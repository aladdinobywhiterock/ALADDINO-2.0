"""Tests DEV-033 — operations reelles (sandbox, audit, HTTP)."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from aladdino.api.server import AladdinoControlApp, create_http_server
from aladdino.orchestration.audit_journal import AuditJournal
from aladdino.orchestration.operations import (
    op_deploy_pilot,
    op_merge_staging_to_canonical,
    op_rollback_deploy,
)
from aladdino.orchestration.sandbox import Sandbox, SandboxError


@pytest.fixture()
def server_ctx(tmp_path):
    cfg = Path(__file__).resolve().parents[1] / "config" / "aladdino.example.json"
    app = AladdinoControlApp(tmp_path / "ui_test.db", config_path=str(cfg))
    server = create_http_server(app, host="127.0.0.1", port=0)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", tmp_path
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
        body = e.read()
        try: body = json.loads(body)
        except Exception: pass
        return e.code, body


def _get(url):
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def _manifest():
    return {
        "repo": "github.com/aladdinobywhiterock/ALADDINO-2.0",
        "branch": "main",
        "parent_commit": "abc123",
        "files": ["TASKS.md"],
        "action": "merge",
        "scope": "canonical",
    }


def _create_go(base_url, nonce="n-1"):
    body = {
        "manifest": _manifest(),
        "approver": "HUMAIN",
        "expires_at": "2099-01-01T00:00:00Z",
        "nonce": nonce,
        "justification": "test",
    }
    return _post(f"{base_url}/api/go", body)


# --- Sandbox ---

def test_sandbox_resolve_inside(tmp_path):
    sb = Sandbox(tmp_path / "sb")
    p = sb.resolve_inside("staging/foo")
    assert str(p).startswith(str(sb.root))


def test_sandbox_resolve_outside_refused(tmp_path):
    sb = Sandbox(tmp_path / "sb")
    with pytest.raises(SandboxError):
        sb.resolve_inside("../../etc/passwd")


def test_sandbox_creates_subdirs(tmp_path):
    sb = Sandbox(tmp_path / "sb")
    for sub in ("staging", "canonical", "deploy", "deploy_backup"):
        assert (sb.root / sub).is_dir()


# --- AuditJournal ---

def test_audit_record_and_list(tmp_path):
    aj = AuditJournal(tmp_path / "audit.db")
    try:
        eid = aj.record(operation_id="echo_analysis", outcome="EXECUTED",
                       role="ORCHESTRATOR", target="/x", detail={"n": 1})
        assert eid.startswith("evt-")
        events = aj.list()
        assert len(events) == 1
        assert events[0]["operation_id"] == "echo_analysis"
        assert events[0]["outcome"] == "EXECUTED"
        assert aj.count() == 1
    finally:
        aj.close()


# --- Operations ---

def test_op_merge_happy(tmp_path):
    sb = Sandbox(tmp_path / "sb")
    aj = AuditJournal(tmp_path / "audit.db")
    try:
        staging = sb.root / "staging" / "chg-1"
        staging.mkdir(parents=True)
        (staging / "foo.md").write_text("hello")
        (staging / "sub").mkdir()
        (staging / "sub" / "bar.txt").write_text("world")
        result = op_merge_staging_to_canonical(
            {"staging_path": "staging/chg-1", "canonical_branch": "main"},
            sb, aj, role="ORCHESTRATOR", go_id="go-1",
        )
        assert result.ok is True
        assert result.detail["files_copied"] == 2
        assert (sb.root / "canonical" / "main" / "foo.md").read_text() == "hello"
        assert (sb.root / "canonical" / "main" / "sub" / "bar.txt").read_text() == "world"
        assert aj.count() == 1
    finally:
        aj.close()


def test_op_merge_outside_sandbox_rejected(tmp_path):
    sb = Sandbox(tmp_path / "sb")
    aj = AuditJournal(tmp_path / "audit.db")
    try:
        result = op_merge_staging_to_canonical(
            {"staging_path": "../../etc", "canonical_branch": "main"},
            sb, aj,
        )
        assert result.ok is False
        assert "hors sandbox" in result.error
    finally:
        aj.close()


def test_op_merge_missing_staging_rejected(tmp_path):
    sb = Sandbox(tmp_path / "sb")
    aj = AuditJournal(tmp_path / "audit.db")
    try:
        result = op_merge_staging_to_canonical(
            {"staging_path": "staging/nope", "canonical_branch": "main"},
            sb, aj,
        )
        assert result.ok is False
        assert "introuvable" in result.error
    finally:
        aj.close()


def test_op_deploy_happy(tmp_path):
    sb = Sandbox(tmp_path / "sb")
    aj = AuditJournal(tmp_path / "audit.db")
    try:
        canon = sb.root / "canonical" / "main"
        canon.mkdir(parents=True)
        (canon / "app.tar.gz").write_text("artifact content")
        result = op_deploy_pilot(
            {"artifact_sha256": "sha256:app", "target": "app.tar.gz"},
            sb, aj, role="ORCHESTRATOR", go_id="go-1",
        )
        assert result.ok is True
        assert result.detail["target"].endswith("app.tar.gz")
        assert (sb.root / "deploy" / "app.tar.gz").read_text() == "artifact content"
        # pas de backup la premiere fois
        assert result.detail["backup"] is None
    finally:
        aj.close()


def test_op_deploy_creates_backup(tmp_path):
    sb = Sandbox(tmp_path / "sb")
    aj = AuditJournal(tmp_path / "audit.db")
    try:
        canon = sb.root / "canonical" / "main"
        canon.mkdir(parents=True)
        (canon / "app.tar.gz").write_text("v2")
        deploy = sb.root / "deploy"
        deploy.mkdir(exist_ok=True)
        (deploy / "app.tar.gz").write_text("v1")
        result = op_deploy_pilot(
            {"artifact_sha256": "sha256:app", "target": "app.tar.gz"},
            sb, aj,
        )
        assert result.ok is True
        assert result.detail["backup"] is not None
        assert (sb.root / "deploy" / "app.tar.gz").read_text() == "v2"
    finally:
        aj.close()


def test_op_deploy_missing_artifact(tmp_path):
    sb = Sandbox(tmp_path / "sb")
    aj = AuditJournal(tmp_path / "audit.db")
    try:
        result = op_deploy_pilot(
            {"artifact_sha256": "sha256:nope", "target": "app.tar.gz"},
            sb, aj,
        )
        assert result.ok is False
        assert "introuvable" in result.error
    finally:
        aj.close()


def test_op_rollback_happy(tmp_path):
    sb = Sandbox(tmp_path / "sb")
    aj = AuditJournal(tmp_path / "audit.db")
    try:
        (sb.root / "deploy").mkdir(exist_ok=True)
        (sb.root / "deploy" / "app.tar.gz").write_text("v2")
        (sb.root / "deploy_backup").mkdir(exist_ok=True)
        (sb.root / "deploy_backup" / "app.tar.gz.20261217T000000").write_text("v1")
        result = op_rollback_deploy(
            {"target": "app.tar.gz", "to_version": "20261217T000000"},
            sb, aj,
        )
        assert result.ok is True
        assert (sb.root / "deploy" / "app.tar.gz").read_text() == "v1"
    finally:
        aj.close()


def test_op_rollback_missing_backup(tmp_path):
    sb = Sandbox(tmp_path / "sb")
    aj = AuditJournal(tmp_path / "audit.db")
    try:
        result = op_rollback_deploy(
            {"target": "app.tar.gz", "to_version": "nope"},
            sb, aj,
        )
        assert result.ok is False
        assert "introuvable" in result.error
    finally:
        aj.close()


# --- HTTP end-to-end ---

def test_http_merge_end_to_end(server_ctx):
    url, tmp_path = server_ctx
    sb = tmp_path / "sandbox"
    staging = sb / "staging" / "chg-1"
    staging.mkdir(parents=True)
    (staging / "foo.md").write_text("hello")

    s, created = _create_go(url, nonce="n-merge")
    assert s == 201
    go_id = created["go_id"]
    body = {
        "operation_id": "merge_staging_to_canonical",
        "args": {
            "staging_path": "staging/chg-1",
            "canonical_branch": "main",
            "go_id": go_id,
        },
        "manifest": _manifest(),
    }
    s, resp = _post(f"{url}/api/orchestrator/execute", body)
    assert s == 200
    assert resp["status"] == "EXECUTED"
    assert resp["detail"]["files_copied"] == 1
    assert (sb / "canonical" / "main" / "foo.md").read_text() == "hello"
    # Audit log recorded
    s2, audit_resp = _get(f"{url}/api/audit")
    assert s2 == 200
    ops = [e["operation_id"] for e in audit_resp["items"]]
    assert "merge_staging_to_canonical" in ops


def test_http_deploy_end_to_end(server_ctx):
    url, tmp_path = server_ctx
    canon = tmp_path / "sandbox" / "canonical" / "main"
    canon.mkdir(parents=True)
    (canon / "app.tar.gz").write_text("v1")
    s, created = _create_go(url, nonce="n-deploy")
    go_id = created["go_id"]
    body = {
        "operation_id": "deploy_pilot",
        "args": {
            "artifact_sha256": "sha256:app",
            "target": "app.tar.gz",
            "go_id": go_id,
        },
        "manifest": _manifest(),
    }
    s, resp = _post(f"{url}/api/orchestrator/execute", body)
    assert s == 200
    assert resp["status"] == "EXECUTED"
    assert (tmp_path / "sandbox" / "deploy" / "app.tar.gz").read_text() == "v1"


def test_http_merge_outside_sandbox_400(server_ctx):
    url, _tmp = server_ctx
    s, created = _create_go(url, nonce="n-bad")
    go_id = created["go_id"]
    body = {
        "operation_id": "merge_staging_to_canonical",
        "args": {
            "staging_path": "../../etc",
            "canonical_branch": "main",
            "go_id": go_id,
        },
        "manifest": _manifest(),
    }
    s, resp = _post(f"{url}/api/orchestrator/execute", body)
    assert s == 400
    assert resp["status"] == "REJECTED"
    assert resp["go_consumed_nonce"] == "n-bad"


def test_http_audit_list_empty(server_ctx):
    url, _tmp = server_ctx
    s, body = _get(f"{url}/api/audit")
    assert s == 200
    assert body["items"] == []