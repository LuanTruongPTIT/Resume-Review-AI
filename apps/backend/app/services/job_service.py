import json
import logging
import uuid

from typing import Dict, List, Optional
from apps.backend.app.agent.manager import AgentManager
from apps.backend.app.models.job import Job, ProcessedJob
from apps.backend.app.models.resume import Resume
from apps.backend.app.prompt import prompt_factory
from apps.backend.app.schemas.json import json_schema_factory
from apps.backend.app.schemas.pydantic.structured_job import StructuredJobModel
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

class JobService:
  def __init__(self, db: AsyncSession):
    self.db = db
    self.json_agent_manager = AgentManager()


  async def _extract_structured_json(
    self, job_description_text: str
  ) -> Dict[str, any] | None:
    prompt_template = prompt_factory.get("structured_job")
    prompt = prompt_template.format(
            json.dumps(json_schema_factory.get("structured_job"), indent=2),
            job_description_text,
        )
    logger.info(f"Structured Job Prompt: {prompt}")
    raw_output = await self.json_agent_manager.run(prompt=prompt)
    
    try:
       structured_job: StructuredJobModel = StructuredJobModel.model_validate(raw_output)
    
    except ValidationError as e:
      logger.info(f"Validation error: {e}")
      error_details = []
      for error in e.errors():
          logger.info(f"Validation error: {error}")
          field = " -> ".join(str(loc) for loc in error["loc"])
          error_details.append(f"{field}: {error['msg']}")
          
      logger.info(f"Validation error details: {error_details}")
      return None

    return structured_job.model_dump(mode="json")
  

  async def _extract_and_store_structured_job(
        self, job_id, job_description_text: str
  ):
    structured_job = await self._extract_structured_json(job_description_text)
    if not structured_job:
       logger.info("Structured job extraction failed.")
       return None
    
    processed_job = ProcessedJob(
            job_id=job_id,
            job_title=structured_job.get("job_title"),
            company_profile=json.dumps(structured_job.get("company_profile"))
            if structured_job.get("company_profile")
            else None,
            location=json.dumps(structured_job.get("location"))
            if structured_job.get("location")
            else None,
            date_posted=structured_job.get("date_posted"),
            employment_type=structured_job.get("employment_type"),
            job_summary=structured_job.get("job_summary"),
            key_responsibilities=json.dumps(
                {"key_responsibilities": structured_job.get("key_responsibilities", [])}
            )
            if structured_job.get("key_responsibilities")
            else None,
            qualifications=json.dumps(structured_job.get("qualifications", []))
            if structured_job.get("qualifications")
            else None,
            compensation_and_benfits=json.dumps(
                structured_job.get("compensation_and_benfits", [])
            )
            if structured_job.get("compensation_and_benfits")
            else None,
            application_info=json.dumps(structured_job.get("application_info", []))
            if structured_job.get("application_info")
            else None,
            extracted_keywords=json.dumps(
                {"extracted_keywords": structured_job.get("extracted_keywords", [])}
            )
            if structured_job.get("extracted_keywords")
            else None,
        )
    
    self.db.add(processed_job)
    await self.db.flush()
    await self.db.commit()

    return job_id
  
  async def create_and_store_job(self, job_data: dict) -> List[str]:
     resume_id = str(job_data.get("resume_id"))

     if not await self._is_resume_available("resume_id"):
        raise AssertionError(
           f"Resume corresponding to resume_id {resume_id} does not exist."
        )
     job_ids = []
     for job_description in job_data.get("job_descriptions", []):
        job_id = str(uuid.uuid4())
        job = Job(job_id=job_id, resume_id=str(resume_id), content=job_description)

        self.db.add(job)
        
        await self._extract_and_store_structured_job(job_id, job_description)
        logger.info(f"Job ID: {job_id}")
        job_ids.append(job_id)

     await self.db.flush()
     await self.db.commit()

     return job_ids
  
  async def _is_resume_available(self, resume_id: str) -> bool:
     
     query = select(Resume).where(Resume.resume_id == resume_id)
     result = await self.db.scalar(query)

     return result is not None
  
  # async def get_job_with_processed_data(self, job_id: str) -> Optional[Dict]:
     