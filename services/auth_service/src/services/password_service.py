"""Service for password operations: hashing, verification, reset, and management.

This service handles all password-related operations including:
- Password hashing and verification (bcrypt)
- Password reset workflows (forgot/reset)
- Password change for authenticated users
- Password validation
"""

import logging
from datetime import timedelta
from typing import TYPE_CHECKING
from uuid import UUID

from passlib.context import CryptContext

from core.exceptions import ApiException
from core.utils import get_current_utc_datetime, parse_error_code
from src.constants import PASSWORD_RESET_TOKEN_EXPIRE_MINUTES
from src.models import User
from src.repositories import (
    PasswordResetRepository,
    RefreshTokenRepository,
    UserRepository,
)
from src.settings import settings
from src.utils import generate_reset_token

if TYPE_CHECKING:
    from .email_service import EmailService

logger = logging.getLogger(__name__)

# Bcrypt context for password hashing with explicit configuration
# Using bcrypt cost factor 12 provides strong security (~400ms per hash)
# while maintaining acceptable user experience. This explicit configuration
# ensures consistent performance across all environments (dev/staging/prod).
#
# Cost Factor Guidelines:
# - 10: Minimum acceptable (~100ms) - Not recommended for production
# - 12: Good balance for most applications (~400ms) - RECOMMENDED
# - 14: High security for sensitive apps (~1.6s) - Financial/Healthcare
# - 15: Very high security (~3.2s) - May impact UX
#
# The $2b$ variant is the recommended bcrypt identifier that properly
# handles all UTF-8 characters and fixes security issues from older variants.
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12,  # Explicit cost factor for production consistency
    bcrypt__ident="2b",  # Use $2b$ variant (recommended, secure)
)


