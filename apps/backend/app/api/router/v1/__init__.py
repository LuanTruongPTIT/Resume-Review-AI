from fastapi import APIRouter

from .resume import resume_router
from .auth import auth_router
v1_router = APIRouter(prefix="/api/v1", tags=["v1"])
v1_router.include_router(auth_router, prefix="/auth")
v1_router.include_router(resume_router, prefix="/resumes")

__all__ = ["v1_router"]