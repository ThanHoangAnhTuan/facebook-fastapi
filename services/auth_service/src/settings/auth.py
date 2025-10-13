from pydantic import Field
from pydantic_settings import BaseSettings


class AuthSettings(BaseSettings):
    """
    Authentication configuration settings.

    These settings control JWT token behavior including secret keys,
    algorithms, and expiration times. Values can be overridden via
    environment variables.

    Attributes:
        jwt_secret_key: Secret key for JWT token signing (load from env in production)
        jwt_algorithm: Algorithm used for JWT encoding/decoding
        access_token_expire_minutes: Access token expiration time in minutes
        refresh_token_expire_days: Refresh token expiration time in days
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
        default=30,
        description="Access token expiration time in minutes",
    )

    refresh_token_expire_days: int = Field(
        default=7,
        description="Refresh token expiration time in days",
    )
