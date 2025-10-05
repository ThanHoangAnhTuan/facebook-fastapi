from enum import Enum


class DateTimeFormat(Enum):
    """Standard datetime format patterns used across the application."""

    HUMAN_TIME_24H = "%H:%M"
    API_TIMESTAMP = "%Y-%m-%dT%H:%M:%SZ"
    LOG_TIMESTAMP = "%Y-%m-%dT%H:%M:%SZ"
