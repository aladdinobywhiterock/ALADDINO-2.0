"""DEV-060 — API locale protégée du kill switch."""
from __future__ import annotations

import json

from aladdino.domain.models import AgentRole
from aladdino.governance.kill_switch import StopScope


def test_kill_switch_api_requires_explicit_human_confirmation(live_server):
    base_url, app = live_server

    code, _, raw = _req(base_url, "GET", "/api/kill-switch")
    assert code == 200
    assert json.loads(raw)["active_stops"] == []

    code, _, raw = _req(
        base_url, "POST", "/api/kill-switch/engage",
        {"scope": "GLOBAL", "reason": "incident", "actor": "HUMAIN", "confirm": False},
    )
    assert code == 400
    assert app.engine.kill_switch.is_blocked()[0] is False

    code, _, raw = _req(
        base_url, "POST", "/api/kill-switch/engage",
        {"scope": "GLOBAL", "reason": "incident", "actor": "HUMAIN", "confirm": True},
    )
    assert code == 200
    assert app.engine.kill_switch.is_blocked()[0] is True
    state = json.loads(raw)["state"]
    assert state["scope"] == "GLOBAL"
    assert state["engaged"] is True

    code, _, raw = _req(base_url, "GET", "/api/kill-switch")
    assert code == 200
    snapshot = json.loads(raw)
    assert len(snapshot["active_stops"]) == 1
    assert snapshot["journal"][0]["action"] == "ENGAGE"

    code, _, raw = _req(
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
        code, _, raw = _req(base_url, "POST", "/api/kill-switch/engage", body)
        assert code == 400
        assert "error" in json.loads(raw)
    assert app.engine.kill_switch.active_stops() == []


def test_kill_switch_api_role_and_task_scopes_are_persisted(live_server):
    base_url, app = live_server
    for scope, target in (("ROLE", AgentRole.HAND_1M.value), ("TASK", "TASK-060")):
        code, _, _ = _req(
            base_url, "POST", "/api/kill-switch/engage",
            {"scope": scope, "target": target, "reason": "pause", "actor": "HUMAIN", "confirm": True},
        )
        assert code == 200
    active = app.engine.kill_switch.active_stops()
    assert {(item.scope.value, item.target) for item in active} == {
        ("ROLE", "1M"), ("TASK", "TASK-060")
    }
