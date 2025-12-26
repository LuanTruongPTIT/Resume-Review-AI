import logging

from sqlalchemy.ext.asyncio import AsyncSession
from markitdown import MarkItDown

logger = logging.getLogger(__name__)


class ResumeService:
  def __init__(self, db: AsyncSession): 
    self.db = db
    self.md = MarkItDown(enable_plugins=False)
    self.json_a