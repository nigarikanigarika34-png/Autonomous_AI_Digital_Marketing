"""URL validation and SSRF protection utilities."""

import ipaddress
import socket
from typing import Tuple
from urllib.parse import urlparse


BLOCKED_HOSTNAMES = {
    "localhost",
    "localhost.localdomain",
    "metadata.google.internal",
    "metadata.goog",
    "169.254.169.254",
    "0.0.0.0",
}

ALLOWED_SCHEMES = {"http", "https"}


class SSRFValidationError(ValueError):
    """Raised when a URL fails safety or SSRF validation checks."""


def _is_forbidden_ip(ip_str: str) -> bool:
    """Return True if the IP belongs to loopback, private, link-local, or reserved space."""
    try:
        ip_obj = ipaddress.ip_address(ip_str)
    except ValueError:
        return True

    return (
        ip_obj.is_private
        or ip_obj.is_loopback
        or ip_obj.is_link_local
        or ip_obj.is_multicast
        or ip_obj.is_reserved
        or ip_obj.is_unspecified
    )


def validate_public_url(raw_url: str, resolve_dns: bool = True) -> Tuple[str, str]:
    """
    Validate that a URL is well-formed HTTP/HTTPS and does not target
    private networks, localhost, or cloud metadata endpoints.

    Returns:
        Tuple of (normalized_url, hostname)
    """
    if not raw_url or not isinstance(raw_url, str):
        raise SSRFValidationError("A valid website URL is required.")

    candidate = raw_url.strip()
    if "://" not in candidate:
        candidate = f"https://{candidate}"

    parsed = urlparse(candidate)
    if parsed.scheme.lower() not in ALLOWED_SCHEMES:
        raise SSRFValidationError(
            f"Unsupported URL scheme '{parsed.scheme}'. Only HTTP and HTTPS are allowed."
        )

    if parsed.username or parsed.password:
        raise SSRFValidationError("Embedded credentials in URLs are not permitted.")

    hostname = (parsed.hostname or "").strip().lower()
    if not hostname:
        raise SSRFValidationError("URL must include a valid domain hostname.")

    if hostname in BLOCKED_HOSTNAMES or hostname.endswith(".local") or hostname.endswith(".internal"):
        raise SSRFValidationError(
            f"Target hostname '{hostname}' is restricted for security reasons."
        )

    # Check if hostname is already an IP literal
    parsed_ip = None
    try:
        parsed_ip = ipaddress.ip_address(hostname)
    except ValueError:
        parsed_ip = None

    if parsed_ip is not None:
        if _is_forbidden_ip(hostname):
            raise SSRFValidationError(
                "Crawling private, loopback, or reserved IP addresses is prohibited."
            )
    else:
        # Domain name: must contain at least one dot for public internet TLD
        if "." not in hostname:
            raise SSRFValidationError(
                f"Hostname '{hostname}' does not appear to be a public domain."
            )

    if resolve_dns:
        try:
            addr_info = socket.getaddrinfo(hostname, parsed.port or (443 if parsed.scheme == "https" else 80))
        except socket.gaierror as exc:
            raise SSRFValidationError(
                f"Could not resolve hostname '{hostname}': {exc}"
            ) from exc

        resolved_ips = {info[4][0] for info in addr_info if info and info[4]}
        if not resolved_ips:
            raise SSRFValidationError(f"No DNS records found for '{hostname}'.")
        for ip_addr in resolved_ips:
            if _is_forbidden_ip(ip_addr):
                raise SSRFValidationError(
                    f"Hostname '{hostname}' resolves to a restricted IP address."
                )

    normalized_path = parsed.path or "/"
    netloc = parsed.netloc.lower()
    normalized = f"{parsed.scheme.lower()}://{netloc}{normalized_path}"
    if parsed.query:
        normalized = f"{normalized}?{parsed.query}"
    return normalized, hostname
