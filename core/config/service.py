import os

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class BaseServiceSettings(BaseSettings):
    """Base service configuration that all services should inherit from"""

    # Service metadata
    title: str = Field(default="My Service", description="Service title")
    service_name: str = Field(default="my-service", description="Service name")
    description: str = Field(
        default="This is my service", description="Service description"
    )
    version: str = Field(default="1.0.0", description="Service version")
    environment: str = Field(
        default="development",
        description="Environment (development, staging, production)",
    )

    # Server settings
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    reload: bool = Field(default=True, description="Auto reload on code changes")
    log_level: str = Field(default="info", description="Log level")

    # Debug settings
    debug: bool = Field(default=False, description="Enable debug mode")

    # API settings
    docs_url: str | None = Field(default="/docs", description="OpenAPI docs URL")
    redoc_url: str | None = Field(default="/redoc", description="ReDoc URL")
    openapi_url: str | None = Field(
        default="/openapi.json", description="OpenAPI JSON URL"
    )

    @field_validator("docs_url", "redoc_url", "openapi_url", mode="before")
    @classmethod
    def handle_none(cls, value):
        """
        Convert string representations of None to actual None values.

        Args:
            value: Field value to validate

        Returns:
            None if value is 'none', 'null', or empty string, otherwise the original value
        """
        if isinstance(value, str) and value.lower() in ('none', 'null', ''):
            return None
        return value

    @classmethod
    def get_selected_env(cls) -> str:
        """
        Get the environment file name to use.

        Returns:
            Environment file name (default: .env)
        """
        env_name = ".env"
        return env_name

    @classmethod
    def get_env_file_path(cls, env_name: str) -> str:
        """
        Get the full path to the environment file.

        Args:
            env_name: Name of the environment file

        Returns:
            Full path to environment file, or empty string if not found
        """
        env_file = os.path.join(os.getcwd(), "src/envs", env_name)
        if not os.path.exists(env_file):
            print(
                f"⚠️  Warning: .env file not found at {env_file}. Using default settings or environment variables."
            )
            return ""
        return env_file
