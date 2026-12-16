"""Stdlib HTTP transport helper shared across HTTP-backed model adapters."""

from __future__ import annotations

import json
import socket
import urllib.error
import urllib.request
from typing import Any

from .base import AdapterTimeoutError, AdapterUnavailableError
from .security_guard import redact_secrets


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Refuse all HTTP redirects to prevent SSRF via 3xx hop."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        raise urllib.error.HTTPError(
            req.get_full_url(), code, f"Redirect non autorisé vers {newurl}", headers, fp
        )


_NO_REDIRECT_OPENER = urllib.request.build_opener(_NoRedirectHandler)


def default_http_json_transport(
    method: str,
    url: str,
    body: dict[str, Any] | None,
    headers: dict[str, str],
    timeout_seconds: int,
    extra_secrets: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Perform a JSON HTTP request using Python stdlib urllib without leaking secrets.

    Redirects are refused (defense against SSRF via 3xx hop).
    """
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req_headers = {"Accept": "application/json", **headers}
    if body is not None:
        req_headers.setdefault("Content-Type", "application/json")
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