class PasswordService:
    """Service for all password operations.

    Handles password hashing, verification, reset workflows, and password changes.
    Can be used in two modes:
    - Basic mode (no repositories): Just hashing and verification
    - Full mode (with repositories): Complete password management including reset/change
    """

    def __init__(
        self,
        user_repository: UserRepository | None = None,
        password_reset_repository: PasswordResetRepository | None = None,
        email_service: "EmailService | None" = None,
        refresh_token_repository: RefreshTokenRepository | None = None,
    ):
        """Initialize password service with optional repositories.

        Args:
            user_repository: Repository for user data access (required for reset/change).
            password_reset_repository: Repository for password reset tokens
                (required for reset operations).
            email_service: Service for sending emails (required for reset/change).
            refresh_token_repository: Repository for refresh tokens
                (required for session invalidation).
        """
        self.user_repository = user_repository
        self.password_reset_repository = password_reset_repository
        self.email_service = email_service
        self.refresh_token_repository = refresh_token_repository

    # ==================== Password Hashing & Verification ====================

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a plain-text password using bcrypt.

        Input:
        - password (str): Plain-text password to hash

        Output:
        - str: Bcrypt hashed password

        Exceptions:
        - ValueError: If password is empty or None
        """
        if not password:
            raise ValueError("Password cannot be empty")
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a plain-text password against a hashed password.

        Input:
        - plain_password (str): Plain-text password to verify
        - hashed_password (str): Hashed password to compare against

        Output:
        - bool: True if password matches, False otherwise

        Exceptions:
        - ValueError: If passwords are empty or None
        """
        if not plain_password or not hashed_password:
            raise ValueError("Password and hash cannot be empty")
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def is_hash_valid(hashed_password: str) -> bool:
        """Check if a password hash is valid and uses current algorithm.

        Input:
        - hashed_password (str): Hashed password to check

        Output:
        - bool: True if hash is valid and current, False otherwise

        Exceptions:
        - None
        """
        try:
            return not pwd_context.needs_update(hashed_password)
        except Exception:
            return False

    # ==================== Password Reset Workflows ====================

    async def request_password_reset(self, email: str) -> str:
        """Request password reset by sending reset email.

        Generates a password reset token and sends it via email. Uses generic
        response to prevent user enumeration attacks (always returns success
        even if email doesn't exist).

        Input:
        - email (str): User's email address

        Output:
        - str: User's email address (for response)

        Exceptions:
        - ApiException (50003009): Failed to send password reset email
        """
        if (
            not self.user_repository
            or not self.password_reset_repository
            or not self.email_service
        ):
            raise RuntimeError(
                "PasswordService requires user_repository, password_reset_repository, "
                "and email_service for reset operations"
            )

        try:
            # Look up user by email
            user = await self.user_repository.get_user_by_email(email)

            # If user exists, generate token and send email
            if user:
                # Generate secure reset token
                reset_token = generate_reset_token()

                # Calculate expiration time
                expires_at = get_current_utc_datetime() + timedelta(
                    minutes=PASSWORD_RESET_TOKEN_EXPIRE_MINUTES
                )

                # Store token in database
                await self.password_reset_repository.create_reset_token(
                    user_id=user.id,
                    token=reset_token,
                    expires_at=expires_at,
                )

                # Send password reset email
                await self.email_service.send_password_reset_email(
                    email=user.email,
                    reset_token=reset_token,
                    reset_url=settings.auth.password_reset_url,
                )

                logger.info(f"Password reset email sent successfully to user {user.id}")
            else:
                # User doesn't exist - log but don't reveal this information
                logger.warning(
                    f"Password reset requested for non-existent email: {email}"
                )

            # Always return success to prevent user enumeration
            return email

        except Exception as e:
            logger.error(f"Failed to send password reset email: {e!s}", exc_info=True)
            raise ApiException(
                **parse_error_code(50003009),
                details={"error": "Internal server error"},
            ) from e

    async def reset_password_with_token(self, token: str, new_password: str) -> User:
        """Reset password using reset token.

        Validates token, updates user password, invalidates all tokens,
        and logs out all sessions for security.

        Input:
        - token (str): Password reset token from email
        - new_password (str): New password to set

        Output:
        - User: User object with updated password

        Exceptions:
        - ApiException (40003003): Invalid or expired token
        - ApiException (50003010): Failed to reset password
        """
        if (
            not self.user_repository
            or not self.password_reset_repository
            or not self.refresh_token_repository
        ):
            raise RuntimeError(
                "PasswordService requires user_repository, password_reset_repository, "
                "and refresh_token_repository for reset operations"
            )

        try:
            # Validate token (must be unused and not expired)
            reset_token = await self.password_reset_repository.get_valid_token(token)

            if not reset_token:
                logger.warning(
                    f"Invalid or expired password reset token: {token[:20]}..."
                )
                raise ApiException(**parse_error_code(40003003))

            # Get user
            user = await self.user_repository.get_user_by_id(reset_token.user_id)
            if not user:
                logger.error(
                    f"User not found for valid reset token: {reset_token.user_id}"
                )
                raise ApiException(**parse_error_code(40003003))

            # Hash new password
            new_password_hash = self.hash_password(new_password)

            # Update user password
            user.password_hash = new_password_hash
            user.updated_at = get_current_utc_datetime()
            await self.user_repository.update_user(user)

            # Mark token as used
            await self.password_reset_repository.mark_token_as_used(reset_token.id)

            # Invalidate all other reset tokens for security
            await self.password_reset_repository.invalidate_all_user_tokens(user.id)

            # Invalidate all refresh tokens for security (force logout from all devices)
            await self.refresh_token_repository.revoke_all_user_tokens(user.id)
            logger.info(
                f"All sessions invalidated for user {user.id} after password reset"
            )

            logger.info(f"Password reset successfully for user {user.id}")

            return user

        except ApiException:
            raise

        except Exception as e:
            logger.error(f"Failed to reset password: {e!s}", exc_info=True)
            raise ApiException(
                **parse_error_code(50003010),
                details={"error": "Internal server error"},
            ) from e

    # ==================== Password Change for Authenticated Users ====================

    async def change_password(
        self, user_id: UUID, current_password: str, new_password: str
    ) -> User:
        """Change password for authenticated user.

        Verifies current password, updates to new password, and logs out
        all sessions for security.

        Input:
        - user_id (UUID): Authenticated user's ID
        - current_password (str): Current password for verification
        - new_password (str): New password to set

        Output:
        - User: User object with updated password

        Exceptions:
        - ApiException (40403002): User not found
        - ApiException (40003007): Current password is incorrect
        - ApiException (50003011): Failed to change password
        """
        if (
            not self.user_repository
            or not self.email_service
            or not self.refresh_token_repository
        ):
            raise RuntimeError(
                "PasswordService requires user_repository, email_service, "
                "and refresh_token_repository for change operations"
            )

        try:
            # Get user
            user = await self.user_repository.get_user_by_id(user_id)
            if not user:
                logger.error(f"User not found for password change: {user_id}")
                raise ApiException(**parse_error_code(40403002))

            # Verify current password
            if not self.verify_password(current_password, user.password_hash):
                logger.warning(
                    f"Password change failed: incorrect current password for user {user_id}"
                )
                raise ApiException(**parse_error_code(40003007))

            # Hash new password
            new_password_hash = self.hash_password(new_password)

            # Update user password
            user.password_hash = new_password_hash
            user.updated_at = get_current_utc_datetime()
            await self.user_repository.update_user(user)

            # Send notification email
            await self.email_service.send_password_changed_notification(
                email=user.email,
                username=user.username,
            )

            # Invalidate all refresh tokens for security (force logout from all devices)
            await self.refresh_token_repository.revoke_all_user_tokens(user.id)
            logger.info(
                f"All sessions invalidated for user {user.id} after password change"
            )

            logger.info(f"Password changed successfully for user {user.id}")

            return user

        except ApiException:
            raise

        except Exception as e:
            logger.error(f"Failed to change password: {e!s}", exc_info=True)
            raise ApiException(
                **parse_error_code(50003011),
                details={"error": "Internal server error"},
            ) from e

    # ==================== Password Validation ====================

    async def verify_password_for_user(self, user_id: UUID, password: str) -> bool:
        """Verify password for authenticated user.

        Checks if provided password matches user's current password.
        Useful for confirming user identity before sensitive operations.

        Input:
        - user_id (UUID): Authenticated user's ID
        - password (str): Password to verify

        Output:
        - bool: True if password is correct, False otherwise

        Exceptions:
        - ApiException (40403002): User not found
        """
        if not self.user_repository:
            raise RuntimeError(
                "PasswordService requires user_repository for verification operations"
            )

        try:
            # Get user
            user = await self.user_repository.get_user_by_id(user_id)
            if not user:
                logger.error(f"User not found for password verification: {user_id}")
                raise ApiException(**parse_error_code(40403002))

            # Verify password
            is_valid = self.verify_password(password, user.password_hash)

            logger.info(
                f"Password verification for user {user_id}: {'success' if is_valid else 'failed'}"
            )

            return is_valid

        except ApiException:
            raise

        except Exception as e:
            logger.error(f"Failed to verify password: {e!s}", exc_info=True)
            return False
