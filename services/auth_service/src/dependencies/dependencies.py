"""Shared dependencies for FastAPI routers.

This module provides dependency injection functions used across
multiple routers in the authentication service.
"""

import logging
from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import ApiException
from core.utils import parse_error_code
from src.constants import BEARER_TOKEN_PARTS_COUNT
from src.repositories import (
    EmailVerificationRepository,
    PasswordResetRepository,
    RefreshTokenRepository,
    UserRepository,
)
from src.services import (
    AuthService,
    EmailService,
    PasswordService,
    TokenService,
)
from src.settings import get_db

logger = logging.getLogger(__name__)


def get_token_service() -> TokenService:
    """Provide TokenService instance via dependency injection.

    Returns:
        Singleton TokenService instance for token hashing operations.

    Raises:
        Exception: When service initialization fails.
    """
    return TokenService()


async def get_email_service(db: AsyncSession = Depends(get_db)) -> EmailService:
    """Provide EmailService instance via dependency injection.

    Args:
        db: Database session from FastAPI dependency.

    Returns:
        Initialized EmailService instance with repositories for verification operations.

    Raises:
        Exception: When service initialization fails.
    """
    user_repository = UserRepository(db)
    email_verification_repository = EmailVerificationRepository(db)
    return EmailService(user_repository, email_verification_repository)


async def get_password_service(
    db: AsyncSession = Depends(get_db),
    email_service: EmailService = Depends(get_email_service),
) -> PasswordService:
    """Provide PasswordService instance via dependency injection.

    Args:
        db: Database session from FastAPI dependency.
        email_service: EmailService instance for email operations.

    Returns:
        Initialized PasswordService instance with all dependencies for
        complete password management (hashing, reset, change).

    Raises:
        Exception: When service initialization fails.
    """
    user_repository = UserRepository(db)
    password_reset_repository = PasswordResetRepository(db)
    refresh_token_repository = RefreshTokenRepository(db)
    return PasswordService(
        user_repository,
        password_reset_repository,
        email_service,
        refresh_token_repository,
    )


async def get_auth_service(
    db: AsyncSession = Depends(get_db),
    password_service: PasswordService = Depends(get_password_service),
    token_service: TokenService = Depends(get_token_service),
    email_service: EmailService = Depends(get_email_service),
) -> AuthService:
    """Provide AuthService instance via dependency injection.

    Args:
        db: Database session from FastAPI dependency.
        password_service: PasswordService instance for password operations.
        token_service: TokenService instance for JWT and token hashing operations.
        email_service: EmailService for sending emails and verification.

    Returns:
        Initialized AuthService instance with all dependencies.

    Raises:
        Exception: When service initialization fails.
    """
    # Import here to avoid circular dependency
    from src.dependencies.redis import (  # noqa: PLC0415
        get_audit_service,
        get_blacklist_service,
    )

    user_repository = UserRepository(db)
    refresh_token_repository = RefreshTokenRepository(db)
    email_verification_repository = EmailVerificationRepository(db)

    # Get optional Redis-based services (can be None if Redis disabled)
    blacklist_service = await get_blacklist_service()
    audit_service = await get_audit_service()

    return AuthService(
        user_repository,
        refresh_token_repository,
        password_service,
        token_service,
        email_verification_repository,
        email_service,
        blacklist_service,
        audit_service,
    )


async def get_current_user_id(
    authorization: Annotated[str | None, Header()] = None,
    token_service: TokenService = Depends(get_token_service),
) -> UUID:
    """Extract and validate user ID from Authorization header with blacklist check.

    This dependency validates JWT access tokens and extracts the user ID
    for use in protected routes. It performs the following validations:
    - Checks Authorization header presence
    - Validates Bearer token format
    - Verifies JWT signature and expiration
    - Checks token blacklist (if Redis enabled)
    - Checks user-level blacklist (if Redis enabled)
    - Extracts user ID from token payload

    Args:
        authorization: Authorization header value (should be "Bearer <token>").
        token_service: TokenService instance for token verification.

    Returns:
        UUID: User ID extracted from valid access token.

    Raises:
        ApiException (40103003): Invalid or missing Authorization header,
            malformed Bearer token, invalid/expired access token, or blacklisted token.

    Example:
        ```python
        @router.get("/profile")
        async def get_profile(
            user_id: UUID = Depends(get_current_user_id)
        ):
            # user_id is automatically extracted from JWT token
            return {"user_id": user_id}
        ```
    """
    # Import here to avoid circular dependency
    from src.dependencies.redis import get_blacklist_service  # noqa: PLC0415

    # Check if Authorization header is present
    if not authorization:
        logger.warning("Authorization header missing")
        raise ApiException(**parse_error_code(40103003))

    # Extract token from "Bearer <token>" format
    token_parts = authorization.split()
    if (
        len(token_parts) != BEARER_TOKEN_PARTS_COUNT
        or token_parts[0].lower() != "bearer"
    ):
        logger.warning(
            f"Malformed Authorization header - Expected 'Bearer <token>', "
            f"got {len(token_parts)} parts"
        )
        raise ApiException(**parse_error_code(40103003))

    token = token_parts[1]

    # Verify token signature and expiration
    token_payload = token_service.verify_token(token, "access")

    if not token_payload:
        logger.warning("Invalid or expired access token")
        raise ApiException(**parse_error_code(40103003))

    # Extract user ID from token payload
    user_id = UUID(token_payload.sub)

    # Check blacklist (if Redis enabled)
    blacklist_service = await get_blacklist_service()
    if blacklist_service:
        # Hash the token for blacklist lookup
        token_hash = token_service.hash_token(token)

        # Check if token is blacklisted (individual token revocation)
        if await blacklist_service.is_blacklisted(token_hash):
            logger.warning(
                f"Blacklisted access token used: user={user_id}, token={token_hash[:8]}..."
            )
            raise ApiException(**parse_error_code(40103003))

        # Check if user is blacklisted (logout-all scenario)
        if await blacklist_service.is_user_blacklisted(str(user_id)):
            logger.warning(
                f"Access token for blacklisted user: user={user_id} (logout-all)"
            )
            raise ApiException(**parse_error_code(40103003))

    logger.debug(f"Authenticated user: {user_id}")

    return user_id
