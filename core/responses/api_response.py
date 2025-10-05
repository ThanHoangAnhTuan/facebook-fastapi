from typing import Any

from fastapi.responses import JSONResponse

from core.utils import get_current_timestamp


class ApiResponse(JSONResponse):
    """
    Standardized API response wrapper for successful responses.

    Provides consistent response format with optional pagination support.
    """

    def __init__(
        self,
        error_code: int,
        status_code: int | None = None,
        message: str | None = None,
        data: Any = None,
        total: int | None = None,
        page: int | None = None,
        per_page: int | None = None,
    ):
        """
        Initialize API response.

        Args:
            error_code: Application-specific error code (0 for success)
            status_code: HTTP status code
            message: Response message
            data: Response payload data
            total: Total number of items (for pagination)
            page: Current page number (for pagination)
            per_page: Items per page (for pagination)
        """
        self.error_code = error_code
        self.status_code = status_code
        self.message = message
        self.timestamp = get_current_timestamp()
        self.data = data
        self.total = total
        self.page = page
        self.per_page = per_page

        # Calculate total_pages if total and per_page are provided
        self.total_pages = None
        self.pagination = None
        if self.total is not None and self.per_page is not None and self.per_page > 0:
            self.total_pages = (self.total + self.per_page - 1) // self.per_page
            self.pagination = {
                "total": self.total,
                "page": self.page,
                "per_page": self.per_page,
                "total_pages": self.total_pages,
            }
        # Build response content
        content = {
            "success": True,
            "error_code": self.error_code,
            "status_code": self.status_code,
            "message": self.message,
            "timestamp": self.timestamp,
            "data": self.data,
            "pagination": self.pagination,
        }

        content = {k: v for k, v in content.items() if v is not None}
        super().__init__(content=content, status_code=self.status_code)
