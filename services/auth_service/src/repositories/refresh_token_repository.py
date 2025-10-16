"""
Repository for RefreshToken database operations.

This module provides data access methods for refresh token management including
creation, retrieval, revocation, and cleanup operations.
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from core.utils import get_current_utc_datetime
from src.models import RefreshToken


class RefreshTokenRepository:
    """Repository for RefreshToken database operations with session tracking.

    This class provides methods for managing refresh tokens including creation,
    retrieval, revocation, and cleanup of expired tokens.
    """

    def __init__(self, session: AsyncSession):
        """Initialize the refresh token repository with a database session.

        Input:
        - session (AsyncSession): Database session for executing queries

        Output:
        - None

        Exceptions:
        - None
        """
        self.session = session

    async def create_refresh_token(
        self,
        user_id: UUID,
        token_hash: str,
        device_info: str,
        device_fingerprint: str,
        ip_address: str | None,
        expires_at: datetime,
    ) -> RefreshToken:
        """Create a new refresh token in the database.

        Input:
        - user_id (UUID): User's unique identifier
        - token_hash (str): Hashed refresh token (HMAC-SHA256)
        - device_info (str): User-Agent string for device identification
        - device_fingerprint (str): SHA256 hash of device characteristics
        - ip_address (str | None): IP address where token was created
        - expires_at (datetime): Token expiration timestamp

        Output:
        - RefreshToken: Created refresh token object with generated ID and timestamps

        Exceptions:
        - IntegrityError: If token_hash already exists
        - Exception: Database operation errors
        """
        refresh_token = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            device_info=device_info,
            device_fingerprint=device_fingerprint,
            ip_address=ip_address,
            expires_at=expires_at,
        )
        self.session.add(refresh_token)
        try:
            await self.session.commit()
            await self.session.refresh(refresh_token)
            return refresh_token
        except Exception:
            await self.session.rollback()
            raise

    async def device_fingerprint_exists(
        self, user_id: UUID, device_fingerprint: str
    ) -> bool:
        """Check if a device fingerprint exists for a user (new device detection).

        Input:
        - user_id (UUID): User's unique identifier
        - device_fingerprint (str): SHA256 hash of device characteristics

        Output:
        - bool: True if device fingerprint exists (known device), False if new device

        Exceptions:
        - Exception: Database query errors
        """
        statement = select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.device_fingerprint == device_fingerprint,
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none() is not None

    async def get_refresh_token_by_hash(self, token_hash: str) -> RefreshToken | None:
        """Retrieve active refresh token by hash.

        Input:
        - token_hash (str): Hashed refresh token to look up

        Output:
        - RefreshToken | None: Refresh token object if found and not revoked, None otherwise

        Exceptions:
        - Exception: Database query errors
        """
        now = get_current_utc_datetime()
        statement = select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.is_revoked == False,  # noqa: E712
            RefreshToken.expires_at > now,
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_user_refresh_tokens(self, user_id: UUID) -> list[RefreshToken]:
        """Retrieve all active refresh tokens for a user.

        Input:
        - user_id (UUID): User's unique identifier

        Output:
        - list[RefreshToken]: List of active (non-revoked, non-expired) refresh tokens

        Exceptions:
        - Exception: Database query errors
        """
        now = get_current_utc_datetime()
        statement = (
            select(RefreshToken)
            .where(
                RefreshToken.user_id == user_id,
                RefreshToken.is_revoked == False,  # noqa: E712
                RefreshToken.expires_at > now,
            )
            .order_by(RefreshToken.created_at.desc())
        )
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def update_last_used(self, token_id: UUID) -> None:
        """Update the last_used_at timestamp for a refresh token.

        Input:
        - token_id (UUID): Refresh token's unique identifier

        Output:
        - None

        Exceptions:
        - Exception: Database operation errors
        """
        now = get_current_utc_datetime()
        statement = (
            update(RefreshToken)
            .where(RefreshToken.id == token_id)
            .values(last_used_at=now)
        )
        try:
            await self.session.execute(statement)
            await self.session.commit()
        except Exception:
            await self.session.rollback()
            raise

    async def revoke_token(self, token_hash: str) -> bool:
        """Revoke a refresh token by hash.

        Input:
        - token_hash (str): Hashed refresh token to revoke

        Output:
        - bool: True if token was revoked, False if not found

        Exceptions:
        - Exception: Database operation errors
        """
        statement = (
            update(RefreshToken)
            .where(RefreshToken.token_hash == token_hash)
            .values(is_revoked=True)
        )
        try:
            result = await self.session.execute(statement)
            await self.session.commit()
            return result.rowcount > 0
        except Exception:
            await self.session.rollback()
            raise

    async def revoke_token_by_id(self, token_id: UUID, user_id: UUID) -> bool:
        """Revoke a refresh token by ID for a specific user.

        Input:
        - token_id (UUID): Refresh token's unique identifier
        - user_id (UUID): User's unique identifier (for authorization)

        Output:
        - bool: True if token was revoked, False if not found or already revoked

        Exceptions:
        - Exception: Database operation errors
        """
        statement = (
            update(RefreshToken)
            .where(
                RefreshToken.id == token_id,
                RefreshToken.user_id == user_id,
                RefreshToken.is_revoked == False,  # noqa: E712
            )
            .values(is_revoked=True)
        )
        try:
            result = await self.session.execute(statement)
            await self.session.commit()
            return result.rowcount > 0
        except Exception:
            await self.session.rollback()
            raise

    async def revoke_all_user_tokens(self, user_id: UUID) -> int:
        """Revoke all refresh tokens for a user.

        Input:
        - user_id (UUID): User's unique identifier

        Output:
        - int: Number of tokens revoked

        Exceptions:
        - Exception: Database operation errors
        """
        statement = (
            update(RefreshToken)
            .where(
                RefreshToken.user_id == user_id,
                RefreshToken.is_revoked == False,  # noqa: E712
            )
            .values(is_revoked=True)
        )
        try:
            result = await self.session.execute(statement)
            await self.session.commit()
            return result.rowcount
        except Exception:
            await self.session.rollback()
            raise

    async def delete_expired_tokens(self) -> int:
        """Delete expired refresh tokens from database (cleanup job).

        Input:
        - None

        Output:
        - int: Number of tokens deleted

        Exceptions:
        - Exception: Database operation errors
        """
        now = get_current_utc_datetime()
        statement = delete(RefreshToken).where(RefreshToken.expires_at <= now)
        try:
            result = await self.session.execute(statement)
            await self.session.commit()
            return result.rowcount
        except Exception:
            await self.session.rollback()
            raise
