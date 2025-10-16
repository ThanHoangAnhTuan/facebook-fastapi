"""Security audit service for detecting suspicious authentication patterns.

This service tracks and alerts on security-critical events:
- Revoked token reuse attempts (token theft detection)
- Rapid logout-all operations (account takeover detection)
- Threshold-based alerting with structured logging

Security Patterns Detected:
1. Token Theft: Multiple attempts to use revoked tokens
2. Account Takeover: Rapid logout-all requests indicating compromise

Performance: <1ms per operation using Redis counters
"""

import logging

from redis.asyncio import Redis

from core.utils import get_current_utc_datetime

logger = logging.getLogger(__name__)


class AuditService:
    """Service for security audit logging and threat detection.

    This class implements real-time security monitoring using Redis-based
    counters with sliding time windows:
    - Tracks revoked token reuse attempts (potential token theft)
    - Tracks rapid logout-all operations (potential account takeover)
    - Threshold-based alerting with structured logging

    Key Format:
    - Revoked token reuse: audit:revoked_reuse:{user_id}
    - Logout-all tracking: audit:logout_all:{user_id}

    Performance:
    - All operations are O(1) or O(log N) Redis commands
    - Target latency: <1ms per operation
    """

    def __init__(self, redis: Redis):
        """Initialize audit service with Redis connection.

        Input:
        - redis (Redis): Redis async client connection

        Side Effects:
        - Initializes service with key prefixes and thresholds
        """
        self.redis = redis

        # Key prefixes for different audit types
        self.revoked_reuse_prefix = "audit:revoked_reuse:"
        self.logout_all_prefix = "audit:logout_all:"

        # Thresholds for alerting
        self.revoked_reuse_threshold = 3  # 3+ attempts in 1 hour
        self.revoked_reuse_window_seconds = 3600  # 1 hour

        self.logout_all_threshold = 3  # 3+ requests in 5 minutes
        self.logout_all_window_seconds = 300  # 5 minutes

        logger.info(
            "AuditService initialized with thresholds: "
            f"revoked_reuse={self.revoked_reuse_threshold}/{self.revoked_reuse_window_seconds}s, "
            f"logout_all={self.logout_all_threshold}/{self.logout_all_window_seconds}s"
        )

    async def log_revoked_token_reuse(
        self, user_id: str, token_hash: str, ip_address: str | None = None
    ) -> None:
        """Log and detect revoked token reuse attempts (token theft indicator).

        This method tracks attempts to use tokens that have been revoked.
        Multiple attempts indicate potential token theft or replay attacks.

        Input:
        - user_id (str): User's unique identifier
        - token_hash (str): Hash of the revoked token being reused
        - ip_address (str | None): IP address of the attempt

        Output:
        - None

        Exceptions:
        - Does not raise exceptions
        - Logs errors but continues gracefully

        Side Effects:
        - Increments Redis counter with 1-hour TTL
        - Logs WARNING for each attempt
        - Logs CRITICAL alert if threshold exceeded (3+ in 1 hour)

        Performance:
        - Redis commands: INCR + EXPIRE (2 commands)
        - Time complexity: O(1)
        - Target latency: <1ms

        Security Note:
        - CRITICAL alerts should trigger security team notification
        - Consider automated response: rate limiting, account lock, etc.
        """
        try:
            # Create Redis key for tracking this user's revoked token reuse
            key = f"{self.revoked_reuse_prefix}{user_id}"

            # Increment counter atomically
            count = await self.redis.incr(key)

            # Set expiration on first increment (TTL = 1 hour)
            if count == 1:
                await self.redis.expire(key, self.revoked_reuse_window_seconds)

            # Log warning for every attempt
            logger.warning(
                f"SECURITY: Revoked token reuse attempt detected - "
                f"User: {user_id}, Token: {token_hash[:8]}..., IP: {ip_address}, "
                f"Attempt #{count} in last hour",
                extra={
                    "security_event": "revoked_token_reuse",
                    "user_id": user_id,
                    "token_hash": token_hash[:8],
                    "ip_address": ip_address,
                    "attempt_count": count,
                    "threshold": self.revoked_reuse_threshold,
                },
            )

            # CRITICAL alert if threshold exceeded (potential token theft)
            if count >= self.revoked_reuse_threshold:
                logger.critical(
                    f"SECURITY ALERT: Multiple revoked token reuse attempts detected - "
                    f"User: {user_id}, Attempts: {count} in 1 hour, IP: {ip_address}. "
                    f"POSSIBLE TOKEN THEFT OR REPLAY ATTACK. "
                    f"Recommend: Rate limit user, investigate account, consider forced logout.",
                    extra={
                        "security_alert": "token_theft_suspected",
                        "user_id": user_id,
                        "attempt_count": count,
                        "ip_address": ip_address,
                        "action_required": True,
                    },
                )

        except Exception as e:
            # Log error but don't raise - audit failures shouldn't break auth flow
            logger.error(
                f"Failed to log revoked token reuse for user {user_id}: {e!s}",
                exc_info=True,
                extra={"audit_failure": True},
            )

    async def log_logout_all_request(
        self, user_id: str, ip_address: str | None = None
    ) -> None:
        """Log and detect rapid logout-all operations (account takeover indicator).

        This method tracks logout-all requests using a sliding window.
        Multiple rapid requests indicate potential account takeover or
        unauthorized access cleanup.

        Input:
        - user_id (str): User's unique identifier
        - ip_address (str | None): IP address of the request

        Output:
        - None

        Exceptions:
        - Does not raise exceptions
        - Logs errors but continues gracefully

        Side Effects:
        - Adds timestamp to Redis ZSET (sliding window)
        - Removes old entries outside 5-minute window
        - Logs INFO for each request
        - Logs WARNING if threshold exceeded (3+ in 5 minutes)

        Performance:
        - Redis commands: ZADD, ZREMRANGEBYSCORE, ZCARD, EXPIRE (4 commands)
        - Time complexity: O(log N) for ZADD, O(M + log N) for ZREMRANGEBYSCORE
        - Target latency: <2ms

        Security Note:
        - WARNING alerts should trigger investigation
        - May indicate: account compromise, user panic, or legitimate device cleanup
        """
        try:
            # Create Redis key for tracking this user's logout-all operations
            key = f"{self.logout_all_prefix}{user_id}"

            now = get_current_utc_datetime()
            current_timestamp = now.timestamp()

            # Calculate window start time (5 minutes ago)
            window_start = current_timestamp - self.logout_all_window_seconds

            # Use Redis ZSET for sliding window tracking
            # ZADD: Add current request with timestamp as score
            await self.redis.zadd(key, {str(current_timestamp): current_timestamp})

            # ZREMRANGEBYSCORE: Remove entries older than window (cleanup)
            await self.redis.zremrangebyscore(key, "-inf", window_start)

            # ZCARD: Count requests in current window
            count = await self.redis.zcard(key)

            # Set expiration on key (cleanup old keys)
            await self.redis.expire(key, self.logout_all_window_seconds)

            # Log info for every request
            logger.info(
                f"Logout-all request tracked - "
                f"User: {user_id}, IP: {ip_address}, "
                f"Count in last 5 minutes: {count}",
                extra={
                    "security_event": "logout_all_request",
                    "user_id": user_id,
                    "ip_address": ip_address,
                    "request_count": count,
                },
            )

            # WARNING if threshold exceeded (potential account takeover)
            if count >= self.logout_all_threshold:
                logger.warning(
                    f"SECURITY: Rapid logout-all operations detected - "
                    f"User: {user_id}, Requests: {count} in 5 minutes, IP: {ip_address}. "
                    f"POSSIBLE ACCOUNT TAKEOVER OR PANIC LOGOUT. "
                    f"Recommend: Verify user identity, investigate account activity.",
                    extra={
                        "security_alert": "rapid_logout_all",
                        "user_id": user_id,
                        "request_count": count,
                        "ip_address": ip_address,
                        "action_recommended": True,
                    },
                )

        except Exception as e:
            # Log error but don't raise - audit failures shouldn't break auth flow
            logger.error(
                f"Failed to log logout-all request for user {user_id}: {e!s}",
                exc_info=True,
                extra={"audit_failure": True},
            )

    async def log_suspicious_refresh_pattern(
        self, user_id: str, ip_address: str | None = None, details: dict | None = None
    ) -> None:
        """Log suspicious token refresh patterns (future extensibility).

        This method provides a hook for future security pattern detection:
        - Rapid token refresh attempts
        - Refresh from unusual locations
        - Refresh outside normal user hours

        Input:
        - user_id (str): User's unique identifier
        - ip_address (str | None): IP address of the request
        - details (dict | None): Additional context about the suspicious pattern

        Output:
        - None

        Exceptions:
        - Does not raise exceptions

        Side Effects:
        - Logs WARNING with structured data

        Note:
        - This is a placeholder for future security enhancements
        - Can be extended with Redis tracking similar to other methods
        """
        logger.warning(
            f"SECURITY: Suspicious token refresh pattern - "
            f"User: {user_id}, IP: {ip_address}",
            extra={
                "security_event": "suspicious_refresh_pattern",
                "user_id": user_id,
                "ip_address": ip_address,
                "details": details or {},
            },
        )

    async def clear_user_audit_data(self, user_id: str) -> bool:
        """Clear all audit data for a user (administrative function).

        This method removes all audit tracking keys for a user.
        Use cases: False positive cleanup, user request, testing.

        Input:
        - user_id (str): User's unique identifier

        Output:
        - bool: True if data cleared successfully, False on errors

        Exceptions:
        - Does not raise exceptions
        - Logs errors but returns False on failures

        Side Effects:
        - Deletes Redis keys for user's audit data
        - Logs INFO on success
        """
        try:
            # Delete all audit keys for this user
            keys_to_delete = [
                f"{self.revoked_reuse_prefix}{user_id}",
                f"{self.logout_all_prefix}{user_id}",
            ]

            deleted_count = await self.redis.delete(*keys_to_delete)

            logger.info(
                f"Audit data cleared for user {user_id}: "
                f"{deleted_count} keys deleted"
            )
            return True

        except Exception as e:
            logger.error(
                f"Failed to clear audit data for user {user_id}: {e!s}",
                exc_info=True,
            )
            return False
