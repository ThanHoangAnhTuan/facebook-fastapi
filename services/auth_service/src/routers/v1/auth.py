"""
Authentication router for user registration and login endpoints.

This module defines the FastAPI router for authentication operations
including user registration, login, and logout.
"""

import logging

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.repositories import UserRepository
from src.schemas import (
    RegisterRequest,
    RegisterResponse,
    UserResponse,
)
from src.services import AuthService
from src.settings import get_db

from core.exceptions import ApiException
from core.responses import ApiResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])


async def get_auth_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    """
    Dependency injection for AuthService.

    Input:
    - db (AsyncSession): Database session from FastAPI dependency

    Output:
    - AuthService: Initialized authentication service

    Exceptions:
    - Exception: Service initialization errors
    """
    user_repository = UserRepository(db)
    return AuthService(user_repository)


@router.post(
    "/register",
    response_model=None,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user account",
    description="Create a new user account with email, username, and password",
    responses={
        201: {
            "description": "User registered successfully",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "error_code": 0,
                        "status_code": 201,
                        "message": "User registered successfully",
                        "timestamp": "2025-10-07T10:30:00",
                        "data": {
                            "user": {
                                "id": "550e8400-e29b-41d4-a716-446655440000",
                                "email": "john.doe@example.com",
                                "username": "johndoe123",
                                "is_active": True,
                                "is_verified": False,
                                "created_at": "2025-10-07T10:30:00",
                                "updated_at": "2025-10-07T10:30:00",
                            }
                        },
                    }
                }
            },
        },
        400: {
            "description": "Bad request - duplicate email or username",
            "content": {
                "application/json": {
                    "examples": {
                        "email_exists": {
                            "summary": "Email already registered",
                            "value": {
                                "success": False,
                                "error_code": 40003001,
                                "status_code": 400,
                                "message": "Email already registered",
                                "timestamp": "2025-10-07T10:30:00",
                                "details": {"field": "email"},
                            },
                        },
                        "username_exists": {
                            "summary": "Username already taken",
                            "value": {
                                "success": False,
                                "error_code": 40003002,
                                "status_code": 400,
                                "message": "Username already taken",
                                "timestamp": "2025-10-07T10:30:00",
                                "details": {"field": "username"},
                            },
                        },
                    }
                }
            },
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "error_code": 50003001,
                        "status_code": 500,
                        "message": "Failed to create user account",
                        "timestamp": "2025-10-07T10:30:00",
                        "details": {"error": "Internal server error"},
                    }
                }
            },
        },
    },
)
async def register(
    register_data: RegisterRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> ApiResponse:
    """
    Register a new user account.

    This endpoint handles user registration with the following validations:
    - Email format validation
    - Username format validation (alphanumeric, 3-30 chars)
    - Password strength validation (min 8 chars, uppercase, lowercase, number)
    - Email uniqueness check
    - Username uniqueness check

    Input:
    - register_data (RegisterRequest): User registration data containing email, username, password
    - auth_service (AuthService): Authentication service dependency

    Output:
    - ApiResponse: Standardized API response with created user data

    Exceptions:
    - ApiException(40003001): Email already registered
    - ApiException(40003002): Username already taken
    - ApiException(50003001): Failed to create user account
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
            error_code=0,
            status_code=status.HTTP_201_CREATED,
            message="User registered successfully",
            data=register_response.model_dump(mode='json'),
        )

    except ApiException:
        # Re-raise ApiException to be handled by global handler
        raise

    except Exception as e:
        # Handle unexpected errors
        logger.error(f"Unexpected error in registration endpoint: {e!s}", exc_info=True)
        raise ApiException(
            error_code=50003001,
            message="Failed to create user account",
            status_code=500,
            details={"error": "Internal server error"},
        ) from e


@router.post("/login")
async def login() -> dict[str, str]:
    """
    User login endpoint (placeholder).

    TODO: Implement login functionality

    Output:
    - dict: Login response message
    """
    return {"message": "login ok"}


@router.post("/logout")
async def logout() -> dict[str, str]:
    """
    User logout endpoint (placeholder).

    TODO: Implement logout functionality

    Output:
    - dict: Logout response message
    """
    return {"message": "logout ok"}
