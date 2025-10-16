"""Redis configuration settings for caching and blacklist management.

This module provides Redis connection settings and configuration for:
- Token blacklist service
- Rate limiting
- Security audit logging
- Session caching (future)
"""

from pydantic import Field
from pydantic_settings import BaseSettings


class RedisSettings(BaseSettings):
    """
    Redis configuration settings.

    Attributes:
        redis_host: Redis server hostname or IP address
        redis_port: Redis server port number
        redis_db: Redis database number (0-15)
        redis_password: Redis password (optional)
        redis_url: Full Redis connection URL (auto-constructed or explicit)
        redis_max_connections: Maximum connections in connection pool
        redis_socket_timeout: Socket timeout in seconds
        redis_socket_connect_timeout: Socket connection timeout in seconds
        redis_decode_responses: Decode responses to strings (vs bytes)
        enable_redis: Feature flag to enable/disable Redis features
    """

    # Redis connection settings
    redis_host: str = Field(
        default="localhost",
        description="Redis server hostname or IP address",
    )

    redis_port: int = Field(
        default=6379,
        description="Redis server port number",
    )

    redis_db: int = Field(
        default=0,
        description="Redis database number (0-15)",
    )

    redis_password: str | None = Field(
        default=None,
        description="Redis password for authentication (optional)",
    )

    # Connection pool settings
    redis_max_connections: int = Field(
        default=50,
        description="Maximum connections in Redis connection pool",
    )

    redis_socket_timeout: float = Field(
        default=5.0,
        description="Socket operation timeout in seconds",
    )

    redis_socket_connect_timeout: float = Field(
        default=5.0,
        description="Socket connection timeout in seconds",
    )

    # Redis behavior settings
    redis_decode_responses: bool = Field(
        default=False,
        description="Decode responses to strings instead of bytes",
    )

    # Feature flags
    enable_redis: bool = Field(
        default=True,
        description="Enable Redis features (blacklist, rate limiting, audit)",
    )

    enable_rate_limiting: bool = Field(
        default=True,
        description="Enable rate limiting middleware",
    )

    # Explicit Redis URL (overrides individual settings if provided)
    redis_url: str | None = Field(
        default=None,
        description="Full Redis connection URL (e.g., redis://localhost:6379/0)",
    )

    def get_redis_url(self) -> str:
        """
        Get Redis connection URL.

        Constructs URL from individual components if explicit URL not provided.

        Output:
        - str: Redis connection URL

        Examples:
        - With password: redis://:password@localhost:6379/0
        - Without password: redis://localhost:6379/0
        """
        # Use explicit URL if provided
        if self.redis_url:
            return self.redis_url

        # Construct URL from components
        if self.redis_password:
            # Include password in URL
            url = f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        else:
            # No password
            url = f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

        return url

    def get_connection_kwargs(self) -> dict:
        """
        Get Redis connection keyword arguments for redis.asyncio.from_url().

        Output:
        - dict: Connection parameters for Redis client

        Returns:
            Dictionary with connection parameters including:
            - max_connections: Pool size
            - socket_timeout: Operation timeout
            - socket_connect_timeout: Connection timeout
            - decode_responses: String decoding flag
        """
        return {
            "max_connections": self.redis_max_connections,
            "socket_timeout": self.redis_socket_timeout,
            "socket_connect_timeout": self.redis_socket_connect_timeout,
            "decode_responses": self.redis_decode_responses,
        }
