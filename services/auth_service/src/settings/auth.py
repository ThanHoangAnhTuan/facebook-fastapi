from pydantic import Field
from pydantic_settings import BaseSettings


class AuthSettings(BaseSettings):
    """
    Authentication configuration settings.

    These settings control JWT token behavior including secret keys,
    algorithms, expiration times, and frontend URLs for email links.
    Values can be overridden via environment variables.

    Attributes:
        jwt_secret_key: Secret key for JWT token signing (load from env in production)
        jwt_algorithm: Algorithm used for JWT encoding/decoding
        access_token_expire_minutes: Access token expiration time in minutes
        refresh_token_expire_days: Refresh token expiration time in days
        password_reset_url: Frontend URL for password reset page
        email_verification_url: Frontend URL for email verification page
    """

    jwt_secret_key: str = Field(
        default="your-secret-key-change-this-in-production",
        description="Secret key for JWT token signing - MUST be changed in production",
    )

    jwt_algorithm: str = Field(
        default="HS256",
        description="JWT encoding algorithm",
    )

    access_token_expire_minutes: int = Field(
        default=15,
        description="Access token expiration time in minutes",
    )

    refresh_token_expire_days: int = Field(
        default=7,
        description="Refresh token expiration time in days",
    )

    password_reset_url: str = Field(
        default="http://localhost:3000/reset-password",
        description="Frontend URL for password reset page (with placeholder for token)",
    )

    email_verification_url: str = Field(
        default="http://localhost:3000/verify-email",
        description="Frontend URL for email verification page (with placeholder for token)",
    )
