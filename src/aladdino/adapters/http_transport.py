"""Stdlib HTTP transport helper shared across HTTP-backed model adapters.

When pinned_ips is provided, the transport uses http.client directly to
connect to a specific validated IP while preserving the Host header and (for
HTTPS) the TLS SNI hostname.  This closes the DNS rebinding window between the
validation step and the connection.

When cancel_event is provided, the socket timeout is kept short and polled
between reads so blocking I/O aborts within ~200ms of cancel.  (On Windows,
shutdown() from another thread does not unblock a blocking recv; hence the
polling approach.)
"""

from __future__ import annotations

import http.client
import json
import socket
import ssl
import time
import urllib.error
import urllib.request
from typing import Any
from urllib.parse import urlsplit

from .base import AdapterCancelledError, AdapterTimeoutError, AdapterUnavailableError
from .security_guard import redact_secrets


_SOCKET_POLL_SECONDS = 0.2


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Refuse all HTTP redirects to prevent SSRF via 3xx hop."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        raise urllib.error.HTTPError(
            req.get_full_url(), code, f"Redirect non autorisé vers {newurl}", headers, fp
        )


_NO_REDIRECT_OPENER = urllib.request.build_opener(_NoRedirectHandler())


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


def _make_connection(scheme: str, ip: str, port: int, original_host: str, timeout: float) -> http.client.HTTPConnection:
    if scheme == "https":
        ctx = ssl.create_default_context()
        conn = _PinnedHTTPSConnection(ip, port, context=ctx, timeout=timeout)
        conn._pinned_server_hostname = original_host
        return conn
    return http.client.HTTPConnection(ip, port, timeout=timeout)


def _read_response_body(resp, cancel_event, deadline: float, timeout_seconds: int) -> bytes:
    """Read response body; use 64KB chunks when supported, fall back to read()."""
    try:
        first = resp.read(65536)
    except TypeError:
        # Mock objects may only support read() without a size argument.
        return resp.read() or b""
    except (TimeoutError, socket.timeout):
        first = b""

    chunks: list[bytes] = []
    if first:
        chunks.append(first)
    else:
        # Either empty body or timeout on first chunk.
        pass

    while True:
        if cancel_event is not None and cancel_event.is_set():
            raise AdapterCancelledError("Requête annulée pendant I/O")
        if time.monotonic() >= deadline:
            raise AdapterTimeoutError(f"Timeout fournisseur ({timeout_seconds}s)")
        try:
            chunk = resp.read(65536)
        except (TimeoutError, socket.timeout):
            continue
        except TypeError:
            return b"".join(chunks)
        if not chunk:
            break
        chunks.append(chunk)
    return b"".join(chunks)


