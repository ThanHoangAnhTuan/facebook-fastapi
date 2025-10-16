from pydantic import Field
from pydantic_settings import SettingsConfigDict

from core.config import (
    BaseServiceSettings,
    OpenTelemetrySettings,
)

from .auth import AuthSettings
from .database import DatabaseSettings
from .redis import RedisSettings
from .security import SecuritySettings


class ServiceSettings(BaseServiceSettings):
    """Service-specific settings for the Auth Service"""

    opentelemetry: OpenTelemetrySettings = Field(default_factory=OpenTelemetrySettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    auth: AuthSettings = Field(default_factory=AuthSettings)
    security: SecuritySettings = Field(default_factory=SecuritySettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)

    model_config = SettingsConfigDict(
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_nested_delimiter='__',
    )


# Global settings instance
__env_file = ServiceSettings.get_env_file_path(ServiceSettings.get_selected_env())
settings = ServiceSettings(_env_file=__env_file)
