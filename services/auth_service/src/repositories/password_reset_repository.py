"""Repository for PasswordResetToken database operations."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.utils import get_current_utc_datetime
from src.models import PasswordResetToken


class PasswordResetRepository:
    """Repository for PasswordResetToken database operations.

    This class handles all database interactions for password reset tokens
    including creation, retrieval, validation, and consumption.
    """

    def __init__(self, session: AsyncSession):
        """Initialize the password reset repository with a database session.

        Args:
            session (AsyncSession): Database session for executing queries.
        """
        self.session = session

    async def create_reset_token(
        self,
        user_id: UUID,
        token: str,
        expires_at: datetime,
    ) -> PasswordResetToken:
        """Create a new password reset token in the database.

        Args:
            user_id (UUID): User's unique identifier.
            token (str): Unique reset token string.
            expires_at (datetime): Token expiration timestamp.

        Returns:
            PasswordResetToken: Created token object with generated ID.

        Raises:
            Exception: Database operation errors.
        """
        reset_token = PasswordResetToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at,
        )
        self.session.add(reset_token)
        try:
            await self.session.commit()
            await self.session.refresh(reset_token)
            return reset_token
        except Exception:
            await self.session.rollback()
            raise

    async def get_valid_token(self, token: str) -> PasswordResetToken | None:
        """Retrieve a valid (unused and not expired) password reset token.

        Args:
            token (str): Token string to look up.

        Returns:
            PasswordResetToken | None: Token object if valid, None otherwise.

        Raises:
            Exception: Database query errors.
        """
        now = get_current_utc_datetime()
        statement = select(PasswordResetToken).where(
            and_(
                PasswordResetToken.token == token,
                PasswordResetToken.is_used == False,  # noqa: E712
                PasswordResetToken.expires_at > now,
            )
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def mark_token_as_used(self, token_id: UUID) -> bool:
        """Mark a password reset token as used.

        Args:
            token_id (UUID): Token's unique identifier.

        Returns:
            bool: True if token was marked as used, False if not found.

        Raises:
            Exception: Database operation errors.
        """
        statement = select(PasswordResetToken).where(PasswordResetToken.id == token_id)
        result = await self.session.execute(statement)
        token = result.scalar_one_or_none()

        if token:
            token.is_used = True
            token.used_at = get_current_utc_datetime()
            try:
                await self.session.commit()
                return True
            except Exception:
                await self.session.rollback()
                raise
        return False

    async def invalidate_all_user_tokens(self, user_id: UUID) -> int:
        """Invalidate all password reset tokens for a user.

        This is useful when a password reset is completed or when security
        requires invalidating all pending reset requests.

        Args:
            user_id (UUID): User's unique identifier.

        Returns:
            int: Number of tokens invalidated.

        Raises:
            Exception: Database operation errors.
        """
        statement = select(PasswordResetToken).where(
            and_(
                PasswordResetToken.user_id == user_id,
                PasswordResetToken.is_used == False,  # noqa: E712
            )
        )
        result = await self.session.execute(statement)
        tokens = result.scalars().all()

        if tokens:
            now = get_current_utc_datetime()
            for token in tokens:
                token.is_used = True
                token.used_at = now

            try:
                await self.session.commit()
                return len(tokens)
            except Exception:
                await self.session.rollback()
                raise
        return 0

    async def delete_expired_tokens(self) -> int:
        """Delete expired password reset tokens (cleanup operation).

        Args:
            None

        Returns:
            int: Number of tokens deleted.

        Raises:
            Exception: Database operation errors.
        """
        now = get_current_utc_datetime()
        statement = select(PasswordResetToken).where(
            PasswordResetToken.expires_at < now
        )
        result = await self.session.execute(statement)
        tokens = result.scalars().all()

        if tokens:
            for token in tokens:
                await self.session.delete(token)

            try:
                await self.session.commit()
                return len(tokens)
            except Exception:
                await self.session.rollback()
                raise
        return 0
