"""Tests DEV-030 — endpoints HTTP /api/nodes (registre, revocation, verify)."""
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


def _post(url, payload=None):
    data = b"" if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def _get(url):
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def _register(base_url, node_id="n1", roles=("ANALYST",)):
    return _post(f"{base_url}/api/nodes", {"node_id": node_id, "roles": list(roles)})


def test_register_node_returns_201_and_token(server_url):
    s, body = _register(server_url)
    assert s == 201
    assert body["node_id"] == "n1"
    assert body["roles"] == ["ANALYST"]
    assert isinstance(body["token"], str) and len(body["token"]) > 10
    assert "UNE seule fois" in body["note"]


def test_register_duplicate_node_409(server_url):
    _register(server_url)
    s, body = _register(server_url)
    assert s == 409
    assert "deja" in body["error"].lower()


def test_register_unknown_role_409(server_url):
    s, body = _post(f"{server_url}/api/nodes", {"node_id": "n2", "roles": ["PIRATE"]})
    assert s == 409
    assert "inconnu" in body["error"].lower()


def test_register_missing_fields_400(server_url):
    s, body = _post(f"{server_url}/api/nodes", {"node_id": "n3"})
    assert s == 400


def test_list_nodes(server_url):
    _register(server_url, "n1", ("ANALYST",))
    _register(server_url, "n2", ("1M",))
    s, body = _get(f"{server_url}/api/nodes")
    assert s == 200
    ids = {it["node_id"] for it in body["items"]}
    assert ids == {"n1", "n2"}


def test_get_node(server_url):
    _register(server_url, "n1", ("MAIN-LEAD",))
    s, body = _get(f"{server_url}/api/nodes/n1")
    assert s == 200
    assert body["node_id"] == "n1"
    assert body["roles"] == ["MAIN-LEAD"]
    assert body["revoked_at"] is None


def test_get_unknown_node_404(server_url):
    s, _ = _get(f"{server_url}/api/nodes/nope")
    assert s == 404


def test_revoke_node(server_url):
    _register(server_url, "n1", ("ANALYST",))
    s, body = _post(f"{server_url}/api/nodes/n1/revoke", {"reason": "compromised"})
    assert s == 200
    assert body["revoked"] is True
    s2, detail = _get(f"{server_url}/api/nodes/n1")
    assert detail["revoked_at"] is not None
    assert detail["revoked_reason"] == "compromised"


def test_revoke_unknown_404(server_url):
    s, _ = _post(f"{server_url}/api/nodes/nope/revoke", {"reason": "r"})
    assert s == 404


def test_revoke_missing_reason_400(server_url):
    _register(server_url, "n1", ("ANALYST",))
    s, _ = _post(f"{server_url}/api/nodes/n1/revoke", {})
    assert s == 400


def test_revoke_twice_second_404(server_url):
    _register(server_url, "n1", ("ANALYST",))
    s1, _ = _post(f"{server_url}/api/nodes/n1/revoke", {"reason": "r"})
    s2, _ = _post(f"{server_url}/api/nodes/n1/revoke", {"reason": "r2"})
    assert s1 == 200
    assert s2 == 404


def test_verify_ok(server_url):
    s, reg = _register(server_url, "n1", ("ANALYST",))
    token = reg["token"]
    s, body = _post(f"{server_url}/api/nodes/verify", {
        "token": token,
        "action": "WRITE_OPINION",
        "zone": "STAGING_BOARD",
    })
    assert s == 200
    assert body["ok"] is True
    assert body["role"] == "ANALYST"
    assert body["node_id"] == "n1"


def test_verify_unknown_token_403(server_url):
    s, body = _post(f"{server_url}/api/nodes/verify", {
        "token": "garbage",
        "action": "READ_AUDIT",
        "zone": "AUDIT_LOG",
    })
    assert s == 403
    assert body["ok"] is False
    assert body["reason"] == "UNKNOWN"


def test_verify_access_denied_403(server_url):
    s, reg = _register(server_url, "n1", ("ANALYST",))
    token = reg["token"]
    s, body = _post(f"{server_url}/api/nodes/verify", {
        "token": token,
        "action": "WRITE_CANONICAL",
        "zone": "CANONICAL",
    })
    assert s == 403
    assert body["ok"] is False
    assert body["reason"] == "ACCESS_DENIED"


def test_verify_revoked_403(server_url):
    s, reg = _register(server_url, "n1", ("ANALYST",))
    token = reg["token"]
    _post(f"{server_url}/api/nodes/n1/revoke", {"reason": "gone"})
    s, body = _post(f"{server_url}/api/nodes/verify", {
        "token": token,
        "action": "WRITE_OPINION",
        "zone": "STAGING_BOARD",
    })
    assert s == 403
    assert body["ok"] is False
    assert body["reason"] == "REVOKED"


def test_verify_required_role_403(server_url):
    s, reg = _register(server_url, "n1", ("1M",))
    token = reg["token"]
    s, body = _post(f"{server_url}/api/nodes/verify", {
        "token": token,
        "action": "WRITE_SNAPSHOT",
        "zone": "STAGING_1M",
        "required_role": "2M",
    })
    assert s == 403
    assert body["ok"] is False
    assert body["reason"] == "ROLE_FORBIDDEN"


def test_verify_missing_field_400(server_url):
    s, _ = _post(f"{server_url}/api/nodes/verify", {"token": "x"})
    assert s == 400


def test_verify_bad_action_400(server_url):
    s, _ = _post(f"{server_url}/api/nodes/verify", {
        "token": "x", "action": "NOT_AN_ACTION", "zone": "AUDIT_LOG",
    })
    assert s == 400