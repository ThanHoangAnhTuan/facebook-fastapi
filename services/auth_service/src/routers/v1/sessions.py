"""Session management router.

Note: Most session management functionality is already implemented in:
- GET /auth/sessions (in auth.py) - List active sessions
- DELETE /auth/sessions/{session_id} (in tokens.py) - Revoke specific session

This router is kept for API versioning and can be used for additional
session-specific features in the future. Currently, it redirects to the
main endpoints by re-implementing them here for consistency.
"""

import logging
from uuid import UUID

from fastapi import APIRouter, Depends

from core.exceptions import ApiException
from core.responses import ApiResponse
from core.utils import get_current_utc_datetime, parse_error_code
from src.dependencies import get_auth_service, get_current_user_id
from src.schemas import ActiveSessionsResponse, RevokeSessionResponse
from src.services import AuthService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth/sessions", tags=["sessions"])


@router.get(
    "",
    response_model=ApiResponse,
    summary="List active sessions",
    description="Retrieve list of all active sessions/devices for authenticated user",
)
async def list_sessions(
    user_id: UUID = Depends(get_current_user_id),
    auth_service: AuthService = Depends(get_auth_service),
) -> ApiResponse:
    """Get list of active sessions/devices for authenticated user.

    This endpoint provides the same functionality as GET /auth/sessions.
    Requires valid access token in Authorization header.

    Args:
        user_id: User ID extracted from access token.
        auth_service: Authentication service dependency for session management.

    Returns:
        ApiResponse with status 200 and ActiveSessionsResponse data containing
        list of active sessions with device info, IP addresses, and timestamps.

    Raises:
        ApiException (40103003): When access token is invalid or expired.
        ApiException (50003006): When unexpected error occurs during session retrieval.
    """
    try:
        # Get active sessions for user
        sessions = await auth_service.get_active_sessions(user_id)

        # Create active sessions response
        sessions_response = ActiveSessionsResponse(
            sessions=sessions, total=len(sessions)
        )

        logger.info(
            f"Active sessions retrieved for user {user_id}, Count: {len(sessions)}"
        )

        # Return success response
        return ApiResponse(
            **parse_error_code(20003004),
            data=sessions_response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(
            f"Unexpected error in list sessions endpoint: {e!s}", exc_info=True
        )
        raise ApiException(
            **parse_error_code(50003006),
            details={"error": "Internal server error"},
        ) from e


@router.delete(
    "/{session_id}",
    response_model=ApiResponse,
    summary="Delete specific session",
    description="Revoke a specific session/device by its ID",
)
async def delete_session(
    session_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    auth_service: AuthService = Depends(get_auth_service),
) -> ApiResponse:
    """Revoke a specific session/device by its unique identifier.

    This endpoint provides the same functionality as DELETE /auth/sessions/{session_id}.
    Users can only revoke their own sessions. The session_id can be obtained from
    GET /auth/sessions or GET /auth/sessions (this endpoint).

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
            f"Unexpected error in delete session endpoint: {e!s}", exc_info=True
        )
        raise ApiException(
            **parse_error_code(50003008),
            details={"error": "Internal server error"},
        ) from e
