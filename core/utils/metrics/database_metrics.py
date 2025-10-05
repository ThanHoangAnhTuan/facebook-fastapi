"""
Database metrics for tracking query performance and connection usage.

These metrics are used to monitor:
- Query execution time
- Transaction duration
- Connection pool usage
- Database errors
"""

import logging
import time
from contextlib import asynccontextmanager
from typing import Any

from opentelemetry import metrics, trace

logger = logging.getLogger(__name__)

# Get meter and tracer
meter = metrics.get_meter("database")
tracer = trace.get_tracer("database")

# ========== DATABASE QUERY METRICS ==========

db_query_duration_histogram = meter.create_histogram(
    name="db.query.duration",
    description="Duration of database queries in seconds",
    unit="s",
)

db_query_counter = meter.create_counter(
    name="db.queries.total",
    description="Total number of database queries",
    unit="1",
)

db_errors_counter = meter.create_counter(
    name="db.errors.total",
    description="Total number of database errors",
    unit="1",
)

# ========== DATABASE TRANSACTION METRICS ==========

db_transaction_duration_histogram = meter.create_histogram(
    name="db.transaction.duration",
    description="Duration of database transactions in seconds",
    unit="s",
)

db_transaction_counter = meter.create_counter(
    name="db.transactions.total",
    description="Total number of database transactions",
    unit="1",
)

# ========== CONNECTION POOL METRICS ==========

db_connections_active_counter = meter.create_up_down_counter(
    name="db.connections.active",
    description="Number of active database connections",
    unit="1",
)

db_connections_idle_gauge = meter.create_up_down_counter(
    name="db.connections.idle",
    description="Number of idle database connections",
    unit="1",
)


# ========== HELPER FUNCTIONS ==========


@asynccontextmanager
async def track_database_query(
    operation: str,
    table: str,
    query_type: str | None = None,
    attributes: dict[str, Any] | None = None,
):
    """
    Context manager to track database query metrics and create spans.

    Examples:
        # Track SELECT query
        async with track_database_query("SELECT", "users"):
            users = await db.query("SELECT * FROM users WHERE id = ?", user_id)

        # Track INSERT query
        async with track_database_query("INSERT", "orders"):
            await db.execute("INSERT INTO orders (...) VALUES (...)")

        # Track UPDATE with additional attributes
        async with track_database_query("UPDATE", "users", attributes={"user_id": 123}):
            await db.execute("UPDATE users SET status = ? WHERE id = ?", status, user_id)

    Args:
        operation: SQL operation (SELECT, INSERT, UPDATE, DELETE, etc.)
        table: Table name
        query_type: Optional query type (e.g., "simple", "complex", "join")
        attributes: Additional attributes to attach to metrics and span
    """
    base_attrs = {
        "db.operation": operation,
        "db.table": table,
    }
    if query_type:
        base_attrs["db.query_type"] = query_type
    if attributes:
        base_attrs.update(attributes)

    # Increment query counter
    db_query_counter.add(1, base_attrs)

    start_time = time.time()
    error_occurred = False
    error_type = None

    # Create span for distributed tracing
    with tracer.start_as_current_span("database_query") as span:
        span.set_attribute("db.system", "postgresql")  # or mysql, mongodb, etc.
        span.set_attribute("db.operation", operation)
        span.set_attribute("db.table", table)

        if attributes:
            for key, value in attributes.items():
                span.set_attribute(f"db.{key}", str(value))

        try:
            yield span
        except Exception as e:
            error_occurred = True
            error_type = type(e).__name__

            # Record error
            error_attrs = base_attrs.copy()
            error_attrs["error_type"] = error_type
            db_errors_counter.add(1, error_attrs)

            # Add error to span
            span.set_attribute("error", True)
            span.record_exception(e)

            logger.error(
                f"Database query failed ({operation} on {table}): {error_type}",
                exc_info=True,
            )
            raise
        finally:
            # Record duration
            duration = time.time() - start_time

            duration_attrs = base_attrs.copy()
            duration_attrs["status"] = "error" if error_occurred else "success"

            db_query_duration_histogram.record(duration, duration_attrs)

            # Add duration to span
            span.set_attribute("db.duration", duration)

            logger.debug(
                f"Database query {operation} on {table} completed in {duration:.3f}s "
                f"(status: {'error' if error_occurred else 'success'})"
            )


@asynccontextmanager
async def track_database_transaction(
    transaction_type: str = "default", attributes: dict[str, Any] | None = None
):
    """
    Context manager to track database transaction metrics.

    Examples:
        # Track simple transaction
        async with track_database_transaction():
            async with db.transaction():
                await db.execute("INSERT INTO orders ...")
                await db.execute("UPDATE inventory ...")

        # Track transaction with type
        async with track_database_transaction("order_processing"):
            async with db.transaction():
                order = await create_order(...)
                await update_inventory(...)
                await send_notification(...)

    Args:
        transaction_type: Type of transaction for grouping metrics
        attributes: Additional attributes to attach to metrics
    """
    base_attrs = {
        "db.transaction_type": transaction_type,
    }
    if attributes:
        base_attrs.update(attributes)

    # Increment transaction counter
    db_transaction_counter.add(1, base_attrs)

    start_time = time.time()
    success = False
    error_type = None

    # Create span for distributed tracing
    with tracer.start_as_current_span("database_transaction") as span:
        span.set_attribute("db.transaction_type", transaction_type)

        try:
            yield span
            success = True
        except Exception as e:
            error_type = type(e).__name__

            # Record error
            error_attrs = base_attrs.copy()
            error_attrs["error_type"] = error_type
            error_attrs["result"] = "rollback"
            db_errors_counter.add(1, error_attrs)

            # Add error to span
            span.set_attribute("error", True)
            span.set_attribute("db.transaction_result", "rollback")
            span.record_exception(e)

            logger.error(
                f"Database transaction ({transaction_type}) rolled back: {error_type}",
                exc_info=True,
            )
            raise
        finally:
            # Record duration
            duration = time.time() - start_time

            duration_attrs = base_attrs.copy()
            duration_attrs["result"] = "commit" if success else "rollback"

            db_transaction_duration_histogram.record(duration, duration_attrs)

            # Add duration to span
            span.set_attribute("db.transaction_duration", duration)
            span.set_attribute(
                "db.transaction_result", "commit" if success else "rollback"
            )

            logger.debug(
                f"Database transaction ({transaction_type}) completed in {duration:.3f}s "
                f"(result: {'commit' if success else 'rollback'})"
            )


def track_connection_acquired():
    """Track when a database connection is acquired from the pool."""
    db_connections_active_counter.add(1, {})
    logger.debug("Database connection acquired")


def track_connection_released():
    """Track when a database connection is released back to the pool."""
    db_connections_active_counter.add(-1, {})
    logger.debug("Database connection released")
