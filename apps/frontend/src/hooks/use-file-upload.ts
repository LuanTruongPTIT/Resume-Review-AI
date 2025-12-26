/* eslint-disable react-hooks/exhaustive-deps */

"use client";

import {
  useCallback,
  useRef,
  useState,
  // type DragEvent,
  type ChangeEvent,
  type InputHTMLAttributes
} from 'react'
export type FileMetadata = {
  name: string;
  size: number;
  type: string;
  url: string;
  id: string;
  uploaded: boolean;
  uploadError?: string;
}

export type FileWithPreview = {
  file: File | FileMetadata // Can be File initially, then FileMetadata post-upload
  id: string // Unique ID for this FileWithPreview item
  preview?: string // URL for preview, e.g., object URL for images
}

export type FileUploadState = {
  files: FileWithPreview[]
  isDragging: boolean
  errors: string[]
  isUploadingGlobal: boolean
}

export type FileUploadActions = {
  addFiles: (files: FileList | File[]) => void
  removeFile: (id: string) => void
  clearFiles: () => void
  clearErrors: () => void
  // handleDragEnter: (e: DragEvent<HTMLElement>) => void
  // handleDragLeave: (e: DragEvent<HTMLElement>) => void
  // handleDragOver: (e: DragEvent<HTMLElement>) => void
  // handleDrop: (e: DragEvent<HTMLElement>) => void
  openFileDialog: () => void
  getInputProps: (
    props?: InputHTMLAttributes<HTMLInputElement>
  ) => InputHTMLAttributes<HTMLInputElement> & {
    ref: React.Ref<HTMLInputElement>
  }
}

export type FileUploadOptions = {
  maxFiles?: number
  maxSize?: number
  accept?: string
  multiple?: boolean
  initialFiles?: FileMetadata[]
  onFilesChange?: (file: FileWithPreview[]) => void
  onFilesAdded?: (addedFiles: FileWithPreview[]) => void
  onUploadSuccess?: (uploadedFile: FileWithPreview, response: Record<string, unknown>) => void
  onUploadError?: (file: FileWithPreview, error: string) => void
  uploadUrl?: string
}

export const formatBytes = (bytes: number, decimals = 2): string => {
  if (bytes === 0) return "0 Bytes"
  const k = 1024
  const dm = decimals < 0 ? 0 : decimals
  const sizes = ["Bytes", "KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB"]
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return `${parseFloat((bytes / k ** i).toFixed(dm))} ${sizes[i]}`
}


