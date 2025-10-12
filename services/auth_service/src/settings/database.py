"""
Database configuration settings for PostgreSQL.

This module provides database connection settings using Pydantic Settings
for configuration management with PostgreSQL support.
"""

from collections.abc import AsyncGenerator
from typing import Optional

from pydantic import (
    Field,
    field_validator,
)
from pydantic_settings import BaseSettings
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    create_async_engine,
)
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel


class DatabaseSettings(BaseSettings):
    """
    PostgreSQL database configuration settings.

    Attributes:
        postgres_user: PostgreSQL username
        postgres_password: PostgreSQL password
        postgres_host: PostgreSQL host address
        postgres_port: PostgreSQL port number
        postgres_db: PostgreSQL database name
        postgres_schema: PostgreSQL schema name
        database_url: Full PostgreSQL connection URL (auto-constructed)
        pool_size: Database connection pool size
        max_overflow: Maximum number of connections that can be created beyond pool_size
        pool_timeout: Timeout in seconds for getting connection from pool
        pool_recycle: Recycle connections after this many seconds
        echo: Enable SQL query logging for debugging
    """

    # PostgreSQL connection settings
    postgres_user: str = Field(default="postgres", description="PostgreSQL username")
    postgres_password: str = Field(
        default="postgres", description="PostgreSQL password"
    )
    postgres_host: str = Field(default="localhost", description="PostgreSQL host")
    postgres_port: int = Field(default=5432, description="PostgreSQL port")
    postgres_db: str = Field(
        default="facebook_auth", description="PostgreSQL database name"
    )
    postgres_schema: str = Field(default="public", description="PostgreSQL schema")

    # Connection pool settings
    pool_size: int = Field(default=20, description="Database connection pool size")
    max_overflow: int = Field(default=10, description="Maximum overflow connections")
    pool_timeout: int = Field(default=30, description="Pool timeout in seconds")
    pool_recycle: int = Field(default=3600, description="Pool recycle time in seconds")
    echo: bool = Field(default=False, description="Enable SQL echo for debugging")

    # Constructed database URL
    database_url: str | None = None

    @field_validator("database_url", mode="before")
    @classmethod
    def construct_database_url(cls, v: str | None, info) -> str:
        """
        Construct PostgreSQL database URL from individual components.

        Input:
        - v (str | None): Existing database URL value
        - info: Validation info containing other field values

        Output:
        - str: Constructed PostgreSQL connection URL

        Exceptions:
        - ValueError: If required fields are missing
        """
        if isinstance(v, str) and v:
            return v

        # Get values from other fields
        data = info.data
        user = data.get("postgres_user")
        password = data.get("postgres_password")
        host = data.get("postgres_host")
        port = data.get("postgres_port")
        db = data.get("postgres_db")

        # Construct URL
        url = f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{db}"
        return url

    def get_async_database_url(self) -> str:
        """
        Get async-compatible database URL.

        Output:
        - str: Async PostgreSQL connection URL
        """
        return self.database_url or ""

    def get_sync_database_url(self) -> str:
        """
        Get sync database URL (for migrations).

        Output:
        - str: Sync PostgreSQL connection URL for Alembic migrations
        """
        if self.database_url:
            return self.database_url.replace(
                "postgresql+asyncpg://", "postgresql+psycopg2://"
            )
        return ""


class DatabaseManager:
    """
    Database connection manager using singleton pattern.

    Manages database engine and session maker lifecycle without global variables.
    """

    _instance: Optional["DatabaseManager"] = None

    def __init__(self) -> None:
        """Initialize database manager."""
        self._engine: AsyncEngine | None = None
        self._session_maker: sessionmaker | None = None

    @classmethod
    def get_instance(cls) -> "DatabaseManager":
        """
        Get singleton instance of DatabaseManager.

        Returns:
            DatabaseManager: Singleton instance
        """
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def initialize(self, db_settings: DatabaseSettings) -> None:
        """
        Initialize database engine and session maker with provided settings.

        This method should be called once during application startup after
        settings have been properly loaded from environment files.

        Args:
            db_settings: Database configuration settings

        Raises:
            Exception: Database initialization errors
        """
        # Create async engine with connection pooling
        self._engine = create_async_engine(
            db_settings.get_async_database_url(),
            echo=db_settings.echo,
            pool_size=db_settings.pool_size,
            max_overflow=db_settings.max_overflow,
            pool_timeout=db_settings.pool_timeout,
            pool_recycle=db_settings.pool_recycle,
            pool_pre_ping=True,  # Verify connections before using
        )

        # Create async session factory
        self._session_maker = sessionmaker(
            self._engine, class_=AsyncSession, expire_on_commit=False
        )

    def get_engine(self) -> AsyncEngine:
        """
        Get the database engine instance.

        Returns:
            AsyncEngine: Database engine instance

        Raises:
            RuntimeError: If database has not been initialized
        """
        if self._engine is None:
            raise RuntimeError(
                "Database not initialized. Call initialize() during startup."
            )
        return self._engine

    def get_session_maker(self) -> sessionmaker:
        """
        Get the async session maker instance.

        Returns:
            sessionmaker: Async session maker instance

        Raises:
            RuntimeError: If database has not been initialized
        """
        if self._session_maker is None:
            raise RuntimeError(
                "Database not initialized. Call initialize() during startup."
            )
        return self._session_maker

    async def close(self) -> None:
        """
        Close database connections and dispose of the engine.

        This method should be called during application shutdown to ensure
        all database connections are properly closed and resources are released.

        Raises:
            Exception: Database connection closure errors
        """
        if self._engine is not None:
            await self._engine.dispose()
            self._engine = None
            self._session_maker = None


# Convenience functions for backward compatibility and ease of use
def get_db_manager() -> DatabaseManager:
    """
    Get the DatabaseManager singleton instance.

    Returns:
        DatabaseManager: Singleton instance
    """
    return DatabaseManager.get_instance()


def init_database(db_settings: DatabaseSettings) -> None:
    """
    Initialize database engine and session maker.

    Args:
        db_settings: Database configuration settings
    """
    get_db_manager().initialize(db_settings)


def get_engine() -> AsyncEngine:
    """
    Get the database engine instance.

    Returns:
        AsyncEngine: Database engine instance
    """
    return get_db_manager().get_engine()


def get_session_maker() -> sessionmaker:
    """
    Get the async session maker instance.

    Returns:
        sessionmaker: Async session maker instance
    """
    return get_db_manager().get_session_maker()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that provides a database session.

    This function creates a new database session for each request and ensures
    proper cleanup after the request is completed.

    Yields:
        AsyncSession: Database session for executing queries

    Raises:
        Exception: Any database connection errors
    """
    session_maker = get_session_maker()
    async with session_maker() as session:
        try:
            yield session
        finally:
            await session.close()


async def create_db_tables() -> None:
    """
    Create all database tables defined in SQLModel metadata.

    This function should be called during application startup to ensure
    all required tables exist in the database.

    Raises:
        Exception: Database connection or table creation errors
    """
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def drop_db_tables() -> None:
    """
    Drop all database tables defined in SQLModel metadata.

    WARNING: This function should only be used in testing environments.

    Raises:
        Exception: Database connection or table drop errors
    """
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)


async def close_database() -> None:
    """
    Close database connections and dispose of the engine.

    This function should be called during application shutdown to ensure
    all database connections are properly closed and resources are released.

    Raises:
        Exception: Database connection closure errors
    """
    await get_db_manager().close()
