import logging

from sqlalchemy.exc import IntegrityError

from core.exceptions import ApiException
from core.utils import get_current_utc_datetime, parse_error_code
from src.constants import DUMMY_PASSWORD_HASH
from src.models import User
from src.repositories import UserRepository
from src.schemas import LoginRequest, RegisterRequest

from .jwt_service import JWTService
from .password_service import PasswordService

logger = logging.getLogger(__name__)


class AuthService:
    """Service for authentication operations.

    This class implements business logic for user registration, login,
    and account management with proper validation and error handling.
    """

    def __init__(self, user_repository: UserRepository):
        """Initialize authentication service with user repository.

        Args:
            user_repository (UserRepository): Repository for user data access.
        """
        self.user_repository = user_repository
        self.password_service = PasswordService()
        self.jwt_service = JWTService()

    async def register_user(self, register_data: RegisterRequest) -> User:
        """Register a new user account with password hashing and database creation.

        This method handles the complete user registration process including:
        - Password hashing
        - User creation in database
        - Database constraint validation (email/username uniqueness)

        The method relies on database unique constraints rather than
        check-before-create pattern to prevent race conditions in concurrent
        registration scenarios.

        Args:
            register_data (RegisterRequest): User registration data containing email,
                username, and password.

        Returns:
            User: Created user object with all database fields populated.

        Raises:
            ApiException: Error code 40001001 if email already exists.
            ApiException: Error code 40001002 if username already exists.
            ApiException: Error code 50001003 for database errors during user creation.
        """
        try:
            # Hash the password
            password_hash = self.password_service.hash_password(register_data.password)

            # Create user in database (database unique constraints enforce uniqueness)
            user = await self.user_repository.create_user(
                email=register_data.email,
                username=register_data.username,
                password_hash=password_hash,
            )

            logger.info(
                f"User registered successfully - ID: {user.id}, Username: {user.username}"
            )
            return user

        except IntegrityError as e:
            # Handle database constraint violations (email/username uniqueness)
            logger.warning(
                f"Registration failed: database constraint violation - {e!s}"
            )
            error_msg = str(e.orig).lower() if hasattr(e, "orig") else str(e).lower()

            # Check which constraint was violated
            if "email" in error_msg or "users_email_key" in error_msg:
                logger.warning("Registration failed: email already exists")
                raise ApiException(
                    **parse_error_code(40001001),
                    details={"field": "email"},
                ) from e
            elif "username" in error_msg or "users_username_key" in error_msg:
                logger.warning("Registration failed: username already exists")
                raise ApiException(
                    **parse_error_code(40001002),
                    details={"field": "username"},
                ) from e
            else:
                # Unknown constraint violation
                logger.error(f"Unknown database constraint violation: {error_msg}")
                raise ApiException(
                    **parse_error_code(50001003),
                    details={"error": "Database constraint violation"},
                ) from e

        except Exception as e:
            # Handle unexpected errors
            logger.error(f"Unexpected error during registration: {e!s}", exc_info=True)
            raise ApiException(
                **parse_error_code(50001003),
                details={"error": "Internal server error"},
            ) from e

    async def login_user(self, login_data: LoginRequest) -> tuple[User, str, str, int]:
        """Authenticate user and generate JWT tokens.

        This method handles the complete user login process including:
        - User lookup by email or username
        - Password verification
        - Account status validation
        - JWT token generation (access and refresh tokens)

        Security measures:
        - Constant-time password verification to prevent timing attacks
        - Generic error messages to prevent user enumeration
        - Password verification runs even if user not found

        Args:
            login_data (LoginRequest): User login credentials containing identifier
                (email or username) and password.

        Returns:
            tuple[User, str, str, int]: A tuple containing:
                - user: Authenticated user object
                - access_token: JWT access token string
                - refresh_token: JWT refresh token string
                - expires_in: Access token expiration time in seconds

        Raises:
            ApiException: Error code 40101001 for invalid email or password.
            ApiException: Error code 40101002 if account is not active.
            ApiException: Error code 50001002 for unexpected authentication errors.
        """
        try:
            # Try to find user by email or username
            # Note: identifier is already normalized to lowercase by LoginRequest validator
            identifier = login_data.identifier

            # Determine if identifier is email or username (simple check)
            if "@" in identifier:
                user = await self.user_repository.get_user_by_email(identifier)
            else:
                user = await self.user_repository.get_user_by_username(identifier)

            # Verify password (always perform verification to prevent timing attacks)
            if not user:
                # User doesn't exist - verify against dummy hash to maintain constant time
                # This ensures password verification always takes similar time
                self.password_service.verify_password(
                    login_data.password, DUMMY_PASSWORD_HASH
                )
                logger.warning("Login failed: invalid credentials")
                raise ApiException(
                    **parse_error_code(40101001),
                )

            # User exists - verify against actual password hash
            if not self.password_service.verify_password(
                login_data.password, user.password_hash
            ):
                logger.warning("Login failed: invalid credentials")
                raise ApiException(
                    **parse_error_code(40101001),
                )

            # Check if account is active
            if not user.is_active:
                logger.warning(f"Login failed: account not active for user {user.id}")
                raise ApiException(
                    **parse_error_code(40101002),
                    details={"user_id": str(user.id)},
                )

            # Generate JWT tokens
            access_token, refresh_token, access_exp, refresh_exp = (
                self.jwt_service.create_token_pair(user.id, user.email, user.username)
            )

            now = get_current_utc_datetime()
            expires_in = int((access_exp - now).total_seconds())

            logger.info(
                f"User login successful - ID: {user.id}, Username: {user.username}"
            )

            return user, access_token, refresh_token, expires_in

        except ApiException:
            # Re-raise ApiException to be handled by global handler
            raise

        except Exception as e:
            # Handle unexpected errors
            logger.error(f"Unexpected error during login: {e!s}", exc_info=True)
            raise ApiException(
                **parse_error_code(50001002),
                details={"error": "Internal server error"},
            ) from e
