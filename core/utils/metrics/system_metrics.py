"""
System/infrastructure metrics for tracking resource usage.

These metrics are used to monitor:
- Memory usage
- CPU usage
- Thread count
- File descriptors
- Garbage collection
"""

import gc
import logging
import os

import psutil
from opentelemetry import metrics

logger = logging.getLogger(__name__)

# Get meter for system metrics
meter = metrics.get_meter("system")

# ========== PROCESS METRICS ==========


class _Gauges:
    """Container for gauge references to avoid global statement warnings."""

    process_memory_gauge = None
    process_cpu_gauge = None
    process_threads_gauge = None
    process_open_fds_gauge = None
    gc_collections_gauge = None
    disk_usage_gauge = None
    network_io_gauge = None


_gauges = _Gauges()


# ========== HELPER FUNCTIONS ==========


def get_memory_usage(options=None) -> list[metrics.Observation]:
    """
    Get current memory usage of the process.

    Returns:
        List of Observation objects with memory metrics
    """
    try:
        process = psutil.Process()
        memory_info = process.memory_info()

        # RSS (Resident Set Size) - actual physical memory used
        rss_bytes = memory_info.rss

        # VMS (Virtual Memory Size) - total virtual memory
        vms_bytes = memory_info.vms

        yield metrics.Observation(rss_bytes, {"memory.type": "rss", "unit": "bytes"})

        yield metrics.Observation(vms_bytes, {"memory.type": "vms", "unit": "bytes"})

    except Exception as e:
        logger.error(f"Failed to get memory usage: {e}")
        yield metrics.Observation(0, {"memory.type": "rss"})


def get_cpu_usage(options=None) -> list[metrics.Observation]:
    """
    Get current CPU usage of the process.

    Returns:
        List of Observation objects with CPU metrics
    """
    try:
        process = psutil.Process()

        # CPU percent (0-100 per core, so can exceed 100 on multi-core)
        cpu_percent = process.cpu_percent(interval=0.1)

        yield metrics.Observation(
            cpu_percent, {"cpu.type": "percent", "unit": "percent"}
        )

    except Exception as e:
        logger.error(f"Failed to get CPU usage: {e}")
        yield metrics.Observation(0, {"cpu.type": "percent"})


def get_thread_count(options=None) -> list[metrics.Observation]:
    """
    Get current thread count of the process.

    Returns:
        List of Observation objects with thread count
    """
    try:
        process = psutil.Process()
        num_threads = process.num_threads()

        yield metrics.Observation(num_threads, {})

    except Exception as e:
        logger.error(f"Failed to get thread count: {e}")
        yield metrics.Observation(0, {})


def get_open_fds(options=None) -> list[metrics.Observation]:
    """
    Get number of open file descriptors (Unix-like systems only).

    Returns:
        List of Observation objects with file descriptor count
    """
    try:
        process = psutil.Process()

        # num_fds() only available on Unix-like systems
        if hasattr(process, 'num_fds'):
            num_fds = process.num_fds()
            yield metrics.Observation(num_fds, {})
        # Windows doesn't have file descriptors
        # Use num_handles() instead
        elif hasattr(process, 'num_handles'):
            num_handles = process.num_handles()
            yield metrics.Observation(num_handles, {"type": "handles"})
        else:
            yield metrics.Observation(0, {})

    except Exception as e:
        logger.error(f"Failed to get open file descriptors: {e}")
        yield metrics.Observation(0, {})


def get_gc_stats(options=None) -> list[metrics.Observation]:
    """
    Get Python garbage collection statistics.

    Returns:
        List of Observation objects with GC metrics
    """
    try:
        # Get GC stats for each generation
        stats = gc.get_stats()

        for generation, stat in enumerate(stats):
            collections = stat.get('collections', 0)

            yield metrics.Observation(
                collections, {"gc.generation": str(generation), "type": "collections"}
            )

    except Exception as e:
        logger.error(f"Failed to get GC stats: {e}")
        yield metrics.Observation(0, {"gc.generation": "0"})


