import re
from datetime import datetime
from typing import ClassVar
from uuid import UUID

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
)

from src.constants import (
    MAX_IDENTIFIER_LENGTH,
    MAX_PASSWORD_LENGTH,
    MAX_USERNAME_LENGTH,
    MIN_IDENTIFIER_LENGTH,
    MIN_PASSWORD_LENGTH,
    MIN_USERNAME_LENGTH,
    PASSWORD_DIGIT_PATTERN,
    PASSWORD_LOWERCASE_PATTERN,
    PASSWORD_SPECIAL_CHAR_PATTERN,
    PASSWORD_UPPERCASE_PATTERN,
    USERNAME_PATTERN,
)


class RegisterRequest(BaseModel):
    """Request schema for user registration endpoint with validation.

    Validates and normalizes user input for account creation. Email and username
    are normalized to lowercase for case-insensitive storage and comparison.
    Password is validated for strength requirements but not stored in this schema.

    Attributes:
        email: User's email address (must be valid email format, normalized to lowercase).
        username: Alphanumeric username (3-30 characters, normalized to lowercase).
        password: Strong password (min 8 chars, uppercase, lowercase, number).
    """

    email: EmailStr = Field(
        ...,
        description="User's email address",
        examples=["user@example.com"],
    )
    username: str = Field(
        ...,
        min_length=MIN_USERNAME_LENGTH,
        max_length=MAX_USERNAME_LENGTH,
        description=f"Alphanumeric username ({MIN_USERNAME_LENGTH}-{MAX_USERNAME_LENGTH} characters)",
        examples=["johndoe123"],
    )
    password: str = Field(
        ...,
        min_length=MIN_PASSWORD_LENGTH,
        max_length=MAX_PASSWORD_LENGTH,
        description=f"Password (min {MIN_PASSWORD_LENGTH} chars, max {MAX_PASSWORD_LENGTH} chars, uppercase, lowercase, number, special character)",
        examples=["SecurePass123!"],
    )

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: EmailStr) -> str:
        """Normalize email to lowercase for case-insensitive comparison.

        Args:
            v: Email address to normalize.

        Returns:
            Lowercase email address string.
        """
        return str(v).lower()

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        """Validate username format and normalize to lowercase.

        Args:
            v: Username to validate.

        Returns:
            Validated and normalized username in lowercase.

        Raises:
            ValueError: If username contains invalid characters.
        """
        if not re.match(USERNAME_PATTERN, v):
            raise ValueError(
                "Username must contain only letters, numbers, and underscores"
            )
        return v.lower()  # Normalize to lowercase for case-insensitive storage

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        """Validate password meets strength requirements.

        Args:
            v: Password to validate.

        Returns:
            Validated password string.

        Raises:
            ValueError: If password doesn't meet strength requirements.
        """
        if len(v) < MIN_PASSWORD_LENGTH:
            raise ValueError(
                f"Password must be at least {MIN_PASSWORD_LENGTH} characters long"
            )

        if len(v.encode('utf-8')) > MAX_PASSWORD_LENGTH:
            raise ValueError(
                f"Password is too long. Maximum {MAX_PASSWORD_LENGTH} bytes (approximately {MAX_PASSWORD_LENGTH} characters for ASCII)"
            )

        if not re.search(PASSWORD_UPPERCASE_PATTERN, v):
            raise ValueError("Password must contain at least one uppercase letter")

        if not re.search(PASSWORD_LOWERCASE_PATTERN, v):
            raise ValueError("Password must contain at least one lowercase letter")

        if not re.search(PASSWORD_DIGIT_PATTERN, v):
            raise ValueError("Password must contain at least one digit")

        if not re.search(PASSWORD_SPECIAL_CHAR_PATTERN, v):
            raise ValueError(
                "Password must contain at least one special character (!@#$%^&*(),.?\":{}|<>)"
            )

        return v

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "email": "john.doe@example.com",
                "username": "johndoe123",
                "password": "SecurePass123!",
            }
        }


