"""Password management router for forgot, reset, change, and verify operations."""

import logging
from uuid import UUID

from fastapi import APIRouter, Depends

from core.exceptions import ApiException
from core.responses import ApiResponse
from core.utils import get_current_utc_datetime, parse_error_code
from src.dependencies import get_current_user_id, get_password_management_service
from src.schemas import (
    ChangePasswordRequest,
    ChangePasswordResponse,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    ResetPasswordRequest,
    ResetPasswordResponse,
    VerifyPasswordRequest,
    VerifyPasswordResponse,
)
from src.services import PasswordManagementService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth/password", tags=["password"])


@router.post(
    "/forgot",
    response_model=ApiResponse,
    summary="Request password reset",
    description="Send password reset email with reset token link",
)
async def forgot_password(
    request_data: ForgotPasswordRequest,
    password_service: PasswordManagementService = Depends(
        get_password_management_service
    ),
) -> ApiResponse:
    """Request password reset by sending reset email.

    Sends password reset email with secure token. Uses generic response
    to prevent user enumeration attacks (always returns success even if
    email doesn't exist in system).

    Args:
        request_data: Forgot password request containing email address.
        password_service: Password management service dependency.

    Returns:
        ApiResponse with status 200 and ForgotPasswordResponse data containing
        confirmation message and email address.

    Raises:
        ApiException (50003009): When unexpected error occurs during email sending.
    """
    try:
        # Request password reset (service handles token generation and email)
        email = await password_service.request_password_reset(request_data.email)

        # Create response
        response = ForgotPasswordResponse(
            message="If an account exists with this email, a password reset link has been sent.",
            email=email,
        )

        logger.info(f"Password reset requested for email: {email}")

        # Return success response
        return ApiResponse(
            **parse_error_code(20003008),
            data=response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(
            f"Unexpected error in forgot password endpoint: {e!s}", exc_info=True
        )
        raise ApiException(
            **parse_error_code(50003009),
            details={"error": "Internal server error"},
        ) from e


@router.post(
    "/reset",
    response_model=ApiResponse,
    summary="Reset password with token",
    description="Reset password using token from reset email",
)
async def reset_password(
    request_data: ResetPasswordRequest,
    password_service: PasswordManagementService = Depends(
        get_password_management_service
    ),
) -> ApiResponse:
    """Reset password using reset token from email.

    Validates token, updates password, and invalidates all user sessions
    for security.

    Args:
        request_data: Reset password request containing token and new password.
        password_service: Password management service dependency.

    Returns:
        ApiResponse with status 200 and ResetPasswordResponse data containing
        success message and reset timestamp.

    Raises:
        ApiException (40003003): When token is invalid or expired.
        ApiException (50003010): When unexpected error occurs during password reset.
    """
    try:
        # Reset password with token
        user = await password_service.reset_password_with_token(
            request_data.token, request_data.new_password
        )

        # Get current timestamp
        reset_at = get_current_utc_datetime()

        # Create response
        response = ResetPasswordResponse(
            message="Password has been reset successfully. Please login with your new password.",
            reset_at=reset_at,
        )

        logger.info(f"Password reset successfully for user {user.id}")

        # Return success response
        return ApiResponse(
            **parse_error_code(20003009),
            data=response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(
            f"Unexpected error in reset password endpoint: {e!s}", exc_info=True
        )
        raise ApiException(
            **parse_error_code(50003010),
            details={"error": "Internal server error"},
        ) from e


@router.put(
    "/change",
    response_model=ApiResponse,
    summary="Change password (authenticated)",
    description="Change password for authenticated user (requires current password)",
)
async def change_password(
    request_data: ChangePasswordRequest,
    user_id: UUID = Depends(get_current_user_id),
    password_service: PasswordManagementService = Depends(
        get_password_management_service
    ),
) -> ApiResponse:
    """Change password for authenticated user.

    Requires valid access token and current password verification.
    After successful change, all sessions are logged out for security.

    Args:
        request_data: Change password request containing current and new passwords.
        user_id: Authenticated user ID from access token.
        password_service: Password management service dependency.

    Returns:
        ApiResponse with status 200 and ChangePasswordResponse data containing
        success message and change timestamp.

    Raises:
        ApiException (40103003): When access token is invalid or expired.
        ApiException (40003007): When current password is incorrect.
        ApiException (40403002): When user not found.
        ApiException (50003011): When unexpected error occurs during password change.
    """
    try:
        # Change password (service handles verification and update)
        user = await password_service.change_password(
            user_id, request_data.current_password, request_data.new_password
        )

        # Get current timestamp
        changed_at = get_current_utc_datetime()

        # Create response
        response = ChangePasswordResponse(
            message="Password has been changed successfully. All sessions have been logged out for security.",
            changed_at=changed_at,
        )

        logger.info(f"Password changed successfully for user {user.id}")

        # Return success response
        return ApiResponse(
            **parse_error_code(20003010),
            data=response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(
            f"Unexpected error in change password endpoint: {e!s}", exc_info=True
        )
        raise ApiException(
            **parse_error_code(50003011),
            details={"error": "Internal server error"},
        ) from e


@router.post(
    "/verify",
    response_model=ApiResponse,
    summary="Verify password (authenticated)",
    description="Verify if provided password is correct for authenticated user",
)
async def verify_password(
    request_data: VerifyPasswordRequest,
    user_id: UUID = Depends(get_current_user_id),
    password_service: PasswordManagementService = Depends(
        get_password_management_service
    ),
) -> ApiResponse:
    """Verify password for authenticated user.

    Useful for confirming user identity before sensitive operations
    (e.g., account deletion, settings changes).

    Args:
        request_data: Verify password request containing password to check.
        user_id: Authenticated user ID from access token.
        password_service: Password management service dependency.

    Returns:
        ApiResponse with status 200 and VerifyPasswordResponse data containing
        verification result (valid/invalid) and message.

    Raises:
        ApiException (40103003): When access token is invalid or expired.
        ApiException (40403002): When user not found.
    """
    try:
        # Verify password
        is_valid = await password_service.verify_password(
            user_id, request_data.password
        )

        # Create response
        response = VerifyPasswordResponse(
            valid=is_valid,
            message="Password is correct" if is_valid else "Password is incorrect",
        )

        logger.info(
            f"Password verification for user {user_id}: {'success' if is_valid else 'failed'}"
        )

        # Return success response
        return ApiResponse(
            **parse_error_code(20003011),
            data=response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(
            f"Unexpected error in verify password endpoint: {e!s}", exc_info=True
        )
        # Return invalid response on error instead of raising exception
        response = VerifyPasswordResponse(
            valid=False,
            message="Password verification failed",
        )
        return ApiResponse(
            **parse_error_code(20003011),
            data=response.model_dump(mode='json'),
        )
