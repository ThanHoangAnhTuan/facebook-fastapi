"""Middleware components for the auth service.

This package contains middleware for:
- Rate limiting
- Security monitoring
- Request validation
"""

from .rate_limiter import RateLimitMiddleware, create_rate_limit_middleware

__all__ = ["RateLimitMiddleware", "create_rate_limit_middleware"]
