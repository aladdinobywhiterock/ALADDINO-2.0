"""PHASE-DEV-015 — approbations: identité serveur non falsifiable via token env."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from aladdino.adapters.base import AdapterUnavailableError
from aladdino.adapters.ollama_adapter import OllamaAdapter
from aladdino.api.server import AladdinoControlApp, create_http_server


def _req(base_url, method, path, body=None, headers=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req_headers = {"Content-Type": "application/json", **(headers or {})}
    req = urllib.request.Request(f"{base_url}{path}", data=data, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, dict(resp.headers), resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        return exc.code, dict(exc.headers), exc.read().decode("utf-8")


@pytest.fixture()
def live_server(tmp_path):
    cfg = Path(__file__).resolve().parent.parent / "config" / "aladdino.example.json"
    app = AladdinoControlApp(tmp_path / "dev015.db", config_path=cfg)
    app.registry.register_adapter(
        "ollama",
        OllamaAdapter(
            transport=lambda *args: (_ for _ in ()).throw(AdapterUnavailableError("simulated offline"))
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


def _seed_pending_approval(base_url):
    _req(base_url, "POST", "/api/demo/seed", {})
    _, _, raw = _req(base_url, "GET", "/api/approvals")
    for a in json.loads(raw)["approvals"]:
        if a["status"] == "PENDING":
            return a["approval_id"]
    raise AssertionError("no pending approval seeded")


def test_token_required_when_env_active(live_server, monkeypatch):
    base_url, _ = live_server
    monkeypatch.setenv("ALADDINO_HUMAN_TOKEN", "s3cret")
    apr_id = _seed_pending_approval(base_url)
    code, _, raw = _req(
        base_url, "POST", f"/api/approvals/{apr_id}/decide",
        {"approved": True, "confirm": True, "decided_by": "FAKE"},
    )
    assert code == 403, f"expected 403 without header, got {code}: {raw}"


def test_token_wrong_value_rejected(live_server, monkeypatch):
    base_url, _ = live_server
    monkeypatch.setenv("ALADDINO_HUMAN_TOKEN", "s3cret")
    apr_id = _seed_pending_approval(base_url)
    code, _, _ = _req(
        base_url, "POST", f"/api/approvals/{apr_id}/decide",
        {"approved": True, "confirm": True},
        headers={"X-Human-Token": "nope"},
    )
    assert code == 403


def test_valid_token_overrides_body_decided_by(live_server, monkeypatch):
    base_url, app = live_server
    monkeypatch.setenv("ALADDINO_HUMAN_TOKEN", "s3cret")
    monkeypatch.setenv("ALADDINO_HUMAN_NAME", "ALICE-OPERATOR")
    apr_id = _seed_pending_approval(base_url)
    code, _, raw = _req(
        base_url, "POST", f"/api/approvals/{apr_id}/decide",
        {"approved": True, "confirm": True, "decided_by": "FAKE-NAME"},
        headers={"X-Human-Token": "s3cret"},
    )
    assert code == 200, raw
    payload = json.loads(raw)
    assert payload["identity_verified"] is True
    assert payload["approval"]["decided_by"] == "ALICE-OPERATOR"
    stored = app.store.get_approval(apr_id)
    assert stored.decided_by == "ALICE-OPERATOR"


def test_legacy_mode_when_env_unset(live_server, monkeypatch):
    base_url, app = live_server
    monkeypatch.delenv("ALADDINO_HUMAN_TOKEN", raising=False)
    apr_id = _seed_pending_approval(base_url)
    code, _, raw = _req(
        base_url, "POST", f"/api/approvals/{apr_id}/decide",
        {"approved": True, "confirm": True, "decided_by": "HUMAIN"},
    )
    assert code == 200, raw
    payload = json.loads(raw)
    assert payload["identity_verified"] is False
    assert payload["approval"]["decided_by"] == "HUMAIN"


def test_token_blank_env_treated_as_unset(live_server, monkeypatch):
    base_url, _ = live_server
    monkeypatch.setenv("ALADDINO_HUMAN_TOKEN", "")
    apr_id = _seed_pending_approval(base_url)
    code, _, raw = _req(
        base_url, "POST", f"/api/approvals/{apr_id}/decide",
        {"approved": True, "confirm": True, "decided_by": "HUMAIN"},
    )
    assert code == 200, raw
    assert json.loads(raw)["identity_verified"] is False