def get_disk_usage(options=None) -> list[metrics.Observation]:
    """
    Get disk usage statistics.

    Returns:
        List of Observation objects with disk metrics
    """
    try:
        disk = psutil.disk_usage('/')

        yield metrics.Observation(disk.total, {"disk.type": "total", "unit": "bytes"})

        yield metrics.Observation(disk.used, {"disk.type": "used", "unit": "bytes"})

        yield metrics.Observation(
            disk.percent, {"disk.type": "percent", "unit": "percent"}
        )

    except Exception as e:
        logger.error(f"Failed to get disk usage: {e}")
        yield metrics.Observation(0, {"disk.type": "total"})


def get_network_io(options=None) -> list[metrics.Observation]:
    """
    Get network I/O statistics.

    Returns:
        List of Observation objects with network metrics
    """
    try:
        net_io = psutil.net_io_counters()

        yield metrics.Observation(
            net_io.bytes_sent, {"network.direction": "sent", "unit": "bytes"}
        )

        yield metrics.Observation(
            net_io.bytes_recv, {"network.direction": "received", "unit": "bytes"}
        )

        yield metrics.Observation(
            net_io.packets_sent, {"network.direction": "sent", "unit": "packets"}
        )

        yield metrics.Observation(
            net_io.packets_recv, {"network.direction": "received", "unit": "packets"}
        )

    except Exception as e:
        logger.error(f"Failed to get network I/O: {e}")
        yield metrics.Observation(0, {"network.direction": "sent"})


# ========== SETUP FUNCTION ==========


def setup_system_metrics():
    """
    Setup all system metrics with observable gauges.

    This should be called once during application startup,
    after OpenTelemetry has been initialized.

    Example:
        # In main.py
        if settings.opentelemetry.enable_opentelemetry:
            setup_opentelemetry()
            setup_system_metrics()  # ← Call this
    """
    try:
        # Memory usage gauge
        _gauges.process_memory_gauge = meter.create_observable_gauge(
            name="process.memory.usage",
            callbacks=[get_memory_usage],
            description="Process memory usage in bytes",
            unit="bytes",
        )

        # CPU usage gauge
        _gauges.process_cpu_gauge = meter.create_observable_gauge(
            name="process.cpu.usage",
            callbacks=[get_cpu_usage],
            description="Process CPU usage percentage",
            unit="percent",
        )

        # Thread count gauge
        _gauges.process_threads_gauge = meter.create_observable_gauge(
            name="process.threads.total",
            callbacks=[get_thread_count],
            description="Number of threads in the process",
            unit="1",
        )

        # Open file descriptors gauge
        _gauges.process_open_fds_gauge = meter.create_observable_gauge(
            name="process.open_fds",
            callbacks=[get_open_fds],
            description="Number of open file descriptors",
            unit="1",
        )

        # Garbage collection gauge
        _gauges.gc_collections_gauge = meter.create_observable_gauge(
            name="gc.collections.total",
            callbacks=[get_gc_stats],
            description="Number of garbage collection cycles",
            unit="1",
        )

        # Disk usage gauge
        _gauges.disk_usage_gauge = meter.create_observable_gauge(
            name="disk.usage",
            callbacks=[get_disk_usage],
            description="Disk usage statistics",
            unit="bytes",
        )

        # Network I/O gauge
        _gauges.network_io_gauge = meter.create_observable_gauge(
            name="network.io",
            callbacks=[get_network_io],
            description="Network I/O statistics",
            unit="bytes",
        )

        logger.info("System metrics setup completed successfully")

    except Exception as e:
        logger.error(f"Failed to setup system metrics: {e}", exc_info=True)


def get_system_info() -> dict:
    """
    Get comprehensive system information for debugging.

    Returns:
        Dictionary with system information
    """
    try:
        process = psutil.Process()
        memory_info = process.memory_info()

        return {
            "pid": os.getpid(),
            "memory": {
                "rss_mb": memory_info.rss / 1024 / 1024,
                "vms_mb": memory_info.vms / 1024 / 1024,
            },
            "cpu": {
                "percent": process.cpu_percent(interval=0.1),
                "num_threads": process.num_threads(),
            },
            "system": {
                "cpu_count": psutil.cpu_count(),
                "memory_total_gb": psutil.virtual_memory().total / 1024 / 1024 / 1024,
                "memory_available_gb": psutil.virtual_memory().available
                / 1024
                / 1024
                / 1024,
            },
        }
    except Exception as e:
        logger.error(f"Failed to get system info: {e}")
        return {}
