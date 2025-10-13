import logging
from datetime import datetime, timedelta
from typing import Any
from uuid import UUID

import jwt

from core.utils import get_current_utc_datetime
from src.schemas import TokenPayload
from src.settings import settings

logger = logging.getLogger(__name__)


class JWTService:
    """Service for JWT token operations.

    This class provides methods for creating and validating JWT tokens
    used for user authentication and authorization.
    """

    def __init__(self):
        """Initialize JWT service with authentication settings."""
        self.secret_key = settings.auth.jwt_secret_key
        self.algorithm = settings.auth.jwt_algorithm
        self.access_token_expire_minutes = settings.auth.access_token_expire_minutes
        self.refresh_token_expire_days = settings.auth.refresh_token_expire_days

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
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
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
