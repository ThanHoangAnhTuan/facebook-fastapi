"""Email service for sending authentication-related emails and managing verification.

This service handles both email sending and email verification token management.
Mock implementation for development - replace with actual email provider in production.
"""

import logging
from datetime import timedelta
from uuid import UUID

from core.exceptions import ApiException
from core.utils import get_current_utc_datetime, parse_error_code
from src.constants import EMAIL_VERIFICATION_TOKEN_EXPIRE_MINUTES
from src.models import User
from src.repositories import EmailVerificationRepository, UserRepository
from src.settings import settings
from src.utils import generate_verification_token

logger = logging.getLogger(__name__)


class EmailService:
    """Service for email operations and verification management.

    Handles both sending emails (mock for dev) and managing email verification
    tokens and workflows.
    """

    def __init__(
        self,
        user_repository: UserRepository | None = None,
        email_verification_repository: EmailVerificationRepository | None = None,
    ):
        """Initialize email service with optional repositories.

        Args:
            user_repository: Repository for user data access (required for verification).
            email_verification_repository: Repository for verification tokens
                (required for verification).
        """
        self.user_repository = user_repository
        self.email_verification_repository = email_verification_repository

    # ==================== Email Sending Methods ====================

    async def send_password_reset_email(
        self, email: str, reset_token: str, reset_url: str
    ) -> bool:
        """Send password reset email with reset link.

        Input:
        - email (str): Recipient email address
        - reset_token (str): Password reset token
        - reset_url (str): Base URL for password reset page

        Output:
        - bool: True if email was sent successfully

        Exceptions:
        - Exception: If email sending fails
        """
        # Mock implementation - log instead of sending
        logger.info(f"[MOCK EMAIL] Password Reset Email sent to: {email}")
        logger.info(f"[MOCK EMAIL] Reset Link: {reset_url}?token={reset_token}")
        logger.info(
            f"[MOCK EMAIL] Email Content:\n"
            f"Subject: Reset Your Password\n"
            f"---\n"
            f"Hello,\n\n"
            f"You requested to reset your password. Click the link below to reset:\n\n"
            f"{reset_url}?token={reset_token}\n\n"
            f"This link will expire in 1 hour.\n\n"
            f"If you didn't request this, please ignore this email.\n"
            f"---"
        )

        # TODO: In production, replace with actual email sending via email provider
        # (e.g., SendGrid, AWS SES, Mailgun)
        return True

    async def send_email_verification(
        self, email: str, verification_token: str, verification_url: str
    ) -> bool:
        """Send email verification link.

        Input:
        - email (str): Recipient email address
        - verification_token (str): Email verification token
        - verification_url (str): Base URL for email verification page

        Output:
        - bool: True if email was sent successfully

        Exceptions:
        - Exception: If email sending fails
        """
        # Mock implementation - log instead of sending
        logger.info(f"[MOCK EMAIL] Email Verification sent to: {email}")
        logger.info(
            f"[MOCK EMAIL] Verification Link: {verification_url}?token={verification_token}"
        )
        logger.info(
            f"[MOCK EMAIL] Email Content:\n"
            f"Subject: Verify Your Email Address\n"
            f"---\n"
            f"Hello,\n\n"
            f"Thank you for registering! Please verify your email address by clicking the link below:\n\n"
            f"{verification_url}?token={verification_token}\n\n"
            f"This link will expire in 24 hours.\n\n"
            f"If you didn't create an account, please ignore this email.\n"
            f"---"
        )

        # TODO: In production, replace with actual email sending via email provider
        return True

    async def send_password_changed_notification(
        self, email: str, username: str
    ) -> bool:
        """Send notification email after password change.

        Input:
        - email (str): Recipient email address
        - username (str): User's username

        Output:
        - bool: True if email was sent successfully

        Exceptions:
        - Exception: If email sending fails
        """
        # Mock implementation - log instead of sending
        logger.info(f"[MOCK EMAIL] Password Changed Notification sent to: {email}")
        logger.info(
            f"[MOCK EMAIL] Email Content:\n"
            f"Subject: Password Changed Successfully\n"
            f"---\n"
            f"Hello {username},\n\n"
            f"Your password has been changed successfully.\n\n"
            f"If you didn't make this change, please contact support immediately.\n"
            f"---"
        )

        # In production, replace with actual email sending

        return True

    async def send_welcome_email(self, email: str, username: str) -> bool:
        """Send welcome email after successful registration.

        Input:
        - email (str): Recipient email address
        - username (str): User's username

        Output:
        - bool: True if email was sent successfully

        Exceptions:
        - Exception: If email sending fails
        """
        # Mock implementation - log instead of sending
        logger.info(f"[MOCK EMAIL] Welcome Email sent to: {email}")
        logger.info(
            f"[MOCK EMAIL] Email Content:\n"
            f"Subject: Welcome to Our Platform!\n"
            f"---\n"
            f"Hello {username},\n\n"
            f"Welcome to our platform! We're excited to have you here.\n\n"
            f"Get started by completing your profile and exploring features.\n"
            f"---"
        )

        # In production, replace with actual email sending

        return True

    async def send_new_device_alert(
        self,
        email: str,
        username: str,
        device_info: dict[str, str],
        ip_address: str,
        login_time: str,
    ) -> bool:
        """Send security alert email when login from new device is detected.

        Args:
            email (str): Recipient email address
            username (str): User's username
            device_info (dict[str, str]): Device information with keys:
                - browser: Browser name (Chrome, Firefox, etc.)
                - os: Operating system (Windows, macOS, Linux, etc.)
                - device_type: Device category (Desktop, Mobile, Tablet)
            ip_address (str): IP address of the login
            login_time (str): Timestamp of login (ISO format)

        Returns:
            bool: True if email was sent successfully

        Raises:
            Exception: If email sending fails
        """
        browser = device_info.get("browser", "Unknown Browser")
        os = device_info.get("os", "Unknown OS")
        device_type = device_info.get("device_type", "Unknown Device")

        # Mock implementation - log instead of sending
        logger.info(f"[MOCK EMAIL] New Device Alert sent to: {email}")
        logger.info(
            f"[MOCK EMAIL] Email Content:\n"
            f"Subject: 🔐 New Device Login Detected\n"
            f"---\n"
            f"Hello {username},\n\n"
            f"We detected a login to your account from a new device:\n\n"
            f"📱 Device: {device_type}\n"
            f"💻 Browser: {browser}\n"
            f"🖥️  Operating System: {os}\n"
            f"🌐 IP Address: {ip_address}\n"
            f"🕐 Time: {login_time}\n\n"
            f"If this was you, you can safely ignore this email.\n\n"
            f"If you don't recognize this activity:\n"
            f"1. Change your password immediately\n"
            f"2. Review your active sessions\n"
            f"3. Log out from all devices\n\n"
            f"Secure your account: {settings.auth.security_dashboard_url or 'https://yourapp.com/security'}\n\n"
            f"Stay safe,\n"
            f"Security Team\n"
            f"---"
        )

        # TODO: In production, replace with actual email sending via email provider
        # with high priority for security alerts
        return True

    # ==================== Email Verification Methods ====================

    async def send_verification_email(
        self, user_id: UUID, email: str | None = None
    ) -> tuple[str, int]:
        """Send email verification link to user.

        Generates verification token and sends email. If email parameter is None,
        uses user's registered email address.

        Input:
        - user_id (UUID): User's unique identifier
        - email (str | None): Email address to verify (defaults to user's email)

        Output:
        - tuple[str, int]: Email address and expiration minutes

        Exceptions:
        - ApiException (40403002): User not found
        - ApiException (40003005): Email already verified
        - ApiException (50003012): Failed to send verification email
        """
        if not self.user_repository or not self.email_verification_repository:
            raise RuntimeError(
                "EmailService requires user_repository and email_verification_repository "
                "for verification operations"
            )

        try:
            # Get user
            user = await self.user_repository.get_user_by_id(user_id)
            if not user:
                logger.error(f"User not found for email verification: {user_id}")
                raise ApiException(**parse_error_code(40403002))

            # Use user's email if not provided
            target_email = email.lower() if email else user.email

            # Check if email is already verified (only for user's primary email)
            if target_email == user.email and user.is_verified:
                logger.warning(
                    f"Email verification requested for already verified user {user_id}"
                )
                raise ApiException(**parse_error_code(40003005))

            # Generate verification token
            verification_token = generate_verification_token()

            # Calculate expiration time
            expires_at = get_current_utc_datetime() + timedelta(
                minutes=EMAIL_VERIFICATION_TOKEN_EXPIRE_MINUTES
            )

            # Store token in database
            await self.email_verification_repository.create_verification_token(
                user_id=user.id,
                email=target_email,
                token=verification_token,
                expires_at=expires_at,
            )

            # Send verification email
            await self.send_email_verification(
                email=target_email,
                verification_token=verification_token,
                verification_url=settings.auth.email_verification_url,
            )

            logger.info(
                f"Email verification sent successfully to user {user.id} at {target_email}"
            )

            return target_email, EMAIL_VERIFICATION_TOKEN_EXPIRE_MINUTES

        except ApiException:
            raise

        except Exception as e:
            logger.error(f"Failed to send verification email: {e!s}", exc_info=True)
            raise ApiException(
                **parse_error_code(50003012),
                details={"error": "Internal server error"},
            ) from e

    async def verify_email_with_token(self, token: str) -> tuple[User, str]:
        """Verify email address using verification token.

        Validates token, marks email as verified, and updates user status.

        Input:
        - token (str): Email verification token

        Output:
        - tuple[User, str]: User object and verified email address

        Exceptions:
        - ApiException (40003004): Invalid or expired token
        - ApiException (50003013): Failed to verify email
        """
        if not self.user_repository or not self.email_verification_repository:
            raise RuntimeError(
                "EmailService requires user_repository and email_verification_repository "
                "for verification operations"
            )

        try:
            # Validate token (must be unused and not expired)
            verification_token = (
                await self.email_verification_repository.get_valid_token(token)
            )

            if not verification_token:
                logger.warning(
                    f"Invalid or expired email verification token: {token[:20]}..."
                )
                raise ApiException(**parse_error_code(40003004))

            # Get user
            user = await self.user_repository.get_user_by_id(verification_token.user_id)
            if not user:
                logger.error(
                    f"User not found for valid verification token: {verification_token.user_id}"
                )
                raise ApiException(**parse_error_code(40003004))

            # Mark user as verified if verifying primary email
            if verification_token.email == user.email:
                user.is_verified = True
                user.updated_at = get_current_utc_datetime()
                await self.user_repository.update_user(user)

            # Mark token as used
            await self.email_verification_repository.mark_token_as_used(
                verification_token.id
            )

            # Invalidate all other verification tokens for this user
            await self.email_verification_repository.invalidate_all_user_tokens(user.id)

            logger.info(
                f"Email verified successfully for user {user.id}: {verification_token.email}"
            )

            return user, verification_token.email

        except ApiException:
            raise

        except Exception as e:
            logger.error(f"Failed to verify email: {e!s}", exc_info=True)
            raise ApiException(
                **parse_error_code(50003013),
                details={"error": "Internal server error"},
            ) from e

    async def get_verification_status(self, user_id: UUID) -> tuple[str, bool, None]:
        """Get email verification status for user.

        Input:
        - user_id (UUID): User's unique identifier

        Output:
        - tuple[str, bool, None]: Email, is_verified status, verified_at timestamp

        Exceptions:
        - ApiException (40403002): User not found
        """
        if not self.user_repository:
            raise RuntimeError(
                "EmailService requires user_repository for verification operations"
            )

        try:
            # Get user
            user = await self.user_repository.get_user_by_id(user_id)
            if not user:
                logger.error(f"User not found for verification status: {user_id}")
                raise ApiException(**parse_error_code(40403002))

            # For now, we don't track verified_at timestamp in User model
            # In production, consider adding this field
            verified_at = None

            logger.info(
                f"Verification status retrieved for user {user.id}: {user.is_verified}"
            )

            return user.email, user.is_verified, verified_at

        except ApiException:
            raise

        except Exception as e:
            logger.error(f"Failed to get verification status: {e!s}", exc_info=True)
            # Return default values on error
            return "", False, None
