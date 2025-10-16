from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.utils import get_current_utc_datetime
from src.models import User


class UserRepository:
    """Repository for User database operations."""

    def __init__(self, session: AsyncSession):
        """Initialize the user repository with a database session.

        Args:
            session (AsyncSession): Database session for executing queries.
        """
        self.session = session

    async def create_user(self, email: str, username: str, password_hash: str) -> User:
        """Create a new user in the database.

        Args:
            email (str): User's email address.
            username (str): User's username.
            password_hash (str): Hashed password.

        Returns:
            User: Created user object with generated ID and timestamps.

        Raises:
            IntegrityError: If email or username already exists.
            Exception: Database operation errors.
        """
        user = User(
            email=email.lower(),
            username=username.lower(),
            password_hash=password_hash,
        )
        self.session.add(user)
        try:
            await self.session.commit()
            await self.session.refresh(user)
            return user
        except Exception:
            await self.session.rollback()
            raise

    async def get_user_by_email(self, email: str) -> User | None:
        """Retrieve user by email address.

        Args:
            email (str): User's email address.

        Returns:
            User | None: User object if found, None otherwise.

        Raises:
            Exception: Database query errors.
        """
        statement = select(User).where(User.email == email.lower())
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_user_by_username(self, username: str) -> User | None:
        """Retrieve user by username.

        Args:
            username (str): User's username.

        Returns:
            User | None: User object if found, None otherwise.

        Raises:
            Exception: Database query errors.
        """
        statement = select(User).where(User.username == username.lower())
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_user_by_id(self, user_id: UUID) -> User | None:
        """Retrieve user by UUID.

        Args:
            user_id (UUID): User's unique identifier.

        Returns:
            User | None: User object if found, None otherwise.

        Raises:
            Exception: Database query errors.
        """
        statement = select(User).where(User.id == user_id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def email_exists(self, email: str) -> bool:
        """Check if email already exists in database.

        Args:
            email (str): Email address to check.

        Returns:
            bool: True if email exists, False otherwise.

        Raises:
            Exception: Database query errors.
        """
        user = await self.get_user_by_email(email)
        return user is not None

    async def username_exists(self, username: str) -> bool:
        """Check if username already exists in database.

        Args:
            username (str): Username to check.

        Returns:
            bool: True if username exists, False otherwise.

        Raises:
            Exception: Database query errors.
        """
        user = await self.get_user_by_username(username)
        return user is not None

    async def update_user(self, user: User) -> User:
        """Update existing user in database.

        Args:
            user (User): User object with updated values.

        Returns:
            User: Updated user object with refreshed data.

        Raises:
            Exception: Database operation errors.
        """
        self.session.add(user)
        try:
            await self.session.commit()
            await self.session.refresh(user)
            return user
        except Exception:
            await self.session.rollback()
            raise

    async def delete_user(self, user_id: UUID) -> bool:
        """Delete user from database.

        Args:
            user_id (UUID): User's unique identifier.

        Returns:
            bool: True if user was deleted, False if not found.

        Raises:
            Exception: Database operation errors.
        """
        user = await self.get_user_by_id(user_id)
        if user:
            try:
                await self.session.delete(user)
                await self.session.commit()
                return True
            except Exception:
                await self.session.rollback()
                raise
        return False

    # ==================== Failed Login Tracking Methods ====================

    async def increment_failed_attempts(
        self, user_id: UUID, locked_until: datetime | None = None
    ) -> bool:
        """Increment failed login attempts counter and optionally set lockout.

        Args:
            user_id (UUID): User's unique identifier.
            locked_until (datetime | None): Lockout expiration time. None to not lock.

        Returns:
            bool: True if update successful, False if user not found.

        Raises:
            Exception: Database operation errors.
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return False

        user.failed_attempts += 1
        user.last_failed_login_at = get_current_utc_datetime()
        if locked_until:
            user.locked_until = locked_until

        try:
            await self.session.commit()
            return True
        except Exception:
            await self.session.rollback()
            raise

    async def reset_failed_attempts(self, user_id: UUID) -> bool:
        """Reset failed login attempts counter and clear lockout.

        Args:
            user_id (UUID): User's unique identifier.

        Returns:
            bool: True if update successful, False if user not found.

        Raises:
            Exception: Database operation errors.
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return False

        user.failed_attempts = 0
        user.locked_until = None

        try:
            await self.session.commit()
            return True
        except Exception:
            await self.session.rollback()
            raise

    async def update_last_login(self, user_id: UUID, ip_address: str) -> bool:
        """Update last login timestamp and IP address.

        Args:
            user_id (UUID): User's unique identifier.
            ip_address (str): IP address of login request.

        Returns:
            bool: True if update successful, False if user not found.

        Raises:
            Exception: Database operation errors.
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return False

        user.last_login_at = get_current_utc_datetime()
        user.last_login_ip = ip_address

        try:
            await self.session.commit()
            return True
        except Exception:
            await self.session.rollback()
            raise
