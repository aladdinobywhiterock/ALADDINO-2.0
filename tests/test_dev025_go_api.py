"""Tests DEV-025 — endpoints HTTP GO + orchestrator execute (governance)."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from aladdino.api.server import AladdinoControlApp, create_http_server


def _now_plus(hours: int) -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat()


def _manifest(parent_commit: str = "62baf4d") -> dict:
    return {
        "repo": "github.com/aladdinobywhiterock/ALADDINO-2.0",
        "branch": "main",
        "parent_commit": parent_commit,
        "files": ["TASKS.md"],
        "action": "merge",
        "scope": "canonical",
    }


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


def _create_go(base_url, nonce="n-1", go_id=None, manifest=None):
    body = {
        "manifest": manifest or _manifest(),
        "approver": "HUMAIN",
        "expires_at": _now_plus(1),
        "nonce": nonce,
        "justification": "test GO",
    }
    if go_id:
        body["go_id"] = go_id
    return _post(f"{base_url}/api/go", body)


# --- GO endpoints ---

def test_create_go_returns_201(server_url):
    s, body = _create_go(server_url)
    assert s == 201
    assert body["go_id"].startswith("go-")
    assert body["manifest_hash"].startswith("sha256:")
    assert body["nonce"] == "n-1"


def test_create_go_rejects_bad_manifest(server_url):
    body = {
        "manifest": {"repo": "r"},  # missing fields
        "approver": "HUMAIN",
        "expires_at": _now_plus(1),
        "nonce": "n-bad",
        "justification": "test",
    }
    s, resp = _post(f"{server_url}/api/go", body)
    assert s == 400


def test_get_go_by_id(server_url):
    s, created = _create_go(server_url)
    go_id = created["go_id"]
    s, got = _get(f"{server_url}/api/go/{go_id}")
    assert s == 200
    assert got["go_id"] == go_id
    assert got["approver"] == "HUMAIN"
    assert got["consumed_at"] is None


def test_list_go(server_url):
    _create_go(server_url, nonce="n-1")
    _create_go(server_url, nonce="n-2")
    s, body = _get(f"{server_url}/api/go")
    assert s == 200
    assert len(body["items"]) == 2


def test_get_go_404(server_url):
    s, _ = _get(f"{server_url}/api/go/does-not-exist")
    assert s == 404


# --- orchestrator execute ---

def test_execute_echo_analysis(server_url):
    body = {
        "operation_id": "echo_analysis",
        "args": {"payload": {"hello": "world"}},
    }
    s, resp = _post(f"{server_url}/api/orchestrator/execute", body)
    assert s == 200
    assert resp["status"] == "EXECUTED"
    assert resp["result"] == {"hello": "world"}
    assert resp["go_consumed_nonce"] is None


def test_execute_forbidden_operation(server_url):
    body = {
        "operation_id": "RUN_SHELL",
        "args": {"cmd": "ls"},
    }
    s, resp = _post(f"{server_url}/api/orchestrator/execute", body)
    assert s == 400
    assert resp["code"] == "ALLOWLIST_REJECTED"


def test_execute_unknown_operation(server_url):
    body = {"operation_id": "nonexistent_op", "args": {}}
    s, resp = _post(f"{server_url}/api/orchestrator/execute", body)
    assert s == 400
    assert resp["code"] == "ALLOWLIST_REJECTED"


def test_execute_merge_unknown_go_403(server_url):
    body = {
        "operation_id": "merge_staging_to_canonical",
        "args": {
            "staging_path": "/tmp/s",
            "canonical_branch": "main",
            "go_id": "go-unknown",
        },
        "manifest": _manifest(),
    }
    s, resp = _post(f"{server_url}/api/orchestrator/execute", body)
    assert s == 403
    assert resp["code"] == "GO_REJECTED"
    assert resp["error"] == "NOT_FOUND"


def test_execute_merge_missing_manifest_400(server_url):
    body = {
        "operation_id": "merge_staging_to_canonical",
        "args": {
            "staging_path": "/tmp/s",
            "canonical_branch": "main",
            "go_id": "go-x",
        },
    }
    s, resp = _post(f"{server_url}/api/orchestrator/execute", body)
    assert s == 400
    assert resp["code"] == "GO_MISSING"


def test_execute_merge_with_valid_go(server_url):
    """GO consumed even if operation path is invalid (out of sandbox)."""
    s, created = _create_go(server_url, nonce="n-merge")
    assert s == 201
    go_id = created["go_id"]
    body = {
        "operation_id": "merge_staging_to_canonical",
        "args": {
            "staging_path": "/tmp/s",
            "canonical_branch": "main",
            "go_id": go_id,
        },
        "manifest": _manifest(),
    }
    s, resp = _post(f"{server_url}/api/orchestrator/execute", body)
    assert s == 400
    assert resp["status"] == "REJECTED"
    assert resp["go_consumed_nonce"] == "n-merge"


def test_execute_merge_replay_refused(server_url):
    s, created = _create_go(server_url, nonce="n-replay")
    go_id = created["go_id"]
    body = {
        "operation_id": "merge_staging_to_canonical",
        "args": {
            "staging_path": "/tmp/s",
            "canonical_branch": "main",
            "go_id": go_id,
        },
        "manifest": _manifest(),
    }
    s1, _ = _post(f"{server_url}/api/orchestrator/execute", body)
    assert s1 == 400
    s2, resp2 = _post(f"{server_url}/api/orchestrator/execute", body)
    assert s2 == 403
    assert resp2["code"] == "GO_REJECTED"
    assert resp2["error"] == "ALREADY_CONSUMED"


def test_execute_merge_manifest_mismatch(server_url):
    s, created = _create_go(server_url, nonce="n-mismatch", manifest=_manifest("62baf4d"))
    go_id = created["go_id"]
    body = {
        "operation_id": "merge_staging_to_canonical",
        "args": {
            "staging_path": "/tmp/s",
            "canonical_branch": "main",
            "go_id": go_id,
        },
        "manifest": _manifest("deadbeef"),  # different parent_commit
    }
    s, resp = _post(f"{server_url}/api/orchestrator/execute", body)
    assert s == 403
    assert resp["code"] == "GO_REJECTED"
    assert resp["error"] == "MANIFEST_MISMATCH"


def test_execute_after_mismatch_still_works(server_url):
    s, created = _create_go(server_url, nonce="n-retry", manifest=_manifest("62baf4d"))
    go_id = created["go_id"]
    wrong = {
        "operation_id": "merge_staging_to_canonical",
        "args": {"staging_path": "/tmp/s", "canonical_branch": "main", "go_id": go_id},
        "manifest": _manifest("deadbeef"),
    }
    s1, _ = _post(f"{server_url}/api/orchestrator/execute", wrong)
    assert s1 == 403
    good = {
        "operation_id": "merge_staging_to_canonical",
        "args": {"staging_path": "/tmp/s", "canonical_branch": "main", "go_id": go_id},
        "manifest": _manifest("62baf4d"),
    }
    s2, resp2 = _post(f"{server_url}/api/orchestrator/execute", good)
    assert s2 == 400
    assert resp2["go_consumed_nonce"] == "n-retry"