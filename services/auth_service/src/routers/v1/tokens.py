import logging
from uuid import UUID

from fastapi import APIRouter, Depends, Request

from core.exceptions import ApiException
from core.responses import ApiResponse
from core.utils import get_current_utc_datetime, parse_error_code
from src.dependencies import get_auth_service, get_current_user_id
from src.schemas import (
    RefreshTokenRequest,
    RefreshTokenResponse,
    RevokeSessionResponse,
)
from src.services import AuthService
from src.utils import get_client_ip, get_device_info

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["tokens"])


@router.post(
    "/refresh",
    response_model=ApiResponse,
    summary="Refresh access token",
    description="Use refresh token to obtain new access and refresh tokens",
)
async def refresh_token(
    request: Request,
    refresh_data: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> ApiResponse:
    """Refresh access token using refresh token with token rotation.

    Args:
        request: FastAPI request object for extracting device info and IP.
        refresh_data: Refresh token request containing refresh token.
        auth_service: Authentication service dependency for token management.

    Returns:
        ApiResponse with status 200 and RefreshTokenResponse data containing new
        access token, new refresh token, and expiration time.

    Raises:
        ApiException (40103004): When refresh token is invalid or expired.
        ApiException (40103005): When refresh token has been revoked.
        ApiException (50003005): When unexpected error occurs during token refresh.
    """
    try:
        # Extract device info and IP address
        device_info = get_device_info(request)
        ip_address = get_client_ip(request)

        # Refresh access token with token rotation
        new_access_token, new_refresh_token, expires_in = (
            await auth_service.refresh_access_token(
                refresh_data.refresh_token, device_info, ip_address
            )
        )

        # Create refresh token response
        refresh_response = RefreshTokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
            expires_in=expires_in,
        )

        logger.info(f"Token refreshed successfully, Device: {device_info[:50]}")

        # Return success response
        return ApiResponse(
            **parse_error_code(20003006),
            data=refresh_response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(
            f"Unexpected error in refresh token endpoint: {e!s}", exc_info=True
        )
        raise ApiException(
            **parse_error_code(50003005),
            details={"error": "Internal server error"},
        ) from e


@router.delete(
    "/sessions/{session_id}",
    response_model=ApiResponse,
    summary="Revoke specific session",
    description="Revoke a specific session/device by its ID",
)
async def revoke_session(
    session_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    auth_service: AuthService = Depends(get_auth_service),
) -> ApiResponse:
    """Revoke a specific session/device by its unique identifier.

    This endpoint allows authenticated users to revoke a specific session
    (e.g., "Sign out of this device" functionality). Users can only revoke
    their own sessions. The session_id can be obtained from GET /auth/sessions.

    Args:
        session_id: Unique identifier of the session to revoke.
        user_id: Authenticated user ID extracted from access token.
        auth_service: Authentication service dependency for session management.

    Returns:
        ApiResponse with status 200 and RevokeSessionResponse data containing
        revocation confirmation, session ID, and timestamp.

    Raises:
        ApiException (40103003): When access token is invalid or expired.
        ApiException (40403001): When session not found or already revoked.
        ApiException (50003008): When unexpected error occurs during revocation.
    """
    try:
        # Revoke the specific session
        await auth_service.revoke_session_by_id(session_id, user_id)

        # Get current timestamp for response
        revoked_at = get_current_utc_datetime()

        # Create revocation response
        revoke_response = RevokeSessionResponse(
            message="Session revoked successfully. The device has been logged out.",
            session_id=session_id,
            revoked_at=revoked_at,
        )

        logger.info(f"Session {session_id} revoked successfully for user {user_id}")

        # Return success response
        return ApiResponse(
            **parse_error_code(20003007),
            data=revoke_response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(
            f"Unexpected error in revoke session endpoint: {e!s}", exc_info=True
        )
        raise ApiException(
            **parse_error_code(50003008),
            details={"error": "Internal server error"},
        ) from e
