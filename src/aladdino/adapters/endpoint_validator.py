"""SSRF-safe endpoint validation for provider URLs."""

from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlsplit

LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}
_METADATA_IPV4 = {"169.254.169.254", "169.254.170.2"}


def _is_ip_blocked(ip_str: str, *, allow_loopback: bool) -> tuple[bool, str]:
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return True, "invalid_ip"
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped
    if str(ip) in _METADATA_IPV4:
        return True, "cloud_metadata"
    if ip.is_multicast:
        return True, "multicast"
    if ip.is_link_local:
        return True, "link_local"
    if ip.is_reserved:
        return True, "reserved"
    if ip.is_loopback:
        return (False, "") if allow_loopback else (True, "loopback_not_allowed")
    if ip.is_private:
        return (False, "") if allow_loopback else (True, "private_network_not_allowed")
    return False, ""


def validate_endpoint(
    url: str,
    *,
    allow_loopback: bool = False,
    resolve_dns: bool = True,
) -> tuple[bool, str]:
    """Return (ok, reason). reason is empty iff ok."""
    if not isinstance(url, str) or not url:
        return False, "empty_url"
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https"):
        return False, f"bad_scheme:{parsed.scheme}"
    host = (parsed.hostname or "").lower()
    if not host:
        return False, "no_host"
    if host in LOOPBACK_HOSTS:
        return (True, "") if allow_loopback else (False, "loopback_not_allowed")
    # Literal IP: check without DNS
    try:
        ip = ipaddress.ip_address(host)
        blocked, reason = _is_ip_blocked(str(ip), allow_loopback=allow_loopback)
        return (not blocked), reason
    except ValueError:
        pass
    if not resolve_dns:
        return True, ""
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    try:
        infos = socket.getaddrinfo(host, port)
    except socket.gaierror as exc:
        return False, f"dns_error:{exc}"
    if not infos:
        return False, "dns_empty"
    for info in infos:
        ip_str = info[4][0]
        blocked, reason = _is_ip_blocked(ip_str, allow_loopback=allow_loopback)
        if blocked:
            return False, f"{reason}:{ip_str}"
    return True, ""