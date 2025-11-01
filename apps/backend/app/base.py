from asyncio.log import logger
import os

from starlette.middleware.sessions import SessionMiddleware
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .core import settings, setup_logging, async_engine
from .models import Base

@asynccontextmanager
async def lifespan(app: FastAPI):
  async with async_engine.begin() as conn:
    logger.info("Initializing DB models...")
    await conn.run_sync(Base.metadata.create_all)
  yield
  await async_engine.dispose()

def create_app() -> FastAPI:
  setup_logging()

  app = FastAPI(
    title = settings.PROJECT_NAME,
    docs_url = "/api/docs",
    openapi_url = "/api/openapi.json",
    lifespan=lifespan
  )

  app.add_middleware(
    SessionMiddleware,secret_key=settings.SESSION_SECRET_KEY, same_site="lax"
  )

  app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
  )

  return app