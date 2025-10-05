"""
OAuth model for managing OAuth providers and accounts
"""

from datetime import timedelta
from enum import Enum
from typing import Any

from umongo import fields

from core.models import BaseDocument
from core.utils import get_current_utc_datetime


class OAuthProvider(str, Enum):
    """OAuth providers"""

    GOOGLE = "google"
    FACEBOOK = "facebook"
    TWITTER = "twitter"
    LINKEDIN = "linkedin"
    GITHUB = "github"
    MICROSOFT = "microsoft"
    APPLE = "apple"
    DISCORD = "discord"
    SPOTIFY = "spotify"
    CUSTOM = "custom"


class OAuthAccount(BaseDocument):
    """
    OAuth account model for managing OAuth accounts
    """

    user_id = fields.ObjectIdField(required=True)
    provider = fields.StrField(required=True)
    provider_user_id = fields.StrField(required=True)

    # OAuth details
    access_token = fields.StrField(allow_none=True)
    refresh_token = fields.StrField(allow_none=True)
    token_expires_at = fields.DateTimeField(allow_none=True)
    scope = fields.ListField(fields.StrField(), default=list)

    # User information from provider
    provider_username = fields.StrField(allow_none=True)
    provider_email = fields.EmailField(allow_none=True)
    provider_name = fields.StrField(allow_none=True)
    provider_picture = fields.StrField(allow_none=True)
    provider_profile_url = fields.StrField(allow_none=True)

    # Account status
    is_active = fields.BoolField(default=True)
    is_primary = fields.BoolField(default=False)
    is_verified = fields.BoolField(default=False)

    # Connection info
    connected_at = fields.DateTimeField(default=get_current_utc_datetime)
    last_used_at = fields.DateTimeField(allow_none=True)
    usage_count = fields.IntField(default=0)

    # Provider metadata
    provider_metadata = fields.DictField(default=dict)

    # Security
    is_secure = fields.BoolField(default=True)
    requires_reauth = fields.BoolField(default=False)
    last_reauth_at = fields.DateTimeField(allow_none=True)

    class Meta:
        collection_name = "oauth_accounts"
        indexes = [
            ("user_id", "provider"),
            ("provider", "provider_user_id"),
            "user_id",
            "provider",
            "provider_user_id",
            "is_active",
            "is_primary",
            "connected_at",
            "last_used_at",
        ]

    def is_token_expired(self) -> bool:
        """Check if access token has expired"""
        if not self.token_expires_at:
            return False
        return get_current_utc_datetime() > self.token_expires_at

    def is_valid(self) -> bool:
        """Check if OAuth account is valid"""
        return self.is_active and not self.is_token_expired()

    def update_usage(self):
        """Update usage statistics"""
        self.usage_count += 1
        self.last_used_at = get_current_utc_datetime()

    def update_tokens(
        self,
        access_token: str,
        refresh_token: str | None = None,
        expires_in: int | None = None,
    ):
        """Update OAuth tokens"""
        self.access_token = access_token
        if refresh_token:
            self.refresh_token = refresh_token

        if expires_in:
            self.token_expires_at = get_current_utc_datetime() + timedelta(
                seconds=expires_in
            )

        self.requires_reauth = False

    def revoke_tokens(self):
        """Revoke OAuth tokens"""
        self.access_token = None
        self.refresh_token = None
        self.token_expires_at = None
        self.requires_reauth = True

    def disconnect(self):
        """Disconnect OAuth account"""
        self.is_active = False
        self.revoke_tokens()

    def reconnect(self):
        """Reconnect OAuth account"""
        self.is_active = True
        self.requires_reauth = True

    def set_primary(self):
        """Set as primary OAuth account"""
        self.is_primary = True
        self.is_verified = True

    def unset_primary(self):
        """Unset as primary OAuth account"""
        self.is_primary = False

    def add_scope(self, scope: str):
        """Add scope to OAuth account"""
        if scope not in self.scope:
            self.scope.append(scope)

    def remove_scope(self, scope: str):
        """Remove scope from OAuth account"""
        if scope in self.scope:
            self.scope.remove(scope)

    def has_scope(self, scope: str) -> bool:
        """Check if OAuth account has specific scope"""
        return scope in self.scope

    def set_provider_metadata(self, key: str, value: Any):
        """Set provider metadata"""
        if not self.provider_metadata:
            self.provider_metadata = {}
        self.provider_metadata[key] = value

    def get_provider_metadata(self, key: str, default: Any = None) -> Any:
        """Get provider metadata"""
        if not self.provider_metadata:
            return default
        return self.provider_metadata.get(key, default)

    def remove_provider_metadata(self, key: str):
        """Remove provider metadata"""
        if self.provider_metadata and key in self.provider_metadata:
            del self.provider_metadata[key]

    def get_age_days(self) -> int:
        """Get account age in days"""
        if not self.connected_at:
            return 0

        duration = get_current_utc_datetime() - self.connected_at
        return int(duration.total_seconds() / 86400)

    def get_last_used_days(self) -> int:
        """Get days since last use"""
        if not self.last_used_at:
            return 0

        duration = get_current_utc_datetime() - self.last_used_at
        return int(duration.total_seconds() / 86400)

    def to_dict(self) -> dict[str, Any]:
        """Convert OAuth account to dictionary"""
        return {
            'id': str(self.id),
            'user_id': str(self.user_id),
            'provider': self.provider,
            'provider_user_id': self.provider_user_id,
            'access_token': self.access_token,
            'refresh_token': self.refresh_token,
            'token_expires_at': (
                self.token_expires_at.isoformat() if self.token_expires_at else None
            ),
            'scope': self.scope,
            'provider_username': self.provider_username,
            'provider_email': self.provider_email,
            'provider_name': self.provider_name,
            'provider_picture': self.provider_picture,
            'provider_profile_url': self.provider_profile_url,
            'is_active': self.is_active,
            'is_primary': self.is_primary,
            'is_verified': self.is_verified,
            'connected_at': (
                self.connected_at.isoformat() if self.connected_at else None
            ),
            'last_used_at': (
                self.last_used_at.isoformat() if self.last_used_at else None
            ),
            'usage_count': self.usage_count,
            'provider_metadata': self.provider_metadata,
            'is_secure': self.is_secure,
            'requires_reauth': self.requires_reauth,
            'last_reauth_at': (
                self.last_reauth_at.isoformat() if self.last_reauth_at else None
            ),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    async def find_by_user(cls, user_id: str, provider: str | None = None):
        """Find OAuth accounts by user"""
        query = {'user_id': user_id, 'is_active': True}
        if provider:
            query['provider'] = provider
        return cls.find(query)

    @classmethod
    async def find_by_provider(cls, provider: str, provider_user_id: str):
        """Find OAuth account by provider and provider user ID"""
        return await cls.find_one(
            {
                'provider': provider,
                'provider_user_id': provider_user_id,
                'is_active': True,
            }
        )

    @classmethod
    async def find_primary_account(cls, user_id: str, provider: str | None = None):
        """Find primary OAuth account for user"""
        query = {'user_id': user_id, 'is_primary': True, 'is_active': True}
        if provider:
            query['provider'] = provider
        return await cls.find_one(query)

    @classmethod
    async def find_expired_tokens(cls):
        """Find OAuth accounts with expired tokens"""
        query = {
            'is_active': True,
            'token_expires_at': {'$lte': get_current_utc_datetime()},
        }
        return cls.find(query)

    @classmethod
    async def cleanup_expired_tokens(cls):
        """Clean up expired tokens"""
        expired_accounts = await cls.find_expired_tokens().to_list(None)
        for account in expired_accounts:
            account.requires_reauth = True
            await account.save()

        return len(expired_accounts)

    @classmethod
    async def disconnect_user_accounts(cls, user_id: str, provider: str | None = None):
        """Disconnect all OAuth accounts for a user"""
        query = {'user_id': user_id, 'is_active': True}
        if provider:
            query['provider'] = provider

        accounts = await cls.find(query).to_list(None)
        for account in accounts:
            account.disconnect()
            await account.save()

        return len(accounts)

    @classmethod
    async def get_user_providers(cls, user_id: str) -> list[str]:
        """Get list of providers connected to user"""
        accounts = await cls.find_by_user(user_id).to_list(None)
        return [account.provider for account in accounts]

    @classmethod
    async def check_provider_availability(
        cls, provider: str, provider_user_id: str
    ) -> bool:
        """Check if provider account is available (not connected to another user)"""
        existing = await cls.find_by_provider(provider, provider_user_id)
        return existing is None
