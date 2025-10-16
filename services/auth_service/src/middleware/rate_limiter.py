"""Rate limiting middleware using Redis sliding window algorithm.

This middleware provides per-endpoint, per-user rate limiting with:
- Sliding window algorithm using Redis ZSET
- Configurable per-endpoint limits
- Rate limit headers in responses (X-RateLimit-*)
- Per-IP fallback for unauthenticated requests
- Fail-open design (don't block on Redis errors)

Performance: <2ms overhead per request under normal conditions
"""

import logging
import time
from collections.abc import Callable

from fastapi import Request, Response
from redis.asyncio import Redis
from starlette.middleware.base import BaseHTTPMiddleware

from core.exceptions import ApiException
from core.utils import parse_error_code

logger = logging.getLogger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware using Redis sliding window algorithm.

    This middleware implements per-endpoint rate limiting using Redis ZSET
    for sliding window tracking. Features include:
    - Per-user rate limiting for authenticated requests
    - Per-IP rate limiting for unauthenticated requests
    - Configurable limits per endpoint
    - Rate limit headers in responses
    - Fail-open design for high availability

    Rate Limits:
    - /api/v1/auth/logout: 10 requests/user/minute
    - /api/v1/auth/logout-all: 3 requests/user/minute
    - /api/v1/auth/refresh: 60 requests/user/minute

    Headers Added:
    - X-RateLimit-Limit: Maximum requests allowed in window
    - X-RateLimit-Remaining: Requests remaining in current window
    - X-RateLimit-Reset: Unix timestamp when window resets

    Performance:
    - Redis commands per request: 4-5 (ZREMRANGEBYSCORE, ZCARD, ZADD, EXPIRE)
    - Target latency overhead: <2ms
    - Fail-open: Redis errors don't block requests
    """

    def __init__(
        self,
        app,
        redis: Redis | None = None,
        window_seconds: int = 60,
        enable_rate_limiting: bool = True,
    ):
        """Initialize rate limiting middleware with Redis and configuration.

        Input:
        - app: FastAPI application instance
        - redis (Redis | None): Redis async client connection (if None, will get from dependency)
        - window_seconds (int): Time window for rate limiting in seconds (default: 60)
        - enable_rate_limiting (bool): Feature flag to enable/disable rate limiting

        Side Effects:
        - Configures endpoint-specific rate limits
        - Initializes Redis key prefix
        """
        super().__init__(app)
        self.redis = redis  # Can be None initially, will be fetched in dispatch
        self.window_seconds = window_seconds
        self.enable_rate_limiting = enable_rate_limiting
        self.key_prefix = "ratelimit:"

        # Per-endpoint rate limits (requests per window)
        self.endpoint_limits = {
            "/api/v1/auth/logout": 10,  # 10 req/min per user
            "/api/v1/auth/logout-all": 3,  # 3 req/min per user (security sensitive)
            "/api/v1/auth/refresh": 60,  # 60 req/min per user
        }

        logger.info(
            f"RateLimitMiddleware initialized: enabled={enable_rate_limiting}, "
            f"window={window_seconds}s, endpoints={len(self.endpoint_limits)}"
        )

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request with rate limiting check.

        This method is called for every request. It:
        1. Checks if endpoint has rate limit configured
        2. Determines identifier (user_id or IP)
        3. Checks rate limit using Redis sliding window
        4. Adds rate limit headers to response
        5. Blocks request if limit exceeded

        Input:
        - request (Request): FastAPI request object
        - call_next (Callable): Next middleware/endpoint handler

        Output:
        - Response: FastAPI response object with rate limit headers

        Exceptions:
        - ApiException (42903001): Rate limit exceeded
        - Re-raises exceptions from downstream handlers

        Side Effects:
        - Updates Redis ZSET with request timestamp
        - Adds X-RateLimit-* headers to response
        - Logs INFO for rate limit violations

        Performance:
        - Best case (not rate limited): 4 Redis commands
        - Worst case (rate limited): Same, but raises exception early
        - Fail-open: Redis errors allow request through
        """
        # Skip rate limiting if disabled
        if not self.enable_rate_limiting:
            return await call_next(request)

        # Get Redis client from global dependency (if not provided in init)
        if self.redis is None:
            try:
                from src.dependencies.redis import get_redis  # noqa: PLC0415

                self.redis = await get_redis()
            except Exception as e:
                # Fail-open: If Redis not available, allow request
                logger.warning(
                    f"Redis not available for rate limiting: {e!s}. "
                    f"Allowing request (fail-open).",
                    extra={"fail_open": True},
                )
                return await call_next(request)

        # Get endpoint path
        path = request.url.path

        # Check if this endpoint has rate limiting configured
        limit = self.endpoint_limits.get(path)
        if limit is None:
            # No rate limit for this endpoint - pass through
            return await call_next(request)

        # Determine rate limit identifier (user_id or IP)
        identifier = await self._get_identifier(request)

        # Check rate limit
        allowed, remaining, reset_time = await self._check_rate_limit(
            identifier=identifier,
            endpoint=path,
            limit=limit,
        )

        # If rate limit exceeded, return error
        if not allowed:
            logger.info(
                f"Rate limit exceeded: {identifier} on {path}, "
                f"limit={limit}/{self.window_seconds}s",
                extra={
                    "rate_limit_exceeded": True,
                    "identifier": identifier,
                    "endpoint": path,
                    "limit": limit,
                },
            )

            raise ApiException(
                **parse_error_code(42903001),
                details={
                    "limit": limit,
                    "window_seconds": self.window_seconds,
                    "reset_time": reset_time,
                },
            )

        # Process request
        response = await call_next(request)

        # Add rate limit headers to response
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Reset"] = str(int(reset_time))

        return response

    async def _get_identifier(self, request: Request) -> str:
        """Extract rate limit identifier from request.

        Priority order:
        1. user_id from request.state (set by auth dependency)
        2. IP address from request

        Input:
        - request (Request): FastAPI request object

        Output:
        - str: Identifier for rate limiting (user:{user_id} or ip:{ip_address})

        Exceptions:
        - Does not raise exceptions

        Side Effects:
        - Logs DEBUG message with identifier

        Security Note:
        - For authenticated requests: user_id provides accurate limiting
        - For unauthenticated requests: IP provides basic protection
        - Behind proxy: Ensure X-Forwarded-For is properly configured
        """
        # Try to get user_id from request state (set by auth dependency)
        user_id = getattr(request.state, "user_id", None)
        if user_id:
            identifier = f"user:{user_id}"
        else:
            # Fall back to IP address for unauthenticated requests
            # Use X-Forwarded-For if behind proxy, otherwise direct IP
            forwarded_for = request.headers.get("X-Forwarded-For")
            if forwarded_for:
                # Take first IP in chain (original client)
                ip = forwarded_for.split(",")[0].strip()
            else:
                ip = request.client.host if request.client else "unknown"
            identifier = f"ip:{ip}"

        logger.debug(f"Rate limit identifier: {identifier}")
        return identifier

    async def _check_rate_limit(
        self, identifier: str, endpoint: str, limit: int
    ) -> tuple[bool, int, float]:
        """Check rate limit using Redis sliding window algorithm.

        Algorithm:
        1. Remove old entries outside time window (ZREMRANGEBYSCORE)
        2. Count current entries in window (ZCARD)
        3. If count >= limit: DENY
        4. If count < limit: Add new entry (ZADD) and ALLOW
        5. Set expiration on key (EXPIRE)

        Input:
        - identifier (str): Rate limit identifier (user:{id} or ip:{ip})
        - endpoint (str): Endpoint path being accessed
        - limit (int): Maximum requests allowed in window

        Output:
        - tuple[bool, int, float]: (allowed, remaining, reset_time)
            - allowed: True if request is allowed, False if rate limited
            - remaining: Number of requests remaining in window
            - reset_time: Unix timestamp when window resets

        Exceptions:
        - Does not raise exceptions (fail-open design)
        - Returns (True, limit, current_time) on Redis errors

        Side Effects:
        - Updates Redis ZSET with request timestamp
        - Removes old entries from ZSET
        - Sets TTL on Redis key

        Performance:
        - Redis commands: ZREMRANGEBYSCORE, ZCARD, ZADD, EXPIRE (4-5 ops)
        - Time complexity: O(log N + M) where N=entries, M=removed entries
        - Target latency: <2ms
        """
        try:
            # Build Redis key: ratelimit:user:{user_id}:{endpoint}
            # or ratelimit:ip:{ip_address}:{endpoint}
            key = f"{self.key_prefix}{identifier}:{endpoint}"

            # Current timestamp (use time.time() for consistency with Redis)
            current_time = time.time()
            window_start = current_time - self.window_seconds

            # Pipeline Redis commands for efficiency
            pipe = self.redis.pipeline()

            # Remove entries older than window start
            pipe.zremrangebyscore(key, "-inf", window_start)

            # Count current entries in window
            pipe.zcard(key)

            # Execute pipeline
            results = await pipe.execute()
            current_count = results[1]  # ZCARD result

            # Check if limit exceeded
            if current_count >= limit:
                # Rate limit exceeded - don't add new entry
                remaining = 0
                reset_time = current_time + self.window_seconds
                return False, remaining, reset_time

            # Rate limit not exceeded - add new entry
            pipe = self.redis.pipeline()

            # Add current request with timestamp as score
            pipe.zadd(key, {str(current_time): current_time})

            # Set expiration on key (cleanup old keys)
            pipe.expire(key, self.window_seconds + 1)

            # Execute pipeline
            await pipe.execute()

            # Calculate remaining requests
            remaining = limit - current_count - 1  # -1 for current request

            # Calculate reset time (when oldest entry will expire)
            reset_time = current_time + self.window_seconds

            logger.debug(
                f"Rate limit check: {identifier} on {endpoint} - "
                f"allowed, {remaining}/{limit} remaining"
            )

            return True, remaining, reset_time

        except Exception as e:
            # FAIL-OPEN: On Redis errors, allow request through
            # This prevents Redis outages from blocking all requests
            logger.error(
                f"Rate limit check failed for {identifier} on {endpoint}: {e!s}",
                exc_info=True,
                extra={
                    "fail_open": True,
                    "allowing_request": True,
                    "identifier": identifier,
                    "endpoint": endpoint,
                },
            )

            # Return allowed with full limit (as if no rate limiting)
            return True, limit, time.time() + self.window_seconds


def create_rate_limit_middleware(
    redis: Redis,
    window_seconds: int = 60,
    enable_rate_limiting: bool = True,
) -> RateLimitMiddleware:
    """Factory function to create rate limit middleware instance.

    This is a convenience function for creating the middleware with
    explicit configuration.

    Input:
    - redis (Redis): Redis async client connection
    - window_seconds (int): Time window for rate limiting (default: 60)
    - enable_rate_limiting (bool): Enable/disable rate limiting (default: True)

    Output:
    - RateLimitMiddleware: Configured middleware instance

    Exceptions:
    - Does not raise exceptions

    Usage:
        ```python
        app.add_middleware(
            RateLimitMiddleware,
            redis=redis_client,
            window_seconds=60,
            enable_rate_limiting=True,
        )
        ```
    """
    logger.info(
        f"Creating RateLimitMiddleware: window={window_seconds}s, "
        f"enabled={enable_rate_limiting}"
    )

    return RateLimitMiddleware
