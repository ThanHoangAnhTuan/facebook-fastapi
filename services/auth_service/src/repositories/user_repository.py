"""
User repository for database operations.

This module implements the Repository pattern for User data access,
providing an abstraction layer between the business logic and database.
"""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.models import User


class UserRepository:
    """
    Repository for User database operations.

    This class provides methods for creating, reading, updating, and deleting
    user records in the PostgreSQL database using async SQLAlchemy.
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize user repository.

        Input:
        - session (AsyncSession): Database session for executing queries

        Output:
        - None
        """
        self.session = session

    async def create_user(self, email: str, username: str, password_hash: str) -> User:
        """
        Create a new user in the database.

        Input:
        - email (str): User's email address
        - username (str): User's username
        - password_hash (str): Hashed password

        Output:
        - User: Created user object

        Exceptions:
        - IntegrityError: If email or username already exists
        - Exception: Database operation errors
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
        """
        Retrieve user by email address.

        Input:
        - email (str): User's email address

        Output:
        - Optional[User]: User object if found, None otherwise

        Exceptions:
        - Exception: Database query errors
        """
        statement = select(User).where(User.email == email.lower())
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_user_by_username(self, username: str) -> User | None:
        """
        Retrieve user by username.

        Input:
        - username (str): User's username

        Output:
        - Optional[User]: User object if found, None otherwise

        Exceptions:
        - Exception: Database query errors
        """
        statement = select(User).where(User.username == username.lower())
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_user_by_id(self, user_id: UUID) -> User | None:
        """
        Retrieve user by UUID.

        Input:
        - user_id (UUID): User's unique identifier

        Output:
        - Optional[User]: User object if found, None otherwise

        Exceptions:
        - Exception: Database query errors
        """
        statement = select(User).where(User.id == user_id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def email_exists(self, email: str) -> bool:
        """
        Check if email already exists in database.

        Input:
        - email (str): Email address to check

        Output:
        - bool: True if email exists, False otherwise

        Exceptions:
        - Exception: Database query errors
        """
        user = await self.get_user_by_email(email)
        return user is not None

    async def username_exists(self, username: str) -> bool:
        """
        Check if username already exists in database.

        Input:
        - username (str): Username to check

        Output:
        - bool: True if username exists, False otherwise

        Exceptions:
        - Exception: Database query errors
        """
        user = await self.get_user_by_username(username)
        return user is not None

    async def update_user(self, user: User) -> User:
        """
        Update existing user in database.

        Input:
        - user (User): User object with updated values

        Output:
        - User: Updated user object

        Exceptions:
        - Exception: Database operation errors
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
        """
        Delete user from database.

        Input:
        - user_id (UUID): User's unique identifier

        Output:
        - bool: True if user was deleted, False if not found

        Exceptions:
        - Exception: Database operation errors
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
