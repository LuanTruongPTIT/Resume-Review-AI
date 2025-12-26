from asyncio.log import logger
import os

from .api.middleware import RequestIDMiddleware, AuthenticationMiddleware
from fastapi.exceptions import RequestValidationError

from .core.exceptions import custom_http_exception_handler, unhandled_exception_handler, validation_exception_handler
from starlette.middleware.sessions import SessionMiddleware
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .core import settings, setup_logging, async_engine, rabbitmq_manager
from .models import Base
from .api.router.v1 import v1_router
from .api.router.v1 import auth_router
from .api.router import health
from .queues import ALL_QUEUES

@asynccontextmanager
async def lifespan(app: FastAPI):
  # Startup
  async with async_engine.begin() as conn:
    logger.info("Initializing DB models...")
    await conn.run_sync(Base.metadata.create_all)
  
  # Connect to RabbitMQ
  try:
    await rabbitmq_manager.connect()
    # Declare all queues
    for queue_name in ALL_QUEUES:
      await rabbitmq_manager.declare_queue(queue_name)
    logger.info(f"Declared {len(ALL_QUEUES)} RabbitMQ queues")
  except Exception as e:
    logger.warning(f"RabbitMQ connection failed (optional): {e}")
  
  yield
  
  # Shutdown
  await rabbitmq_manager.disconnect()
  await async_engine.dispose()

def create_app() -> FastAPI:
  setup_logging()

  app = FastAPI(
    title = settings.PROJECT_NAME,
    docs_url = "/api/docs",
    openapi_url = "/api/openapi.json",
    lifespan=lifespan
  )

  # Middleware order matters! In Starlette/FastAPI, middleware is executed in LIFO order.
  # The LAST added middleware runs FIRST. So we add CORSMiddleware LAST 
  # to ensure it runs FIRST and handles preflight requests before other middleware.
  
  app.add_middleware(AuthenticationMiddleware)
  app.add_middleware(RequestIDMiddleware)
  app.add_middleware(
    SessionMiddleware, secret_key=settings.SESSION_SECRET_KEY, same_site="lax"
  )
  app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
  )

  app.add_exception_handler(HTTPException, custom_http_exception_handler)
  app.add_exception_handler(RequestValidationError, validation_exception_handler)
  app.add_exception_handler(Exception, unhandled_exception_handler)

  # Include API routers
  app.include_router(health.router, tags=["health"])  # Public health endpoints
  app.include_router(v1_router)

  return app