class UserResponse(BaseModel):
    """Response schema for user data in API responses.

    Represents user account information returned by authentication endpoints.
    Excludes sensitive data such as password hash for security. Used in both
    registration and login response payloads.

    Attributes:
        id: User's unique identifier (UUID).
        email: User's email address.
        username: User's username.
        is_active: Whether the account is active.
        is_verified: Whether the email has been verified.
        created_at: Account creation timestamp.
        updated_at: Last update timestamp.
    """

    id: UUID = Field(..., description="User's unique identifier (UUID)")
    email: str = Field(..., description="User's email address")
    username: str = Field(..., description="User's username")
    is_active: bool = Field(..., description="Whether the account is active")
    is_verified: bool = Field(..., description="Whether email is verified")
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    class Config:
        """Pydantic model configuration."""

        from_attributes = True
        json_schema_extra: ClassVar[dict] = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "email": "john.doe@example.com",
                "username": "johndoe123",
                "is_active": True,
                "is_verified": False,
                "created_at": "2025-10-07T10:30:00",
                "updated_at": "2025-10-07T10:30:00",
            }
        }


class RegisterResponse(BaseModel):
    """Response schema returned after successful user registration.

    Returns minimal data following security best practices. The account requires
    email verification before login. User should check their email for verification link.

    Attributes:
        user_id: Unique identifier for the newly created user account.
        email: Email address where verification link was sent.
        message: Instruction message for next steps.
    """

    user_id: UUID = Field(..., description="Newly created user ID")
    email: str = Field(..., description="Email address (verification link sent)")
    message: str = Field(..., description="Next steps instruction message")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "user_id": "550e8400-e29b-41d4-a716-446655440000",
                "email": "john.doe@example.com",
                "message": "Registration successful. Please check your email to verify your account.",
            }
        }


class LoginRequest(BaseModel):
    """Request schema for user authentication endpoint.

    Accepts either email or username as identifier for flexible login options.
    Identifier is normalized to lowercase for case-insensitive authentication.

    Attributes:
        identifier: User's email or username (normalized to lowercase).
        password: User's password for authentication.
    """

    identifier: str = Field(
        ...,
        min_length=MIN_IDENTIFIER_LENGTH,
        max_length=MAX_IDENTIFIER_LENGTH,
        description="User's email or username",
        examples=["john.doe@example.com", "johndoe123"],
    )
    password: str = Field(
        ...,
        min_length=MIN_PASSWORD_LENGTH,
        max_length=MAX_PASSWORD_LENGTH,
        description="User's password",
        examples=["SecurePass123"],
    )

    @field_validator("identifier")
    @classmethod
    def normalize_identifier(cls, v: str) -> str:
        """Normalize identifier to lowercase for case-insensitive comparison.

        Args:
            v: Email or username to normalize.

        Returns:
            Lowercase identifier string.
        """
        return v.lower()

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "identifier": "john.doe@example.com",
                "password": "SecurePass123",
            }
        }


class TokenData(BaseModel):
    """Schema for JWT authentication tokens.

    Contains access and refresh tokens for authenticated API requests.
    Access token is used for API authentication, while refresh token is used
    to obtain new access tokens when they expire.

    Attributes:
        access_token: JWT access token for API authentication.
        refresh_token: JWT refresh token for getting new access tokens.
        token_type: Type of token (always "bearer" for JWT).
        expires_in: Access token expiration time in seconds.
    """

    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_in": 1800,
            }
        }


class LoginResponse(BaseModel):
    """Response schema returned after successful user authentication.

    Contains authenticated user information and JWT tokens for subsequent
    API requests. Client should store tokens securely for API authentication.

    Attributes:
        user: User data object containing account details.
        tokens: JWT access and refresh tokens for API authentication.
    """

    user: UserResponse = Field(..., description="Authenticated user data")
    tokens: TokenData = Field(..., description="Authentication tokens")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "user": {
                    "id": "550e8400-e29b-41d4-a716-446655440000",
                    "email": "john.doe@example.com",
                    "username": "johndoe123",
                    "is_active": True,
                    "is_verified": False,
                    "created_at": "2025-10-07T10:30:00",
                    "updated_at": "2025-10-07T10:30:00",
                },
                "tokens": {
                    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                    "token_type": "bearer",
                    "expires_in": 1800,
                },
            }
        }


class LogoutResponse(BaseModel):
    """Response schema returned after successful user logout.

    Confirms logout operation completed successfully. Client should discard
    all stored authentication tokens upon receiving this response.

    Attributes:
        message: Confirmation message for successful logout.
        logged_out_at: Timestamp when logout was processed.
    """

    message: str = Field(..., description="Logout confirmation message")
    logged_out_at: datetime = Field(..., description="Logout timestamp")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "message": "Successfully logged out. Please discard your authentication tokens.",
                "logged_out_at": "2025-10-07T10:30:00",
            }
        }


