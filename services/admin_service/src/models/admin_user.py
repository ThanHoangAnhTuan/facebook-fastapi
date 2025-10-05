from datetime import datetime
from enum import Enum
from typing import Any

from bson import ObjectId
from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime

# Constants
PASSWORD_HISTORY_LIMIT = 5
MAX_FAILED_LOGIN_ATTEMPTS = 5


class AdminUserType(str, Enum):
    """Admin user types"""

    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    MODERATOR = "moderator"
    SUPPORT = "support"
    ANALYST = "analyst"
    CUSTOM = "custom"


class AdminUserStatus(str, Enum):
    """Admin user status"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING = "pending"
    LOCKED = "locked"
    EXPIRED = "expired"


class AdminUser(BaseDocument):
    """
    Admin user model for managing administrative users and their access
    """

    # Basic information
    username = fields.StrField(required=True, unique=True, help_text="Admin username")
    email = fields.EmailField(required=True, unique=True, help_text="Admin email")
    password_hash = fields.StrField(required=True, help_text="Hashed password")
    first_name = fields.StrField(required=True, help_text="First name")
    last_name = fields.StrField(required=True, help_text="Last name")
    display_name = fields.StrField(help_text="Display name")

    # Admin user type and status
    user_type = fields.StrField(
        required=True, choices=AdminUserType, help_text="Admin user type"
    )
    status = fields.StrField(
        choices=AdminUserStatus,
        default=AdminUserStatus.ACTIVE,
        help_text="Admin user status",
    )

    # Contact information
    phone_number = fields.StrField(help_text="Phone number")
    address = fields.DictField(default=dict, help_text="Address information")
    timezone = fields.StrField(default="UTC", help_text="User timezone")
    language = fields.StrField(default="en", help_text="Preferred language")
    locale = fields.StrField(default="en_US", help_text="Preferred locale")

    # Profile information
    avatar_url = fields.StrField(help_text="Avatar URL")
    bio = fields.StrField(help_text="User biography")
    department = fields.StrField(help_text="Department")
    job_title = fields.StrField(help_text="Job title")
    employee_id = fields.StrField(help_text="Employee ID")

    # Security settings
    two_factor_enabled = fields.BoolField(
        default=False, help_text="Whether 2FA is enabled"
    )
    two_factor_secret = fields.StrField(help_text="2FA secret key")
    backup_codes = fields.ListField(
        fields.StrField(), default=list, help_text="2FA backup codes"
    )
    password_reset_token = fields.StrField(help_text="Password reset token")
    password_reset_expires = fields.DateTimeField(help_text="Password reset expiration")

    # Login tracking
    last_login_at = fields.DateTimeField(help_text="Last login timestamp")
    last_login_ip = fields.StrField(help_text="Last login IP address")
    login_count = fields.IntField(default=0, help_text="Total login count")
    failed_login_attempts = fields.IntField(
        default=0, help_text="Failed login attempts"
    )
    locked_until = fields.DateTimeField(help_text="Account locked until timestamp")

    # Session management
    active_sessions = fields.ListField(
        fields.DictField(), default=list, help_text="Active sessions"
    )
    max_concurrent_sessions = fields.IntField(
        default=5, help_text="Maximum concurrent sessions"
    )
    session_timeout = fields.IntField(
        default=3600, help_text="Session timeout in seconds"
    )

    # Permissions and roles
    roles = fields.ListField(
        fields.ObjectIdField(), default=list, help_text="Assigned role IDs"
    )
    permissions = fields.ListField(
        fields.StrField(), default=list, help_text="Direct permissions"
    )
    access_level = fields.IntField(default=1, help_text="Access level (1-10)")

    # Admin capabilities
    can_manage_users = fields.BoolField(default=False, help_text="Can manage users")
    can_manage_roles = fields.BoolField(default=False, help_text="Can manage roles")
    can_manage_permissions = fields.BoolField(
        default=False, help_text="Can manage permissions"
    )
    can_view_analytics = fields.BoolField(default=False, help_text="Can view analytics")
    can_manage_system = fields.BoolField(default=False, help_text="Can manage system")
    can_manage_content = fields.BoolField(default=False, help_text="Can manage content")
    can_moderate = fields.BoolField(default=False, help_text="Can moderate content")
    can_support = fields.BoolField(default=False, help_text="Can provide support")

    # Admin settings
    preferences = fields.DictField(default=dict, help_text="User preferences")
    notification_settings = fields.DictField(
        default=dict, help_text="Notification settings"
    )
    dashboard_settings = fields.DictField(default=dict, help_text="Dashboard settings")

    # Audit and compliance
    is_audited = fields.BoolField(default=True, help_text="Whether actions are audited")
    audit_level = fields.StrField(default="standard", help_text="Audit level")
    compliance_requirements = fields.ListField(
        fields.StrField(), default=list, help_text="Compliance requirements"
    )

    # Account management
    account_expires_at = fields.DateTimeField(help_text="Account expiration timestamp")
    password_expires_at = fields.DateTimeField(
        help_text="Password expiration timestamp"
    )
    must_change_password = fields.BoolField(
        default=False, help_text="Must change password on next login"
    )
    password_history = fields.ListField(
        fields.StrField(), default=list, help_text="Password history"
    )

    # Analytics
    analytics_data = fields.DictField(
        default=dict, help_text="Analytics and usage data"
    )

    class Meta:
        collection = "admin_users"
        indexes = [
            "username",
            "email",
            "user_type",
            "status",
            "department",
            "job_title",
            "employee_id",
            "last_login_at",
            "account_expires_at",
            "password_expires_at",
            ("user_type", "status"),
            ("status", "last_login_at"),
            ("department", "status"),
            ("can_manage_users", "status"),
            ("can_manage_system", "status"),
        ]

    def set_password_hash(self, password_hash: str):
        """Set password hash"""
        self.password_hash = password_hash
        self.password_history.append(password_hash)
        # Keep only last PASSWORD_HISTORY_LIMIT passwords
        if len(self.password_history) > PASSWORD_HISTORY_LIMIT:
            self.password_history = self.password_history[-PASSWORD_HISTORY_LIMIT:]

    def set_display_name(self, display_name: str | None = None):
        """Set display name"""
        if display_name:
            self.display_name = display_name
        else:
            self.display_name = f"{self.first_name} {self.last_name}"

    def set_contact_info(
        self, phone_number: str | None = None, address: dict[str, Any] | None = None
    ):
        """Set contact information"""
        if phone_number:
            self.phone_number = phone_number
        if address:
            self.address = address

    def set_profile_info(
        self,
        department: str | None = None,
        job_title: str | None = None,
        employee_id: str | None = None,
        bio: str | None = None,
    ):
        """Set profile information"""
        if department:
            self.department = department
        if job_title:
            self.job_title = job_title
        if employee_id:
            self.employee_id = employee_id
        if bio:
            self.bio = bio

    def set_localization(
        self,
        timezone: str | None = None,
        language: str | None = None,
        locale: str | None = None,
    ):
        """Set localization settings"""
        if timezone:
            self.timezone = timezone
        if language:
            self.language = language
        if locale:
            self.locale = locale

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

    def add_role(self, role_id: ObjectId):
        """Add role to user"""
        if role_id not in self.roles:
            self.roles.append(role_id)

    def remove_role(self, role_id: ObjectId):
        """Remove role from user"""
        if role_id in self.roles:
            self.roles.remove(role_id)

    def has_role(self, role_id: ObjectId) -> bool:
        """Check if user has role"""
        return role_id in self.roles

    def add_permission(self, permission: str):
        """Add direct permission"""
        if permission not in self.permissions:
            self.permissions.append(permission)

    def remove_permission(self, permission: str):
        """Remove direct permission"""
        if permission in self.permissions:
            self.permissions.remove(permission)

    def has_permission(self, permission: str) -> bool:
        """Check if user has permission"""
        return permission in self.permissions

    def set_access_level(self, level: int):
        """Set access level"""
        self.access_level = max(1, min(10, level))

    def set_admin_capabilities(self, **capabilities):
        """Set admin capabilities"""
        for capability, value in capabilities.items():
            if hasattr(self, capability):
                setattr(self, capability, value)

    def can_perform_action(self, action: str) -> bool:
        """Check if user can perform action"""
        # Super admin can do everything
        if self.user_type == AdminUserType.SUPER_ADMIN:
            return True

        # Check specific capabilities
        capability_map = {
            'manage_users': self.can_manage_users,
            'manage_roles': self.can_manage_roles,
            'manage_permissions': self.can_manage_permissions,
            'view_analytics': self.can_view_analytics,
            'manage_system': self.can_manage_system,
            'manage_content': self.can_manage_content,
            'moderate': self.can_moderate,
            'support': self.can_support,
        }

        return capability_map.get(action, False)

    def record_login(self, ip_address: str):
        """Record successful login"""
        self.last_login_at = get_current_utc_datetime()
        self.last_login_ip = ip_address
        self.login_count += 1
        self.failed_login_attempts = 0
        self.locked_until = None

    def record_failed_login(self):
        """Record failed login attempt"""
        self.failed_login_attempts += 1

        # Lock account after MAX_FAILED_LOGIN_ATTEMPTS failed attempts
        if self.failed_login_attempts >= MAX_FAILED_LOGIN_ATTEMPTS:
            self.locked_until = get_current_utc_datetime() + datetime.timedelta(
                minutes=30
            )

    def is_account_locked(self) -> bool:
        """Check if account is locked"""
        if not self.locked_until:
            return False
        return get_current_utc_datetime() < self.locked_until

    def unlock_account(self):
        """Unlock account"""
        self.locked_until = None
        self.failed_login_attempts = 0

    def add_session(self, session_data: dict[str, Any]):
        """Add active session"""
        self.active_sessions.append(session_data)

        # Limit concurrent sessions
        if len(self.active_sessions) > self.max_concurrent_sessions:
            self.active_sessions = self.active_sessions[-self.max_concurrent_sessions :]

    def remove_session(self, session_id: str):
        """Remove session"""
        self.active_sessions = [
            s for s in self.active_sessions if s.get('session_id') != session_id
        ]

    def clear_all_sessions(self):
        """Clear all active sessions"""
        self.active_sessions = []

    def set_preference(self, key: str, value: Any):
        """Set user preference"""
        if not self.preferences:
            self.preferences = {}
        self.preferences[key] = value

    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get user preference"""
        return self.preferences.get(key, default) if self.preferences else default

    def set_notification_setting(self, key: str, value: Any):
        """Set notification setting"""
        if not self.notification_settings:
            self.notification_settings = {}
        self.notification_settings[key] = value

    def get_notification_setting(self, key: str, default: Any = None) -> Any:
        """Get notification setting"""
        return (
            self.notification_settings.get(key, default)
            if self.notification_settings
            else default
        )

    def set_dashboard_setting(self, key: str, value: Any):
        """Set dashboard setting"""
        if not self.dashboard_settings:
            self.dashboard_settings = {}
        self.dashboard_settings[key] = value

    def get_dashboard_setting(self, key: str, default: Any = None) -> Any:
        """Get dashboard setting"""
        return (
            self.dashboard_settings.get(key, default)
            if self.dashboard_settings
            else default
        )

    def set_password_reset_token(self, token: str, expires_in_hours: int = 24):
        """Set password reset token"""
        self.password_reset_token = token
        self.password_reset_expires = get_current_utc_datetime() + datetime.timedelta(
            hours=expires_in_hours
        )

    def clear_password_reset_token(self):
        """Clear password reset token"""
        self.password_reset_token = None
        self.password_reset_expires = None

    def is_password_reset_token_valid(self) -> bool:
        """Check if password reset token is valid"""
        if not self.password_reset_token or not self.password_reset_expires:
            return False
        return get_current_utc_datetime() < self.password_reset_expires

    def set_account_expiration(self, expires_at: datetime):
        """Set account expiration"""
        self.account_expires_at = expires_at

    def set_password_expiration(self, expires_at: datetime):
        """Set password expiration"""
        self.password_expires_at = expires_at

    def is_account_expired(self) -> bool:
        """Check if account has expired"""
        if not self.account_expires_at:
            return False
        return get_current_utc_datetime() > self.account_expires_at

    def is_password_expired(self) -> bool:
        """Check if password has expired"""
        if not self.password_expires_at:
            return False
        return get_current_utc_datetime() > self.password_expires_at

    def activate(self):
        """Activate user account"""
        self.status = AdminUserStatus.ACTIVE

    def deactivate(self):
        """Deactivate user account"""
        self.status = AdminUserStatus.INACTIVE

    def suspend(self):
        """Suspend user account"""
        self.status = AdminUserStatus.SUSPENDED

    def lock(self):
        """Lock user account"""
        self.status = AdminUserStatus.LOCKED

    def set_pending(self):
        """Set user to pending status"""
        self.status = AdminUserStatus.PENDING

    def expire(self):
        """Expire user account"""
        self.status = AdminUserStatus.EXPIRED

    def is_active(self) -> bool:
        """Check if user is active"""
        return self.status == AdminUserStatus.ACTIVE

    def is_suspended(self) -> bool:
        """Check if user is suspended"""
        return self.status == AdminUserStatus.SUSPENDED

    def is_locked(self) -> bool:
        """Check if user is locked"""
        return self.status == AdminUserStatus.LOCKED

    def is_pending(self) -> bool:
        """Check if user is pending"""
        return self.status == AdminUserStatus.PENDING

    def is_expired(self) -> bool:
        """Check if user is expired"""
        return self.status == AdminUserStatus.EXPIRED

    def is_super_admin(self) -> bool:
        """Check if user is super admin"""
        return self.user_type == AdminUserType.SUPER_ADMIN

    def is_admin(self) -> bool:
        """Check if user is admin"""
        return self.user_type == AdminUserType.ADMIN

    def is_moderator(self) -> bool:
        """Check if user is moderator"""
        return self.user_type == AdminUserType.MODERATOR

    def is_support(self) -> bool:
        """Check if user is support"""
        return self.user_type == AdminUserType.SUPPORT

    def is_analyst(self) -> bool:
        """Check if user is analyst"""
        return self.user_type == AdminUserType.ANALYST

    def get_full_name(self) -> str:
        """Get full name"""
        return f"{self.first_name} {self.last_name}"

    def get_display_name_or_full_name(self) -> str:
        """Get display name or full name"""
        return self.display_name or self.get_full_name()

    def get_age_days(self) -> int:
        """Get account age in days"""
        return int(
            (get_current_utc_datetime() - self.created_at).total_seconds() / 86400
        )

    def get_days_since_last_login(self) -> int | None:
        """Get days since last login"""
        if not self.last_login_at:
            return None
        return int(
            (get_current_utc_datetime() - self.last_login_at).total_seconds() / 86400
        )

    def set_analytics_data(self, key: str, value: Any):
        """Set analytics data"""
        if not self.analytics_data:
            self.analytics_data = {}
        self.analytics_data[key] = value

    def get_analytics_data(self, key: str, default: Any = None) -> Any:
        """Get analytics data"""
        return self.analytics_data.get(key, default) if self.analytics_data else default

    def to_public_dict(self) -> dict[str, Any]:
        """Convert to public dictionary, excluding sensitive information"""
        data = self.to_dict(
            exclude_fields=[
                'analytics_data',
                'password_hash',
                'two_factor_secret',
                'backup_codes',
                'password_reset_token',
                'password_reset_expires',
                'password_history',
                'last_login_ip',
                'active_sessions',
            ]
        )

        # Add computed fields
        data['is_active'] = self.is_active()
        data['is_suspended'] = self.is_suspended()
        data['is_locked'] = self.is_locked()
        data['is_pending'] = self.is_pending()
        data['is_expired'] = self.is_expired()
        data['is_super_admin'] = self.is_super_admin()
        data['is_admin'] = self.is_admin()
        data['is_moderator'] = self.is_moderator()
        data['is_support'] = self.is_support()
        data['is_analyst'] = self.is_analyst()
        data['is_account_locked'] = self.is_account_locked()
        data['is_account_expired'] = self.is_account_expired()
        data['is_password_expired'] = self.is_password_expired()
        data['full_name'] = self.get_full_name()
        data['display_name_or_full_name'] = self.get_display_name_or_full_name()
        data['age_days'] = self.get_age_days()
        data['days_since_last_login'] = self.get_days_since_last_login()
        data['active_sessions_count'] = len(self.active_sessions)

        return data
