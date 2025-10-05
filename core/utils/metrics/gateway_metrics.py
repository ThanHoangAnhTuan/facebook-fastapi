"""
Gateway-specific metrics for tracking upstream service calls and gateway operations.

These metrics are used in API Gateway to monitor:
- Requests to upstream services
- Upstream service latency
- Upstream service errors
- Circuit breaker states
- Rate limiting
"""

import logging
import time
from contextlib import asynccontextmanager
from typing import Any

from opentelemetry import metrics

logger = logging.getLogger(__name__)

# Get meter for gateway metrics
meter = metrics.get_meter("gateway")

# ========== UPSTREAM SERVICE METRICS ==========

upstream_requests_counter = meter.create_counter(
    name="gateway.upstream.requests.total",
    description="Total number of requests sent to upstream services",
    unit="1",
)

upstream_duration_histogram = meter.create_histogram(
    name="gateway.upstream.duration",
    description="Duration of requests to upstream services in seconds",
    unit="s",
)

upstream_errors_counter = meter.create_counter(
    name="gateway.upstream.errors.total",
    description="Total number of errors from upstream services",
    unit="1",
)

gateway_active_requests_counter = meter.create_up_down_counter(
    name="gateway.active_requests",
    description="Number of requests currently being processed by gateway",
    unit="1",
)

# ========== RATE LIMITING METRICS ==========

rate_limit_exceeded_counter = meter.create_counter(
    name="gateway.rate_limit.exceeded",
    description="Number of requests blocked by rate limiting",
    unit="1",
)

# ========== CIRCUIT BREAKER METRICS ==========

circuit_breaker_state_counter = meter.create_counter(
    name="gateway.circuit_breaker.state_changes",
    description="Circuit breaker state changes",
    unit="1",
)


# ========== HELPER FUNCTIONS ==========


@asynccontextmanager
async def track_upstream_request(
    service_name: str,
    endpoint: str,
    method: str = "GET",
    attributes: dict[str, Any] | None = None,
):
    """
    Context manager to automatically track upstream service request metrics.

    This tracks:
    - Request count
    - Request duration
    - Errors

    Usage:
        async with track_upstream_request("auth_service", "/verify", "GET"):
            response = await client.get(auth_service_url)

    Args:
        service_name: Name of the upstream service (e.g., "auth_service")
        endpoint: Endpoint being called (e.g., "/verify")
        method: HTTP method (e.g., "GET", "POST")
        attributes: Additional attributes to attach to metrics
    """
    base_attrs = {
        "upstream_service": service_name,
        "endpoint": endpoint,
        "method": method,
    }
    if attributes:
        base_attrs.update(attributes)

    # Increment request counter
    upstream_requests_counter.add(1, base_attrs)

    start_time = time.time()
    error_occurred = False
    error_type = None
    status_code = None

    try:
        yield
    except Exception as e:
        error_occurred = True
        error_type = type(e).__name__

        # Record error
        error_attrs = base_attrs.copy()
        error_attrs["error_type"] = error_type
        upstream_errors_counter.add(1, error_attrs)

        logger.error(
            f"Upstream request to {service_name}{endpoint} failed: {error_type}",
            exc_info=True,
        )
        raise
    finally:
        # Record duration
        duration = time.time() - start_time

        duration_attrs = base_attrs.copy()
        duration_attrs["status"] = "error" if error_occurred else "success"
        if status_code:
            duration_attrs["status_code"] = str(status_code)

        upstream_duration_histogram.record(duration, duration_attrs)

        logger.debug(
            f"Upstream request to {service_name}{endpoint} completed in {duration:.3f}s "
            f"(status: {'error' if error_occurred else 'success'})"
        )


class TrackGatewayActiveRequests:
    """
    Context manager to track active requests in gateway.

    Usage:
        with TrackGatewayActiveRequests("/api/users"):
            # Process request
            result = await process_request()
    """

    def __init__(self, endpoint: str, attributes: dict[str, Any] | None = None):
        self.attrs = {"endpoint": endpoint}
        if attributes:
            self.attrs.update(attributes)

    def __enter__(self):
        gateway_active_requests_counter.add(1, self.attrs)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        gateway_active_requests_counter.add(-1, self.attrs)
        return False


# Backwards compatibility alias
track_gateway_active_requests = TrackGatewayActiveRequests


def track_rate_limit_exceeded(
    client_id: str, endpoint: str, limit_type: str = "requests_per_minute"
):
    """
    Track rate limit exceeded event.

    Args:
        client_id: Client identifier
        endpoint: Endpoint that was rate limited
        limit_type: Type of rate limit (e.g., "requests_per_minute", "requests_per_hour")
    """
    rate_limit_exceeded_counter.add(
        1,
        {
            "client_id": client_id,
            "endpoint": endpoint,
            "limit_type": limit_type,
        },
    )

    logger.warning(
        f"Rate limit exceeded for client {client_id} on {endpoint} ({limit_type})"
    )


def track_circuit_breaker_state_change(
    service_name: str, old_state: str, new_state: str
):
    """
    Track circuit breaker state change.

    Args:
        service_name: Name of the upstream service
        old_state: Previous state (e.g., "closed", "open", "half_open")
        new_state: New state
    """
    circuit_breaker_state_counter.add(
        1,
        {
            "upstream_service": service_name,
            "old_state": old_state,
            "new_state": new_state,
        },
    )

    logger.warning(
        f"Circuit breaker for {service_name} changed: {old_state} -> {new_state}"
    )
