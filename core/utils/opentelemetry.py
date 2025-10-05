import logging

from opentelemetry import metrics, trace
from opentelemetry.exporter.otlp.proto.grpc._log_exporter import OTLPLogExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.sdk._logs import LoggerProvider, LoggingHandler
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from src.settings import settings

from core.constant import ALLOWED_PREFIXES


class AllowedPrefixFilter(logging.Filter):
    """
    Filter to only send logs from project modules to OpenTelemetry.
    Logs from external libraries (httpx, uvicorn, etc.) will not be sent to OTLP.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        """
        Check if log record should be sent to OpenTelemetry.

        Args:
            record: Log record to check

        Returns:
            True if logger name starts with allowed prefixes
        """
        return record.name.startswith(ALLOWED_PREFIXES)


def setup_opentelemetry():
    """
    Setup OpenTelemetry for logging, tracing with OTLP exporter.
    This adds OTLP logging handler to the existing root logger without removing other handlers.
    Uses service settings from the settings module, including OTLP endpoint configuration.
    """
    # Create resource with service information from settings
    try:
        resource = Resource.create(
            {
                "service.name": settings.service_name,
                "service.version": settings.version,
                "deployment.environment": settings.environment,
            }
        )

        # ========== TRACING SETUP ==========
        # Setup Trace Provider (for trace_id and span_id)
        trace_provider = TracerProvider(resource=resource)

        # Add OTLP exporter for traces
        trace_exporter = OTLPSpanExporter(
            endpoint=settings.opentelemetry.otlp_endpoint, insecure=True
        )
        trace_processor = BatchSpanProcessor(trace_exporter)
        trace_provider.add_span_processor(trace_processor)

        # Set as global tracer provider
        trace.set_tracer_provider(trace_provider)

        # ========== METRICS SETUP ==========
        # Setup Metric Reader and Exporter
        metric_exporter = OTLPMetricExporter(
            endpoint=settings.opentelemetry.otlp_endpoint, insecure=True
        )
        metric_reader = PeriodicExportingMetricReader(
            exporter=metric_exporter,
            export_interval_millis=60000,  # Export every 60 seconds
            export_timeout_millis=30000,  # Timeout after 30 seconds
        )

        # Setup Meter Provider
        meter_provider = MeterProvider(
            resource=resource, metric_readers=[metric_reader]
        )

        # Set as global meter provider
        metrics.set_meter_provider(meter_provider)

        # ========== LOGGING SETUP ==========
        # Setup Logger Provider
        logger_provider = LoggerProvider(resource=resource)

        # Add OTLP exporter for logs
        log_exporter = OTLPLogExporter(
            endpoint=settings.opentelemetry.otlp_endpoint, insecure=True
        )
        logger_provider.add_log_record_processor(BatchLogRecordProcessor(log_exporter))

        # Create logging handler for OpenTelemetry
        otel_handler = LoggingHandler(
            level=logging.NOTSET, logger_provider=logger_provider
        )
        otel_handler.addFilter(AllowedPrefixFilter())

        # Add OpenTelemetry handler to root logger (without removing existing handlers)
        root_logger = logging.getLogger()
        root_logger.addHandler(otel_handler)

        # ========== AUTO-INSTRUMENTATION ==========
        # Instrument httpx for automatic trace propagation
        HTTPXClientInstrumentor().instrument()
    except Exception as e:
        logging.getLogger(__name__).error(f"Failed to set up OpenTelemetry: {e!s}")


def instrument_fastapi(app):
    """
    Instrument FastAPI application with OpenTelemetry.

    This enables automatic collection of:
    - HTTP server spans (traces)
    - HTTP server metrics (request count, duration, etc.)

    Args:
        app: FastAPI application instance
    """
    try:
        FastAPIInstrumentor.instrument_app(app)
        logging.getLogger(__name__).info("FastAPI instrumentation enabled")
    except Exception as e:
        logging.getLogger(__name__).error(
            f"Failed to instrument FastAPI: {e}", exc_info=True
        )
