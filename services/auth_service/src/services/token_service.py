"""Service for token operations: JWT tokens and fast token hashing.

This service provides comprehensive token functionality:
- JWT token creation and verification (access + refresh tokens)
- HMAC-SHA256 token hashing for fast database lookups
- Token validation and security checks
"""

import hashlib
import hmac
import logging
from datetime import datetime, timedelta
from typing import Any
from uuid import UUID

import jwt

from core.utils import get_current_utc_datetime
from src.schemas import TokenPayload
from src.settings import settings

logger = logging.getLogger(__name__)

# Whitelist of allowed JWT algorithms (only HMAC-based algorithms)
# This prevents algorithm confusion attacks where an attacker could:
# 1. Change algorithm to "none" (no signature verification)
# 2. Change from HS256 to RS256 and use public key as secret
ALLOWED_ALGORITHMS = ["HS256", "HS384", "HS512"]


class TokenService:
    """Service for all token operations.

    Handles both JWT token operations (authentication) and fast token hashing
    (refresh token storage). Combines functionality for:

    JWT Operations:
    - Create access/refresh JWT tokens
    - Verify and decode JWT tokens
    - Token pair creation

    Token Hashing (HMAC-SHA256):
    - Fast, deterministic token hashing for database lookups
    - ~1 microsecond vs bcrypt's ~100-300ms
    - Enables O(1) token lookup with database indexes
    """

    def __init__(self):
        """Initialize token service with authentication settings.

        Raises:
            ValueError: If configured JWT algorithm is not in the allowed whitelist.
        """
        # JWT configuration
        self.secret_key = settings.auth.jwt_secret_key
        self.algorithm = settings.auth.jwt_algorithm

        # Validate algorithm is in whitelist to prevent algorithm confusion attacks
        if self.algorithm not in ALLOWED_ALGORITHMS:
            error_msg = (
                f"JWT algorithm '{self.algorithm}' not allowed. "
                f"Must be one of: {ALLOWED_ALGORITHMS}. "
                f"This prevents algorithm confusion attacks (e.g., 'none' algorithm, "
                f"HS256->RS256 substitution)."
            )
            logger.error(error_msg)
            raise ValueError(error_msg)

        self.access_token_expire_minutes = settings.auth.access_token_expire_minutes
        self.refresh_token_expire_days = settings.auth.refresh_token_expire_days

        # Token hashing configuration (HMAC-SHA256)
        self.secret_key_bytes = self.secret_key.encode("utf-8")

        logger.info(
            f"TokenService initialized with JWT algorithm: {self.algorithm} "
            f"(validated against whitelist), Token hashing: HMAC-SHA256"
        )

    # ==================== JWT Token Operations ====================

    def create_access_token(
        self, user_id: UUID, email: str, username: str
    ) -> tuple[str, datetime]:
        """Create JWT access token for user authentication.

        Args:
            user_id: User's unique identifier
            email: User's email address
            username: User's username

        Returns:
            Tuple containing the JWT access token and its expiration time

        Raises:
            Exception: If token creation fails
        """
        now = get_current_utc_datetime()
        expire = now + timedelta(minutes=self.access_token_expire_minutes)

        payload = {
            "sub": str(user_id),
            "email": email,
            "username": username,
            "exp": expire,
            "iat": now,
            "token_type": "access",
        }

        try:
            token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
            logger.debug(
                f"Access token created for user {user_id}, expires at {expire}"
            )
            return token, expire
        except Exception as e:
            logger.error(f"Failed to create access token: {e!s}", exc_info=True)
            raise

    def create_refresh_token(
        self, user_id: UUID, email: str, username: str
    ) -> tuple[str, datetime]:
        """Create JWT refresh token for token renewal.

        Args:
            user_id: User's unique identifier
            email: User's email address
            username: User's username

        Returns:
            Tuple containing the JWT refresh token and its expiration time

        Raises:
            Exception: If token creation fails
        """
        now = get_current_utc_datetime()
        expire = now + timedelta(days=self.refresh_token_expire_days)

        payload = {
            "sub": str(user_id),
            "email": email,
            "username": username,
            "exp": expire,
            "iat": now,
            "token_type": "refresh",
        }

        try:
            token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
            logger.debug(
                f"Refresh token created for user {user_id}, expires at {expire}"
            )
            return token, expire
        except Exception as e:
            logger.error(f"Failed to create refresh token: {e!s}", exc_info=True)
            raise

    def decode_token(self, token: str) -> dict[str, Any]:
        """Decode and validate JWT token.

        Security: Uses hardcoded algorithm whitelist instead of trusting the
        configured algorithm. This prevents algorithm confusion attacks where
        an attacker could manipulate the JWT header's "alg" field.

        Args:
            token: JWT token to decode

        Returns:
            Decoded token payload as dictionary

        Raises:
            jwt.ExpiredSignatureError: If token has expired
            jwt.InvalidTokenError: If token is invalid
            Exception: If other decoding errors occur
        """
        try:
            # IMPORTANT: Use hardcoded ALLOWED_ALGORITHMS whitelist, not self.algorithm
            # This prevents algorithm confusion attacks where token header could specify
            # a different algorithm (e.g., "none", or RS256 with public key as secret)
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=ALLOWED_ALGORITHMS,  # Hardcoded whitelist, not config
                options={
                    "verify_signature": True,  # Explicitly require signature verification
                    "verify_exp": True,  # Verify expiration
                    "verify_iat": True,  # Verify issued-at time
                    "require": ["exp", "iat", "sub"],  # Require critical claims
                },
            )
            return payload
        except jwt.ExpiredSignatureError:
            logger.warning("Token has expired")
            raise
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid token: {e!s}")
            raise
        except Exception as e:
            logger.error(f"Failed to decode token: {e!s}", exc_info=True)
            raise

    def verify_token(self, token: str, token_type: str) -> TokenPayload | None:
        """Verify JWT token and return payload if valid.

        Args:
            token: JWT token to verify
            token_type: Expected token type ("access" or "refresh")

        Returns:
            Token payload if valid, None otherwise

        Raises:
            Does not raise exceptions; returns None on validation failure
        """
        try:
            payload = self.decode_token(token)

            if payload.get("token_type") != token_type:
                logger.warning(
                    f"Token type mismatch: expected {token_type}, got {payload.get('token_type')}"
                )
                return None

            return TokenPayload(**payload)
        except Exception as e:
            logger.error(f"Token verification failed: {e!s}")
            return None

    def create_token_pair(
        self, user_id: UUID, email: str, username: str
    ) -> tuple[str, str, datetime, datetime]:
        """Create both access and refresh tokens for user.

        Args:
            user_id: User's unique identifier
            email: User's email address
            username: User's username

        Returns:
            Tuple containing (access_token, refresh_token, access_exp, refresh_exp)

        Raises:
            Exception: If token creation fails
        """
        access_token, access_exp = self.create_access_token(user_id, email, username)
        refresh_token, refresh_exp = self.create_refresh_token(user_id, email, username)

        logger.info(f"Token pair created for user {user_id}")

        return access_token, refresh_token, access_exp, refresh_exp

    # ==================== Fast Token Hashing (HMAC-SHA256) ====================

    def hash_token(self, token: str) -> str:
        """Hash token using HMAC-SHA256 for fast, deterministic lookup.

        This method creates a deterministic hash suitable for database
        lookups with unique indexes. The hash is:
        - Deterministic: same token always produces same hash
        - Fast: microseconds vs bcrypt's milliseconds
        - Secure: HMAC with secret key prevents forgery

        Performance comparison (per token):
        - bcrypt: ~100-300ms (intentionally slow for passwords)
        - HMAC-SHA256: ~1 microsecond

        For 100K requests/sec with 5 tokens per user:
        - bcrypt: Would need 50K-150K CPU cores just for verification
        - HMAC-SHA256: Can handle on single core

        Args:
            token: Plain refresh token string to hash.

        Returns:
            Hexadecimal string of HMAC-SHA256 hash (64 characters).

        Examples:
            >>> service = TokenService()
            >>> hash1 = service.hash_token("my-token-123")
            >>> hash2 = service.hash_token("my-token-123")
            >>> hash1 == hash2  # Deterministic
            True
            >>> len(hash1)
            64

        Performance:
            - Time complexity: O(1) - constant time for any token length
            - Typical execution: <1 microsecond
        """
        return hmac.new(
            self.secret_key_bytes, token.encode("utf-8"), hashlib.sha256
        ).hexdigest()

    def verify_token_hash(self, token: str, token_hash: str) -> bool:
        """Verify token matches the stored hash.

        This is a convenience method for explicit verification.
        Since HMAC-SHA256 is deterministic, this simply re-hashes
        and compares.

        Args:
            token: Plain refresh token string.
            token_hash: Stored hash to verify against.

        Returns:
            True if token matches hash, False otherwise.

        Examples:
            >>> service = TokenService()
            >>> token = "my-token-123"
            >>> hash_val = service.hash_token(token)
            >>> service.verify_token_hash(token, hash_val)
            True
            >>> service.verify_token_hash("wrong-token", hash_val)
            False

        Performance:
            - Same as hash_token: <1 microsecond
            - Uses constant-time comparison to prevent timing attacks
        """
        computed_hash = self.hash_token(token)
        # Use constant-time comparison to prevent timing attacks
        return hmac.compare_digest(computed_hash, token_hash)