def _do_pinned_request(
    method: str,
    url: str,
    data: bytes | None,
    req_headers: dict[str, str],
    timeout_seconds: int,
    extra_secrets: tuple[str, ...],
    pinned_ips: tuple[str, ...],
    cancel_event=None,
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

    connect_timeout = min(2.0, float(timeout_seconds))
    last_exc: Exception | None = None
    conn = None
    for ip in pinned_ips:
        if cancel_event is not None and cancel_event.is_set():
            raise AdapterCancelledError("Requête annulée avant connexion")
        candidate = _make_connection(scheme, ip, port, original_host, connect_timeout)
        try:
            candidate.connect()
        except (ConnectionError, TimeoutError, socket.timeout, OSError) as exc:
            last_exc = exc
            try:
                candidate.close()
            except Exception:
                pass
            continue
        conn = candidate
        break

    if conn is None:
        if isinstance(last_exc, (TimeoutError, socket.timeout)):
            raise AdapterTimeoutError(f"Timeout fournisseur ({timeout_seconds}s)") from last_exc
        detail = redact_secrets(str(last_exc), extra_secrets) if last_exc else "connexion échouée"
        raise AdapterUnavailableError(f"Fournisseur inaccessible: {detail}") from last_exc

    try:
        if getattr(conn, "sock", None) is not None:
            conn.sock.settimeout(
                _SOCKET_POLL_SECONDS if cancel_event is not None else float(timeout_seconds)
            )
    except Exception:
        pass

    try:
        if cancel_event is not None and cancel_event.is_set():
            raise AdapterCancelledError("Requête annulée avant envoi")
        try:
            conn.request(method.upper(), path, body=data, headers=request_headers)
        except (TimeoutError, socket.timeout) as exc:
            raise AdapterTimeoutError(f"Timeout envoi ({timeout_seconds}s)") from exc

        deadline = time.monotonic() + float(timeout_seconds)
        resp = None
        while True:
            if cancel_event is not None and cancel_event.is_set():
                raise AdapterCancelledError("Requête annulée pendant I/O")
            if time.monotonic() >= deadline:
                raise AdapterTimeoutError(f"Timeout fournisseur ({timeout_seconds}s)")
            try:
                resp = conn.getresponse()
                break
            except (TimeoutError, socket.timeout):
                continue
        raw_bytes = _read_response_body(resp, cancel_event, deadline, timeout_seconds)
        status = resp.status
    except (AdapterCancelledError, AdapterTimeoutError, AdapterUnavailableError):
        raise
    except Exception as exc:
        if cancel_event is not None and cancel_event.is_set():
            raise AdapterCancelledError("Requête annulée pendant I/O") from exc
        raise AdapterUnavailableError(f"Erreur pendant requête: {exc}") from exc
    finally:
        try:
            conn.close()
        except Exception:
            pass

    raw = raw_bytes.decode("utf-8", errors="replace")
    if status >= 400:
        detail = redact_secrets(raw or f"HTTP {status}", extra_secrets)
        raise AdapterUnavailableError(f"HTTP {status}: {detail}")
    if status >= 300:
        raise AdapterUnavailableError(f"HTTP {status} (redirection refusée en mode pinned)")
    try:
        return json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError as exc:
        raise AdapterUnavailableError(f"Réponse non-JSON du fournisseur (HTTP {status})") from exc


def _do_unpinned_request_polling(
    method: str,
    url: str,
    data: bytes | None,
    req_headers: dict[str, str],
    timeout_seconds: int,
    extra_secrets: tuple[str, ...],
    cancel_event,
) -> dict[str, Any]:
    """HTTP request with cooperative cancellation via short socket polling.

    Used for non-pinned transport when a cancel_event is supplied.  Redirections
    are never followed (http.client); a 3xx is surfaced as AdapterUnavailableError.
    """
    parsed = urlsplit(url)
    scheme = parsed.scheme
    host = parsed.hostname or ""
    port = parsed.port or (443 if scheme == "https" else 80)
    path = parsed.path or "/"
    if parsed.query:
        path = f"{path}?{parsed.query}"

    connect_timeout = min(2.0, float(timeout_seconds))
    if scheme == "https":
        ctx = ssl.create_default_context()
        conn = http.client.HTTPSConnection(host, port, timeout=connect_timeout, context=ctx)
    else:
        conn = http.client.HTTPConnection(host, port, timeout=connect_timeout)

    try:
        if cancel_event is not None and cancel_event.is_set():
            raise AdapterCancelledError("Requête annulée avant envoi")
        try:
            conn.request(method.upper(), path, body=data, headers=req_headers)
        except (TimeoutError, socket.timeout) as exc:
            raise AdapterTimeoutError(f"Timeout envoi ({timeout_seconds}s)") from exc
        except (ConnectionError, OSError) as exc:
            raise AdapterUnavailableError(f"Fournisseur inaccessible: {exc}") from exc

        try:
            if conn.sock is not None:
                conn.sock.settimeout(_SOCKET_POLL_SECONDS)
        except Exception:
            pass

        deadline = time.monotonic() + float(timeout_seconds)
        resp = None
        while True:
            if cancel_event is not None and cancel_event.is_set():
                raise AdapterCancelledError("Requête annulée pendant I/O")
            if time.monotonic() >= deadline:
                raise AdapterTimeoutError(f"Timeout fournisseur ({timeout_seconds}s)")
            try:
                resp = conn.getresponse()
                break
            except (TimeoutError, socket.timeout):
                continue
            except (ConnectionError, OSError) as exc:
                raise AdapterUnavailableError(f"Fournisseur inaccessible: {exc}") from exc

        chunks: list[bytes] = []
        while True:
            if cancel_event is not None and cancel_event.is_set():
                raise AdapterCancelledError("Requête annulée pendant I/O")
            if time.monotonic() >= deadline:
                raise AdapterTimeoutError(f"Timeout fournisseur ({timeout_seconds}s)")
            try:
                chunk = resp.read(65536)
                if not chunk:
                    break
                chunks.append(chunk)
            except (TimeoutError, socket.timeout):
                continue
        raw_bytes = b"".join(chunks)
        status = resp.status
    finally:
        try:
            conn.close()
        except Exception:
            pass

    raw = raw_bytes.decode("utf-8", errors="replace")
    if status >= 400:
        detail = redact_secrets(raw or f"HTTP {status}", extra_secrets)
        raise AdapterUnavailableError(f"HTTP {status}: {detail}")
    if status >= 300:
        raise AdapterUnavailableError(f"HTTP {status} (redirection refusée)")
    try:
        return json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError as exc:
        raise AdapterUnavailableError(f"Réponse non-JSON du fournisseur (HTTP {status})") from exc


def default_http_json_transport(
    method: str,
    url: str,
    body: dict[str, Any] | None,
    headers: dict[str, str],
    timeout_seconds: int,
    extra_secrets: tuple[str, ...] = (),
    pinned_ips: tuple[str, ...] | None = None,
    cancel_event=None,
) -> dict[str, Any]:
    """Perform a JSON HTTP request using Python stdlib."""
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req_headers = {"Accept": "application/json", **headers}
    if body is not None:
        req_headers.setdefault("Content-Type", "application/json")

    if pinned_ips:
        return _do_pinned_request(
            method, url, data, req_headers, timeout_seconds, extra_secrets, pinned_ips,
            cancel_event=cancel_event,
        )

    if cancel_event is not None:
        if cancel_event.is_set():
            raise AdapterCancelledError("Requête annulée avant envoi")
        return _do_unpinned_request_polling(
            method, url, data, req_headers, timeout_seconds, extra_secrets, cancel_event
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
