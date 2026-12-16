"""Stdlib HTTP transport helper shared across HTTP-backed model adapters.

When ``pinned_ips`` is provided, the transport uses ``http.client`` directly to
connect to a specific validated IP while preserving the ``Host`` header and (for
HTTPS) the TLS SNI hostname.  This closes the DNS rebinding window between the
validation step and the connection.
"""

from __future__ import annotations

import http.client
import json
import socket
import ssl
import urllib.error
import urllib.request
from typing import Any
from urllib.parse import urlsplit

from .base import AdapterTimeoutError, AdapterUnavailableError
from .security_guard import redact_secrets


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Refuse all HTTP redirects to prevent SSRF via 3xx hop."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        raise urllib.error.HTTPError(
            req.get_full_url(), code, f"Redirect non autorisé vers {newurl}", headers, fp
        )


_NO_REDIRECT_OPENER = urllib.request.build_opener(_NoRedirectHandler)


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    """HTTPS connection that connects to a fixed IP while presenting a fixed SNI."""

    _pinned_server_hostname: str | None = None

    def connect(self) -> None:  # type: ignore[override]
        sock = socket.create_connection(
            (self.host, self.port), self.timeout, self.source_address
        )
        if self._tunnel_host:
            self.sock = sock
            self._tunnel()
        server_hostname = self._pinned_server_hostname or self.host
        self.sock = self._context.wrap_socket(sock, server_hostname=server_hostname)


def _make_connection(
    scheme: str, ip: str, port: int, original_host: str, timeout: int
) -> http.client.HTTPConnection:
    if scheme == "https":
        ctx = ssl.create_default_context()
        conn = _PinnedHTTPSConnection(ip, port, context=ctx, timeout=timeout)
        conn._pinned_server_hostname = original_host
        return conn
    return http.client.HTTPConnection(ip, port, timeout=timeout)


def _do_pinned_request(
    method: str,
    url: str,
    data: bytes | None,
    req_headers: dict[str, str],
    timeout_seconds: int,
    extra_secrets: tuple[str, ...],
    pinned_ips: tuple[str, ...],
) -> dict[str, Any]:
    parsed = urlsplit(url)
    scheme = parsed.scheme
    original_host = parsed.hostname or ""
    port = parsed.port or (443 if scheme == "https" else 80)
    path = parsed.path or "/"
    if parsed.query:
        path = f"{path}?{parsed.query}"

    host_header = original_host
    if parsed.port:
        host_header = f"{original_host}:{parsed.port}"

    request_headers = dict(req_headers)
    request_headers["Host"] = host_header

    last_exc: Exception | None = None
    for ip in pinned_ips:
        try:
            conn = _make_connection(scheme, ip, port, original_host, timeout_seconds)
            try:
                conn.request(method.upper(), path, body=data, headers=request_headers)
                resp = conn.getresponse()
                raw = resp.read().decode("utf-8", errors="replace")
                status = resp.status
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except (TimeoutError, socket.timeout) as exc:
            last_exc = exc
            continue
        except Exception as exc:
            last_exc = exc
            continue

        # Response received — stop trying.
        if status >= 400:
            detail = redact_secrets(raw or f"HTTP {status}", extra_secrets)
            raise AdapterUnavailableError(f"HTTP {status}: {detail}")
        if status >= 300:
            raise AdapterUnavailableError(
                f"HTTP {status} (redirection refusée en mode pinned)"
            )
        try:
            return json.loads(raw) if raw.strip() else {}
        except json.JSONDecodeError as exc:
            raise AdapterUnavailableError(
                f"Réponse non-JSON du fournisseur (HTTP {status})"
            ) from exc

    if isinstance(last_exc, (TimeoutError, socket.timeout)):
        raise AdapterTimeoutError(f"Timeout fournisseur ({timeout_seconds}s)") from last_exc
    detail = redact_secrets(str(last_exc), extra_secrets) if last_exc else "connexion échouée"
    raise AdapterUnavailableError(f"Fournisseur inaccessible: {detail}") from last_exc


def default_http_json_transport(
    method: str,
    url: str,
    body: dict[str, Any] | None,
    headers: dict[str, str],
    timeout_seconds: int,
    extra_secrets: tuple[str, ...] = (),
    pinned_ips: tuple[str, ...] | None = None,
) -> dict[str, Any]:
    """Perform a JSON HTTP request using Python stdlib.

    Redirects are refused.  When ``pinned_ips`` is provided, the connection is
    made to those IPs directly (Host header and TLS SNI are preserved) — this is
    the DNS rebinding defense.
    """
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req_headers = {"Accept": "application/json", **headers}
    if body is not None:
        req_headers.setdefault("Content-Type", "application/json")

    if pinned_ips:
        return _do_pinned_request(
            method, url, data, req_headers, timeout_seconds, extra_secrets, pinned_ips
        )

    req = urllib.request.Request(url, data=data, headers=req_headers, method=method.upper())
    try:
        with _NO_REDIRECT_OPENER.open(req, timeout=timeout_seconds) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw) if raw.strip() else {}
    except (TimeoutError, socket.timeout) as exc:
        raise AdapterTimeoutError(f"Timeout fournisseur ({timeout_seconds}s)") from exc
    except urllib.error.HTTPError as exc:
        detail = redact_secrets(exc.read().decode("utf-8", errors="replace"), extra_secrets)
        raise AdapterUnavailableError(f"HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        detail = redact_secrets(str(exc.reason), extra_secrets)
        if "timed out" in detail.lower():
            raise AdapterTimeoutError(f"Timeout réseau: {detail}") from exc
        raise AdapterUnavailableError(f"Fournisseur inaccessible: {detail}") from exc