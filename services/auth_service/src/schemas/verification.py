"""Schemas for email and phone verification operations."""

from datetime import datetime
from typing import ClassVar

from pydantic import BaseModel, EmailStr, Field, field_validator

# Phone validation constants
MIN_PHONE_DIGITS = 10  # Minimum digits in phone number
MAX_PHONE_DIGITS = 15  # Maximum digits in phone number


class SendVerificationEmailRequest(BaseModel):
    """Request schema for sending verification email.

    Attributes:
        email: Email address to verify (optional, defaults to user's current email).
    """

    email: EmailStr | None = Field(
        default=None,
        description="Email address to verify (optional, defaults to user's email)",
        examples=["user@example.com"],
    )

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: EmailStr | None) -> str | None:
        """Normalize email to lowercase.

        Args:
            v: Email address to normalize.

        Returns:
            Lowercase email address string or None.
        """
        return str(v).lower() if v else None

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "email": "user@example.com",
            }
        }


class SendVerificationEmailResponse(BaseModel):
    """Response schema after sending verification email.

    Attributes:
        message: Confirmation message.
        email: Email address where verification link was sent.
        expires_in_minutes: Token expiration time in minutes.
    """

    message: str = Field(..., description="Confirmation message")
    email: str = Field(
        ..., description="Email address where verification link was sent"
    )
    expires_in_minutes: int = Field(..., description="Token expiration time in minutes")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "message": "Verification email has been sent. Please check your inbox.",
                "email": "user@example.com",
                "expires_in_minutes": 60,
            }
        }


class VerifyEmailRequest(BaseModel):
    """Request schema for verifying email with token.

    Attributes:
        token: Email verification token from email link.
    """

    token: str = Field(
        ...,
        min_length=32,
        max_length=255,
        description="Email verification token from email",
        examples=["a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6"],
    )

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "token": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
            }
        }


class VerifyEmailResponse(BaseModel):
    """Response schema after successful email verification.

    Attributes:
        message: Success confirmation message.
        email: Email address that was verified.
        verified_at: Timestamp when email was verified.
    """

    message: str = Field(..., description="Success confirmation message")
    email: str = Field(..., description="Email address that was verified")
    verified_at: datetime = Field(..., description="Email verification timestamp")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "message": "Email has been verified successfully.",
                "email": "user@example.com",
                "verified_at": "2025-10-07T12:00:00",
            }
        }


class VerificationStatusResponse(BaseModel):
    """Response schema for email verification status check.

    Attributes:
        email: User's email address.
        is_verified: Whether the email is verified.
        verified_at: Timestamp when email was verified (None if not verified).
    """

    email: str = Field(..., description="User's email address")
    is_verified: bool = Field(..., description="Whether email is verified")
    verified_at: datetime | None = Field(
        None, description="Email verification timestamp"
    )

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "email": "user@example.com",
                "is_verified": True,
                "verified_at": "2025-10-07T12:00:00",
            }
        }


class SendVerificationPhoneRequest(BaseModel):
    """Request schema for sending phone verification code.

    Attributes:
        phone_number: Phone number to verify (E.164 format recommended).
    """

    phone_number: str = Field(
        ...,
        min_length=10,
        max_length=15,
        description="Phone number to verify (E.164 format)",
        examples=["+1234567890"],
    )

    @field_validator("phone_number")
    @classmethod
    def validate_phone_format(cls, v: str) -> str:
        """Basic phone number format validation.

        Args:
            v: Phone number to validate.

        Returns:
            Validated phone number.

        Raises:
            ValueError: If phone number format is invalid.
        """
        # Remove spaces and hyphens
        cleaned = v.replace(" ", "").replace("-", "")

        # Must start with + or be all digits
        if not (cleaned.startswith("+") or cleaned.isdigit()):
            raise ValueError("Phone number must be in E.164 format (e.g., +1234567890)")

        # Check digit count
        digit_count = sum(c.isdigit() for c in cleaned)
        if digit_count < MIN_PHONE_DIGITS or digit_count > MAX_PHONE_DIGITS:
            raise ValueError(
                f"Phone number must contain {MIN_PHONE_DIGITS}-{MAX_PHONE_DIGITS} digits"
            )

        return cleaned

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "phone_number": "+1234567890",
            }
        }


class SendVerificationPhoneResponse(BaseModel):
    """Response schema after sending phone verification code.

    Attributes:
        message: Confirmation message.
        phone_number: Masked phone number where code was sent.
        expires_in_minutes: Code expiration time in minutes.
    """

    message: str = Field(..., description="Confirmation message")
    phone_number: str = Field(..., description="Masked phone number")
    expires_in_minutes: int = Field(..., description="Code expiration time in minutes")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "message": "Verification code has been sent to your phone.",
                "phone_number": "+123****890",
                "expires_in_minutes": 10,
            }
        }


class ConfirmPhoneRequest(BaseModel):
    """Request schema for confirming phone with verification code.

    Attributes:
        phone_number: Phone number being verified.
        code: Verification code sent via SMS.
    """

    phone_number: str = Field(
        ...,
        min_length=10,
        max_length=15,
        description="Phone number being verified",
        examples=["+1234567890"],
    )
    code: str = Field(
        ...,
        min_length=4,
        max_length=8,
        description="Verification code from SMS",
        examples=["123456"],
    )

    @field_validator("code")
    @classmethod
    def validate_code_format(cls, v: str) -> str:
        """Validate verification code format.

        Args:
            v: Verification code to validate.

        Returns:
            Validated code.

        Raises:
            ValueError: If code format is invalid.
        """
        if not v.isdigit():
            raise ValueError("Verification code must contain only digits")
        return v

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "phone_number": "+1234567890",
                "code": "123456",
            }
        }


class ConfirmPhoneResponse(BaseModel):
    """Response schema after successful phone verification.

    Attributes:
        message: Success confirmation message.
        phone_number: Phone number that was verified.
        verified_at: Timestamp when phone was verified.
    """

    message: str = Field(..., description="Success confirmation message")
    phone_number: str = Field(..., description="Phone number that was verified")
    verified_at: datetime = Field(..., description="Phone verification timestamp")

    class Config:
        """Pydantic model configuration."""

        json_schema_extra: ClassVar[dict] = {
            "example": {
                "message": "Phone number has been verified successfully.",
                "phone_number": "+1234567890",
                "verified_at": "2025-10-07T12:00:00",
            }
        }
