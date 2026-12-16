"""PR-004 review — SSRF guard + API security frontier."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from aladdino.adapters.base import AdapterUnavailableError
from aladdino.adapters.endpoint_validator import validate_endpoint
from aladdino.adapters.http_transport import _NoRedirectHandler
from aladdino.adapters.ollama_adapter import OllamaAdapter
from aladdino.api.server import AladdinoControlApp, create_http_server


# ---------- SSRF validator ----------

@pytest.mark.parametrize("bad", [
    "http://169.254.169.254/latest/meta-data",
    "http://10.0.0.1/",
    "http://192.168.1.1/",
    "http://172.16.0.1/",
    "http://127.0.0.1/",
    "http://[::1]/",
])
def test_validate_endpoint_blocks_unsafe(bad):
    ok, reason = validate_endpoint(bad, allow_loopback=False)
    assert not ok, f"{bad} should be blocked"
    assert reason, f"{bad} missing reason"


def test_validate_endpoint_allows_loopback_when_asked():
    for url in ("http://127.0.0.1:11434", "http://localhost:11434", "http://[::1]:11434"):
        ok, reason = validate_endpoint(url, allow_loopback=True)
        assert ok, f"{url} should be allowed, reason={reason}"


def test_validate_endpoint_blocks_loopback_when_not_asked():
    ok, _ = validate_endpoint("http://127.0.0.1:11434", allow_loopback=False)
    assert not ok


def test_validate_endpoint_rejects_bad_scheme():
    ok, reason = validate_endpoint("file:///etc/passwd", allow_loopback=False)
    assert not ok and "scheme" in reason


def test_validate_endpoint_allows_public_dns(monkeypatch):
    import socket as real_socket

    def fake_getaddrinfo(host, port, *args, **kwargs):
        return [(real_socket.AF_INET, real_socket.SOCK_STREAM, 6, "", ("93.184.216.34", port))]

    monkeypatch.setattr("aladdino.adapters.endpoint_validator.socket.getaddrinfo", fake_getaddrinfo)
    ok, _ = validate_endpoint("https://example.com/", allow_loopback=False)
    assert ok


def test_http_transport_refuses_redirect():
    handler = _NoRedirectHandler()
    req = urllib.request.Request("http://example.com/")
    with pytest.raises(urllib.error.HTTPError):
        handler.redirect_request(req, None, 302, "Found", {}, "http://evil.com/")


def test_ollama_probe_rejects_non_loopback_endpoint():
    called = {"n": 0}

    def transport(*a):
        called["n"] += 1
        return {"models": []}

    adapter = OllamaAdapter(transport=transport)
    cap = adapter.probe_capabilities({
        "id": "x", "provider": "ollama", "model_name": "qwen",
        "endpoint": "http://169.254.169.254/",
    })
    assert cap.available is False
    assert called["n"] == 0, "transport must not be called on bad endpoint"
    assert "refus" in cap.detail.lower() or "link_local" in cap.detail.lower()


def test_ollama_probe_allows_loopback_endpoint():
    adapter = OllamaAdapter(transport=lambda *a: {"models": [{"name": "qwen"}]})
    cap = adapter.probe_capabilities({
        "id": "x", "provider": "ollama", "model_name": "qwen",
        "endpoint": "http://127.0.0.1:11434",
    })
    assert cap.available is True


def test_supports_cancellation_is_false_for_http_adapters():
    """Honesty: HTTP adapters cannot cancel mid-flight; flag must be False."""
    adapter = OllamaAdapter(transport=lambda *a: {"models": [{"name": "qwen"}]})
    cap = adapter.probe_capabilities({
        "id": "x", "provider": "ollama", "model_name": "qwen",
        "endpoint": "http://127.0.0.1:11434",
    })
    assert cap.supports_cancellation is False


# ---------- API security ----------

@pytest.fixture()
def live_server(tmp_path):
    cfg = Path(__file__).resolve().parent.parent / "config" / "aladdino.example.json"
    app = AladdinoControlApp(tmp_path / "sec.db", config_path=cfg)
    app.registry.register_adapter(
        "ollama",
        OllamaAdapter(
            transport=lambda *a: (_ for _ in ()).throw(AdapterUnavailableError("offline"))
        ),
    )
    server = create_http_server(app, host="127.0.0.1", port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", app
    finally:
        server.shutdown()
        app.close()


def _req(base_url, method, path, body=None, headers=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req_headers = {"Content-Type": "application/json", **(headers or {})}
    req = urllib.request.Request(f"{base_url}{path}", data=data, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8")


def test_origin_evil_rejected_on_post(live_server):
    base_url, _ = live_server
    code, _ = _req(
        base_url, "POST", "/api/tasks",
        {"title": "x", "operation_id": "echo_analysis"},
        headers={"Origin": "http://evil.example.com"},
    )
    assert code == 403


def test_origin_null_rejected(live_server):
    base_url, _ = live_server
    code, _ = _req(
        base_url, "POST", "/api/tasks",
        {"title": "x", "operation_id": "echo_analysis"},
        headers={"Origin": "null"},
    )
    assert code == 403


def test_origin_loopback_allowed(live_server):
    base_url, _ = live_server
    code, _ = _req(
        base_url, "POST", "/api/tasks",
        {"title": "x", "operation_id": "echo_analysis", "required_capabilities": []},
        headers={"Origin": base_url},
    )
    assert code == 201


def test_content_type_required(live_server):
    base_url, _ = live_server
    req = urllib.request.Request(
        f"{base_url}/api/tasks",
        data=json.dumps({"title": "x"}).encode("utf-8"),
        headers={"Content-Type": "text/plain"},
        method="POST",
    )
    try:
        urllib.request.urlopen(req, timeout=5)
        assert False, "expected 415"
    except urllib.error.HTTPError as exc:
        assert exc.code == 415


def test_post_models_rejects_ssrf_endpoint(live_server):
    base_url, _ = live_server
    code, raw = _req(
        base_url, "POST", "/api/models",
        {
            "id": "evil",
            "provider": "remote_api",
            "model_name": "x",
            "endpoint": "http://169.254.169.254/latest/meta-data",
        },
    )
    assert code == 400
    assert "refus" in raw.lower() or "link_local" in raw.lower()


def test_post_models_allows_loopback_ollama(live_server):
    base_url, _ = live_server
    code, _ = _req(
        base_url, "POST", "/api/models",
        {
            "id": "ok-ollama",
            "provider": "ollama",
            "model_name": "qwen",
            "endpoint": "http://127.0.0.1:11434",
        },
    )
    assert code == 200