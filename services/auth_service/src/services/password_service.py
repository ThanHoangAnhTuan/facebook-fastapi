"""
Password hashing and verification service.

This module provides secure password hashing and verification using
passlib with bcrypt algorithm.
"""

from passlib.context import CryptContext

# Configure password context with bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class PasswordService:
    """
    Service for password hashing and verification.

    This class provides methods for securely hashing passwords and verifying
    password hashes using bcrypt algorithm.
    """

    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hash a plain-text password using bcrypt.

        Input:
        - password (str): Plain-text password to hash

        Output:
        - str: Bcrypt hashed password

        Exceptions:
        - ValueError: If password is empty or None
        """
        if not password:
            raise ValueError("Password cannot be empty")
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """
        Verify a plain-text password against a hashed password.

        Input:
        - plain_password (str): Plain-text password to verify
        - hashed_password (str): Hashed password to compare against

        Output:
        - bool: True if password matches, False otherwise

        Exceptions:
        - ValueError: If passwords are empty or None
        """
        if not plain_password or not hashed_password:
            raise ValueError("Password and hash cannot be empty")
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def is_hash_valid(hashed_password: str) -> bool:
        """
        Check if a password hash is valid and uses current algorithm.

        Input:
        - hashed_password (str): Hashed password to check

        Output:
        - bool: True if hash is valid and current, False otherwise

        Exceptions:
        - None
        """
        try:
            return not pwd_context.needs_update(hashed_password)
        except Exception:
            return False
