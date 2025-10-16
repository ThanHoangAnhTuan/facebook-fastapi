"""
PostgreSQL User model using SQLModel for the auth service.

This module defines the User table model for storing user authentication data
in PostgreSQL database.
"""

from datetime import datetime
from typing import ClassVar
from uuid import (
    UUID,
    uuid4,
)

from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlmodel import (
    Column,
    DateTime,
    Field,
    SQLModel,
    String,
)

from core.utils import get_current_utc_datetime


class User(SQLModel, table=True):
    """
    PostgreSQL User model for authentication service.

    This model represents the users table in PostgreSQL and stores all
    user authentication and profile information.

    Attributes:
        id: Primary key, UUID
        email: User's email address (unique)
        username: User's username (unique, alphanumeric)
        password_hash: Hashed password using bcrypt
        created_at: Account creation timestamp
        updated_at: Last update timestamp
        is_active: Whether the account is active
        is_verified: Whether the email has been verified
        failed_attempts: Number of consecutive failed login attempts
        locked_until: Timestamp when account lockout expires (None if not locked)
        last_failed_login_at: Timestamp of last failed login attempt
        last_login_at: Timestamp of last successful login
        last_login_ip: IP address of last successful login
    """

    __tablename__ = "users"

    id: UUID = Field(
        default_factory=uuid4,
        sa_column=Column(
            PGUUID(as_uuid=True), primary_key=True, unique=True, nullable=False
        ),
    )
    email: str = Field(
        sa_column=Column(String(255), unique=True, nullable=False, index=True)
    )
    username: str = Field(
        sa_column=Column(String(30), unique=True, nullable=False, index=True)
    )
    password_hash: str = Field(sa_column=Column(String(255), nullable=False))
    created_at: datetime = Field(
        default_factory=get_current_utc_datetime,
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
    updated_at: datetime = Field(
        default_factory=get_current_utc_datetime,
        sa_column=Column(
            DateTime(timezone=True), nullable=False, onupdate=get_current_utc_datetime
        ),
    )
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)

    # Failed login tracking for security
    failed_attempts: int = Field(default=0)
    locked_until: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )
    last_failed_login_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )

    # Login tracking
    last_login_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )
    last_login_ip: str | None = Field(
        default=None,
        sa_column=Column(String(45), nullable=True),  # IPv6 max length
    )

    class Config:
        """Pydantic configuration"""

        from_attributes = True
        json_schema_extra: ClassVar[dict] = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "email": "user@example.com",
                "username": "johndoe",
                "is_active": True,
                "is_verified": False,
            }
        }
