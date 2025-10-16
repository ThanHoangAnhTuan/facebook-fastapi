import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from opentelemetry import trace
from redis.asyncio import Redis

from core.exceptions import ApiException, handle_api_exception
from core.responses import ApiResponse
from core.utils import (
    instrument_fastapi,
    parse_error_code,
    setup_logging,
    setup_opentelemetry,
)
from src.dependencies.redis import close_redis, set_redis_client
from src.middleware import RateLimitMiddleware
from src.routers import routers
from src.settings import close_database, create_db_tables, init_database, settings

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
    - Initializes Redis connection (if enabled)

    Shutdown:
    - Cleans up database resources
    - Cleans up Redis resources

    Args:
        app: FastAPI application instance

    Yields:
        None

    Raises:
        RuntimeError: If database initialization fails (fail fast)
    """
    # Startup
    try:
        # Initialize database
        logger.info("Initializing database connection...")
        init_database(settings.database)
        logger.info(
            f"Database initialized with URL: {settings.database.get_async_database_url()}"
        )

        logger.info("Creating database tables...")
        await create_db_tables()
        logger.info("Database tables created successfully")

        # Initialize Redis if enabled
        if settings.redis.enable_redis:
            try:
                logger.info("Initializing Redis connection...")
                redis_client = Redis.from_url(
                    settings.redis.get_redis_url(),
                    **settings.redis.get_connection_kwargs(),
                )

                # Test Redis connection
                await redis_client.ping()

                # Set global Redis client for dependencies
                set_redis_client(redis_client)

                logger.info(
                    f"Redis initialized successfully: {settings.redis.get_redis_url()}"
                )
            except Exception as redis_error:
                # Log error but don't fail startup (fail-open design)
                logger.error(
                    f"Failed to initialize Redis: {redis_error!s}. "
                    f"Continuing without Redis features (blacklist, rate limiting, audit).",
                    exc_info=True,
                    extra={"fail_open": True, "redis_disabled": True},
                )
        else:
            logger.info("Redis disabled in settings, skipping initialization")

        logger.info("Application startup complete")
    except Exception as e:
        logger.error(f"Failed to initialize application: {e!s}", exc_info=True)
        # Fail fast - raise exception to prevent app startup
        raise RuntimeError(f"Application initialization failed: {e!s}") from e

    yield  # Application is running

    # Shutdown
    logger.info("Application shutdown initiated")

    # Close Redis connection
    if settings.redis.enable_redis:
        try:
            logger.info("Closing Redis connection...")
            await close_redis()
            logger.info("Redis connection closed successfully")
        except Exception as e:
            logger.error(f"Error during Redis cleanup: {e!s}", exc_info=True)

    # Close database connection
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

# Add rate limiting middleware (if Redis enabled)
# NOTE: Middleware is added dynamically after app startup in lifespan
# because it depends on Redis client initialization
if settings.redis.enable_redis and settings.redis.enable_rate_limiting:
    try:

        # Add rate limiting middleware
        # This will be functional after Redis is initialized in lifespan
        app.add_middleware(
            RateLimitMiddleware,
            redis=None,  # Will be set via dependency in dispatch method
            window_seconds=60,
            enable_rate_limiting=settings.redis.enable_rate_limiting,
        )
        logger.info(
            "Rate limiting middleware registered (pending Redis initialization)"
        )
    except Exception as e:
        logger.warning(
            f"Failed to register rate limiting middleware: {e!s}. "
            f"Continuing without rate limiting.",
            exc_info=True,
        )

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
