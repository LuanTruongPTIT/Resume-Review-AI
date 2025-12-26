import json
import logging
import os
import tempfile
import uuid

from ..schemas.pydantic.structured_job import StructuredJobModel
from .exceptions import ResumeValidationError
from pydantic import ValidationError

from ..prompt import prompt_factory
from ..schemas.json import json_schema_factory

from ..models.resume import ProcessedResume, Resume
from ..schemas.pydantic.structured_resume import StructuredResumeModel

from ..agent.manager import AgentManager
from sqlalchemy.ext.asyncio import AsyncSession
from markitdown import MarkItDown

logger = logging.getLogger(__name__)


class ResumeService:
  def __init__(self, db: AsyncSession): 
    self.db = db
    self.md = MarkItDown(enable_plugins=True)
    self.json_agent_manager = AgentManager()
    self._validate_docx_dependencies()

  def _validate_docx_dependencies(self):

    missing_deps = []

    try:
        # from markitdown.converters import DocxConverter
        from markitdown.converters import PdfConverter
        # DocxConverter()
        PdfConverter()
    except ImportError:
        missing_deps.append("markitdown[all]=0.1.2")
    except Exception as e:
         if "MissingDependencyException" in str(e) or "dependencies needed to read .docx files" in str(e):
                missing_deps.append("markitdown[all]==0.1.2 (current installation missing DOCX extras)")
  
  async def convert_and_store_resume(self, file_bytes: bytes, file_type: str, filename: str, content_type: str = "md"):
      with tempfile.NamedTemporaryFile(
          delete=False, suffix=self._get_file_extension(file_type)
      ) as temp_file:
          temp_file.write(file_bytes)
          temp_path = temp_file.name
      
      try:
          try:
              logger.info(f"Resume file path: {temp_path}")
              result = self.md.convert(temp_path)
              logger.info(f"Resume conversion result: {result}")
              text_content = result.text_content
              logger.info(f"Resume content: {text_content}")
          except Exception as e:
              error_msg = str(e)
              if "MissingDependencyException" in error_msg or "DocxConverter" in error_msg:
                  raise Exception(
                      "File conversion failed: maritdown is missing DOCX support."
                      "Please install missing dependencies: pip install 'markitdown[all]==0.1.2' or contact system administrator."
                  ) from e
              elif "docx" in error_msg.lower():
                  raise Exception(
                      f"DOCX file processing failed: {error_msg}"
                      "Please ensure the file is a valid DOCX document."
                  )
              else:
                  raise Exception(
                      f"file conversion failed: {error_msg}") from e
          resume_id = await self._store_resume_in_db(text_content, content_type)

          await self._extract_and_store_structured_resume(
              resume_id=resume_id, resume_text=text_content
          )
          return resume_id
      finally:
          if os.path.exists(temp_path):
              os.remove(temp_path)

  def _get_file_extension(self, file_type: str) -> str:
      if file_type == "application/pdf":
          return ".pdf"
      elif(
          file_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
      ):
          return ".docx"
      return ""
  
  async def _store_resume_in_db(self, text_content:str, content_type: str):
      
      resume_id = str(uuid.uuid4())
      resume = Resume(
          resume_id=resume_id, content=text_content, content_type=content_type
      )

      self.db.add(resume)
      await self.db.flush()
      await self.db.commit()

      return resume_id
  
  async def _extract_and_store_structured_resume(
          self, resume_id, resume_text: str
  ) -> None:
      try:
          structured_resume = await self._extract_structured_json(resume_text)
          logger.info(f"structured_resume: {structured_resume}")
          if not structured_resume:
              logger.error("Structured resume extraction returned None.")
              raise ResumeValidationError(
                  resume=resume_id,
                  message="Failed to extract structured data from resume. Please ensure your resume contains all required sections.",
              )
          processed_resume = ProcessedResume(
                resume_id=resume_id,
                personal_data=json.dumps(
                    structured_resume.get("personal_data", {}))
                if structured_resume.get("personal_data")
                else None,
                experiences=json.dumps(
                    {"experiences": structured_resume.get("experiences", [])}
                )
                if structured_resume.get("experiences")
                else None,
                projects=json.dumps(
                    {"projects": structured_resume.get("projects", [])})
                if structured_resume.get("projects")
                else None,
                skills=json.dumps(
                    {"skills": structured_resume.get("skills", [])})
                if structured_resume.get("skills")
                else None,
                research_work=json.dumps(
                    {"research_work": structured_resume.get(
                        "research_work", [])}
                )
                if structured_resume.get("research_work")
                else None,
                achievements=json.dumps(
                    {"achievements": structured_resume.get("achievements", [])}
                )
                if structured_resume.get("achievements")
                else None,
                education=json.dumps(
                    {"education": structured_resume.get("education", [])}
                )
                if structured_resume.get("education")
                else None,
                extracted_keywords=json.dumps(
                    {
                        "extracted_keywords": structured_resume.get(
                            "extracted_keywords", []
                        )
                    }
                    if structured_resume.get("extracted_keywords")
                    else None
                ),
            )
          self.db.add(processed_resume)
          await self.db.commit()
      except ResumeValidationError: 
          raise
      except Exception as e:
          logger.error(f"Failed to extract structured resume: {e}")
          raise ResumeValidationError(
              resume_id=resume_id,
              message=f"failed to store structured resume data: {str(e)}"
          )
        
  async def _extract_structured_json(
        self, resume_text: str
    ) -> StructuredResumeModel | None:
        """
        Uses the AgentManager+JSONWrapper to ask the LLM to
        return the data in exact JSON schema we need.
        """
        prompt_template = prompt_factory.get("structured_resume")
        prompt = prompt_template.format(
            json.dumps(json_schema_factory.get("structured_resume"), indent=2),
            resume_text,
        )
        logger.info(f"Structured Resume Prompt: {prompt}")
        raw_output = await self.json_agent_manager.run(prompt=prompt)

        try:
            structured_resume: StructuredResumeModel = (
                StructuredResumeModel.model_validate(raw_output)
            )
        except ValidationError as e:
            logger.info(f"Validation error: {e}")
            error_details = []
            for error in e.errors():
                field = " -> ".join(str(loc) for loc in error["loc"])
                error_details.append(f"{field}: {error['msg']}")

            user_friendly_message = "Resume validation failed. " + "; ".join(
                error_details
            )
            raise ResumeValidationError(
                validation_error=user_friendly_message,
                message=f"Resume structure validation failed: {user_friendly_message}",
            )
        return structured_resume.model_dump()

  # async

              