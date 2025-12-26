"""
Health check endpoints for Kubernetes liveness and readiness probes.
"""
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.database import get_sync_db_session

router = APIRouter()


@router.get("/health")
async def health_check() -> dict[str, Any]:
    """
    Basic health check endpoint for Kubernetes liveness probe.
    Returns 200 if the application is running.
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "resume-review-backend"
    }


@router.get("/health/ready")
def readiness_check(
    db: Session = Depends(get_sync_db_session)
) -> dict[str, Any]:
    """
    Readiness check endpoint for Kubernetes readiness probe.
    Verifies database connectivity before accepting traffic.
    """
    try:
        # Test database connection
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return {
        "status": "ready" if db_status == "connected" else "not_ready",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": {
            "database": db_status
        }
    }


@router.get("/health/live")
async def liveness_check() -> dict[str, Any]:
    """
    Liveness check endpoint - lightweight check that app is responding.
    """
    return {"status": "alive"}
