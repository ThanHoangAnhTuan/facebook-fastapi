"""
Token model for managing refresh tokens and other tokens
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class TokenType(str, Enum):
    """Token types"""

    REFRESH = "refresh"
    ACCESS = "access"
    VERIFICATION = "verification"
    PASSWORD_RESET = "password_reset"
    EMAIL_VERIFICATION = "email_verification"
    PHONE_VERIFICATION = "phone_verification"
    TWO_FACTOR = "two_factor"
    API_KEY = "api_key"
    INVITATION = "invitation"


class RefreshToken(BaseDocument):
    """
    Refresh token model for managing refresh tokens
    """

    user_id = fields.ObjectIdField(required=True)
    token_hash = fields.StrField(required=True, unique=True)
    token_type = fields.StrField(default=TokenType.REFRESH)

    # Token details
    expires_at = fields.DateTimeField(required=True)
    issued_at = fields.DateTimeField(default=get_current_utc_datetime)
    last_used_at = fields.DateTimeField(allow_none=True)

    # Usage tracking
    usage_count = fields.IntField(default=0)
    max_usage_count = fields.IntField(allow_none=True)
    is_revoked = fields.BoolField(default=False)
    revoked_at = fields.DateTimeField(allow_none=True)
    revoked_by = fields.ObjectIdField(allow_none=True)
    revocation_reason = fields.StrField(allow_none=True)

    # Device and session info
    device_id = fields.StrField(allow_none=True)
    device_name = fields.StrField(allow_none=True)
    user_agent = fields.StrField(allow_none=True)
    ip_address = fields.StrField(allow_none=True)
    session_id = fields.ObjectIdField(allow_none=True)

    # Token metadata
    scope = fields.ListField(fields.StrField(), default=list)
    audience = fields.StrField(allow_none=True)
    issuer = fields.StrField(allow_none=True)

    # Security
    is_secure = fields.BoolField(default=True)
    is_http_only = fields.BoolField(default=True)
    same_site = fields.StrField(default="lax")

    # Additional data
    payload = fields.DictField(default=dict)

    class Meta:
        collection_name = "refresh_tokens"
        indexes = [
            "user_id",
            "token_hash",
            "token_type",
            "expires_at",
            "is_revoked",
            "issued_at",
            "device_id",
            "session_id",
        ]

    def is_expired(self) -> bool:
        """Check if token has expired"""
        return get_current_utc_datetime() > self.expires_at

    def check_is_revoked(self) -> bool:
        """Check if token is revoked"""
        return self.is_revoked

    def is_valid(self) -> bool:
        """Check if token is valid (not expired and not revoked)"""
        return not self.is_expired() and not self.check_is_revoked()

    def can_be_used(self) -> bool:
        """Check if token can be used"""
        if not self.is_valid():
            return False

        return not (self.max_usage_count and self.usage_count >= self.max_usage_count)

    def use_token(self):
        """Mark token as used"""
        if self.can_be_used():
            self.usage_count += 1
            self.last_used_at = get_current_utc_datetime()
            return True
        return False

    def revoke(self, revoked_by: str | None = None, reason: str | None = None):
        """Revoke token"""
        self.is_revoked = True
        self.revoked_at = get_current_utc_datetime()
        self.revoked_by = revoked_by
        self.revocation_reason = reason

    def extend_expiration(self, duration_hours: int):
        """Extend token expiration"""
        if not self.check_is_revoked():
            self.expires_at = get_current_utc_datetime() + timedelta(
                hours=duration_hours
            )

    def set_device_info(
        self, device_id: str, device_name: str, user_agent: str, ip_address: str
    ):
        """Set device information"""
        self.device_id = device_id
        self.device_name = device_name
        self.user_agent = user_agent
        self.ip_address = ip_address

    def add_scope(self, scope: str):
        """Add scope to token"""
        if scope not in self.scope:
            self.scope.append(scope)

    def remove_scope(self, scope: str):
        """Remove scope from token"""
        if scope in self.scope:
            self.scope.remove(scope)

    def has_scope(self, scope: str) -> bool:
        """Check if token has specific scope"""
        return scope in self.scope

    def set_payload(self, key: str, value: Any):
        """Set payload data"""
        if not self.payload:
            self.payload = {}
        self.payload[key] = value

    def get_payload(self, key: str, default: Any = None) -> Any:
        """Get payload data"""
        if not self.payload:
            return default
        return self.payload.get(key, default)

    def get_remaining_usage(self) -> int | None:
        """Get remaining usage count"""
        if not self.max_usage_count:
            return None
        return max(0, self.max_usage_count - self.usage_count)

    def get_age_hours(self) -> int:
        """Get token age in hours"""
        if not self.issued_at:
            return 0

        duration = get_current_utc_datetime() - self.issued_at
        return int(duration.total_seconds() / 3600)

    def get_remaining_time_hours(self) -> int:
        """Get remaining time in hours"""
        if not self.expires_at:
            return 0

        duration = self.expires_at - get_current_utc_datetime()
        return max(0, int(duration.total_seconds() / 3600))

    def to_dict(self) -> dict[str, Any]:
        """Convert token to dictionary"""
        return {
            'id': str(self.id),
            'user_id': str(self.user_id),
            'token_hash': self.token_hash,
            'token_type': self.token_type,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'issued_at': self.issued_at.isoformat() if self.issued_at else None,
            'last_used_at': (
                self.last_used_at.isoformat() if self.last_used_at else None
            ),
            'usage_count': self.usage_count,
            'max_usage_count': self.max_usage_count,
            'is_revoked': self.is_revoked,
            'revoked_at': self.revoked_at.isoformat() if self.revoked_at else None,
            'revoked_by': str(self.revoked_by) if self.revoked_by else None,
            'revocation_reason': self.revocation_reason,
            'device_id': self.device_id,
            'device_name': self.device_name,
            'user_agent': self.user_agent,
            'ip_address': self.ip_address,
            'session_id': str(self.session_id) if self.session_id else None,
            'scope': self.scope,
            'audience': self.audience,
            'issuer': self.issuer,
            'is_secure': self.is_secure,
            'is_http_only': self.is_http_only,
            'same_site': self.same_site,
            'payload': self.payload,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_active_tokens(cls, user_id: str, token_type: str | None = None):
        """Find active tokens for a user"""
        query = {
            'user_id': user_id,
            'is_revoked': False,
            'expires_at': {'$gt': get_current_utc_datetime()},
        }

        if token_type:
            query['token_type'] = token_type

        return cls.find(query)

    @classmethod
    async def find_expired_tokens(cls):
        """Find expired tokens"""
        query = {
            'is_revoked': False,
            'expires_at': {'$lte': get_current_utc_datetime()},
        }
        return cls.find(query)

    @classmethod
    async def cleanup_expired_tokens(cls):
        """Clean up expired tokens"""
        expired_tokens = await cls.find_expired_tokens().to_list(None)
        for token in expired_tokens:
            token.revoke(reason="expired")
            await token.save()

        return len(expired_tokens)

    @classmethod
    async def revoke_all_user_tokens(
        cls,
        user_id: str,
        revoked_by: str | None = None,
        reason: str | None = None,
    ):
        """Revoke all tokens for a user"""
        active_tokens = await cls.find_active_tokens(user_id).to_list(None)
        for token in active_tokens:
            token.revoke(revoked_by, reason)
            await token.save()

        return len(active_tokens)

    @classmethod
    async def revoke_device_tokens(
        cls,
        user_id: str,
        device_id: str,
        revoked_by: str | None = None,
        reason: str | None = None,
    ):
        """Revoke all tokens for a specific device"""
        query = {'user_id': user_id, 'device_id': device_id, 'is_revoked': False}

        device_tokens = await cls.find(query).to_list(None)
        for token in device_tokens:
            token.revoke(revoked_by, reason)
            await token.save()

        return len(device_tokens)
