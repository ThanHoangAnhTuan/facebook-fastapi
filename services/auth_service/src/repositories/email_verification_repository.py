"""Repository for EmailVerificationToken database operations."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.utils import get_current_utc_datetime
from src.models import EmailVerificationToken


class EmailVerificationRepository:
    """Repository for EmailVerificationToken database operations.

    This class handles all database interactions for email verification tokens
    including creation, retrieval, validation, and consumption.
    """

    def __init__(self, session: AsyncSession):
        """Initialize the email verification repository with a database session.

        Args:
            session (AsyncSession): Database session for executing queries.
        """
        self.session = session

    async def create_verification_token(
        self,
        user_id: UUID,
        email: str,
        token: str,
        expires_at: datetime,
    ) -> EmailVerificationToken:
        """Create a new email verification token in the database.

        Args:
            user_id (UUID): User's unique identifier.
            email (str): Email address to verify.
            token (str): Unique verification token string.
            expires_at (datetime): Token expiration timestamp.

        Returns:
            EmailVerificationToken: Created token object with generated ID.

        Raises:
            Exception: Database operation errors.
        """
        verification_token = EmailVerificationToken(
            user_id=user_id,
            email=email.lower(),
            token=token,
            expires_at=expires_at,
        )
        self.session.add(verification_token)
        try:
            await self.session.commit()
            await self.session.refresh(verification_token)
            return verification_token
        except Exception:
            await self.session.rollback()
            raise

    async def get_valid_token(self, token: str) -> EmailVerificationToken | None:
        """Retrieve a valid (unused and not expired) email verification token.

        Args:
            token (str): Token string to look up.

        Returns:
            EmailVerificationToken | None: Token object if valid, None otherwise.

        Raises:
            Exception: Database query errors.
        """
        now = get_current_utc_datetime()
        statement = select(EmailVerificationToken).where(
            and_(
                EmailVerificationToken.token == token,
                EmailVerificationToken.is_used == False,  # noqa: E712
                EmailVerificationToken.expires_at > now,
            )
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def mark_token_as_used(self, token_id: UUID) -> bool:
        """Mark an email verification token as used.

        Args:
            token_id (UUID): Token's unique identifier.

        Returns:
            bool: True if token was marked as used, False if not found.

        Raises:
            Exception: Database operation errors.
        """
        statement = select(EmailVerificationToken).where(
            EmailVerificationToken.id == token_id
        )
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
        """Invalidate all email verification tokens for a user.

        This is useful when an email is verified or when security
        requires invalidating all pending verification requests.

        Args:
            user_id (UUID): User's unique identifier.

        Returns:
            int: Number of tokens invalidated.

        Raises:
            Exception: Database operation errors.
        """
        statement = select(EmailVerificationToken).where(
            and_(
                EmailVerificationToken.user_id == user_id,
                EmailVerificationToken.is_used == False,  # noqa: E712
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
        """Delete expired email verification tokens (cleanup operation).

        Args:
            None

        Returns:
            int: Number of tokens deleted.

        Raises:
            Exception: Database operation errors.
        """
        now = get_current_utc_datetime()
        statement = select(EmailVerificationToken).where(
            EmailVerificationToken.expires_at < now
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
