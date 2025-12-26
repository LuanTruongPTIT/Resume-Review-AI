"use client";

import {
  FileMetadata,
  formatBytes,
  useFileUpload,
} from "@/src/hooks/use-file-upload";
import {
  AlertCircleIcon,
  Loader2Icon,
  PaperclipIcon,
  UploadIcon,
  XIcon,
} from "lucide-react";
import { useState } from "react";
import { Button } from "../ui/button";

const acceptedFileTypes = [
  "application/pdf", // .pdf
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document", // .docx
];

const acceptString = acceptedFileTypes.join(",");
const API_RESUME_UPLOAD_URL = `${process.env.NEXT_PUBLIC_API_URL}/api/v1/resumes/upload`; // API endpoint

export default function FileUpload() {
  const maxSize = 2 * 1024 * 1024; // 2MB
  const [uploadFeedback, setUploadFeedback] = useState<{
    type: "success" | "error";
    message: string;
  } | null>(null);
  const [
    { files, isDragging, errors: validationOrUploadErrors, isUploadingGlobal },
    { openFileDialog, getInputProps, removeFile },
  ] = useFileUpload({
    maxSize,
    accept: acceptString,
    multiple: false,
    uploadUrl: API_RESUME_UPLOAD_URL,
    onUploadSuccess: (uploadedFile, response) => {
      console.log("Upload successful:", uploadedFile, response);
      const data = response as Record<string, unknown> & { resume_id?: string };
      const resumeId = typeof data.resume_id === "string" ? data.resume_id : "";

      if (!resumeId) {
        console.error("Missing resume_id in upload response", response);
        setUploadFeedback({
          type: "error",
          message: "Upload succeeded but no resume ID received.",
        });
        return;
      }
      setUploadFeedback({
        type: "success",
        message: `${(uploadedFile.file as FileMetadata).name} uploaded successfully!`,
      });
    },

    onUploadError: (file, errorMsg) => {
      console.error("Upload error:", file, errorMsg);
      setUploadFeedback({
        type: "error",
        message: errorMsg,
      });
    },

    onFilesChange: (currentFiles) => {
      if (currentFiles.length === 0) {
        setUploadFeedback(null);
      }
    },
  });

  const currentFile = files[0];

  const displayErrors =
    uploadFeedback?.type === "error"
      ? [uploadFeedback.message]
      : validationOrUploadErrors;

  const handleRemoveFile = (id: string) => {
    removeFile(id);
    setUploadFeedback(null);
  };

  return (
    <div className="flex w-full flex-col gap-4 rounded-lg">
      <div
        role="button"
        onClick={
          !currentFile && !isUploadingGlobal ? openFileDialog : undefined
        }
        className={`relative rounded-xl border-2 border-dashed transition-all duration-300 ease-in-out
          ${
            currentFile || isUploadingGlobal
              ? "cursor-not-allowed opacity-70 border-gray-700"
              : "cursor-pointer border-gray-600 hover:border-primary hover:bg-gray-900/70 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-background"
          }
              ${
                isDragging && !isUploadingGlobal
                  ? "border-primary bg-primary/10"
                  : "bg-gray-900/50"
              }
          `}
        aria-disabled={Boolean(currentFile) || isUploadingGlobal}
        aria-label={
          currentFile
            ? "File selected. Remove to upload another."
            : "File upload dropzone. Drag & drop or click to browse."
        }
      >
        <div className="flex min-h-48 w-full flex-col items-center justify-center p-6 text-center">
          <input {...getInputProps()} />
          {isUploadingGlobal ? (
            <>
              <Loader2Icon className="mb-4 size-10 animate-spin text-primary" />
              <p className="text-lg font-semibold text-white">Uploading...</p>
              <p className="text-sm text-muted-foreground">
                Your file is being processed.
              </p>
            </>
          ) : (
            <>
              <div className="mb-4 flex size-12 items-center justify-center rounded-full border border-gray-700 bg-gray-800 text-gray-400">
                <UploadIcon className="size-6" />
              </div>
              <p className="mb-1 text-lg font-semibold text-white">
                {currentFile ? "File Ready" : "Upload Your Resume"}
              </p>
              <p className="text-sm text-muted-foreground">
                {currentFile
                  ? currentFile.file.name // name is on both File and FileMetadata
                  : `Drag & drop or click (PDF, DOCX up to ${formatBytes(
                      maxSize
                    )})`}
              </p>
            </>
          )}
        </div>
      </div>

      {displayErrors.length > 0 &&
        !isUploadingGlobal &&
        (!uploadFeedback || uploadFeedback.type === "error") && (
          <div
            className="rounded-md border border-destructive/50 bg-destructive/10 p-3 text-sm text-destructive"
            role="alert"
          >
            <div className="flex items-start gap-2">
              <AlertCircleIcon className="mt-0.5 size-5 shrink-0" />
              <div>
                <p className="font-semibold">Error</p>
                {displayErrors.map((error, index) => (
                  <p key={index}>{error}</p>
                ))}
              </div>
            </div>
          </div>
        )}
      {currentFile && !isUploadingGlobal && (
        <div className="rounded-xl border border-gray-700 bg-background/60 p-4">
          <div className="flex items-center justify-between gap-3">
            <div className="flex min-w-0 items-center gap-3">
              <PaperclipIcon className="size-5 shrink-0 text-muted-foreground" />
              <div className="min-w-0 flex-1">
                <p className="truncate text-sm font-medium text-white">
                  {currentFile.file.name}{" "}
                  {/* name is on both File and FileMetadata */}
                </p>
                <p className="text-xs text-muted-foreground">
                  {formatBytes(currentFile.file.size)} -{" "}
                  {/* size is on both File and FileMetadata */}
                  {/* After upload attempt, .file is FileMetadata */}
                  {(currentFile.file as FileMetadata).uploaded === true
                    ? "Uploaded"
                    : (currentFile.file as FileMetadata).uploadError
                      ? "Upload failed"
                      : "Pending upload"}
                </p>
              </div>
            </div>
            <Button
              size="icon"
              variant="ghost"
              className="size-8 shrink-0 text-muted-foreground hover:text-white"
              onClick={() => handleRemoveFile(currentFile.id)}
              aria-label="Remove file"
              disabled={isUploadingGlobal}
            >
              <XIcon className="size-5" />
            </Button>
          </div>
          {/* Display uploadError if it exists on FileMetadata */}
          {(currentFile.file as FileMetadata).uploadError && (
            <p className="mt-2 text-xs text-destructive">
              Error: {(currentFile.file as FileMetadata).uploadError}
            </p>
          )}
        </div>
      )}
    </div>
  );
}
