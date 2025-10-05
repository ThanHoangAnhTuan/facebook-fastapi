"""
User session model for managing user sessions
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class SessionStatus(str, Enum):
    """Session status"""

    ACTIVE = "active"
    EXPIRED = "expired"
    REVOKED = "revoked"
    SUSPENDED = "suspended"


class UserSession(BaseDocument):
    """
    User session model for managing user sessions
    """

    user_id = fields.ObjectIdField(required=True)
    session_token = fields.StrField(required=True, unique=True)
    refresh_token = fields.StrField(allow_none=True)

    # Session details
    status = fields.StrField(default=SessionStatus.ACTIVE)
    expires_at = fields.DateTimeField(required=True)
    last_activity = fields.DateTimeField(default=get_current_utc_datetime)

    # Device and location info
    device_id = fields.StrField(allow_none=True)
    device_name = fields.StrField(allow_none=True)
    device_type = fields.StrField(allow_none=True)  # "desktop", "mobile", "tablet"
    user_agent = fields.StrField(allow_none=True)
    ip_address = fields.StrField(allow_none=True)
    location = fields.DictField(
        allow_none=True
    )  # {"country": "US", "city": "New York"}

    # Session metadata
    is_remember_me = fields.BoolField(default=False)
    login_method = fields.StrField(allow_none=True)  # "password", "oauth", "2fa"
    oauth_provider = fields.StrField(allow_none=True)  # "google", "facebook", etc.

    # Security
    is_secure = fields.BoolField(default=True)
    is_http_only = fields.BoolField(default=True)
    same_site = fields.StrField(default="lax")  # "strict", "lax", "none"

    # Activity tracking
    activity_count = fields.IntField(default=0)
    last_request_path = fields.StrField(allow_none=True)
    last_request_method = fields.StrField(allow_none=True)

    # Session limits
    max_idle_time = fields.IntField(default=30)  # minutes
    max_session_time = fields.IntField(default=1440)  # minutes (24 hours)

    # Revocation info
    revoked_at = fields.DateTimeField(allow_none=True)
    revoked_by = fields.ObjectIdField(allow_none=True)
    revocation_reason = fields.StrField(allow_none=True)

    class Meta:
        collection_name = "user_sessions"
        indexes = [
            "user_id",
            "session_token",
            "refresh_token",
            "status",
            "expires_at",
            "last_activity",
            "device_id",
            "ip_address",
        ]

    def is_expired(self) -> bool:
        """Check if session has expired"""
        return get_current_utc_datetime() > self.expires_at

    def is_idle_expired(self) -> bool:
        """Check if session has been idle too long"""
        if not self.max_idle_time:
            return False

        idle_threshold = get_current_utc_datetime() - timedelta(
            minutes=self.max_idle_time
        )
        return self.last_activity < idle_threshold

    def is_active(self) -> bool:
        """Check if session is currently active"""
        return (
            self.status == SessionStatus.ACTIVE
            and not self.is_expired()
            and not self.is_idle_expired()
        )

    def extend_session(self, duration_minutes: int | None = None):
        """Extend session expiration"""
        if duration_minutes is None:
            duration_minutes = self.max_session_time

        self.expires_at = get_current_utc_datetime() + timedelta(
            minutes=duration_minutes
        )

    def update_activity(
        self, request_path: str | None = None, request_method: str | None = None
    ):
        """Update session activity"""
        self.last_activity = get_current_utc_datetime()
        self.activity_count += 1

        if request_path:
            self.last_request_path = request_path
        if request_method:
            self.last_request_method = request_method

    def revoke(self, revoked_by: str | None = None, reason: str | None = None):
        """Revoke session"""
        self.status = SessionStatus.REVOKED
        self.revoked_at = get_current_utc_datetime()
        self.revoked_by = revoked_by
        self.revocation_reason = reason

    def suspend(self, reason: str | None = None):
        """Suspend session"""
        self.status = SessionStatus.SUSPENDED
        if reason:
            self.set_metadata("suspension_reason", reason)

    def activate(self):
        """Activate session"""
        self.status = SessionStatus.ACTIVE

    def expire(self):
        """Mark session as expired"""
        self.status = SessionStatus.EXPIRED

    def set_device_info(
        self, device_id: str, device_name: str, device_type: str, user_agent: str
    ):
        """Set device information"""
        self.device_id = device_id
        self.device_name = device_name
        self.device_type = device_type
        self.user_agent = user_agent

    def set_location_info(self, ip_address: str, location: dict[str, str]):
        """Set location information"""
        self.ip_address = ip_address
        self.location = location

    def get_session_duration(self) -> int:
        """Get session duration in minutes"""
        if not self.created_at:
            return 0

        duration = get_current_utc_datetime() - self.created_at
        return int(duration.total_seconds() / 60)

    def get_idle_duration(self) -> int:
        """Get idle duration in minutes"""
        if not self.last_activity:
            return 0

        duration = get_current_utc_datetime() - self.last_activity
        return int(duration.total_seconds() / 60)

    def to_dict(self) -> dict[str, Any]:
        """Convert session to dictionary"""
        return {
            'id': str(self.id),
            'user_id': str(self.user_id),
            'session_token': self.session_token,
            'refresh_token': self.refresh_token,
            'status': self.status,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'last_activity': (
                self.last_activity.isoformat() if self.last_activity else None
            ),
            'device_id': self.device_id,
            'device_name': self.device_name,
            'device_type': self.device_type,
            'user_agent': self.user_agent,
            'ip_address': self.ip_address,
            'location': self.location,
            'is_remember_me': self.is_remember_me,
            'login_method': self.login_method,
            'oauth_provider': self.oauth_provider,
            'is_secure': self.is_secure,
            'is_http_only': self.is_http_only,
            'same_site': self.same_site,
            'activity_count': self.activity_count,
            'last_request_path': self.last_request_path,
            'last_request_method': self.last_request_method,
            'max_idle_time': self.max_idle_time,
            'max_session_time': self.max_session_time,
            'revoked_at': self.revoked_at.isoformat() if self.revoked_at else None,
            'revoked_by': str(self.revoked_by) if self.revoked_by else None,
            'revocation_reason': self.revocation_reason,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_active_sessions(cls, user_id: str):
        """Find active sessions for a user"""
        query = {
            'user_id': user_id,
            'status': SessionStatus.ACTIVE,
            'expires_at': {'$gt': get_current_utc_datetime()},
        }
        return cls.find(query)

    @classmethod
    async def find_expired_sessions(cls):
        """Find expired sessions"""
        query = {
            'status': SessionStatus.ACTIVE,
            'expires_at': {'$lte': get_current_utc_datetime()},
        }
        return cls.find(query)

    @classmethod
    async def cleanup_expired_sessions(cls):
        """Clean up expired sessions"""
        expired_sessions = await cls.find_expired_sessions().to_list(None)
        for session in expired_sessions:
            session.expire()
            await session.save()

        return len(expired_sessions)

    @classmethod
    async def revoke_all_user_sessions(
        cls,
        user_id: str,
        revoked_by: str | None = None,
        reason: str | None = None,
    ):
        """Revoke all sessions for a user"""
        active_sessions = await cls.find_active_sessions(user_id).to_list(None)
        for session in active_sessions:
            session.revoke(revoked_by, reason)
            await session.save()

        return len(active_sessions)
