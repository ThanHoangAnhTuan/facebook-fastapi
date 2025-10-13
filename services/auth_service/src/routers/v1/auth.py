import logging

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import ApiException
from core.responses import ApiResponse
from core.utils import parse_error_code
from src.repositories import UserRepository
from src.schemas import (
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    RegisterResponse,
    TokenData,
    UserResponse,
)
from src.services import AuthService
from src.settings import get_db

logger = logging.getLogger(__name__)


router = APIRouter(prefix="/auth", tags=["auth"])


async def get_auth_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    """Provide AuthService instance via dependency injection.

    Args:
        db: Database session from FastAPI dependency.

    Returns:
        Initialized AuthService instance with user repository.

    Raises:
        Exception: When service initialization fails.
    """
    user_repository = UserRepository(db)
    return AuthService(user_repository)


@router.post(
    "/register",
    response_model=ApiResponse,
    summary="Register new user account",
    description="Create a new user account with email, username, and password",
)
async def register(
    register_data: RegisterRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> ApiResponse:
    """Register a new user account with validation and persistence.

    Args:
        register_data: User registration data containing email, username, and password.
        auth_service: Authentication service dependency for user operations.

    Returns:
        ApiResponse with status 200 and RegisterResponse data containing created user
        information (ID, email, username, timestamps).

    Raises:
        ApiException: When email already registered, username already taken, or user
            creation fails. Re-raised from service layer.
        ApiException (50001001): When unexpected error occurs during registration.
    """
    try:
        # Register the user
        user = await auth_service.register_user(register_data)

        # Convert user model to response schema
        user_response = UserResponse.model_validate(user)
        register_response = RegisterResponse(user=user_response)

        logger.info(f"User registration successful - ID: {user.id}")

        # Return success response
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
    login_data: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> ApiResponse:
    """Authenticate user and generate JWT tokens.

    Args:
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
        # Authenticate user and generate tokens
        user, access_token, refresh_token, expires_in = await auth_service.login_user(
            login_data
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


@router.post("/logout")
async def logout() -> dict[str, str]:
    """Handle user logout and token invalidation.

    TODO: Implement logout functionality including:
    - Token blacklisting/invalidation
    - Session cleanup
    - Audit logging

    Returns:
        Dictionary containing logout confirmation message.
    """
    return {"message": "logout ok"}
