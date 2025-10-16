import logging
from uuid import UUID

from fastapi import APIRouter, Depends, Request

from core.exceptions import ApiException
from core.responses import ApiResponse
from core.utils import get_current_utc_datetime, parse_error_code
from src.dependencies import get_auth_service, get_current_user_id
from src.schemas import (
    ActiveSessionsResponse,
    LoginRequest,
    LoginResponse,
    LogoutAllResponse,
    LogoutRequest,
    LogoutResponse,
    RegisterRequest,
    RegisterResponse,
    TokenData,
    UserResponse,
)
from src.services import AuthService
from src.utils import get_client_ip, get_device_info

logger = logging.getLogger(__name__)


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=ApiResponse,
    status_code=201,
    summary="Register new user account",
    description="Create a new user account with email, username, and password. "
    "Sends verification email automatically. User must verify email before login.",
)
async def register(
    register_data: RegisterRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> ApiResponse:
    """Register a new user account with validation and email verification.

    This endpoint follows security best practices:
    - Returns 201 Created status code
    - Returns minimal user information (user_id, email, message)
    - Does NOT return authentication tokens (email verification required)
    - Automatically sends verification email asynchronously
    - Sets is_verified=False by default in database

    Args:
        register_data: User registration data containing email, username, and password.
        auth_service: Authentication service dependency for user operations.

    Returns:
        ApiResponse with status 201 and RegisterResponse data containing user_id,
        email, and next-steps message.

    Raises:
        ApiException (40001001): When email already registered.
        ApiException (40001002): When username already taken.
        ApiException (50001001): When unexpected error occurs during registration.
    """
    try:
        # Register the user (includes automatic email verification sending)
        user = await auth_service.register_user(register_data)

        # Create minimal response following best practices
        register_response = RegisterResponse(
            user_id=user.id,
            email=user.email,
            message="Registration successful. Please check your email to verify your account.",
        )

        logger.info(
            f"User registration successful - ID: {user.id}, Email: {user.email}, "
            f"Verification required: {not user.is_verified}"
        )

        # Return success response with 201 Created
        return ApiResponse(
            **parse_error_code(20001002),
            data=register_response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(f"Unexpected error in registration endpoint: {e!s}", exc_info=True)
        raise ApiException(
            **parse_error_code(50001001),
            details={"error": "Internal server error"},
        ) from e


@router.post(
    "/login",
    response_model=ApiResponse,
    summary="User login",
    description="Authenticate user with email/username and password, returns JWT tokens",
)
async def login(
    request: Request,
    login_data: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> ApiResponse:
    """Authenticate user and generate JWT tokens with session tracking.

    Args:
        request: FastAPI request object for extracting device info and IP.
        login_data: Login credentials containing identifier (email/username) and password.
        auth_service: Authentication service dependency for user authentication.

    Returns:
        ApiResponse with status 200 and LoginResponse data containing user information
        and JWT tokens (access_token, refresh_token, token_type, expires_in).

    Raises:
        ApiException (40101001): When email/username or password is invalid.
        ApiException (40101002): When user account is not active.
        ApiException (50001002): When unexpected error occurs during authentication.
    """
    try:
        # Extract device info and IP address
        device_info = get_device_info(request)
        ip_address = get_client_ip(request)

        # Authenticate user and generate tokens
        user, access_token, refresh_token, expires_in = await auth_service.login_user(
            login_data, device_info, ip_address
        )

        # Convert user model to response schema
        user_response = UserResponse.model_validate(user)

        # Create token data
        token_data = TokenData(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=expires_in,
        )

        # Create login response
        login_response = LoginResponse(user=user_response, tokens=token_data)

        logger.info(f"User login successful - ID: {user.id}, Username: {user.username}")

        # Return success response
        return ApiResponse(
            **parse_error_code(20001001),
            data=login_response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(f"Unexpected error in login endpoint: {e!s}", exc_info=True)
        raise ApiException(
            **parse_error_code(50001002),
            details={"error": "Internal server error"},
        ) from e


@router.post(
    "/logout",
    response_model=ApiResponse,
    summary="User logout (single device)",
    description="Logout from current device by revoking refresh token",
)
async def logout(
    logout_data: LogoutRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> ApiResponse:
    """Logout from specific device by revoking refresh token.

    This endpoint implements server-side logout by revoking the provided
    refresh token, effectively terminating the session for that device.

    Args:
        logout_data: Logout request containing refresh token to revoke.
        auth_service: Authentication service dependency for token management.

    Returns:
        ApiResponse with status 200 and LogoutResponse data containing logout
        confirmation message and timestamp.

    Raises:
        ApiException (40103004): When refresh token is invalid or expired.
        ApiException (50003004): When unexpected error occurs during logout processing.
    """
    try:
        # Revoke refresh token
        await auth_service.logout_device(logout_data.refresh_token)

        # Get current timestamp for response
        logged_out_at = get_current_utc_datetime()

        # Create logout response
        logout_response = LogoutResponse(
            message="Successfully logged out from device. Refresh token has been revoked.",
            logged_out_at=logged_out_at,
        )

        # Return success response
        return ApiResponse(
            **parse_error_code(20003003),
            data=logout_response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(f"Unexpected error in logout endpoint: {e!s}", exc_info=True)
        raise ApiException(
            **parse_error_code(50003004),
            details={"error": "Internal server error"},
        ) from e


@router.post(
    "/logout-all",
    response_model=ApiResponse,
    summary="Logout from all devices",
    description="Revoke all refresh tokens to logout from all devices",
)
async def logout_all(
    user_id: UUID = Depends(get_current_user_id),
    auth_service: AuthService = Depends(get_auth_service),
) -> ApiResponse:
    """Logout from all devices by revoking all user's refresh tokens.

    Requires valid access token in Authorization header.

    Args:
        user_id: User ID extracted from access token.
        auth_service: Authentication service dependency for token management.

    Returns:
        ApiResponse with status 200 and LogoutAllResponse data containing logout
        confirmation, number of sessions revoked, and timestamp.

    Raises:
        ApiException (40103003): When access token is invalid or expired.
        ApiException (50003007): When unexpected error occurs during logout.
    """
    try:
        # Revoke all user's refresh tokens
        sessions_revoked = await auth_service.logout_all_devices(user_id)

        # Get current timestamp for response
        logged_out_at = get_current_utc_datetime()

        # Create logout response
        logout_all_response = LogoutAllResponse(
            message=f"Successfully logged out from all devices. {sessions_revoked} session(s) revoked.",
            sessions_revoked=sessions_revoked,
            logged_out_at=logged_out_at,
        )

        logger.info(
            f"User {user_id} logged out from all devices, "
            f"Sessions revoked: {sessions_revoked}"
        )

        # Return success response
        return ApiResponse(
            **parse_error_code(20003005),
            data=logout_all_response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(f"Unexpected error in logout all endpoint: {e!s}", exc_info=True)
        raise ApiException(
            **parse_error_code(50003007),
            details={"error": "Internal server error"},
        ) from e


@router.get(
    "/sessions",
    response_model=ApiResponse,
    summary="Get active sessions",
    description="Retrieve list of all active sessions/devices for authenticated user",
)
async def get_active_sessions(
    user_id: UUID = Depends(get_current_user_id),
    auth_service: AuthService = Depends(get_auth_service),
) -> ApiResponse:
    """Get list of active sessions/devices for authenticated user.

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
            f"Unexpected error in get active sessions endpoint: {e!s}", exc_info=True
        )
        raise ApiException(
            **parse_error_code(50003006),
            details={"error": "Internal server error"},
        ) from e
