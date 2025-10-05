from src.constants import ERROR_MESSAGES


def get_message_from_code(error_code: int) -> str:
    """
    Retrieve human-readable error message for a given error code.

    Args:
        error_code: Application-specific error code

    Returns:
        Error message string or "Unknown Error Code" if not found
    """
    return ERROR_MESSAGES.get(error_code, "Unknown Error Code")


def parse_error_code(error_code: int) -> dict:
    """
    Parse error code into its components.

    Extracts HTTP status code (first 3 digits) and retrieves the corresponding
    error message from the error code mapping.

    Args:
        error_code: Application-specific error code (format: HTTPSSEE)
                   - HTTP: 3-digit HTTP status code
                   - SS: 2-digit service ID
                   - EE: 2-digit error sequence

    Returns:
        Dictionary containing:
            - status_code: HTTP status code
            - message: Human-readable error message
            - error_code: Original error code
    """
    # Convert to string for easier parsing
    code_str = str(error_code)

    # Extract components
    message = get_message_from_code(error_code)
    status_code = int(code_str[:3])

    return {"status_code": status_code, "message": message, "error_code": error_code}
