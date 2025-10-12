import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from opentelemetry import trace
from src.routers import routers
from src.settings import close_database, create_db_tables, init_database, settings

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


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.

    Handles startup and shutdown events for the FastAPI application.
    This replaces the deprecated @app.on_event("startup") and @app.on_event("shutdown").

    Startup:
    - Initializes database connection
    - Creates database tables

    Shutdown:
    - Cleans up resources

    Args:
        app: FastAPI application instance

    Yields:
        None

    Raises:
        RuntimeError: If database initialization fails (fail fast)
    """
    # Startup
    try:
        logger.info("Initializing database connection...")
        init_database(settings.database)
        logger.info(
            f"Database initialized with URL: {settings.database.get_async_database_url()}"
        )

        logger.info("Creating database tables...")
        await create_db_tables()
        logger.info("Database tables created successfully")
        logger.info("Application startup complete")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e!s}", exc_info=True)
        # Fail fast - raise exception to prevent app startup
        raise RuntimeError(f"Database initialization failed: {e!s}") from e

    yield  # Application is running

    # Shutdown
    logger.info("Application shutdown initiated")
    try:
        logger.info("Closing database connections...")
        await close_database()
        logger.info("Database connections closed successfully")
    except Exception as e:
        logger.error(f"Error during database cleanup: {e!s}", exc_info=True)
    logger.info("Application shutdown complete")


# Create the FastAPI application with lifespan
app = FastAPI(
    title=settings.title,
    description=settings.description,
    version=settings.version,
    docs_url=settings.docs_url,
    redoc_url=settings.redoc_url,
    openapi_url=settings.openapi_url,
    debug=settings.debug,
    lifespan=lifespan,  # Use modern lifespan pattern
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
