"""Health check endpoint for monitoring and load balancers."""

import logging

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.responses import ApiResponse
from core.utils import get_current_utc_datetime
from src.settings import get_db, settings

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


@router.get(
    "/health",
    response_model=ApiResponse,
    summary="Health check endpoint",
    description="Check service health status including database connectivity",
)
async def health_check(db: AsyncSession = Depends(get_db)) -> ApiResponse:
    """Health check endpoint for monitoring and load balancers.

    Performs checks on:
    - Service availability
    - Database connectivity
    - Timestamp generation

    Returns HTTP 200 if healthy, HTTP 503 if unhealthy.

    Args:
        db: Database session for connectivity check.

    Returns:
        ApiResponse with health status details.

    Example Response (Healthy):
        {
            "error_code": 0,
            "status_code": 200,
            "message": "Service healthy",
            "data": {
                "service": "auth_service",
                "version": "1.0.0",
                "status": "healthy",
                "database": "connected",
                "timestamp": "2025-10-15T12:00:00Z"
            }
        }

    Example Response (Unhealthy):
        {
            "error_code": 50003016,
            "status_code": 503,
            "message": "Service unhealthy",
            "data": {
                "service": "auth_service",
                "version": "1.0.0",
                "status": "unhealthy",
                "database": "disconnected",
                "error": "Database connection failed",
                "timestamp": "2025-10-15T12:00:00Z"
            }
        }
    """
    try:
        # Test database connectivity
        await db.execute(select(1))
        db_healthy = True
        db_status = "connected"
        db_error = None

    except Exception as e:
        logger.error(f"Health check failed - Database error: {e!s}", exc_info=True)
        db_healthy = False
        db_status = "disconnected"
        db_error = str(e)

    # Determine overall health status
    is_healthy = db_healthy
    status_code = 200 if is_healthy else 503
    error_code = 0 if is_healthy else 50003016

    # Build response data
    health_data = {
        "service": settings.service_name,
        "version": settings.version,
        "status": "healthy" if is_healthy else "unhealthy",
        "database": db_status,
        "timestamp": get_current_utc_datetime().isoformat(),
    }

    # Add error details if unhealthy
    if not is_healthy and db_error:
        health_data["error"] = db_error

    logger.info(
        f"Health check completed - Status: {health_data['status']}, "
        f"Database: {db_status}"
    )

    return ApiResponse(
        error_code=error_code,
        status_code=status_code,
        message="Service healthy" if is_healthy else "Service unhealthy",
        data=health_data,
    )


@router.get(
    "/health/ready",
    response_model=ApiResponse,
    summary="Readiness check endpoint",
    description="Check if service is ready to accept traffic",
)
async def readiness_check(db: AsyncSession = Depends(get_db)) -> ApiResponse:
    """Readiness check endpoint for Kubernetes readiness probes.

    Checks if the service is ready to accept traffic. Similar to health check
    but may include additional checks for dependencies.

    Args:
        db: Database session for connectivity check.

    Returns:
        ApiResponse with readiness status.
    """
    try:
        # Test database connectivity
        await db.execute(select(1))

        return ApiResponse(
            error_code=0,
            status_code=200,
            message="Service ready",
            data={
                "service": settings.service_name,
                "ready": True,
                "timestamp": get_current_utc_datetime().isoformat(),
            },
        )

    except Exception as e:
        logger.error(f"Readiness check failed: {e!s}", exc_info=True)

        return ApiResponse(
            error_code=50003016,
            status_code=503,
            message="Service not ready",
            data={
                "service": settings.service_name,
                "ready": False,
                "error": str(e),
                "timestamp": get_current_utc_datetime().isoformat(),
            },
        )


@router.get(
    "/health/live",
    response_model=ApiResponse,
    summary="Liveness check endpoint",
    description="Check if service is alive (for Kubernetes liveness probes)",
)
async def liveness_check() -> ApiResponse:
    """Liveness check endpoint for Kubernetes liveness probes.

    Simple check that the service is running. Does not check dependencies.
    If this fails, Kubernetes will restart the pod.

    Returns:
        ApiResponse with liveness status (always returns 200 if reachable).
    """
    return ApiResponse(
        error_code=0,
        status_code=200,
        message="Service alive",
        data={
            "service": settings.service_name,
            "alive": True,
            "timestamp": get_current_utc_datetime().isoformat(),
        },
    )
