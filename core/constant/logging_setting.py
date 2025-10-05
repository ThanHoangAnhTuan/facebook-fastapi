from enum import Enum


class LogFormat(Enum):
    """Log output format types for different destinations."""

    JSON = "json"
    TEXT = "text"


class Colors(Enum):
    """ANSI color codes for terminal log output."""

    RESET = "\033[0m"
    DEBUG = "\033[96m"
    INFO = "\033[92m"
    WARNING = "\033[93m"
    ERROR = "\033[91m"
