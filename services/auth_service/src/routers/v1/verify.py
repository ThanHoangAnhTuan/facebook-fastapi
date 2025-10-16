"""Email and phone verification router."""

import logging
from uuid import UUID

from fastapi import APIRouter, Depends

from core.exceptions import ApiException
from core.responses import ApiResponse
from core.utils import get_current_utc_datetime, parse_error_code
from src.dependencies import get_current_user_id, get_email_verification_service
from src.schemas import (
    ConfirmPhoneRequest,
    ConfirmPhoneResponse,
    SendVerificationEmailRequest,
    SendVerificationEmailResponse,
    SendVerificationPhoneRequest,
    SendVerificationPhoneResponse,
    VerificationStatusResponse,
    VerifyEmailRequest,
    VerifyEmailResponse,
)
from src.services import EmailVerificationService

logger = logging.getLogger(__name__)

# Phone masking and verification constants
MIN_PHONE_LENGTH_FOR_MASKING = (
    6  # Minimum phone length to show first 3 and last 3 digits
)
EXPECTED_VERIFICATION_CODE_LENGTH = 6  # Expected length for SMS verification codes

router = APIRouter(prefix="/auth/verify", tags=["verify"])


@router.post(
    "/email/send",
    response_model=ApiResponse,
    summary="Send email verification",
    description="Send verification email to user's email address",
)
async def send_verify_email(
    request_data: SendVerificationEmailRequest,
    user_id: UUID = Depends(get_current_user_id),
    verification_service: EmailVerificationService = Depends(
        get_email_verification_service
    ),
) -> ApiResponse:
    """Send email verification link to user.

    Generates verification token and sends email. Requires authentication.

    Args:
        request_data: Request containing optional email (defaults to user's email).
        user_id: Authenticated user ID from access token.
        verification_service: Email verification service dependency.

    Returns:
        ApiResponse with status 200 and SendVerificationEmailResponse data
        containing confirmation message, email, and expiration time.

    Raises:
        ApiException (40103003): When access token is invalid or expired.
        ApiException (40403002): When user not found.
        ApiException (40003005): When email is already verified.
        ApiException (50003012): When unexpected error occurs during email sending.
    """
    try:
        # Send verification email
        email, expires_in_minutes = await verification_service.send_verification_email(
            user_id, request_data.email
        )

        # Create response
        response = SendVerificationEmailResponse(
            message="Verification email has been sent. Please check your inbox.",
            email=email,
            expires_in_minutes=expires_in_minutes,
        )

        logger.info(f"Email verification sent to user {user_id} at {email}")

        # Return success response
        return ApiResponse(
            **parse_error_code(20003012),
            data=response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(
            f"Unexpected error in send verification email endpoint: {e!s}",
            exc_info=True,
        )
        raise ApiException(
            **parse_error_code(50003012),
            details={"error": "Internal server error"},
        ) from e


@router.post(
    "/email",
    response_model=ApiResponse,
    summary="Verify email with token",
    description="Verify email address using token from verification email",
)
async def verify_email(
    request_data: VerifyEmailRequest,
    verification_service: EmailVerificationService = Depends(
        get_email_verification_service
    ),
) -> ApiResponse:
    """Verify email address using verification token.

    Validates token and marks email as verified. Does not require authentication
    (token acts as proof of email ownership).

    Args:
        request_data: Request containing verification token from email.
        verification_service: Email verification service dependency.

    Returns:
        ApiResponse with status 200 and VerifyEmailResponse data containing
        success message, verified email, and timestamp.

    Raises:
        ApiException (40003004): When token is invalid or expired.
        ApiException (50003013): When unexpected error occurs during verification.
    """
    try:
        # Verify email with token
        user, email = await verification_service.verify_email_with_token(
            request_data.token
        )

        # Get current timestamp
        verified_at = get_current_utc_datetime()

        # Create response
        response = VerifyEmailResponse(
            message="Email has been verified successfully.",
            email=email,
            verified_at=verified_at,
        )

        logger.info(f"Email verified successfully for user {user.id}: {email}")

        # Return success response
        return ApiResponse(
            **parse_error_code(20003013),
            data=response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(f"Unexpected error in verify email endpoint: {e!s}", exc_info=True)
        raise ApiException(
            **parse_error_code(50003013),
            details={"error": "Internal server error"},
        ) from e


@router.get(
    "/status",
    response_model=ApiResponse,
    summary="Get verification status",
    description="Check if user's email is verified",
)
async def get_verification_status(
    user_id: UUID = Depends(get_current_user_id),
    verification_service: EmailVerificationService = Depends(
        get_email_verification_service
    ),
) -> ApiResponse:
    """Get email verification status for authenticated user.

    Args:
        user_id: Authenticated user ID from access token.
        verification_service: Email verification service dependency.

    Returns:
        ApiResponse with status 200 and VerificationStatusResponse data
        containing email, verification status, and timestamp.

    Raises:
        ApiException (40103003): When access token is invalid or expired.
        ApiException (40403002): When user not found.
    """
    try:
        # Get verification status
        email, is_verified, verified_at = (
            await verification_service.get_verification_status(user_id)
        )

        # Create response
        response = VerificationStatusResponse(
            email=email,
            is_verified=is_verified,
            verified_at=verified_at,
        )

        logger.info(f"Verification status retrieved for user {user_id}: {is_verified}")

        # Return success response
        return ApiResponse(
            **parse_error_code(20003014),
            data=response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(
            f"Unexpected error in get verification status endpoint: {e!s}",
            exc_info=True,
        )
        raise ApiException(
            **parse_error_code(50003012),
            details={"error": "Internal server error"},
        ) from e


@router.post(
    "/phone/send",
    response_model=ApiResponse,
    summary="Send phone verification code",
    description="Send verification code to phone number via SMS",
)
async def send_verify_phone(
    request_data: SendVerificationPhoneRequest,
    user_id: UUID = Depends(get_current_user_id),
) -> ApiResponse:
    """Send phone verification code via SMS.

    This is a placeholder implementation. In production, integrate with
    SMS service provider (Twilio, AWS SNS, etc.).

    Args:
        request_data: Request containing phone number to verify.
        user_id: Authenticated user ID from access token.

    Returns:
        ApiResponse with status 200 and SendVerificationPhoneResponse data
        containing confirmation message, masked phone, and expiration time.

    Raises:
        ApiException (40103003): When access token is invalid or expired.
        ApiException (50003014): When unexpected error occurs during SMS sending.
    """
    try:
        # TODO: Implement actual SMS sending logic with service provider
        # For now, return mock response

        # Mask phone number (show first 3 and last 3 digits)
        phone = request_data.phone_number
        masked_phone = (
            f"{phone[:3]}****{phone[-3:]}"
            if len(phone) > MIN_PHONE_LENGTH_FOR_MASKING
            else "****"
        )

        # Mock verification code (in production, send via SMS)
        logger.info(f"[MOCK SMS] Verification code sent to {phone} for user {user_id}")
        logger.info("[MOCK SMS] Code: 123456 (expires in 10 minutes)")

        # Create response
        response = SendVerificationPhoneResponse(
            message="Verification code has been sent to your phone.",
            phone_number=masked_phone,
            expires_in_minutes=10,
        )

        logger.info(f"Phone verification sent to user {user_id} at {masked_phone}")

        # Return success response
        return ApiResponse(
            **parse_error_code(20003015),
            data=response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(
            f"Unexpected error in send phone verification endpoint: {e!s}",
            exc_info=True,
        )
        raise ApiException(
            **parse_error_code(50003014),
            details={"error": "Internal server error"},
        ) from e


@router.post(
    "/phone/confirm",
    response_model=ApiResponse,
    summary="Confirm phone verification",
    description="Verify phone number using code from SMS",
)
async def confirm_phone(
    request_data: ConfirmPhoneRequest,
    user_id: UUID = Depends(get_current_user_id),
) -> ApiResponse:
    """Confirm phone verification using code from SMS.

    This is a placeholder implementation. In production, integrate with
    SMS service provider and implement code storage/validation logic.

    Args:
        request_data: Request containing phone number and verification code.
        user_id: Authenticated user ID from access token.

    Returns:
        ApiResponse with status 200 and ConfirmPhoneResponse data containing
        success message, phone number, and verification timestamp.

    Raises:
        ApiException (40103003): When access token is invalid or expired.
        ApiException (40003006): When verification code is invalid or expired.
        ApiException (50003015): When unexpected error occurs during verification.
    """
    try:
        # TODO: Implement actual code verification logic
        # For now, return mock response

        # Mock verification (accept any 6-digit code)
        if len(request_data.code) == EXPECTED_VERIFICATION_CODE_LENGTH:
            # Get current timestamp
            verified_at = get_current_utc_datetime()

            # Create response
            response = ConfirmPhoneResponse(
                message="Phone number has been verified successfully.",
                phone_number=request_data.phone_number,
                verified_at=verified_at,
            )

            logger.info(
                f"Phone verified successfully for user {user_id}: {request_data.phone_number}"
            )

            # Return success response
            return ApiResponse(
                **parse_error_code(20003016),
                data=response.model_dump(mode='json'),
            )
        else:
            # Invalid code
            logger.warning(f"Invalid phone verification code for user {user_id}")
            raise ApiException(**parse_error_code(40003006))

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(
            f"Unexpected error in confirm phone endpoint: {e!s}", exc_info=True
        )
        raise ApiException(
            **parse_error_code(50003015),
            details={"error": "Internal server error"},
        ) from e
