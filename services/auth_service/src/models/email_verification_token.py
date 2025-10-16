"""
PostgreSQL EmailVerificationToken model for email verification functionality.

This module defines the EmailVerificationToken table for secure email verification
with token expiration and single-use enforcement.
"""

from datetime import datetime
from typing import ClassVar
from uuid import UUID, uuid4

from sqlalchemy import Boolean, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlmodel import Column, DateTime, Field, SQLModel, String

from core.utils import get_current_utc_datetime


class EmailVerificationToken(SQLModel, table=True):
    """
    PostgreSQL EmailVerificationToken model for authentication service.

    This model stores email verification tokens with expiration and single-use
    enforcement. Tokens are generated when users register or request email
    verification and are consumed when verification is completed.

    Attributes:
        id: Primary key, UUID
        user_id: Foreign key to users table
        token: Unique verification token (stored as plain text, sent via email)
        email: Email address being verified
        expires_at: Token expiration timestamp
        created_at: Token creation timestamp
        is_used: Whether token has been used for verification
        used_at: Timestamp when token was used (nullable)
    """

    __tablename__ = "email_verification_tokens"
    __table_args__ = (
        Index("ix_email_verification_tokens_user_id", "user_id"),
        Index("ix_email_verification_tokens_token", "token", unique=True),
        Index("ix_email_verification_tokens_expires_at", "expires_at"),
    )

    id: UUID = Field(
        default_factory=uuid4,
        sa_column=Column(
            PGUUID(as_uuid=True), primary_key=True, unique=True, nullable=False
        ),
    )
    user_id: UUID = Field(
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        )
    )
    token: str = Field(
        sa_column=Column(String(255), unique=True, nullable=False, index=True),
        description="Unique email verification token",
    )
    email: str = Field(
        sa_column=Column(String(255), nullable=False),
        description="Email address being verified",
    )
    expires_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False, index=True)
    )
    created_at: datetime = Field(
        default_factory=get_current_utc_datetime,
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
    is_used: bool = Field(
        default=False,
        sa_column=Column(Boolean, nullable=False, default=False),
    )
    used_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )

    class Config:
        """Pydantic configuration"""

        from_attributes = True
        json_schema_extra: ClassVar[dict] = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440003",
                "user_id": "550e8400-e29b-41d4-a716-446655440000",
                "token": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
                "email": "user@example.com",
                "expires_at": "2025-10-07T11:30:00",
                "is_used": False,
            }
        }
