from datetime import datetime

from pydantic import BaseModel


class TokenPayload(BaseModel):
    """JWT token payload schema.

    This schema defines the structure of JWT token payloads used for
    authentication and authorization in the system.

    Attributes:
        sub: Subject (user ID)
        email: User's email address
        username: User's username
        exp: Expiration timestamp
        iat: Issued at timestamp
        token_type: Type of token (access or refresh)
    """

    sub: str  # User ID
    email: str
    username: str
    exp: datetime
    iat: datetime
    token_type: str  # "access" or "refresh"
