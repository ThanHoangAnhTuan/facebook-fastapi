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
        description=f"Password (min {MIN_PASSWORD_LENGTH} chars, max {MAX_PASSWORD_LENGTH} chars, uppercase, lowercase, number)",
        examples=["SecurePass123"],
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

        return v

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "email": "john.doe@example.com",
                "username": "johndoe123",
                "password": "SecurePass123",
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

    Contains newly created user account information. This response indicates
    the account was created successfully but may require email verification.

    Attributes:
        user: User data object containing account details.
    """

    user: UserResponse = Field(..., description="Registered user data")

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
                }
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
