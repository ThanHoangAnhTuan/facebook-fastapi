import ipaddress

from fastapi import Request

from src.settings import settings


def get_device_info(request: Request) -> str:
    """Extract device information from request User-Agent header.

    Args:
        request: FastAPI request object.

    Returns:
        User-Agent string or default value if not present.
    """
    return request.headers.get("user-agent", "Unknown Device")


def get_client_ip(request: Request) -> str | None:
    """Extract client IP address from request with proxy validation.

    Only trusts X-Forwarded-For header if the request comes from a trusted proxy.
    This prevents IP spoofing attacks where clients can set arbitrary X-Forwarded-For values.

    Security:
    - If request is from trusted proxy: uses X-Forwarded-For (real client IP)
    - If request is not from trusted proxy: uses direct client IP (prevents spoofing)
    - Validates IP address format to prevent injection attacks

    Args:
        request: FastAPI request object.

    Returns:
        Client IP address or None if not available.

    Example:
        # In production with load balancer at 10.0.0.1:
        # Request: Client (1.2.3.4) -> Load Balancer (10.0.0.1) -> App
        # X-Forwarded-For: "1.2.3.4"
        # request.client.host: "10.0.0.1"
        # Returns: "1.2.3.4" (from X-Forwarded-For, trusted)

        # Direct request from untrusted source:
        # Request: Client (5.6.7.8) with fake X-Forwarded-For: "1.2.3.4"
        # request.client.host: "5.6.7.8"
        # Returns: "5.6.7.8" (ignores fake X-Forwarded-For)
    """
    # Get direct client IP
    client_ip = request.client.host if request.client else None

    # Get trusted proxies from settings
    trusted_proxies = settings.security.trusted_proxies if settings.security else []

    # Only trust X-Forwarded-For if request comes from a trusted proxy
    if client_ip and trusted_proxies and client_ip in trusted_proxies:
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            # X-Forwarded-For format: "client, proxy1, proxy2"
            # Take the first IP (original client) before proxy chain
            ips = [ip.strip() for ip in forwarded_for.split(",")]
            if ips:
                potential_ip = ips[0]
                # Validate IP format to prevent injection
                try:
                    ipaddress.ip_address(potential_ip)
                    return potential_ip
                except ValueError:
                    # Invalid IP format, fall back to direct client IP
                    pass

    # Return direct client IP (no trusted proxy or invalid X-Forwarded-For)
    return client_ip
