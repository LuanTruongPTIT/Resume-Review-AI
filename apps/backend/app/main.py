from .base import create_app
import uvicorn
import os
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.asyncpg import AsyncPGInstrumentor
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry import trace

# OTEL_EXPORTER = os.getenv(
#     "OPENTELEMETRY_COLLECTOR_ENDPOINT", "http://localhost:4318/v1/traces")

# provider = TracerProvider(
#     resource=Resource.create({SERVICE_NAME: "resume-backend-fastapi"})
# )
# processor = BatchSpanProcessor(OTLPSpanExporter(
#     endpoint=OTEL_EXPORTER))
# provider.add_span_processor(processor)
# trace.set_tracer_provider(provider)


app = create_app()

# # instrument FastAPI after app init
# FastAPIInstrumentor().instrument_app(app)
# # instrument asyncpg nếu có truy cập Postgres async
# AsyncPGInstrumentor().instrument()

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
