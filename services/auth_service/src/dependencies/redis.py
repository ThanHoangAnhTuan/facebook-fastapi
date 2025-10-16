"""Redis dependency providers for FastAPI dependency injection.

This module provides FastAPI dependencies for:
- Redis client connection
- Blacklist service
- Audit service

These dependencies are used throughout the application for token blacklisting,
rate limiting, and security auditing.
"""

import logging

from fastapi import Depends
from redis.asyncio import Redis

from src.services.audit_service import AuditService
from src.services.redis_blacklist_service import RedisBlacklistService
from src.settings import settings

logger = logging.getLogger(__name__)

# Global Redis client instance (initialized in main.py lifespan)
_redis_client: Redis | None = None


def set_redis_client(redis: Redis) -> None:
    """
    Set the global Redis client instance.

    This function should be called during application startup in main.py
    lifespan function to initialize the Redis connection.

    Input:
    - redis (Redis): Redis async client instance

    Output:
    - None

    Side Effects:
    - Sets global _redis_client variable
    - Logs INFO message
    """
    global _redis_client  # noqa: PLW0603
    _redis_client = redis
    logger.info("Redis client initialized for dependency injection")


async def get_redis() -> Redis:
    """
    FastAPI dependency that provides Redis client connection.

    This dependency returns the global Redis client instance that was
    initialized during application startup. Used by other dependencies
    and services that need Redis access.

    Output:
    - Redis: Redis async client instance

    Exceptions:
    - RuntimeError: If Redis client not initialized

    Usage:
        ```python
        @app.get("/endpoint")
        async def endpoint(redis: Redis = Depends(get_redis)):
            await redis.set("key", "value")
        ```

    Note:
    - This dependency does NOT create a new connection per request
    - Uses global connection pool managed by Redis client
    - Connection pooling is configured in RedisSettings
    """
    if _redis_client is None:
        error_msg = (
            "Redis client not initialized. "
            "Ensure set_redis_client() is called during application startup."
        )
        logger.error(error_msg)
        raise RuntimeError(error_msg)

    return _redis_client


async def get_blacklist_service(
    redis: Redis = Depends(get_redis),
) -> RedisBlacklistService | None:
    """
    FastAPI dependency that provides Redis blacklist service.

    This dependency creates a blacklist service instance if Redis is enabled.
    Returns None if Redis is disabled (fail-safe design).

    Input:
    - redis (Redis): Redis client from get_redis dependency

    Output:
    - RedisBlacklistService | None: Blacklist service instance or None if disabled

    Exceptions:
    - Does not raise exceptions
    - Returns None if Redis disabled or initialization fails

    Usage:
        ```python
        @app.post("/logout")
        async def logout(
            blacklist: RedisBlacklistService | None = Depends(get_blacklist_service)
        ):
            if blacklist:
                await blacklist.blacklist_token(token_hash, expires_at)
        ```

    Note:
    - Returns None if Redis is disabled in settings
    - Callers should check for None before using
    - Fail-safe design: Disabled Redis doesn't break authentication
    """
    try:
        # Check if Redis is enabled in settings
        if not settings.redis.enable_redis:
            logger.debug("Redis blacklist disabled in settings, returning None")
            return None

        # Create and return blacklist service
        return RedisBlacklistService(redis)

    except Exception as e:
        # Log error but return None (fail-safe)
        logger.error(
            f"Failed to create blacklist service: {e!s}",
            exc_info=True,
            extra={"fail_safe": True, "returning_none": True},
        )
        return None


async def get_audit_service(
    redis: Redis = Depends(get_redis),
) -> AuditService | None:
    """
    FastAPI dependency that provides security audit service.

    This dependency creates an audit service instance if Redis is enabled.
    Returns None if Redis is disabled (fail-safe design).

    Input:
    - redis (Redis): Redis client from get_redis dependency

    Output:
    - AuditService | None: Audit service instance or None if disabled

    Exceptions:
    - Does not raise exceptions
    - Returns None if Redis disabled or initialization fails

    Usage:
        ```python
        @app.post("/logout-all")
        async def logout_all(
            audit: AuditService | None = Depends(get_audit_service)
        ):
            if audit:
                await audit.log_logout_all_request(user_id, ip)
        ```

    Note:
    - Returns None if Redis is disabled in settings
    - Callers should check for None before using
    - Fail-safe design: Disabled audit doesn't break authentication
    """
    try:
        # Check if Redis is enabled in settings
        if not settings.redis.enable_redis:
            logger.debug("Redis audit disabled in settings, returning None")
            return None

        # Create and return audit service
        return AuditService(redis)

    except Exception as e:
        # Log error but return None (fail-safe)
        logger.error(
            f"Failed to create audit service: {e!s}",
            exc_info=True,
            extra={"fail_safe": True, "returning_none": True},
        )
        return None


async def close_redis() -> None:
    """
    Close Redis connection and cleanup resources.

    This function should be called during application shutdown in main.py
    lifespan function to properly close the Redis connection.

    Output:
    - None

    Side Effects:
    - Closes global Redis client connection
    - Sets _redis_client to None
    - Logs INFO message

    Exceptions:
    - Logs errors but does not raise
    """
    global _redis_client  # noqa: PLW0603

    if _redis_client is not None:
        try:
            await _redis_client.close()
            logger.info("Redis connection closed successfully")
        except Exception as e:
            logger.error(
                f"Error closing Redis connection: {e!s}",
                exc_info=True,
            )
        finally:
            _redis_client = None
