from pydantic import Field
from pydantic_settings import BaseSettings


class SecuritySettings(BaseSettings):
    """
    Security configuration settings.

    These settings control security features like trusted proxies for
    IP address validation, CORS, and other security-related configurations.

    Attributes:
        trusted_proxies: List of trusted proxy IP addresses (load balancers, reverse proxies)
        enable_cors: Whether to enable CORS middleware
        cors_origins: List of allowed CORS origins
    """

    trusted_proxies: list[str] = Field(
        default_factory=list,
        description="List of trusted proxy IP addresses (e.g., load balancer IPs)",
    )

    enable_cors: bool = Field(
        default=True,
        description="Enable CORS middleware",
    )

    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000"],
        description="List of allowed CORS origins",
    )

    cors_allow_credentials: bool = Field(
        default=True,
        description="Allow credentials in CORS requests",
    )

    cors_allow_methods: list[str] = Field(
        default_factory=lambda: ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
        description="Allowed HTTP methods for CORS",
    )

    cors_allow_headers: list[str] = Field(
        default_factory=lambda: ["*"],
        description="Allowed headers for CORS",
    )
