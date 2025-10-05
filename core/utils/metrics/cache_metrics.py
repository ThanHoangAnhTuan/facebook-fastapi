"""
Cache metrics for tracking cache performance (Redis, Memcached, etc.).

These metrics are used to monitor:
- Cache hit/miss rates
- Cache operation duration
- Cache size and memory usage
"""

import asyncio
import logging
import time
from contextlib import asynccontextmanager
from typing import Any, Literal

from opentelemetry import metrics

logger = logging.getLogger(__name__)

# Get meter for cache metrics
meter = metrics.get_meter("cache")

# ========== CACHE OPERATION METRICS ==========

cache_operations_counter = meter.create_counter(
    name="cache.operations.total",
    description="Total number of cache operations",
    unit="1",
)

cache_operation_duration_histogram = meter.create_histogram(
    name="cache.operation.duration",
    description="Duration of cache operations in seconds",
    unit="s",
)

# ========== CACHE HIT/MISS METRICS ==========

cache_hits_counter = meter.create_counter(
    name="cache.hits.total",
    description="Total number of cache hits",
    unit="1",
)

cache_misses_counter = meter.create_counter(
    name="cache.misses.total",
    description="Total number of cache misses",
    unit="1",
)

# ========== CACHE ERROR METRICS ==========

cache_errors_counter = meter.create_counter(
    name="cache.errors.total",
    description="Total number of cache errors",
    unit="1",
)

# ========== CACHE SIZE METRICS ==========
# Note: These should be set up with observable gauges
# See setup_cache_size_metrics() function below


# ========== HELPER FUNCTIONS ==========


@asynccontextmanager
async def track_cache_operation(
    operation: Literal["get", "set", "delete", "exists", "expire"],
    cache_type: str = "default",
    key_pattern: str | None = None,
    attributes: dict[str, Any] | None = None,
):
    """
    Context manager to track cache operation metrics.

    Examples:
        # Track cache get
        async with track_cache_operation("get", "user_cache", "user:*"):
            value = await redis.get(f"user:{user_id}")

        # Track cache set
        async with track_cache_operation("set", "session_cache"):
            await redis.set(f"session:{session_id}", session_data, ex=3600)

        # Track cache delete
        async with track_cache_operation("delete", "user_cache"):
            await redis.delete(f"user:{user_id}")

    Args:
        operation: Cache operation type
        cache_type: Type/name of cache (e.g., "user_cache", "session_cache")
        key_pattern: Optional key pattern for grouping (e.g., "user:*", "session:*")
        attributes: Additional attributes to attach to metrics
    """
    base_attrs = {
        "cache.operation": operation,
        "cache.type": cache_type,
    }
    if key_pattern:
        base_attrs["cache.key_pattern"] = key_pattern
    if attributes:
        base_attrs.update(attributes)

    # Increment operation counter
    cache_operations_counter.add(1, base_attrs)

    start_time = time.time()
    error_occurred = False
    error_type = None

    try:
        yield
    except Exception as e:
        error_occurred = True
        error_type = type(e).__name__

        # Record error
        error_attrs = base_attrs.copy()
        error_attrs["error_type"] = error_type
        cache_errors_counter.add(1, error_attrs)

        logger.error(
            f"Cache operation {operation} on {cache_type} failed: {error_type}",
            exc_info=True,
        )
        raise
    finally:
        # Record duration
        duration = time.time() - start_time

        duration_attrs = base_attrs.copy()
        duration_attrs["status"] = "error" if error_occurred else "success"

        cache_operation_duration_histogram.record(duration, duration_attrs)

        logger.debug(
            f"Cache operation {operation} on {cache_type} completed in {duration:.3f}s "
            f"(status: {'error' if error_occurred else 'success'})"
        )


def track_cache_hit(
    cache_type: str = "default",
    key_pattern: str | None = None,
    attributes: dict[str, Any] | None = None,
):
    """
    Track a cache hit.

    Example:
        value = await redis.get(cache_key)
        if value is not None:
            track_cache_hit("user_cache", "user:*")
            return value
        else:
            track_cache_miss("user_cache", "user:*")
            # Fetch from database

    Args:
        cache_type: Type/name of cache
        key_pattern: Optional key pattern
        attributes: Additional attributes
    """
    attrs = {
        "cache.type": cache_type,
        "cache.result": "hit",
    }
    if key_pattern:
        attrs["cache.key_pattern"] = key_pattern
    if attributes:
        attrs.update(attributes)

    cache_hits_counter.add(1, attrs)
    logger.debug(f"Cache hit on {cache_type}")


def track_cache_miss(
    cache_type: str = "default",
    key_pattern: str | None = None,
    attributes: dict[str, Any] | None = None,
):
    """
    Track a cache miss.

    Example:
        value = await redis.get(cache_key)
        if value is not None:
            track_cache_hit("user_cache", "user:*")
            return value
        else:
            track_cache_miss("user_cache", "user:*")
            # Fetch from database

    Args:
        cache_type: Type/name of cache
        key_pattern: Optional key pattern
        attributes: Additional attributes
    """
    attrs = {
        "cache.type": cache_type,
        "cache.result": "miss",
    }
    if key_pattern:
        attrs["cache.key_pattern"] = key_pattern
    if attributes:
        attrs.update(attributes)

    cache_misses_counter.add(1, attrs)
    logger.debug(f"Cache miss on {cache_type}")


def calculate_cache_hit_rate(cache_type: str = "default") -> float:
    """
    Calculate cache hit rate (for logging/monitoring purposes).

    Note: This is a helper function. Actual hit rate should be calculated
    in your monitoring system (Prometheus, Grafana) using:

    hit_rate = cache_hits_total / (cache_hits_total + cache_misses_total)

    Args:
        cache_type: Type/name of cache

    Returns:
        Hit rate as percentage (0-100)
    """
    # This is just a placeholder - actual calculation happens in Prometheus
    # Example Prometheus query:
    # rate(cache_hits_total[5m]) / (rate(cache_hits_total[5m]) + rate(cache_misses_total[5m])) * 100
    pass


def setup_cache_size_metrics(get_cache_size_func):
    """
    Setup observable gauge for cache size.

    Example:
        async def get_redis_size():
            info = await redis.info("memory")
            return info.get("used_memory", 0)

        setup_cache_size_metrics(get_redis_size)

    Args:
        get_cache_size_func: Async function that returns cache size in bytes
    """

    def cache_size_callback(options):
        """Callback for observable gauge"""
        try:
            # Get cache size
            size = asyncio.run(get_cache_size_func())
            yield metrics.Observation(size, {"cache.type": "default"})
        except Exception as e:
            logger.error(f"Failed to get cache size: {e}")
            yield metrics.Observation(0, {"cache.type": "default"})

    cache_size_gauge = meter.create_observable_gauge(
        name="cache.size.bytes",
        callbacks=[cache_size_callback],
        description="Current cache size in bytes",
        unit="bytes",
    )

    return cache_size_gauge
