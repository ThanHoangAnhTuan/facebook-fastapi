"""
PostgreSQL RefreshToken model for managing user session tokens.

This module defines the RefreshToken table for server-side token management,
enabling secure token rotation and session tracking.
"""

from datetime import datetime
from typing import ClassVar
from uuid import UUID, uuid4

from sqlalchemy import Boolean, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlmodel import Column, DateTime, Field, SQLModel, String

from core.utils import get_current_utc_datetime


class RefreshToken(SQLModel, table=True):
    """
    PostgreSQL RefreshToken model for authentication service.

    This model stores refresh tokens with device tracking for secure session
    management. Tokens are hashed before storage and support rotation on refresh.

    Attributes:
        id: Primary key, UUID
        user_id: Foreign key to users table
        token_hash: Hashed refresh token (bcrypt)
        device_info: User-Agent string for device identification
        device_fingerprint: SHA256 hash of device characteristics for new device detection
        ip_address: IP address where token was created/used (optional)
        expires_at: Token expiration timestamp
        created_at: Token creation timestamp
        last_used_at: Last time token was used for refresh (nullable)
        is_revoked: Whether token has been manually revoked
    """

    __tablename__ = "refresh_tokens"
    __table_args__ = (
        Index("ix_refresh_tokens_user_id", "user_id"),
        Index("ix_refresh_tokens_token_hash", "token_hash", unique=True),
        Index("ix_refresh_tokens_expires_at", "expires_at"),
        Index("ix_refresh_tokens_device_fingerprint", "device_fingerprint"),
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
    token_hash: str = Field(
        sa_column=Column(String(255), unique=True, nullable=False, index=True)
    )
    device_info: str = Field(
        sa_column=Column(String(512), nullable=False),
        description="User-Agent string for device identification",
    )
    device_fingerprint: str = Field(
        sa_column=Column(String(64), nullable=False, index=True),
        description="SHA256 hash of device characteristics for new device detection",
    )
    ip_address: str | None = Field(
        default=None,
        sa_column=Column(String(45), nullable=True),
        description="IPv4 or IPv6 address",
    )
    expires_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False, index=True)
    )
    created_at: datetime = Field(
        default_factory=get_current_utc_datetime,
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
    last_used_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )
    is_revoked: bool = Field(
        default=False,
        sa_column=Column(Boolean, nullable=False, default=False),
    )

    class Config:
        """Pydantic configuration"""

        from_attributes = True
        json_schema_extra: ClassVar[dict] = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440001",
                "user_id": "550e8400-e29b-41d4-a716-446655440000",
                "token_hash": "$2b$12$...",
                "device_info": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                "ip_address": "192.168.1.100",
                "is_revoked": False,
            }
        }
