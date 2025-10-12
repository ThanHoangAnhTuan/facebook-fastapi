"""
Authentication schemas for request validation and response serialization.

This module defines Pydantic schemas for user registration and authentication
endpoints, including input validation and response formatting.
"""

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

# Password validation constants
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 72  # Bcrypt limitation


class RegisterRequest(BaseModel):
    """
    User registration request schema.

    Validates user input for account registration including email format,
    username constraints, and password strength requirements.

    Attributes:
        email: User's email address (must be valid email format)
        username: Alphanumeric username (3-30 characters)
        password: Strong password (min 8 chars, uppercase, lowercase, number)
    """

    email: EmailStr = Field(
        ...,
        description="User's email address",
        examples=["user@example.com"],
    )
    username: str = Field(
        ...,
        min_length=3,
        max_length=30,
        description="Alphanumeric username (3-30 characters)",
        examples=["johndoe123"],
    )
    password: str = Field(
        ...,
        min_length=8,
        max_length=72,  # Bcrypt limitation
        description="Password (min 8 chars, max 72 chars, uppercase, lowercase, number)",
        examples=["SecurePass123"],
    )

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        """
        Validate username format.

        Username must be alphanumeric (letters, numbers, underscores only)
        and between 3-30 characters.

        Input:
        - v (str): Username to validate

        Output:
        - str: Validated username

        Exceptions:
        - ValueError: If username contains invalid characters
        """
        if not re.match(r"^[a-zA-Z0-9_ ]+$", v):
            raise ValueError(
                "Username must contain only letters, numbers, and underscores"
            )
        return v.lower()  # Normalize to lowercase

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        """
        Validate password strength.

        Password must contain:
        - At least 8 characters
        - At most 72 characters (bcrypt limitation)
        - At least one uppercase letter
        - At least one lowercase letter
        - At least one digit

        Input:
        - v (str): Password to validate

        Output:
        - str: Validated password

        Exceptions:
        - ValueError: If password doesn't meet strength requirements
        """
        if len(v) < MIN_PASSWORD_LENGTH:
            raise ValueError(
                f"Password must be at least {MIN_PASSWORD_LENGTH} characters long"
            )

        # Bcrypt has a 72-byte limitation
        if len(v.encode('utf-8')) > MAX_PASSWORD_LENGTH:
            raise ValueError(
                f"Password is too long. Maximum {MAX_PASSWORD_LENGTH} bytes (approximately {MAX_PASSWORD_LENGTH} characters for ASCII)"
            )

        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")

        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")

        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")

        return v

    class Config:
        """Pydantic configuration"""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "email": "john.doe@example.com",
                "username": "johndoe123",
                "password": "SecurePass123",
            }
        }


class UserResponse(BaseModel):
    """
    User response schema for API responses.

    Serializes user data for API responses, excluding sensitive information
    like password hashes.

    Attributes:
        id: User's unique identifier (UUID)
        email: User's email address
        username: User's username
        is_active: Whether the account is active
        is_verified: Whether the email has been verified
        created_at: Account creation timestamp
        updated_at: Last update timestamp
    """

    id: UUID = Field(..., description="User's unique identifier (UUID)")
    email: str = Field(..., description="User's email address")
    username: str = Field(..., description="User's username")
    is_active: bool = Field(..., description="Whether the account is active")
    is_verified: bool = Field(..., description="Whether email is verified")
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    class Config:
        """Pydantic configuration"""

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
    """
    Registration response schema.

    Returns user data after successful registration.

    Attributes:
        user: User data object
    """

    user: UserResponse = Field(..., description="Registered user data")

    class Config:
        """Pydantic configuration"""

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
