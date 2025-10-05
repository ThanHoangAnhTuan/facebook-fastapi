"""
User model for auth service
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_timestamp, get_current_utc_datetime

# Security constants
MAX_FAILED_LOGIN_ATTEMPTS = 5


class UserStatus(str, Enum):
    """User account status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    DELETED = "deleted"
    PENDING_VERIFICATION = "pending_verification"


class User(BaseDocument):
    """
    User model for authentication service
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

    # Account status
    status = fields.StrField(default=UserStatus.ACTIVE)
    is_verified = fields.BoolField(default=False)
    email_verified = fields.BoolField(default=False)
    phone_verified = fields.BoolField(default=False)

    # Authentication
    two_factor_enabled = fields.BoolField(default=False)
    two_factor_secret = fields.StrField(allow_none=True)
    backup_codes = fields.ListField(fields.StrField(), default=list)

    # Security
    failed_login_attempts = fields.IntField(default=0)
    account_locked_until = fields.DateTimeField(allow_none=True)
    password_changed_at = fields.DateTimeField(allow_none=True)
    last_password_reset = fields.DateTimeField(allow_none=True)

    # Activity tracking
    last_login = fields.DateTimeField(allow_none=True)
    last_active = fields.DateTimeField(allow_none=True)
    login_count = fields.IntField(default=0)

    # Registration info
    registration_ip = fields.StrField(allow_none=True)
    registration_source = fields.StrField(allow_none=True)  # "web", "mobile", "api"
    registration_user_agent = fields.StrField(allow_none=True)

    # Roles and permissions
    roles = fields.ListField(fields.StrField(), default=["user"])
    permissions = fields.ListField(fields.StrField(), default=list)

    # OAuth accounts
    oauth_accounts = fields.ListField(fields.ObjectIdField(), default=list)

    # Security questions (format: [{"question": "What is your pet's name?", "answer_hash": "hashed_answer"}])
    security_questions = fields.ListField(fields.DictField(), default=list)

    # Account recovery
    recovery_email = fields.EmailField(allow_none=True)
    recovery_phone = fields.StrField(allow_none=True)

    class Meta:
        collection_name = "auth_users"
        indexes = [
            "username",
            "email",
            "phone_number",
            "status",
            "is_verified",
            "email_verified",
            "phone_verified",
            "created_at",
            "last_login",
            "last_active",
            "account_locked_until",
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

    @property
    def is_pending_verification(self) -> bool:
        """Check if user account is pending verification"""
        return self.status == UserStatus.PENDING_VERIFICATION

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
        # Auto-lock after MAX_FAILED_LOGIN_ATTEMPTS failed attempts
        if self.failed_login_attempts >= MAX_FAILED_LOGIN_ATTEMPTS:
            self.lock_account()

    def reset_failed_login(self):
        """Reset failed login attempts"""
        self.failed_login_attempts = 0

    def verify_email(self):
        """Mark email as verified"""
        self.email_verified = True
        if self.status == UserStatus.PENDING_VERIFICATION:
            self.status = UserStatus.ACTIVE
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
        self.two_factor_secret = None
        self.backup_codes = []
        # Keep username for uniqueness but mark as deleted
        self.username = f"deleted_{self.username}_{self.id}"

    def enable_two_factor(self, secret: str, backup_codes: list[str]):
        """Enable two-factor authentication"""
        self.two_factor_enabled = True
        self.two_factor_secret = secret
        self.backup_codes = backup_codes

    def disable_two_factor(self):
        """Disable two-factor authentication"""
        self.two_factor_enabled = False
        self.two_factor_secret = None
        self.backup_codes = []

    def add_role(self, role: str):
        """Add role to user"""
        if role not in self.roles:
            self.roles.append(role)

    def remove_role(self, role: str):
        """Remove role from user"""
        if role in self.roles:
            self.roles.remove(role)

    def has_role(self, role: str) -> bool:
        """Check if user has specific role"""
        return role in self.roles

    def add_permission(self, permission: str):
        """Add permission to user"""
        if permission not in self.permissions:
            self.permissions.append(permission)

    def remove_permission(self, permission: str):
        """Remove permission from user"""
        if permission in self.permissions:
            self.permissions.remove(permission)

    def has_permission(self, permission: str) -> bool:
        """Check if user has specific permission"""
        return permission in self.permissions

    def add_oauth_account(self, oauth_account_id: str):
        """Add OAuth account to user"""
        if oauth_account_id not in self.oauth_accounts:
            self.oauth_accounts.append(oauth_account_id)

    def remove_oauth_account(self, oauth_account_id: str):
        """Remove OAuth account from user"""
        if oauth_account_id in self.oauth_accounts:
            self.oauth_accounts.remove(oauth_account_id)

    def add_security_question(self, question: str, answer_hash: str):
        """Add security question"""
        security_question = {
            "question": question,
            "answer_hash": answer_hash,
            "created_at": get_current_timestamp(),
        }
        self.security_questions.append(security_question)

    def remove_security_question(self, question: str):
        """Remove security question"""
        self.security_questions = [
            sq for sq in self.security_questions if sq["question"] != question
        ]

    def update_password(self, new_password_hash: str):
        """Update user password"""
        self.password_hash = new_password_hash
        self.password_changed_at = get_current_utc_datetime()
        self.failed_login_attempts = 0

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
            'two_factor_secret',
            'backup_codes',
            'security_questions',
            'recovery_email',
            'recovery_phone',
        ]
        for field in sensitive_fields:
            data.pop(field, None)
        return data

    def to_auth_dict(self) -> dict[str, Any]:
        """Convert to authentication dictionary"""
        return {
            'id': str(self.id),
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.full_name,
            'status': self.status,
            'is_verified': self.is_verified,
            'email_verified': self.email_verified,
            'phone_verified': self.phone_verified,
            'two_factor_enabled': self.two_factor_enabled,
            'roles': self.roles,
            'permissions': self.permissions,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
