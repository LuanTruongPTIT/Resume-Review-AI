import logging
import traceback
from uuid import uuid4
from ....core.database import get_db_session
from ....services.exceptions import ResumeValidationError
from ....services.resume_service import ResumeService
from fastapi import (
  APIRouter,
  Depends,
  File,
  HTTPException,
  Request,
  UploadFile,
  status
)
from sqlalchemy.ext.asyncio import AsyncSession

resume_router = APIRouter()
logger = logging.getLogger(__name__)


@resume_router.post(
      "/upload",
      summary="Upload a resume in PDF or DOCX format and store it into DB in HTML/Markdown format"
)
async def upload_resume(
    request: Request,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db_session)
):
  
  request_id = getattr(request.state, "request_id", str(uuid4()))

  allowed_content_types = [
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  ]

  if file.content_type not in allowed_content_types:
    raise HTTPException(
        status_code = status.HTTP_400_BAD_REQUEST,
        detail = "Invalid file type. Only PDF and DOCS files are allowed",
    )
  MAX_FILE_SIZE = 2 * 1024 * 1024

  # try to get size from file object or Content-Length header
  file_size = getattr(file, 'size', None)
  if file_size is None and hasattr(request, 'headers'):
      content_length = request.headers.get('content-length')
      if content_length:
         try:
            file_size = int(content_length)
         except ValueError:
            pass
         
  if file_size and file_size > MAX_FILE_SIZE:
     raise HTTPException(
        status_code=status.HTTP_431_REQUEST_HEADER_FIELDS_TOO_LARGE,
        detail="File size exceeds maximum allowed size of 2MB",
     )
  
  file_bytes = await file.read()
  if not file_bytes:
     raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="File is empty",
     )
  
  if len(file_bytes) > MAX_FILE_SIZE:
     raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Empty file. Please upload a valid file."
     )
  
  try:
     resume_service = ResumeService(db)
     resume_id = await resume_service.convert_and_store_resume(
          file_bytes=file_bytes,
            file_type=file.content_type,
            filename=file.filename,
            content_type="md",
     )
  except ResumeValidationError as e:
     logger.error(f"Resume validation failed: {str(e)}")
     raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=str(e),
     ) from e
  except Exception as e:
     logger.error(
        f"Error processing file: {str(e)} - traceback: {traceback.format_exc()}"
     )
     raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Error processing file",
     ) from e
  
  return {
     "message": f"File {file.filename} successfully processed as MD and stored in the DB",
     "request_id": request_id,
     "resume_id": resume_id
  }
