"""
OpenTelemetry Configuration

Configuration for OpenTelemetry observability including OTLP endpoint settings.
"""

from pydantic import BaseModel, Field


class OpenTelemetrySettings(BaseModel):
    """OpenTelemetry configuration settings"""

    otlp_endpoint: str = Field(
        default="http://localhost:4317",
        description="OTLP collector endpoint for logs and traces",
    )

    enable_opentelemetry: bool = Field(
        default=False,
        description="Enable OpenTelemetry instrumentation",
    )
