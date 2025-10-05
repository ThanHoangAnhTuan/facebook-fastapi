"""
Metrics utilities for observability.

This package provides helper functions and context managers for tracking metrics
across different components of the application.
"""

from .cache_metrics import (
    cache_hits_counter,
    cache_misses_counter,
    cache_operation_duration_histogram,
    cache_operations_counter,
    track_cache_hit,
    track_cache_miss,
    track_cache_operation,
)
from .database_metrics import (
    db_connections_active_counter,
    db_errors_counter,
    db_query_duration_histogram,
    db_transaction_duration_histogram,
    track_database_query,
    track_database_transaction,
)
from .gateway_metrics import (
    gateway_active_requests_counter,
    track_gateway_active_requests,
    track_upstream_request,
    upstream_duration_histogram,
    upstream_errors_counter,
    upstream_requests_counter,
)
from .service_metrics import (
    business_operation_duration_histogram,
    business_operations_counter,
    external_api_calls_counter,
    external_api_duration_histogram,
    track_business_operation,
    track_external_api_call,
)
from .system_metrics import (
    get_cpu_usage,
    get_memory_usage,
    process_cpu_gauge,
    process_memory_gauge,
    setup_system_metrics,
)

__all__ = [
    "business_operation_duration_histogram",
    "business_operations_counter",
    "cache_hits_counter",
    "cache_misses_counter",
    "cache_operation_duration_histogram",
    "cache_operations_counter",
    "db_connections_active_counter",
    "db_errors_counter",
    "db_query_duration_histogram",
    "db_transaction_duration_histogram",
    "external_api_calls_counter",
    "external_api_duration_histogram",
    "gateway_active_requests_counter",
    "get_cpu_usage",
    "get_memory_usage",
    "process_cpu_gauge",
    "process_memory_gauge",
    "setup_system_metrics",
    "track_business_operation",
    "track_cache_hit",
    "track_cache_miss",
    "track_cache_operation",
    "track_database_query",
    "track_database_transaction",
    "track_external_api_call",
    "track_gateway_active_requests",
    "track_upstream_request",
    "upstream_duration_histogram",
    "upstream_errors_counter",
    "upstream_requests_counter",
]
