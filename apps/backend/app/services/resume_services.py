import logging

from ..agent.manager import AgentManager
from sqlalchemy.ext.asyncio import AsyncSession
from markitdown import MarkItDown

logger = logging.getLogger(__name__)


class ResumeService:
  def __init__(self, db: AsyncSession): 
    self.db = db
    self.md = MarkItDown(enable_plugins=False)
    self.json_agent_manager = AgentManager()
    self._validate_docx_dependencies()

  def _validate_docx_dependencies(self):

    missing_deps = []

    try:
        from markitdown.converters import DocxConverter

        DocxConverter()
    except ImportError:
        missing_deps.append("markitdown[all]=0.1.2")
    except Exception as e:
         if "MissingDependencyException" in str(e) or "dependencies needed to read .docx files" in str(e):
                missing_deps.append("markitdown[all]==0.1.2 (current installation missing DOCX extras)")
  
  # async def convert_and_store_resume()