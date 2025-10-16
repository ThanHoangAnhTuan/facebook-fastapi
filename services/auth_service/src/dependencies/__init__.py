"""Dependencies module for authentication service.

Exports dependency injection functions used across routers.
"""

from .dependencies import (
    get_auth_service,
    get_current_user_id,
    get_email_service,
    get_password_service,
    get_token_service,
)
from .redis import (
    close_redis,
    get_audit_service,
    get_blacklist_service,
    get_redis,
    set_redis_client,
)

__all__ = [
    "close_redis",
    "get_audit_service",
    "get_auth_service",
    "get_blacklist_service",
    "get_current_user_id",
    "get_email_service",
    "get_password_service",
    "get_redis",
    "get_token_service",
    "set_redis_client",
]
