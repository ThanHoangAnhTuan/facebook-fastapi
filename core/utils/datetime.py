from datetime import UTC, datetime

from core.constant import DateTimeFormat


def get_current_utc_datetime() -> datetime:
    """
    Get current UTC datetime.

    Returns:
            Current datetime in UTC timezone
    """
    return datetime.now(UTC)


def get_current_timestamp(fmt: DateTimeFormat = DateTimeFormat.API_TIMESTAMP) -> str:
    """
    Get current UTC timestamp as formatted string.

    Args:
            fmt: Datetime format pattern (default: API_TIMESTAMP)

    Returns:
            Formatted timestamp string in UTC
    """
    return datetime.now(UTC).strftime(fmt.value)
