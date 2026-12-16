"""SSRF-safe endpoint validation for provider URLs.

Policy:
- Loopback (127.0.0.0/8, ::1, localhost) is allowed only when ``allow_loopback=True``.
- RFC1918 private networks are **always** rejected.  A LAN policy would have to be
  introduced separately with explicit human authorisation.
- Link-local (169.254/16, fe80::/10), multicast, cloud metadata, and reserved ranges
  are always rejected.

``validate_endpoint_and_resolve`` also returns the resolved IPs so callers can pin
the connection and defeat DNS rebinding.
"""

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
    # RFC1918 private networks are ALWAYS rejected (loopback is not private in our policy).
    if ip.is_private:
        return True, "private_network_not_allowed"
    return False, ""


def validate_endpoint_and_resolve(
    url: str,
    *,
    allow_loopback: bool = False,
    resolve_dns: bool = True,
) -> tuple[bool, str, tuple[str, ...]]:
    """Return ``(ok, reason, resolved_ips)``.

    ``resolved_ips`` is empty when ``resolve_dns=False`` or when the host is a
    non-resolved name.  When ``ok=True`` and ``resolve_dns=True``, callers should
    pin the connection to one of the returned IPs to defeat DNS rebinding.
    """
    if not isinstance(url, str) or not url:
        return False, "empty_url", ()
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https"):
        return False, f"bad_scheme:{parsed.scheme}", ()
    host = (parsed.hostname or "").lower()
    if not host:
        return False, "no_host", ()

    # Literal IP: validate without DNS.
    try:
        ip = ipaddress.ip_address(host)
        blocked, reason = _is_ip_blocked(str(ip), allow_loopback=allow_loopback)
        if blocked:
            return False, reason, ()
        return True, "", (str(ip),)
    except ValueError:
        pass

    # Named loopback host.
    if host == "localhost":
        if not allow_loopback:
            return False, "loopback_not_allowed", ()
        return True, "", ("127.0.0.1",)

    if not resolve_dns:
        return True, "", ()

    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    try:
        infos = socket.getaddrinfo(host, port)
    except socket.gaierror as exc:
        return False, f"dns_error:{exc}", ()
    if not infos:
        return False, "dns_empty", ()
    resolved: list[str] = []
    for info in infos:
        ip_str = info[4][0]
        blocked, reason = _is_ip_blocked(ip_str, allow_loopback=allow_loopback)
        if blocked:
            return False, f"{reason}:{ip_str}", ()
        resolved.append(ip_str)
    return True, "", tuple(resolved)


def validate_endpoint(
    url: str,
    *,
    allow_loopback: bool = False,
    resolve_dns: bool = True,
) -> tuple[bool, str]:
    """Backward-compatible wrapper. Prefer ``validate_endpoint_and_resolve``."""
    ok, reason, _ = validate_endpoint_and_resolve(
        url, allow_loopback=allow_loopback, resolve_dns=resolve_dns
    )
    return ok, reason