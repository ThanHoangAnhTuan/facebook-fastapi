import json
import logging
import sys
from enum import Enum

from src.settings import settings

from core.constant import Colors, DateTimeFormat, LogFormat


class LoggerFormatter(logging.Formatter):
    """
    Formatter supporting text format (with colors) for stdout and JSON for files.
    Only supports 4 log levels: DEBUG, INFO, WARNING, ERROR.
    """

    def __init__(self, fmt_type=LogFormat.TEXT):
        super().__init__()
        self.fmt_type = fmt_type.value if isinstance(fmt_type, Enum) else fmt_type

    def _format_json(self, record):
        """Format log as JSON (no colors, for ELK)."""
        log_record = {
            "timestamp": self.formatTime(
                record, datefmt=DateTimeFormat.LOG_TIMESTAMP.value
            ),
            "level": record.levelname,
            "levelno": record.levelno,
            "pathname": record.pathname,
            "filename": record.filename,
            "message": record.getMessage(),
            "service": settings.service_name,
            "version": settings.version,
        }

        if hasattr(record, 'request_id'):
            log_record['request_id'] = record.request_id

        if record.exc_info:
            log_record['exception'] = self.formatException(record.exc_info)

        return json.dumps(log_record)

    def _format_text(self, record):
        """Format log as text with colors for terminal."""
        # Select color based on level
        level_colors = {
            logging.DEBUG: Colors.DEBUG.value,
            logging.INFO: Colors.INFO.value,
            logging.WARNING: Colors.WARNING.value,
            logging.ERROR: Colors.ERROR.value,
        }
        level_color = level_colors.get(record.levelno, Colors.RESET.value)
        log_line = (
            f"[{self.formatTime(record, datefmt=DateTimeFormat.LOG_TIMESTAMP.value)}] - "
            f"[{record.name}] - "
            f"[{record.levelname}] - "
            f"{record.getMessage()}"
        )
        return f"{level_color}{log_line}{Colors.RESET.value}"

    def format(self, record):
        """Format log record based on format type."""
        if self.fmt_type == LogFormat.JSON.value:
            return self._format_json(record)
        return self._format_text(record)


def setup_logging():
    """
    Setup stdout logging for the application.
    Writes logs to stdout in text format (with colors).
    """
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.log_level.upper()))

    # Remove existing handlers
    for handler in root_logger.handlers:
        root_logger.removeHandler(handler)

    # Handler for stdout (text, with colors)
    stdout_handler = logging.StreamHandler(sys.stdout)
    stdout_handler.setFormatter(LoggerFormatter(fmt_type=LogFormat.TEXT.value))
    root_logger.addHandler(stdout_handler)

    return root_logger
