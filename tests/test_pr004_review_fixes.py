"""PR-004 review fixes: approval semantics, decide validation, SQLite concurrency."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from aladdino.adapters.base import AdapterUnavailableError
from aladdino.adapters.ollama_adapter import OllamaAdapter
from aladdino.api.server import AladdinoControlApp, create_http_server
from aladdino.domain.models import AgentRole, AgentStatus, TaskStatus
from aladdino.storage.sqlite_store import SqliteStore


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
    app = AladdinoControlApp(tmp_path / "pr004.db", config_path=cfg)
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


# ---------- 1. Approval semantics ----------

def test_echo_analysis_with_client_flag_true_requires_approval(live_server):
    base_url, _ = live_server
    code, _, raw = _req(
        base_url,
        "POST",
        "/api/tasks",
        {
            "title": "Echo with explicit human gate",
            "operation_id": "echo_analysis",
            "required_capabilities": ["analysis"],
            "requires_human_approval": True,
        },
    )
    assert code == 201
    task = json.loads(raw)["task"]
    assert task["requires_human_approval"] is True
    assert task["status"] == "BLOCKED"

    code_run, _, _ = _req(base_url, "POST", f"/api/tasks/{task['task_id']}/run", {})
    assert code_run == 409


def test_client_cannot_disable_server_imposed_approval(live_server):
    base_url, _ = live_server
    code, _, raw = _req(
        base_url,
        "POST",
        "/api/tasks",
        {
            "title": "Sensitive with false flag",
            "operation_id": "sensitive_proposal",
            "required_capabilities": ["analysis"],
            "requires_human_approval": False,
        },
    )
    assert code == 201
    task = json.loads(raw)["task"]
    assert task["requires_human_approval"] is True
    assert task["status"] == "BLOCKED"

    code_run, _, _ = _req(base_url, "POST", f"/api/tasks/{task['task_id']}/run", {})
    assert code_run == 409


# ---------- 2. Strict decision validation ----------

def _seed_pending_approval(base_url):
    _req(base_url, "POST", "/api/demo/seed", {})
    _, _, apr_raw = _req(base_url, "GET", "/api/approvals")
    approvals = json.loads(apr_raw)["approvals"]
    pending = [a for a in approvals if a["status"] == "PENDING"]
    assert pending, "expected a pending approval from seed"
    return pending[0]["approval_id"]


@pytest.mark.parametrize("bad_value", ["true", "false", 1, 0, None, ["true"], {"v": True}])
def test_decide_rejects_non_boolean_approved(live_server, bad_value):
    base_url, _ = live_server
    apr_id = _seed_pending_approval(base_url)
    body = {"confirm": True, "decided_by": "HUMAIN", "note": ""}
    if bad_value is not None:
        body["approved"] = bad_value
    code, _, raw = _req(base_url, "POST", f"/api/approvals/{apr_id}/decide", body)
    assert code == 400, f"expected 400 for approved={bad_value!r}, got {code}: {raw}"

    _, _, apr_raw = _req(base_url, "GET", "/api/approvals")
    still = [a for a in json.loads(apr_raw)["approvals"] if a["approval_id"] == apr_id][0]
    assert still["status"] == "PENDING", "rejected decision must not mutate approval"


def test_decide_accepts_boolean_and_returns_identity_notice(live_server):
    base_url, _ = live_server
    apr_id = _seed_pending_approval(base_url)
    code, _, raw = _req(
        base_url,
        "POST",
        f"/api/approvals/{apr_id}/decide",
        {"approved": True, "confirm": True, "decided_by": "HUMAIN"},
    )
    assert code == 200
    payload = json.loads(raw)
    assert payload["approval"]["status"] == "APPROVED"
    assert "notice" in payload
    assert "authentifié" in payload["notice"]


# ---------- 3. SQLite concurrency ----------

def test_sqlite_store_serializes_concurrent_audit_writes(tmp_path):
    store = SqliteStore(tmp_path / "conc.db")

    def write(i):
        store.record_audit("CONC_EVENT", f"worker-{i}", {"i": i}, target_id=f"t-{i}")
        return i

    try:
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(write, range(200)))
        assert sorted(results) == list(range(200))
        events = store.list_audit_events(limit=500)
        conc = [e for e in events if e["event_type"] == "CONC_EVENT"]
        assert len(conc) == 200
    finally:
        store.close()


def test_sqlite_store_serializes_concurrent_task_and_agent_writes(tmp_path):
    store = SqliteStore(tmp_path / "conc2.db")
    from aladdino.domain.models import AgentRecord

    def do_work(i):
        agent = AgentRecord(
            agent_id=f"agent-{i}",
            name=f"Agent {i}",
            role=AgentRole.HAND_1M,
            status=AgentStatus.AVAILABLE,
            responsibilities="load test",
            capabilities=("work",),
        )
        store.upsert_agent(agent)
        return store.get_agent(f"agent-{i}") is not None

    try:
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(do_work, range(100)))
        assert all(results)
        assert len(store.list_agents()) == 100
    finally:
        store.close()


def test_threading_http_server_handles_concurrent_approval_requests(live_server):
    """Exactly one concurrent decision wins; all others receive 409."""
    base_url, app = live_server
    apr_id = _seed_pending_approval(base_url)

    def hit(i):
        code = _req(
            base_url,
            "POST",
            f"/api/approvals/{apr_id}/decide",
            {"approved": True, "confirm": True, "decided_by": f"HUMAIN-{i}"},
        )[0]
        return i, code

    try:
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(hit, range(6)))
    except Exception as exc:
        pytest.fail(f"concurrent decide crashed: {exc}")

    codes = [c for _, c in results]
    winners = [i for i, c in results if c == 200]
    losers = [i for i, c in results if c == 409]
    assert len(winners) == 1, f"expected exactly 1 winner, got {codes}"
    assert len(losers) == 5, f"expected 5 losers, got {codes}"
    assert sorted(codes) == [200, 409, 409, 409, 409, 409]

    final = app.store.get_approval(apr_id)
    assert final is not None
    assert final.status.value == "APPROVED"
    assert final.decided_by == f"HUMAIN-{winners[0]}"

    audits = app.store.list_audit_events(limit=500)
    matching = []
    for e in audits:
        if e["event_type"] != "HUMAN_APPROVAL_DECIDED":
            continue
        detail = e.get("detail")
        if detail is None:
            detail = json.loads(e.get("detail_json") or "{}")
        if detail.get("approval_id") == apr_id:
            matching.append(e)
    assert len(matching) == 1, f"expected exactly 1 audit, got {len(matching)}"
    assert matching[0]["actor"] == f"HUMAIN-{winners[0]}"


def test_decide_approval_rejects_already_decided(tmp_path):
    """Direct coordinator check: second decide on the same approval raises."""
    from aladdino.orchestration.coordinator import (
        ApprovalAlreadyDecidedError,
        MainLeadCoordinator,
    )

    store = SqliteStore(tmp_path / "single.db")
    try:
        coord = MainLeadCoordinator(store)
        coord.register_agent(
            agent_id="a1",
            name="A1",
            role=AgentRole.HAND_1M,
            responsibilities="r",
            capabilities=("work",),
        )
        task = coord.create_task(
            title="Gate",
            description="Needs approval",
            operation_id="sensitive_proposal",
            required_capabilities=("work",),
            requires_human_approval=True,
        )
        approvals = store.list_approvals()
        apr = [a for a in approvals if a.task_id == task.task_id and a.status.value == "PENDING"][0]
        first = coord.decide_approval(apr.approval_id, approved=True, decided_by="H1")
        assert first.status.value == "APPROVED"
        with pytest.raises(ApprovalAlreadyDecidedError):
            coord.decide_approval(apr.approval_id, approved=False, decided_by="H2")
        again = store.get_approval(apr.approval_id)
        assert again.status.value == "APPROVED"
        assert again.decided_by == "H1"
    finally:
        store.close()