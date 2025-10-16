"""Schemas for password management operations (reset, change, forgot)."""

import re
from datetime import datetime
from typing import ClassVar

from pydantic import BaseModel, EmailStr, Field, field_validator

from src.constants import (
    MAX_PASSWORD_LENGTH,
    MIN_PASSWORD_LENGTH,
    PASSWORD_DIGIT_PATTERN,
    PASSWORD_LOWERCASE_PATTERN,
    PASSWORD_UPPERCASE_PATTERN,
)


class ForgotPasswordRequest(BaseModel):
    """Request schema for forgot password endpoint.

    Attributes:
        email: User's email address to send reset link.
    """

    email: EmailStr = Field(
        ...,
        description="User's email address",
        examples=["user@example.com"],
    )

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: EmailStr) -> str:
        """Normalize email to lowercase.

        Args:
            v: Email address to normalize.

        Returns:
            Lowercase email address string.
        """
        return str(v).lower()

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "email": "user@example.com",
            }
        }


class ForgotPasswordResponse(BaseModel):
    """Response schema after requesting password reset.

    Attributes:
        message: Confirmation message.
        email: Email address where reset link was sent (for confirmation).
    """

    message: str = Field(..., description="Confirmation message")
    email: str = Field(..., description="Email address where reset link was sent")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "message": "If an account exists with this email, a password reset link has been sent.",
                "email": "user@example.com",
            }
        }


class ResetPasswordRequest(BaseModel):
    """Request schema for reset password endpoint.

    Attributes:
        token: Password reset token from email.
        new_password: New password to set.
    """

    token: str = Field(
        ...,
        min_length=32,
        max_length=255,
        description="Password reset token from email",
        examples=["a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6"],
    )
    new_password: str = Field(
        ...,
        min_length=MIN_PASSWORD_LENGTH,
        max_length=MAX_PASSWORD_LENGTH,
        description=f"New password (min {MIN_PASSWORD_LENGTH} chars, max {MAX_PASSWORD_LENGTH} chars, uppercase, lowercase, number)",
        examples=["NewSecurePass123"],
    )

    @field_validator("new_password")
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
                f"Password is too long. Maximum {MAX_PASSWORD_LENGTH} bytes"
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
                "token": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
                "new_password": "NewSecurePass123",
            }
        }


class ResetPasswordResponse(BaseModel):
    """Response schema after successful password reset.

    Attributes:
        message: Success confirmation message.
        reset_at: Timestamp when password was reset.
    """

    message: str = Field(..., description="Success confirmation message")
    reset_at: datetime = Field(..., description="Password reset timestamp")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "message": "Password has been reset successfully. Please login with your new password.",
                "reset_at": "2025-10-07T12:00:00",
            }
        }


class ChangePasswordRequest(BaseModel):
    """Request schema for change password endpoint (requires authentication).

    Attributes:
        current_password: User's current password for verification.
        new_password: New password to set.
    """

    current_password: str = Field(
        ...,
        min_length=MIN_PASSWORD_LENGTH,
        max_length=MAX_PASSWORD_LENGTH,
        description="Current password",
        examples=["CurrentPass123"],
    )
    new_password: str = Field(
        ...,
        min_length=MIN_PASSWORD_LENGTH,
        max_length=MAX_PASSWORD_LENGTH,
        description=f"New password (min {MIN_PASSWORD_LENGTH} chars, max {MAX_PASSWORD_LENGTH} chars, uppercase, lowercase, number)",
        examples=["NewSecurePass123"],
    )

    @field_validator("new_password")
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
                f"Password is too long. Maximum {MAX_PASSWORD_LENGTH} bytes"
            )

        if not re.search(PASSWORD_UPPERCASE_PATTERN, v):
            raise ValueError("Password must contain at least one uppercase letter")

        if not re.search(PASSWORD_LOWERCASE_PATTERN, v):
            raise ValueError("Password must contain at least one lowercase letter")

        if not re.search(PASSWORD_DIGIT_PATTERN, v):
            raise ValueError("Password must contain at least one digit")

        return v

    @field_validator("new_password")
    @classmethod
    def passwords_must_differ(cls, v: str, info) -> str:
        """Ensure new password is different from current password.

        Args:
            v: New password value.
            info: Validation context with other fields.

        Returns:
            Validated new password.

        Raises:
            ValueError: If new password is same as current password.
        """
        if 'current_password' in info.data and v == info.data['current_password']:
            raise ValueError("New password must be different from current password")
        return v

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "current_password": "CurrentPass123",
                "new_password": "NewSecurePass123",
            }
        }


class ChangePasswordResponse(BaseModel):
    """Response schema after successful password change.

    Attributes:
        message: Success confirmation message.
        changed_at: Timestamp when password was changed.
    """

    message: str = Field(..., description="Success confirmation message")
    changed_at: datetime = Field(..., description="Password change timestamp")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "message": "Password has been changed successfully. All sessions have been logged out.",
                "changed_at": "2025-10-07T12:00:00",
            }
        }


class VerifyPasswordRequest(BaseModel):
    """Request schema for password verification endpoint.

    This endpoint allows checking if a password is correct without full login.
    Useful for confirming user identity before sensitive operations.

    Attributes:
        password: Password to verify.
    """

    password: str = Field(
        ...,
        min_length=MIN_PASSWORD_LENGTH,
        max_length=MAX_PASSWORD_LENGTH,
        description="Password to verify",
        examples=["SecurePass123"],
    )

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "password": "SecurePass123",
            }
        }


class VerifyPasswordResponse(BaseModel):
    """Response schema after password verification.

    Attributes:
        valid: Whether the password is correct.
        message: Verification result message.
    """

    valid: bool = Field(..., description="Whether password is correct")
    message: str = Field(..., description="Verification result message")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "valid": True,
                "message": "Password is correct",
            }
        }
