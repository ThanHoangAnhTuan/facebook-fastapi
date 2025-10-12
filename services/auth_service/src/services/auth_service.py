"""
Authentication service for user registration and management.

This module implements the business logic for user registration,
including validation, password hashing, and error handling.
"""

import logging

from sqlalchemy.exc import IntegrityError
from src.models import User
from src.repositories import UserRepository
from src.schemas import RegisterRequest

from core.exceptions import ApiException
from core.utils import parse_error_code

from .password_service import PasswordService

logger = logging.getLogger(__name__)


class AuthService:
    """
    Service for authentication operations.

    This class implements business logic for user registration, login,
    and account management with proper validation and error handling.
    """

    def __init__(self, user_repository: UserRepository):
        """
        Initialize authentication service.

        Input:
        - user_repository (UserRepository): Repository for user data access

        Output:
        - None
        """
        self.user_repository = user_repository
        self.password_service = PasswordService()

    async def register_user(self, register_data: RegisterRequest) -> User:
        """
        Register a new user account.

        This method handles the complete user registration process including:
        - Email uniqueness validation
        - Username uniqueness validation
        - Password hashing
        - User creation in database

        Input:
        - register_data (RegisterRequest): User registration data

        Output:
        - User: Created user object

        Exceptions:
        - ApiException(40003001): Email already exists
        - ApiException(40003002): Username already exists
        - ApiException(50003001): Database error during user creation
        """
        try:
            # Check if email already exists
            if await self.user_repository.email_exists(register_data.email):
                logger.warning(
                    f"Registration failed: email already exists - {register_data.email}"
                )
                raise ApiException(
                    **parse_error_code(40003001),
                    details={"field": "email", "value": register_data.email},
                )

            # Check if username already exists
            if await self.user_repository.username_exists(register_data.username):
                logger.warning(
                    f"Registration failed: username already exists - {register_data.username}"
                )
                raise ApiException(
                    **parse_error_code(40003002),
                    details={"field": "username", "value": register_data.username},
                )

            # Hash the password
            password_hash = self.password_service.hash_password(register_data.password)

            # Create user in database
            user = await self.user_repository.create_user(
                email=register_data.email,
                username=register_data.username,
                password_hash=password_hash,
            )

            logger.info(
                f"User registered successfully - ID: {user.id}, Username: {user.username}"
            )
            return user

        except ApiException:
            # Re-raise ApiException to be handled by global handler
            raise

        except IntegrityError as e:
            # Handle database constraint violations
            logger.error(f"Database integrity error during registration: {e!s}")
            error_msg = str(e.orig).lower() if hasattr(e, "orig") else str(e).lower()

            if "email" in error_msg:
                raise ApiException(
                    **parse_error_code(40003001),
                    details={"field": "email"},
                ) from e
            elif "username" in error_msg:
                raise ApiException(
                    **parse_error_code(40003002),
                    details={"field": "username"},
                ) from e
            else:
                raise ApiException(
                    **parse_error_code(50003001),
                    details={"error": "Database constraint violation"},
                ) from e

        except Exception as e:
            # Handle unexpected errors
            logger.error(f"Unexpected error during registration: {e!s}", exc_info=True)
            raise ApiException(
                **parse_error_code(50003001),
                details={"error": "Internal server error"},
            ) from e
