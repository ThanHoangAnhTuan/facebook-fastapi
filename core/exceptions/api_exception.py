import logging
from typing import Any

from fastapi.responses import JSONResponse

from core.constant import DateTimeFormat
from core.utils import get_current_timestamp

# Create a logger
logger = logging.getLogger(__name__)


class ApiException(Exception):
    """
    Custom API exception class.

    This exception will be caught by the global exception handler and converted
    to an appropriate API response.
    """

    def __init__(
        self,
        error_code: int,
        message: str | None = None,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
    ):
        # Store as instance attributes
        self.error_code = error_code
        self.message = message or "An error occurred"
        self.status_code = status_code or 500
        self.timestamp = get_current_timestamp(DateTimeFormat.API_TIMESTAMP)
        self.details = details or {}

        # Format the exception message
        exception_message = f"API Error {self.error_code}: {self.message}"
        super().__init__(exception_message)

    def to_dict(self) -> dict[str, Any]:
        """
        Convert the exception to a dictionary for the response.
        """
        response_dict = {
            "success": False,
            "error_code": self.error_code,
            "message": self.message,
            "status_code": self.status_code,
            "timestamp": self.timestamp,
            "details": self.details,
        }
        # Remove None values
        return {k: v for k, v in response_dict.items() if v is not None}


def handle_api_exception(request, exc: ApiException):
    """
    Exception handler for ApiException.
    """

    # Return a JSON response with the exception details
    return JSONResponse(status_code=exc.status_code, content=exc.to_dict())
