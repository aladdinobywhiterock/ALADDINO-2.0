"""End-to-end API and UI tests for PHASE-DEV-004."""

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from aladdino.adapters.base import AdapterUnavailableError
from aladdino.adapters.ollama_adapter import OllamaAdapter
from aladdino.api.server import AladdinoControlApp, create_http_server


def _req(base_url: str, method: str, path: str, body: dict | None = None, headers: dict | None = None):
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
    app = AladdinoControlApp(tmp_path / "ui_test.db", config_path=cfg)
    app.registry.register_adapter(
        "ollama",
        OllamaAdapter(
            transport=lambda *args: (_ for _ in ()).throw(AdapterUnavailableError("simulated offline"))
        ),
    )
    server = create_http_server(app, host="127.0.0.1", port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_port}"
    try:
        yield base_url, app
    finally:
        server.shutdown()
        app.close()


def test_static_ui_and_security_headers(live_server):
    base_url, _ = live_server
    code, headers, html = _req(base_url, "GET", "/")
    assert code == 200
    assert "ALADDINO 2.0" in html
    assert "Content-Security-Policy" in headers

    # Arbitrary .py or .env paths must be refused
    code_py, _, _ = _req(base_url, "GET", "/../server.py")
    assert code_py == 404

    # Host header mismatch (DNS rebinding guard) must return 403
    code_host, _, _ = _req(base_url, "GET", "/api/health", headers={"Host": "evil.example.com"})
    assert code_host == 403


def test_demo_seed_tasks_errors_models_and_human_approval_flow(live_server):
    base_url, app = live_server

    # Seed clearly marked demo data
    code, _, raw = _req(base_url, "POST", "/api/demo/seed", {})
    assert code == 200
    assert json.loads(raw)["is_demo"] is True

    _, _, dash_raw = _req(base_url, "GET", "/api/dashboard")
    dash = json.loads(dash_raw)
    assert dash["has_demo_data"] is True
    assert dash["approvals_pending"] == 1

    # Errors view includes offline demo-2m agent
    _, _, err_raw = _req(base_url, "GET", "/api/errors")
    errors = json.loads(err_raw)["errors"]
    assert any(e["id"] == "demo-2m-offline" for e in errors)

    # Sensitive task cannot run before human approval
    code_run_blocked, _, _ = _req(base_url, "POST", "/api/tasks/DEMO-TASK-002/run", {})
    assert code_run_blocked == 409

    # Human approval without confirm=true must be rejected
    _, _, apr_raw = _req(base_url, "GET", "/api/approvals")
    apr_id = json.loads(apr_raw)["approvals"][0]["approval_id"]

    code_no_confirm, _, _ = _req(
        base_url,
        "POST",
        f"/api/approvals/{apr_id}/decide",
        {"approved": True, "confirm": False},
    )
    assert code_no_confirm == 400

    # Explicit confirmation approves and unblocks sensitive task
    code_ok, _, _ = _req(
        base_url,
        "POST",
        f"/api/approvals/{apr_id}/decide",
        {"approved": True, "confirm": True, "decided_by": "HUMAIN"},
    )
    assert code_ok == 200

    code_run_ok, _, run_raw = _req(base_url, "POST", "/api/tasks/DEMO-TASK-002/run", {})
    assert code_run_ok == 200
    assert json.loads(run_raw)["task"]["status"] == "DONE"

    # Model config rejects raw secrets
    code_secret, _, _ = _req(
        base_url,
        "POST",
        "/api/models",
        {"id": "bad", "provider": "remote_api", "model_name": "x", "api_key": "sk-1234567890"},
    )
    assert code_secret == 403

    # Safe model config + task creation + execution + models/executions endpoints
    code_m_ok, _, _ = _req(
        base_url,
        "POST",
        "/api/models",
        {
            "id": "custom-sim",
            "provider": "deepseek_harness",
            "model_name": "ds-test",
            "enabled": True,
        },
    )
    assert code_m_ok == 200
    code_models_get, _, models_raw = _req(base_url, "GET", "/api/models")
    assert code_models_get == 200
    assert any(c["id"] == "custom-sim" for c in json.loads(models_raw)["configs"])

    code_t_create, _, t_raw = _req(
        base_url,
        "POST",
        "/api/tasks",
        {
            "title": "Analyse manuelle UI",
            "operation_id": "echo_analysis",
            "required_capabilities": ["analysis"],
        },
    )
    assert code_t_create == 201
    created_tid = json.loads(t_raw)["task"]["task_id"]
    code_t_run, _, t_run_raw = _req(base_url, "POST", f"/api/tasks/{created_tid}/run", {})
    assert code_t_run == 200
    assert json.loads(t_run_raw)["task"]["status"] == "DONE"

    code_execs, _, execs_raw = _req(base_url, "GET", "/api/executions")
    assert code_execs == 200
    assert len(json.loads(execs_raw)["executions"]) >= 3

    # Audit trail records human approval decision
    _, _, msgs_raw = _req(base_url, "GET", "/api/messages")
    audits = json.loads(msgs_raw)["audit_events"]
    assert any(e["event_type"] == "HUMAN_APPROVAL_DECIDED" for e in audits)


def test_api_enforces_server_side_human_approval(live_server):
    base_url, _ = live_server
    _req(base_url, "POST", "/api/demo/seed", {})

    code, _, raw = _req(
        base_url,
        "POST",
        "/api/tasks",
        {
            "title": "Sensitive bypass attempt",
            "operation_id": "sensitive_proposal",
            "required_capabilities": ["analysis"],
            "requires_human_approval": False,
        },
    )
    assert code == 201
    task = json.loads(raw)["task"]
    tid = task["task_id"]
    assert task["status"] == "BLOCKED"

    code_run, _, _ = _req(base_url, "POST", f"/api/tasks/{tid}/run", {})
    assert code_run == 409

    _, _, apr_raw = _req(base_url, "GET", "/api/approvals")
    approvals = json.loads(apr_raw)["approvals"]
    assert any(a["task_id"] == tid and a["status"] == "PENDING" for a in approvals)