"""
User model for user service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from src.settings import settings
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class UserStatus(str, Enum):
    """User account status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    DELETED = "deleted"


class User(BaseDocument):
    """
    Main user model with authentication and basic profile information
    """

    # Basic information
    username = fields.StrField(required=True, unique=True, max_length=30)
    email = fields.EmailField(required=True, unique=True)
    password_hash = fields.StrField(required=True)
    first_name = fields.StrField(required=True, max_length=50)
    last_name = fields.StrField(required=True, max_length=50)

    # Contact information
    phone_number = fields.StrField(allow_none=True)
    phone_verified = fields.BoolField(default=False)

    # Profile information
    date_of_birth = fields.DateTimeField(allow_none=True)
    gender = fields.StrField(allow_none=True)
    bio = fields.StrField(max_length=500, allow_none=True)
    profile_picture_url = fields.StrField(allow_none=True)
    cover_photo_url = fields.StrField(allow_none=True)

    # Account status
    status = fields.StrField(default=UserStatus.ACTIVE)
    is_verified = fields.BoolField(default=False)
    email_verified = fields.BoolField(default=False)
    is_public = fields.BoolField(default=True)

    # Activity tracking
    last_login = fields.DateTimeField(allow_none=True)
    last_active = fields.DateTimeField(allow_none=True)
    login_count = fields.IntField(default=0)

    # Statistics
    followers_count = fields.IntField(default=0)
    following_count = fields.IntField(default=0)
    friends_count = fields.IntField(default=0)
    posts_count = fields.IntField(default=0)

    # Security
    two_factor_enabled = fields.BoolField(default=False)
    failed_login_attempts = fields.IntField(default=0)
    account_locked_until = fields.DateTimeField(allow_none=True)

    # Registration info
    registration_ip = fields.StrField(allow_none=True)
    registration_source = fields.StrField(allow_none=True)  # "web", "mobile", "api"

    # Roles and permissions
    roles = fields.ListField(fields.StrField(), default=["user"])

    class Meta:
        collection_name = "users"
        indexes = [
            "username",
            "email",
            "phone_number",
            "status",
            "is_verified",
            "created_at",
            "last_login",
            "last_active",
        ]

    @property
    def full_name(self) -> str:
        """Get user's full name"""
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def is_active(self) -> bool:
        """Check if user account is active"""
        return self.status == UserStatus.ACTIVE

    @property
    def is_suspended(self) -> bool:
        """Check if user account is suspended"""
        return self.status == UserStatus.SUSPENDED

    @property
    def is_deleted(self) -> bool:
        """Check if user account is deleted"""
        return self.status == UserStatus.DELETED

    def increment_login_count(self):
        """Increment login count and update last login"""
        self.login_count += 1
        self.last_login = get_current_utc_datetime()
        self.last_active = get_current_utc_datetime()

    def update_last_active(self):
        """Update last active timestamp"""
        self.last_active = get_current_utc_datetime()

    def lock_account(self, duration_hours: int = 24):
        """Lock account for specified duration"""

        self.account_locked_until = get_current_utc_datetime() + timedelta(
            hours=duration_hours
        )
        self.status = UserStatus.SUSPENDED

    def unlock_account(self):
        """Unlock account"""
        self.account_locked_until = None
        self.failed_login_attempts = 0
        if self.status == UserStatus.SUSPENDED:
            self.status = UserStatus.ACTIVE

    def is_account_locked(self) -> bool:
        """Check if account is currently locked"""
        if not self.account_locked_until:
            return False
        return get_current_utc_datetime() < self.account_locked_until

    def increment_failed_login(self):
        """Increment failed login attempts"""
        self.failed_login_attempts += 1
        # Auto-lock after max failed attempts
        if self.failed_login_attempts >= settings.max_failed_login_attempts:
            self.lock_account()

    def reset_failed_login(self):
        """Reset failed login attempts"""
        self.failed_login_attempts = 0

    def verify_email(self):
        """Mark email as verified"""
        self.email_verified = True
        self.is_verified = True

    def verify_phone(self):
        """Mark phone as verified"""
        self.phone_verified = True

    def suspend(self, reason: str | None = None):
        """Suspend user account"""
        self.status = UserStatus.SUSPENDED
        if reason:
            self.set_metadata("suspension_reason", reason)

    def activate(self):
        """Activate user account"""
        self.status = UserStatus.ACTIVE

    def deactivate(self):
        """Deactivate user account"""
        self.status = UserStatus.INACTIVE

    def delete_account(self):
        """Soft delete user account"""
        self.status = UserStatus.DELETED
        # Clear sensitive data
        self.email = f"deleted_{self.id}@deleted.com"
        self.phone_number = None
        self.password_hash = "deleted"
        # Keep username for uniqueness but mark as deleted
        self.username = f"deleted_{self.username}_{self.id}"

    def to_public_dict(self) -> dict[str, Any]:
        """Convert to public dictionary, excluding sensitive information"""
        data = super().to_public_dict()
        # Remove additional sensitive fields
        sensitive_fields = [
            'password_hash',
            'phone_number',
            'email',
            'registration_ip',
            'failed_login_attempts',
            'account_locked_until',
            'two_factor_enabled',
        ]
        for field in sensitive_fields:
            data.pop(field, None)
        return data

    def to_profile_dict(self) -> dict[str, Any]:
        """Convert to profile dictionary for public viewing"""
        return {
            'id': str(self.id),
            'username': self.username,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.full_name,
            'bio': self.bio,
            'profile_picture_url': self.profile_picture_url,
            'cover_photo_url': self.cover_photo_url,
            'is_verified': self.is_verified,
            'is_public': self.is_public,
            'followers_count': self.followers_count,
            'following_count': self.following_count,
            'friends_count': self.friends_count,
            'posts_count': self.posts_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_active': self.last_active.isoformat() if self.last_active else None,
        }
