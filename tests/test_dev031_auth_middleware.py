"""Tests DEV-031 — middleware auth X-Node-Token sur routes sensibles."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from aladdino.api.server import AladdinoControlApp, create_http_server


@pytest.fixture()
def server_url(tmp_path):
    cfg = Path(__file__).resolve().parents[1] / "config" / "aladdino.example.json"
    app = AladdinoControlApp(tmp_path / "ui_test.db", config_path=str(cfg))
    server = create_http_server(app, host="127.0.0.1", port=0)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()


def _req(method, url, payload=None, headers=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    h = {"Content-Type": "application/json"} if payload is not None else {}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read()
        try: body = json.loads(body)
        except Exception: pass
        return e.code, body


def _post(url, payload=None, headers=None):
    return _req("POST", url, payload, headers)


def _get(url, headers=None):
    return _req("GET", url, None, headers)


def _register(base_url, node_id, roles):
    s, body = _post(f"{base_url}/api/nodes", {"node_id": node_id, "roles": list(roles)})
    assert s == 201, body
    return body["token"]


def _opinion(delib="del-1", analyst="a1"):
    return {
        "opinion_id": f"op-{delib}-{analyst}",
        "schema_version": "1.0.0",
        "deliberation_id": delib,
        "analyst_id": analyst,
        "analyst_role": "ANALYST",
        "subject": "m",
        "stance": "LONG",
        "conviction": "MEDIUM",
        "thesis": "t",
        "forecast": {"YES": 0.7, "NO": 0.3},
        "horizon": "7d",
        "resolution_date": "2027-01-01T00:00:00Z",
    }


# --- LEGACY mode ---

def test_legacy_mode_when_no_nodes(server_url):
    s, body = _post(f"{server_url}/api/opinions", _opinion())
    assert s == 201


def test_legacy_mode_go_without_token(server_url):
    body = {
        "manifest": {
            "repo": "r", "branch": "main", "parent_commit": "abc",
            "files": ["f.md"], "action": "merge", "scope": "canonical",
        },
        "approver": "HUMAIN",
        "expires_at": "2099-01-01T00:00:00Z",
        "nonce": "n-legacy",
        "justification": "test",
    }
    s, _ = _post(f"{server_url}/api/go", body)
    assert s == 201


# --- Mode strict (au moins un noeud enregistre) ---

def test_strict_mode_missing_token_401(server_url):
    _register(server_url, "n-analyst", ["ANALYST"])
    s, body = _post(f"{server_url}/api/opinions", _opinion())
    assert s == 401
    assert body["code"] == "AUTH_REQUIRED"


def test_strict_mode_valid_token_ok(server_url):
    token = _register(server_url, "n-analyst", ["ANALYST"])
    s, _ = _post(
        f"{server_url}/api/opinions", _opinion(),
        headers={"X-Node-Token": token},
    )
    assert s == 201


def test_strict_mode_wrong_role_403(server_url):
    token = _register(server_url, "n-1m", ["1M"])
    s, body = _post(
        f"{server_url}/api/opinions", _opinion(),
        headers={"X-Node-Token": token},
    )
    assert s == 403
    assert body["code"] == "AUTH_REJECTED"
    assert body["error"] == "ACCESS_DENIED"


def test_strict_mode_unknown_token_403(server_url):
    _register(server_url, "n-analyst", ["ANALYST"])
    s, body = _post(
        f"{server_url}/api/opinions", _opinion(),
        headers={"X-Node-Token": "garbage"},
    )
    assert s == 403
    assert body["error"] == "UNKNOWN"


def test_strict_mode_revoked_token_403(server_url):
    token = _register(server_url, "n-analyst", ["ANALYST"])
    _post(f"{server_url}/api/nodes/n-analyst/revoke", {"reason": "gone"})
    s, body = _post(
        f"{server_url}/api/opinions", _opinion(),
        headers={"X-Node-Token": token},
    )
    assert s == 403
    assert body["error"] == "REVOKED"


def test_strict_mode_close_requires_token(server_url):
    token = _register(server_url, "n-analyst", ["ANALYST"])
    _post(f"{server_url}/api/opinions", _opinion(), headers={"X-Node-Token": token})
    s, body = _post(
        f"{server_url}/api/deliberations/del-1/close",
        headers={"X-Node-Token": token},
    )
    assert s == 403
    assert body["code"] == "AUTH_REJECTED"


def test_strict_mode_close_with_main_lead_token(server_url):
    tok_a = _register(server_url, "n-analyst", ["ANALYST"])
    tok_ml = _register(server_url, "n-ml", ["MAIN-LEAD"])
    _post(f"{server_url}/api/opinions", _opinion(), headers={"X-Node-Token": tok_a})
    s, _ = _post(
        f"{server_url}/api/deliberations/del-1/close",
        headers={"X-Node-Token": tok_ml},
    )
    assert s == 200


def test_strict_mode_go_requires_main_lead(server_url):
    tok_ml = _register(server_url, "n-ml", ["MAIN-LEAD"])
    tok_a = _register(server_url, "n-analyst", ["ANALYST"])
    body = {
        "manifest": {
            "repo": "r", "branch": "main", "parent_commit": "abc",
            "files": ["f.md"], "action": "merge", "scope": "canonical",
        },
        "approver": "HUMAIN",
        "expires_at": "2099-01-01T00:00:00Z",
        "nonce": "n-strict",
        "justification": "test",
    }
    s1, body1 = _post(f"{server_url}/api/go", body, headers={"X-Node-Token": tok_a})
    assert s1 == 403
    assert body1["error"] == "ACCESS_DENIED"
    s2, _ = _post(f"{server_url}/api/go", body, headers={"X-Node-Token": tok_ml})
    assert s2 == 201


def test_strict_mode_orchestrator_requires_token(server_url):
    _register(server_url, "n-orch", ["ORCHESTRATOR"])
    body = {
        "operation_id": "echo_analysis",
        "args": {"payload": {"hello": "x"}},
    }
    s, body = _post(f"{server_url}/api/orchestrator/execute", body)
    assert s == 401
    assert body["code"] == "AUTH_REQUIRED"


def test_strict_mode_orchestrator_with_token_ok(server_url):
    tok = _register(server_url, "n-orch", ["ORCHESTRATOR"])
    body = {
        "operation_id": "echo_analysis",
        "args": {"payload": {"hello": "x"}},
    }
    s, resp = _post(
        f"{server_url}/api/orchestrator/execute", body,
        headers={"X-Node-Token": tok},
    )
    assert s == 200
    assert resp["status"] == "EXECUTED"


def test_strict_mode_main_lead_cannot_execute(server_url):
    tok_ml = _register(server_url, "n-ml", ["MAIN-LEAD"])
    body = {
        "operation_id": "echo_analysis",
        "args": {"payload": {"hello": "x"}},
    }
    s, body_resp = _post(
        f"{server_url}/api/orchestrator/execute", body,
        headers={"X-Node-Token": tok_ml},
    )
    assert s == 403
    assert body_resp["error"] == "ACCESS_DENIED"


def test_strict_mode_list_endpoints_still_public(server_url):
    _register(server_url, "n-ml", ["MAIN-LEAD"])
    s, _ = _get(f"{server_url}/api/nodes")
    assert s == 200
    s2, _ = _get(f"{server_url}/api/go")
    assert s2 == 200


def test_strict_mode_synthesize_requires_token(server_url):
    tok_ml = _register(server_url, "n-ml", ["MAIN-LEAD"])
    tok_a = _register(server_url, "n-analyst", ["ANALYST"])
    for aid in ("a1", "a2", "a3"):
        _post(
            f"{server_url}/api/opinions",
            _opinion("del-syn", aid),
            headers={"X-Node-Token": tok_a},
        )
    s, body = _post(f"{server_url}/api/deliberations/del-syn/synthesize")
    assert s == 401
    assert body["code"] == "AUTH_REQUIRED"
    s2, _ = _post(
        f"{server_url}/api/deliberations/del-syn/synthesize",
        headers={"X-Node-Token": tok_ml},
    )
    assert s2 == 200