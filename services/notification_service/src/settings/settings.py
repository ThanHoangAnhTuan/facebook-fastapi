from pydantic import Field
from pydantic_settings import SettingsConfigDict

from core.config import BaseServiceSettings, OpenTelemetrySettings


class ServiceSettings(BaseServiceSettings):
    """Service-specific settings for the API Gateway"""

    opentelemetry: OpenTelemetrySettings = Field(default_factory=OpenTelemetrySettings)

    model_config = SettingsConfigDict(
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_nested_delimiter='__',
    )


# Global settings instance
__env_file = ServiceSettings.get_env_file_path(ServiceSettings.get_selected_env())
print(
    f"🔧 Loading settings from: {__env_file if __env_file else 'default settings / environment variables'}"
)
settings = ServiceSettings(_env_file=__env_file)
