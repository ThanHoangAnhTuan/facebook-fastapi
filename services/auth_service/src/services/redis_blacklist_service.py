"""Redis-based token blacklist service for revoked token tracking.

This service provides high-performance token blacklisting with automatic expiration:
- Token-level blacklist: Track individual revoked tokens
- User-level blacklist: Track all tokens for a user (logout-all scenario)
- Auto-expiration using Redis TTL to prevent memory bloat
- Fail-open design for high availability (if Redis down, don't block auth)
- Performance: <1ms per operation

Security Design:
- Uses Redis for O(1) lookup performance at scale
- TTL ensures keys expire with tokens (no memory leaks)
- Fail-open: Service degradation doesn't block authentication
- Separate keys for token and user-level blacklists
"""

import logging
from datetime import datetime

from redis.asyncio import Redis

from core.utils import get_current_utc_datetime

logger = logging.getLogger(__name__)


class RedisBlacklistService:
    """Service for managing token blacklists in Redis.

    This class implements a fail-safe token blacklist system using Redis:
    - Individual token blacklisting for single device logout
    - User-level blacklisting for logout-all scenarios
    - Automatic expiration using Redis TTL
    - Fail-open design: Redis errors don't block authentication

    Key Format:
    - Token blacklist: blacklist:token:{token_hash}
    - User blacklist: blacklist:user:{user_id}

    Performance:
    - All operations are O(1) Redis commands
    - Target latency: <1ms per operation
    - No scanning or iteration required
    """

    def __init__(self, redis: Redis):
        """Initialize blacklist service with Redis connection.

        Input:
        - redis (Redis): Redis async client connection

        Side Effects:
        - Initializes service with key prefix for namespacing
        """
        self.redis = redis
        self.token_key_prefix = "blacklist:token:"
        self.user_key_prefix = "blacklist:user:"

        logger.info(
            "RedisBlacklistService initialized with key prefixes: "
            f"token={self.token_key_prefix}, user={self.user_key_prefix}"
        )

    async def blacklist_token(self, token_hash: str, expires_at: datetime) -> bool:
        """Add a token to the blacklist with automatic expiration.

        This method blacklists a single token (typically from device logout).
        The token is automatically removed from Redis when it expires naturally.

        Input:
        - token_hash (str): HMAC-SHA256 hash of the token to blacklist
        - expires_at (datetime): Token's natural expiration time (for TTL calculation)

        Output:
        - bool: True if token was blacklisted successfully, False on Redis errors

        Exceptions:
        - Does not raise exceptions (fail-safe design)
        - Logs errors but returns False on Redis failures

        Side Effects:
        - Creates Redis key: blacklist:token:{token_hash}
        - Sets TTL to match token expiration time
        - Logs INFO on success, ERROR on failure

        Performance:
        - Redis command: SETEX (single atomic operation)
        - Time complexity: O(1)
        - Target latency: <1ms
        """
        try:
            # Calculate TTL in seconds from now until token expiration
            now = get_current_utc_datetime()
            ttl_seconds = int((expires_at - now).total_seconds())

            # If token already expired, no need to blacklist
            if ttl_seconds <= 0:
                logger.debug(
                    f"Token {token_hash[:8]}... already expired, skipping blacklist"
                )
                return True

            # Add to blacklist with expiration (SETEX: atomic set + expire)
            key = f"{self.token_key_prefix}{token_hash}"
            await self.redis.setex(
                name=key,
                time=ttl_seconds,
                value="1",  # Value doesn't matter, just presence
            )

            logger.info(
                f"Token {token_hash[:8]}... blacklisted successfully, "
                f"TTL: {ttl_seconds}s"
            )
            return True

        except Exception as e:
            # FAIL-OPEN: Log error but don't raise - allow auth to continue
            # This prevents Redis outages from blocking all authentication
            logger.error(
                f"Failed to blacklist token {token_hash[:8]}...: {e!s}",
                exc_info=True,
                extra={"fail_open": True},
            )
            return False

    async def is_blacklisted(self, token_hash: str) -> bool:
        """Check if a token is blacklisted.

        Input:
        - token_hash (str): HMAC-SHA256 hash of the token to check

        Output:
        - bool: True if token is blacklisted, False if not blacklisted or Redis error

        Exceptions:
        - Does not raise exceptions (fail-safe design)
        - Returns False on Redis failures (fail-open)

        Side Effects:
        - Performs Redis EXISTS command
        - Logs DEBUG on check, ERROR on failures

        Performance:
        - Redis command: EXISTS (single operation)
        - Time complexity: O(1)
        - Target latency: <1ms

        Security Note:
        - Fail-open design: Redis errors return False (allow access)
        - This prioritizes availability over security
        - Assumes token expiration in JWT is still enforced
        """
        try:
            key = f"{self.token_key_prefix}{token_hash}"
            exists = await self.redis.exists(key)

            logger.debug(
                f"Blacklist check for token {token_hash[:8]}...: "
                f"{'BLACKLISTED' if exists else 'NOT BLACKLISTED'}"
            )
            return bool(exists)

        except Exception as e:
            # FAIL-OPEN: Return False on Redis errors (allow access)
            # This prevents Redis outages from blocking all authentication
            logger.error(
                f"Failed to check blacklist for token {token_hash[:8]}...: {e!s}",
                exc_info=True,
                extra={"fail_open": True, "assuming_not_blacklisted": True},
            )
            return False

    async def blacklist_user_tokens(self, user_id: str, expires_at: datetime) -> bool:
        """Blacklist all tokens for a user (logout-all scenario).

        This method creates a user-level blacklist entry that invalidates ALL
        tokens for the user until the longest-lived token expires. Used when
        user triggers "logout from all devices".

        Input:
        - user_id (str): User's unique identifier (UUID as string)
        - expires_at (datetime): Expiration time of longest-lived token

        Output:
        - bool: True if user was blacklisted successfully, False on Redis errors

        Exceptions:
        - Does not raise exceptions (fail-safe design)
        - Logs errors but returns False on Redis failures

        Side Effects:
        - Creates Redis key: blacklist:user:{user_id}
        - Sets TTL to match longest token expiration
        - Logs INFO on success, ERROR on failure

        Performance:
        - Redis command: SETEX (single atomic operation)
        - Time complexity: O(1)
        - Target latency: <1ms

        Design Note:
        - User-level blacklist is checked BEFORE token-level blacklist
        - This allows logout-all to invalidate ALL tokens with one Redis key
        - More efficient than blacklisting each token individually
        """
        try:
            # Calculate TTL in seconds from now until token expiration
            now = get_current_utc_datetime()
            ttl_seconds = int((expires_at - now).total_seconds())

            # If token already expired, no need to blacklist
            if ttl_seconds <= 0:
                logger.debug(
                    f"User {user_id} tokens already expired, skipping blacklist"
                )
                return True

            # Add user to blacklist with expiration
            key = f"{self.user_key_prefix}{user_id}"
            await self.redis.setex(
                name=key,
                time=ttl_seconds,
                value="1",  # Value doesn't matter, just presence
            )

            logger.info(
                f"User {user_id} blacklisted successfully (logout-all), "
                f"TTL: {ttl_seconds}s"
            )
            return True

        except Exception as e:
            # FAIL-OPEN: Log error but don't raise
            logger.error(
                f"Failed to blacklist user {user_id}: {e!s}",
                exc_info=True,
                extra={"fail_open": True},
            )
            return False

    async def is_user_blacklisted(self, user_id: str) -> bool:
        """Check if a user is blacklisted (logout-all scenario).

        Input:
        - user_id (str): User's unique identifier (UUID as string)

        Output:
        - bool: True if user is blacklisted, False if not blacklisted or Redis error

        Exceptions:
        - Does not raise exceptions (fail-safe design)
        - Returns False on Redis failures (fail-open)

        Side Effects:
        - Performs Redis EXISTS command
        - Logs DEBUG on check, ERROR on failures

        Performance:
        - Redis command: EXISTS (single operation)
        - Time complexity: O(1)
        - Target latency: <1ms

        Security Note:
        - Fail-open design: Redis errors return False (allow access)
        - Checked BEFORE individual token blacklist for efficiency
        """
        try:
            key = f"{self.user_key_prefix}{user_id}"
            exists = await self.redis.exists(key)

            logger.debug(
                f"User blacklist check for {user_id}: "
                f"{'BLACKLISTED' if exists else 'NOT BLACKLISTED'}"
            )
            return bool(exists)

        except Exception as e:
            # FAIL-OPEN: Return False on Redis errors (allow access)
            logger.error(
                f"Failed to check user blacklist for {user_id}: {e!s}",
                exc_info=True,
                extra={"fail_open": True, "assuming_not_blacklisted": True},
            )
            return False

    async def remove_token_blacklist(self, token_hash: str) -> bool:
        """Remove a token from the blacklist (manual unrevoke).

        This is a utility method for administrative purposes.
        Normal operation relies on TTL for automatic removal.

        Input:
        - token_hash (str): HMAC-SHA256 hash of the token to remove

        Output:
        - bool: True if removed successfully, False on Redis errors

        Exceptions:
        - Does not raise exceptions
        - Logs errors but returns False on failures
        """
        try:
            key = f"{self.token_key_prefix}{token_hash}"
            deleted = await self.redis.delete(key)

            logger.info(
                f"Token {token_hash[:8]}... removed from blacklist: "
                f"{'success' if deleted else 'key not found'}"
            )
            return bool(deleted)

        except Exception as e:
            logger.error(
                f"Failed to remove token {token_hash[:8]}... from blacklist: {e!s}",
                exc_info=True,
            )
            return False

    async def remove_user_blacklist(self, user_id: str) -> bool:
        """Remove a user from the blacklist (manual unrevoke).

        This is a utility method for administrative purposes.
        Normal operation relies on TTL for automatic removal.

        Input:
        - user_id (str): User's unique identifier

        Output:
        - bool: True if removed successfully, False on Redis errors

        Exceptions:
        - Does not raise exceptions
        - Logs errors but returns False on failures
        """
        try:
            key = f"{self.user_key_prefix}{user_id}"
            deleted = await self.redis.delete(key)

            logger.info(
                f"User {user_id} removed from blacklist: "
                f"{'success' if deleted else 'key not found'}"
            )
            return bool(deleted)

        except Exception as e:
            logger.error(
                f"Failed to remove user {user_id} from blacklist: {e!s}",
                exc_info=True,
            )
            return False