export const useFileUpload = (
  options: FileUploadOptions = {}
): [FileUploadState, FileUploadActions] => {
  const {
    maxFiles = Infinity,
    maxSize = Infinity,
    accept = "*/*",
    multiple = false,
    initialFiles = [],
    onFilesChange,
    onFilesAdded,
    onUploadSuccess,
    onUploadError,
    uploadUrl,
  } = options

  const [state, setState] = useState<FileUploadState>({
    files: initialFiles.map((fileMeta) => ({
      file: fileMeta,
      id: fileMeta.id,
      preview: fileMeta.url,
    })),
    isDragging: false,
    errors: [],
    isUploadingGlobal: false,
  })

  const inputRef = useRef<HTMLInputElement>(null)

  const validateFile = useCallback(
    (file: File): string | null => {
      if (file.size > maxSize) {
        return `File is too large. Max size: ${formatBytes(maxSize)}`
      }

      if (accept !== "*/*" && accept !== "*") {
        const acceptedTypes = accept.split(",").map((type) => type.trim().toLowerCase())
        const fileType = file.type.toLowerCase()
        const fileName = file.name.toLowerCase()
        const fileExtension = `.${fileName.split(".").pop()}`

        const isAccepted = acceptedTypes.some((type) => {
          if (type.startsWith(".")) {
            return fileExtension === type
          }

          if (type.endsWith("/*")) {
            const baseType = type.slice(0, -2)
            return fileType.startsWith(baseType)
          }
          return fileType === type
        })

        if (!isAccepted) {
          return `File type not accepted. Accepted types: ${acceptedTypes.join(", ")}`
        }
      }

      return null
    },
    [accept, maxSize]
  )

  const createPreview = useCallback((file: File): string | undefined => {
    if (file.type.startsWith("image/")) {
      return URL.createObjectURL(file)
    }
    return undefined
  }, [])

  const generateUniqueId = useCallback((file: File): string => {
    return `${file.name}-${file.size}-${file.lastModified}-${Math.random().toString(36).substring(2, 9)}`
  }, [])

  const _uploadFileInternal = async (fileToUpload: FileWithPreview) => {
    if (!(fileToUpload.file instanceof File)) {
      const errorMsg = `Cannot upload "${(fileToUpload.file as FileMetadata).name}"; it's not a valid file object for direct upload.`;

      const updatedFileWithMetaError: FileWithPreview = {
        ...fileToUpload,
        file: {
          ...(fileToUpload.file as FileMetadata),
          uploadError: errorMsg,
          uploaded: false
        }
      };

      setState(prev => ({
        ...prev,
        files: prev.files.map(f => f.id === updatedFileWithMetaError.id ? updatedFileWithMetaError : f),
        errors: [...prev.errors, errorMsg],
        isUploadingGlobal: false
      }));

      onUploadError?.(updatedFileWithMetaError, errorMsg)
      return;
    }

    if (!uploadUrl) {
      const errorMsg = "Upload URL is not configured.";
      console.warn(errorMsg, "File not uploaded:", fileToUpload.file.name);

      const fileWithConfigError: FileWithPreview = {
        ...fileToUpload,
        file: {
          name: fileToUpload.file.name,
          size: fileToUpload.file.size,
          type: fileToUpload.file.type,
          id: fileToUpload.id,
          url: fileToUpload.preview || '',
          uploaded: false,
          uploadError: errorMsg
        }
      };

      setState(prev => ({
        ...prev,
        files: prev.files.map(f => f.id === fileWithConfigError.id ? fileWithConfigError : f),
        errors: [...prev.errors, errorMsg],
        isUploadingGlobal: false
      }));

      onUploadError?.(fileWithConfigError, errorMsg)
      return;
    }

    const formData = new FormData();
    formData.append("file", fileToUpload.file);

    setState(prev => ({ ...prev, isUploadingGlobal: true, errors: [] }));

    try {
      const response = await fetch(uploadUrl,
        {
          method: "POST",
          body: formData
        });

      let responseData: Record<string, unknown> = {};
      const contentType = response.headers.get("content-type");

      if (!response.ok) {
        let errorDetail = `Upload failed for ${fileToUpload.file.name}. Status: ${response.status} ${response.statusText}`;
        const errorText = await response.text();
        errorDetail += `- Server response: ${errorText.substring(0, 200)}${errorText.length > 200 ? '...' : ''}`;
        throw new Error(errorDetail);
      }

      if (contentType && contentType.includes("application/json")) {
        responseData = await response.json() as Record<string, unknown>;
      } else {
        // Handle non-JSON or missing Content-Type response if necessary,
        // or assume success if response.ok and no JSON is expected for some cases.
        // For now, we'll assume JSON is expected on success.
        console.warn(`Response for ${fileToUpload.file.name} was not JSON. Content-Type: ${contentType}`);
        // If JSON is strictly required, this could be an error condition:
        // throw new Error(`Unexpected response type: ${contentType}. Expected JSON.`);
      }

      const successfullyUploadedFile: FileWithPreview = {
        ...fileToUpload,
        file: {
          // This is FileMetadata
          name: fileToUpload.file.name,
          size: fileToUpload.file.size,
          type: fileToUpload.file.type,
          id: fileToUpload.id, // Use existing FileWithPreview ID as FileMetadata ID
          url:
            typeof responseData.file_url === 'string'
              ? responseData.file_url // Assuming server returns 'file_url'
              : typeof responseData.url === 'string'
                ? responseData.url
                : fileToUpload.preview || '',
          uploaded: true,
        },
      };

      setState((prev) => {
        const updatedFiles = prev.files.map((f) =>
          f.id === successfullyUploadedFile.id ? successfullyUploadedFile : f
        );
        onUploadSuccess?.(successfullyUploadedFile, responseData);
        return {
          ...prev,
          files: updatedFiles,
          isUploadingGlobal: false,
        };
      })
    } catch (error) {
      const errorMessage =
        error instanceof Error
          ? error.message
          : `Error uploading ${(fileToUpload.file as File).name}.`;
      const fileWithError: FileWithPreview = {
        ...fileToUpload,
        file: {
          // This is FileMetadata
          name: (fileToUpload.file as File).name,
          size: (fileToUpload.file as File).size,
          type: (fileToUpload.file as File).type,
          id: fileToUpload.id,
          url: fileToUpload.preview || '',
          uploaded: false,
          uploadError: errorMessage,
        },
      };
      setState((prev) => {
        const updatedFiles = prev.files.map((f) => (f.id === fileWithError.id ? fileWithError : f));
        // Add to general errors in addition to specific file error
        const newErrors = prev.errors.filter((e) => !e.includes(fileWithError.file.name)); // Avoid duplicate general messages for the same file
        newErrors.push(errorMessage);

        onUploadError?.(fileWithError, errorMessage);
        return { ...prev, files: updatedFiles, errors: newErrors, isUploadingGlobal: false };
      });
    }
  }

  const addFilesAndUpload = useCallback(
    (newFilesInput: FileList | File[]) => {
      if (state.isUploadingGlobal) return; // Don't add if already uploading (for single mode primarily)
      if (!newFilesInput || newFilesInput.length === 0) return;

      const newFilesArray = Array.from(newFilesInput);
      const currentValidationErrors: string[] = []; // Local to this call

      // For single file mode, if a file already exists (even if being uploaded or failed), replace it.
      if (!multiple && state.files.length > 0) {
        state.files.forEach((fwp) => {
          // Revoke old preview
          if (fwp.preview && fwp.file instanceof File && fwp.file.type.startsWith('image/')) {
            URL.revokeObjectURL(fwp.preview);
          }
        });
        setState((prev) => ({ ...prev, files: [], errors: [] })); // Clear existing files and their errors
      } else {
        setState((prev) => ({ ...prev, errors: [] })); // Clear general errors for new batch
      }

      if (!multiple && newFilesArray.length > 1) {
        currentValidationErrors.push('Please select only one file.');
        setState((prev) => ({ ...prev, errors: currentValidationErrors }));
        if (inputRef.current) inputRef.current.value = '';
        return;
      }

      if (
        multiple &&
        maxFiles !== Infinity &&
        state.files.length + newFilesArray.length > maxFiles
      ) {
        currentValidationErrors.push(`You can only upload a maximum of ${maxFiles} files.`);
        setState((prev) => ({ ...prev, errors: [...prev.errors, ...currentValidationErrors] }));
        if (inputRef.current) inputRef.current.value = '';
        return;
      }

      const filesToProcess: FileWithPreview[] = [];

      for (const file of newFilesArray) {
        if (!(file instanceof File)) continue; // Skip if not a File object

        // Duplicate check (more robust for multiple additions)
        const isDuplicate =
          !multiple && state.files.length > 0
            ? false // In single mode, we already cleared
            : state.files.some(
              (existingFwp) =>
                existingFwp.file.name === file.name &&
                existingFwp.file.size === file.size &&
                (existingFwp.file instanceof File
                  ? existingFwp.file.lastModified === file.lastModified
                  : true)
            );
        if (isDuplicate) continue;

        const validationError = validateFile(file);
        if (validationError) {
          currentValidationErrors.push(validationError);
        } else {
          filesToProcess.push({
            file, // Actual File object
            id: generateUniqueId(file),
            preview: createPreview(file),
          });
        }
      }

      if (currentValidationErrors.length > 0) {
        setState((prev) => ({ ...prev, errors: [...prev.errors, ...currentValidationErrors] }));
        if (inputRef.current) inputRef.current.value = '';
        return;
      }

      if (filesToProcess.length > 0) {
        const filesToAddUpdate = !multiple ? filesToProcess.slice(0, 1) : filesToProcess;

        setState((prev) => {
          const updatedFilesState = !multiple
            ? filesToAddUpdate
            : [...prev.files, ...filesToAddUpdate];
          onFilesChange?.(updatedFilesState); // Call with the full list
          onFilesAdded?.(filesToAddUpdate); // Call with only the newly added valid files
          return {
            ...prev,
            files: updatedFilesState,
          };
        });

        if (uploadUrl) {
          filesToAddUpdate.forEach((fileToUpload) => _uploadFileInternal(fileToUpload));
        } else {
          console.warn('uploadUrl not provided. Files added locally but not uploaded.');
          // If no uploadUrl, mark files as 'pending' or similar if needed, or convert to FileMetadata locally
          const filesAsMetadataLocally = filesToAddUpdate.map((fwp) => ({
            ...fwp,
            file: {
              // Convert to FileMetadata to indicate they are processed by the hook
              name: (fwp.file as File).name,
              size: (fwp.file as File).size,
              type: (fwp.file as File).type,
              id: fwp.id,
              url: fwp.preview || '', // Use preview as URL if no upload
              uploaded: false, // Not uploaded
              uploadError: 'Upload URL not configured',
            } as FileMetadata,
          }));

          setState((prev) => {
            const updatedFiles = prev.files.map((existingFile) => {
              const found = filesAsMetadataLocally.find(
                (processedFile) => processedFile.id === existingFile.id
              );
              return found || existingFile;
            });
            return { ...prev, files: updatedFiles };
          });
        }
      }

      if (inputRef.current) {
        inputRef.current.value = '';
      }
    },
    [
      state.isUploadingGlobal,
      state.files, // Critical for logic within
      multiple,
      maxFiles,
      uploadUrl,
      validateFile,
      generateUniqueId,
      createPreview, // Other useCallback deps
      onFilesChange,
      onFilesAdded, // Callbacks
      // _uploadFileInternal is not directly a dep but its logic is tied to uploadUrl etc.
      // setState itself is stable.
    ]
  );

  const handleFileChange = useCallback(
    (e: ChangeEvent<HTMLInputElement>) => {
      // isUploadingGlobal check is handled within addFilesAndUpload for single mode
      if (e.target.files && e.target.files.length > 0) {
        addFilesAndUpload(e.target.files); // This is addFilesAndUpload
      }
    },
    [addFilesAndUpload] // addFilesAndUpload is from useCallback
  );

  const openFileDialog = useCallback(() => {
    if (state.isUploadingGlobal && !multiple) return;
    if (!multiple && state.files.length > 0) return;
    if (inputRef.current) {
      inputRef.current.click();
    }
  }, [state.isUploadingGlobal, state.files.length, multiple]);

  const getInputProps = useCallback(
    (props?: InputHTMLAttributes<HTMLInputElement>) => ({
      ...props,
      ref: inputRef,
      type: 'file',
      onChange: handleFileChange,
      accept: accept,
      multiple: multiple,
      // Disable if global upload is happening (especially for single mode)
      // or if it's single mode and a file is already present.
      disabled: (state.isUploadingGlobal && !multiple) || (!multiple && state.files.length > 0),
      style: { display: 'none', ...props?.style },
    }),
    [handleFileChange, accept, multiple, state.isUploadingGlobal, state.files.length]
  );

  const removeFile = useCallback((id: string) => {
    setState((prev) => {
      const fileToRemove = prev.files.find((file) => file.id === id);
      if (
        fileToRemove?.preview &&
        fileToRemove.file instanceof File &&
        fileToRemove.file.type.startsWith('image/')
      ) {
        URL.revokeObjectURL(fileToRemove.preview);
      }

      const newFiles = prev.files.filter((file) => file.id !== id);
      onFilesChange?.(newFiles);

      let updatedErrors = prev.errors;
      if (fileToRemove?.file?.name) {
        updatedErrors = prev.errors.filter((err) => !err.includes(fileToRemove.file.name));
      }

      if (newFiles.length === 0) {
        updatedErrors = [];
      }

      if (inputRef.current && newFiles.length === 0) {
        inputRef.current.value = '';
      }
      return {
        ...prev,
        files: newFiles,
        errors: updatedErrors,
        isUploadingGlobal: newFiles.length > 0 ? prev.isUploadingGlobal : false,
      }
    })
  },
    [onFilesChange]
  )

  const clearErrors = useCallback(() => {
    setState((prev) => ({
      ...prev,
      errors: []
    }))
  }, [onFilesChange])

  const clearFiles = useCallback(() => {
    setState((prev) => {
      prev.files.forEach((fwp) => {
        if (fwp.preview && fwp) {

        }
      })
    })
  })
  return [
    state,
    {
      addFiles: addFilesAndUpload,
      openFileDialog,
      getInputProps,
      removeFile,
      clearErrors
    }
  ]
}