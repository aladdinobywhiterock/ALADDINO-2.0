"""DEV-060 — API locale protégée du kill switch."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from aladdino.api.server import AladdinoControlApp, create_http_server
from aladdino.governance.node_registry import NodeRegistryStore


def _req(base_url: str, method: str, path: str, body: dict | None = None, headers: dict | None = None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = urllib.request.Request(
        f"{base_url}{path}", data=data,
        headers={"Content-Type": "application/json", **(headers or {})}, method=method,
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8")


@pytest.fixture()
def live_server(tmp_path):
    config = Path(__file__).resolve().parent.parent / "config" / "aladdino.example.json"
    app = AladdinoControlApp(tmp_path / "dev060.db", config_path=config)
    server = create_http_server(app, host="127.0.0.1", port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_port}"
    try:
        yield base_url, app
    finally:
        server.shutdown()
        app.close()


def test_kill_switch_api_requires_explicit_human_confirmation(live_server):
    base_url, app = live_server

    code, raw = _req(base_url, "GET", "/api/kill-switch")
    assert code == 200
    assert json.loads(raw)["active_stops"] == []

    code, raw = _req(
        base_url, "POST", "/api/kill-switch/engage",
        {"scope": "GLOBAL", "reason": "incident", "actor": "HUMAIN", "confirm": False},
    )
    assert code == 400
    assert app.engine.kill_switch.is_blocked()[0] is False

    code, raw = _req(
        base_url, "POST", "/api/kill-switch/engage",
        {"scope": "GLOBAL", "reason": "incident", "actor": "HUMAIN", "confirm": True},
    )
    assert code == 200
    assert app.engine.kill_switch.is_blocked()[0] is True
    assert json.loads(raw)["state"]["engaged"] is True

    code, raw = _req(base_url, "GET", "/api/kill-switch")
    assert code == 200
    snapshot = json.loads(raw)
    assert len(snapshot["active_stops"]) == 1
    assert snapshot["journal"][0]["action"] == "ENGAGE"

    code, raw = _req(
        base_url, "POST", "/api/kill-switch/release",
        {"scope": "GLOBAL", "reason": "incident resolu", "actor": "HUMAIN", "confirm": True},
    )
    assert code == 200
    assert app.engine.kill_switch.is_blocked()[0] is False
    assert json.loads(raw)["state"]["engaged"] is False


def test_kill_switch_api_validates_scope_target_and_actor(live_server):
    base_url, app = live_server
    cases = [
        {"scope": "UNKNOWN", "target": "x", "reason": "r", "actor": "HUMAIN", "confirm": True},
        {"scope": "ROLE", "reason": "r", "actor": "HUMAIN", "confirm": True},
        {"scope": "TASK", "target": " ", "reason": "r", "actor": "MAIN-LEAD", "confirm": True},
    ]
    for body in cases:
        code, raw = _req(base_url, "POST", "/api/kill-switch/engage", body)
        assert code == 400
        assert "error" in json.loads(raw)
    assert app.engine.kill_switch.active_stops() == []


def test_kill_switch_api_role_and_task_scopes_are_persisted(live_server):
    base_url, app = live_server
    for scope, target in (("ROLE", "1M"), ("TASK", "TASK-060")):
        code, _ = _req(
            base_url, "POST", "/api/kill-switch/engage",
            {"scope": scope, "target": target, "reason": "pause", "actor": "HUMAIN", "confirm": True},
        )
        assert code == 200
    active = app.engine.kill_switch.active_stops()
    assert {(item.scope.value, item.target) for item in active} == {
        ("ROLE", "1M"), ("TASK", "TASK-060")
    }


def test_registered_non_human_node_cannot_manage_kill_switch(live_server, tmp_path):
    base_url, app = live_server
    nodes = NodeRegistryStore(app.db_path.parent / "nodes.db")
    try:
        _record, token = nodes.register(node_id="worker-node", roles=("ORCHESTRATOR",))
    finally:
        nodes.close()

    body = {"scope": "GLOBAL", "reason": "attempt", "actor": "HUMAIN", "confirm": True}
    code, raw = _req(base_url, "POST", "/api/kill-switch/engage", body)
    assert code == 401

    code, raw = _req(
        base_url, "POST", "/api/kill-switch/engage", body,
        headers={"X-Node-Token": token},
    )
    assert code == 403
    assert app.engine.kill_switch.is_blocked()[0] is False
