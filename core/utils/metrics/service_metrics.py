"""
Common service metrics for tracking business operations and external API calls.

These metrics are used across all microservices to monitor:
- Business logic operations (logins, orders, registrations, etc.)
- External API calls (Stripe, SendGrid, AWS, etc.)
- Service-specific operations
"""

import logging
import time
from contextlib import asynccontextmanager
from typing import Any

from opentelemetry import metrics

logger = logging.getLogger(__name__)

# Get meter for service metrics
meter = metrics.get_meter("service")

# ========== BUSINESS OPERATIONS METRICS ==========

business_operations_counter = meter.create_counter(
    name="service.business_operations.total",
    description="Total number of business operations",
    unit="1",
)

business_operation_duration_histogram = meter.create_histogram(
    name="service.business_operation.duration",
    description="Duration of business operations in seconds",
    unit="s",
)

business_operation_errors_counter = meter.create_counter(
    name="service.business_operations.errors.total",
    description="Total number of business operation errors",
    unit="1",
)

# ========== EXTERNAL API METRICS ==========

external_api_calls_counter = meter.create_counter(
    name="service.external_api.calls.total",
    description="Total number of external API calls",
    unit="1",
)

external_api_duration_histogram = meter.create_histogram(
    name="service.external_api.duration",
    description="Duration of external API calls in seconds",
    unit="s",
)

external_api_errors_counter = meter.create_counter(
    name="service.external_api.errors.total",
    description="Total number of external API errors",
    unit="1",
)


# ========== HELPER FUNCTIONS ==========


@asynccontextmanager
async def track_business_operation(
    operation_name: str,
    operation_type: str,
    attributes: dict[str, Any] | None = None,
):
    """
    Context manager to track business operation metrics.

    Examples:
        # Track login
        async with track_business_operation("user_login", "authentication"):
            result = await authenticate_user(username, password)

        # Track order creation
        async with track_business_operation("create_order", "order_processing"):
            order = await create_order(order_data)

        # Track registration
        async with track_business_operation("user_registration", "user_management"):
            user = await register_user(user_data)

    Args:
        operation_name: Name of the operation (e.g., "user_login", "create_order")
        operation_type: Type/category (e.g., "authentication", "order_processing")
        attributes: Additional attributes to attach to metrics
    """
    base_attrs = {
        "operation": operation_name,
        "operation_type": operation_type,
    }
    if attributes:
        base_attrs.update(attributes)

    # Increment operation counter
    business_operations_counter.add(1, base_attrs)

    start_time = time.time()
    success = False
    error_type = None

    try:
        yield
        success = True
    except Exception as e:
        error_type = type(e).__name__

        # Record error
        error_attrs = base_attrs.copy()
        error_attrs["error_type"] = error_type
        business_operation_errors_counter.add(1, error_attrs)

        logger.error(
            f"Business operation {operation_name} failed: {error_type}", exc_info=True
        )
        raise
    finally:
        # Record duration
        duration = time.time() - start_time

        duration_attrs = base_attrs.copy()
        duration_attrs["status"] = "success" if success else "error"

        business_operation_duration_histogram.record(duration, duration_attrs)

        logger.debug(
            f"Business operation {operation_name} completed in {duration:.3f}s "
            f"(status: {'success' if success else 'error'})"
        )


@asynccontextmanager
async def track_external_api_call(
    provider: str,
    operation: str,
    endpoint: str | None = None,
    attributes: dict[str, Any] | None = None,
):
    """
    Context manager to track external API call metrics.

    Examples:
        # Track Stripe payment
        async with track_external_api_call("stripe", "create_payment"):
            payment = await stripe.PaymentIntent.create(...)

        # Track SendGrid email
        async with track_external_api_call("sendgrid", "send_email"):
            response = await sendgrid.send(email)

        # Track AWS S3 upload
        async with track_external_api_call("aws_s3", "upload_file", "/bucket/file"):
            await s3_client.upload_file(...)

    Args:
        provider: Provider name (e.g., "stripe", "sendgrid", "aws_s3")
        operation: Operation name (e.g., "create_payment", "send_email")
        endpoint: Optional endpoint path
        attributes: Additional attributes to attach to metrics
    """
    base_attrs = {
        "provider": provider,
        "operation": operation,
    }
    if endpoint:
        base_attrs["endpoint"] = endpoint
    if attributes:
        base_attrs.update(attributes)

    # Increment API call counter
    external_api_calls_counter.add(1, base_attrs)

    start_time = time.time()
    success = False
    error_type = None

    try:
        yield
        success = True
    except Exception as e:
        error_type = type(e).__name__

        # Record error
        error_attrs = base_attrs.copy()
        error_attrs["error_type"] = error_type
        external_api_errors_counter.add(1, error_attrs)

        logger.error(
            f"External API call to {provider} ({operation}) failed: {error_type}",
            exc_info=True,
        )
        raise
    finally:
        # Record duration
        duration = time.time() - start_time

        duration_attrs = base_attrs.copy()
        duration_attrs["status"] = "success" if success else "error"

        external_api_duration_histogram.record(duration, duration_attrs)

        logger.debug(
            f"External API call to {provider} ({operation}) completed in {duration:.3f}s "
            f"(status: {'success' if success else 'error'})"
        )
