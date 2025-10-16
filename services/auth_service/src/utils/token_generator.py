"""Utility functions for generating secure random tokens."""

import secrets
import string

# Security token validation constants
MIN_TOKEN_LENGTH = 16  # Minimum secure token length in characters
MIN_CODE_LENGTH = 4  # Minimum verification code length in digits


def generate_secure_token(length: int = 32) -> str:
    """Generate a cryptographically secure random token.

    Uses secrets module for cryptographically strong random generation
    suitable for security-sensitive applications like password reset
    and email verification tokens.

    Input:
    - length (int): Length of token to generate (default: 32)

    Output:
    - str: Secure random token containing alphanumeric characters

    Exceptions:
    - ValueError: If length is less than MIN_TOKEN_LENGTH
    """
    if length < MIN_TOKEN_LENGTH:
        raise ValueError(f"Token length must be at least {MIN_TOKEN_LENGTH} characters")

    # Use alphanumeric characters (a-z, A-Z, 0-9)
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def generate_numeric_code(length: int = 6) -> str:
    """Generate a numeric verification code.

    Useful for SMS/phone verification codes.

    Input:
    - length (int): Length of code to generate (default: 6)

    Output:
    - str: Numeric code as string

    Exceptions:
    - ValueError: If length is less than MIN_CODE_LENGTH
    """
    if length < MIN_CODE_LENGTH:
        raise ValueError(f"Code length must be at least {MIN_CODE_LENGTH} digits")

    # Generate random number with specified length
    # Using secrets for cryptographic strength
    return ''.join(secrets.choice(string.digits) for _ in range(length))


def generate_verification_token() -> str:
    """Generate a token for email verification (64 characters).

    Output:
    - str: 64-character verification token

    Exceptions:
    - None
    """
    return generate_secure_token(64)


def generate_reset_token() -> str:
    """Generate a token for password reset (64 characters).

    Output:
    - str: 64-character reset token

    Exceptions:
    - None
    """
    return generate_secure_token(64)
