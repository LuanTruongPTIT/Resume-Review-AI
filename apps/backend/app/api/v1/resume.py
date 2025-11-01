import logging
from uuid import uuid4
from app.core.database import get_db_session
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