class LogoutRequest(BaseModel):
    """Request schema for user logout endpoint.

    Contains refresh token to revoke during logout. This enables single-device
    logout by revoking only the specific refresh token.

    Attributes:
        refresh_token: Refresh token to revoke during logout.
    """

    refresh_token: str = Field(
        ...,
        description="Refresh token to revoke",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."],
    )

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
            }
        }


class RefreshTokenRequest(BaseModel):
    """Request schema for refreshing access token.

    Contains the refresh token used to obtain a new access token when the
    current access token expires.

    Attributes:
        refresh_token: Valid refresh token from previous login/refresh.
    """

    refresh_token: str = Field(
        ...,
        description="Valid refresh token",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."],
    )

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
            }
        }


class RefreshTokenResponse(BaseModel):
    """Response schema after refreshing tokens.

    Contains new access and refresh tokens. The old refresh token is revoked
    (token rotation) and a new one is issued for security.

    Attributes:
        access_token: New JWT access token.
        refresh_token: New JWT refresh token (rotated).
        token_type: Type of token (always "bearer").
        expires_in: Access token expiration time in seconds.
    """

    access_token: str = Field(..., description="New JWT access token")
    refresh_token: str = Field(..., description="New JWT refresh token (rotated)")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_in": 900,
            }
        }


class DeviceSession(BaseModel):
    """Schema for active device/session information.

    Represents an active user session with device and usage information.
    Used to display list of active sessions to users.

    Attributes:
        id: Session/token unique identifier.
        device_info: User-Agent string identifying the device/browser.
        ip_address: IP address where session was created (optional).
        last_used_at: Timestamp of last token refresh.
        created_at: Timestamp when session was created.
    """

    id: UUID = Field(..., description="Session unique identifier")
    device_info: str = Field(..., description="User-Agent string")
    ip_address: str | None = Field(None, description="IP address (optional)")
    last_used_at: datetime | None = Field(None, description="Last used timestamp")
    created_at: datetime = Field(..., description="Session creation timestamp")

    class Config:
        """Pydantic model configuration."""

        from_attributes = True
        json_schema_extra: ClassVar[dict] = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440001",
                "device_info": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                "ip_address": "192.168.1.100",
                "last_used_at": "2025-10-07T12:00:00",
                "created_at": "2025-10-07T10:30:00",
            }
        }


class ActiveSessionsResponse(BaseModel):
    """Response schema for active sessions list.

    Contains list of all active sessions/devices for the authenticated user.

    Attributes:
        sessions: List of active device sessions.
        total: Total number of active sessions.
    """

    sessions: list[DeviceSession] = Field(..., description="List of active sessions")
    total: int = Field(..., description="Total number of active sessions")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "sessions": [
                    {
                        "device_info": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                        "ip_address": "192.168.1.100",
                        "last_used_at": "2025-10-07T12:00:00",
                        "created_at": "2025-10-07T10:30:00",
                    }
                ],
                "total": 1,
            }
        }


class LogoutAllResponse(BaseModel):
    """Response schema after logging out from all devices.

    Confirms all user sessions have been terminated.

    Attributes:
        message: Confirmation message.
        sessions_revoked: Number of sessions that were revoked.
        logged_out_at: Timestamp when logout was processed.
    """

    message: str = Field(..., description="Logout confirmation message")
    sessions_revoked: int = Field(..., description="Number of sessions revoked")
    logged_out_at: datetime = Field(..., description="Logout timestamp")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "message": "Successfully logged out from all devices.",
                "sessions_revoked": 3,
                "logged_out_at": "2025-10-07T12:00:00",
            }
        }


class RevokeSessionResponse(BaseModel):
    """Response schema after revoking a specific session.

    Confirms a specific session has been terminated.

    Attributes:
        message: Confirmation message.
        session_id: ID of the session that was revoked.
        revoked_at: Timestamp when revocation was processed.
    """

    message: str = Field(..., description="Revocation confirmation message")
    session_id: UUID = Field(..., description="ID of revoked session")
    revoked_at: datetime = Field(..., description="Revocation timestamp")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "message": "Session revoked successfully.",
                "session_id": "550e8400-e29b-41d4-a716-446655440001",
                "revoked_at": "2025-10-07T12:00:00",
            }
        }
