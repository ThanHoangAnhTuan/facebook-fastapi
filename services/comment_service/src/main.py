import logging

from fastapi import FastAPI
from opentelemetry import trace
from src.routers import routers
from src.settings import settings

from core.exceptions import ApiException, handle_api_exception
from core.responses import ApiResponse
from core.utils import (
    instrument_fastapi,
    parse_error_code,
    setup_logging,
    setup_opentelemetry,
)

# Set up stdout logging first
logger = setup_logging()
logger = logging.getLogger(__name__)
logger.info(f"Starting {settings.title} v{settings.version}")

# Set up OpenTelemetry (adds OTLP handler to existing logger)
if settings.opentelemetry.enable_opentelemetry:
    setup_opentelemetry()
    logger.info(
        f"OpenTelemetry configured - logs will be sent to stdout AND OTLP collector at {settings.opentelemetry.otlp_endpoint}"
    )


# Create the FastAPI application
app = FastAPI(
    title=settings.title,
    description=settings.description,
    version=settings.version,
    docs_url=settings.docs_url,
    redoc_url=settings.redoc_url,
    openapi_url=settings.openapi_url,
    debug=settings.debug,
)

# Instrument FastAPI with OpenTelemetry
instrument_fastapi(app)

# Register exception handlers
app.add_exception_handler(ApiException, handle_api_exception)

app.include_router(routers)

# Get tracer for manual span creation
tracer = trace.get_tracer(__name__)


# Root endpoint for health checks
@app.get("/")
async def root():
    return ApiResponse(
        **parse_error_code(20000000),
        data={
            "service": settings.service_name,
            "version": settings.version,
            "environment": settings.environment,
        },
    )
