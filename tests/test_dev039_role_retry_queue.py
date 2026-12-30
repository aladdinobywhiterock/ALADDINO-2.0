"""DEV-039 — durable ROLE_UNAVAILABLE queue and idempotent bounded retries."""

from __future__ import annotations

import json
import sqlite3
import threading
import urllib.request
from pathlib import Path

import pytest

from aladdino.api.server import AladdinoControlApp, create_http_server
from aladdino.domain.models import AgentRole, AgentStatus, TaskStatus
from aladdino.orchestration.coordinator import NoEligibleAgentError


@pytest.fixture()
def app(tmp_path):
    config = Path(__file__).resolve().parents[1] / "config" / "aladdino.example.json"
    instance = AladdinoControlApp(tmp_path / "dev039.db", config_path=str(config))
    try:
        yield instance
    finally:
        instance.close()


def _task(app, task_id="task-role-retry"):
    return app.coordinator.create_task(
        task_id=task_id,
        title="Role-bound task",
        description="Must remain on its declared role",
        operation_id="echo_analysis",
        preferred_role=AgentRole.HAND_2M,
        payload={"safe": True},
    )


def _make_due(app, task_id):
    with app.store._conn:
        app.store._conn.execute(
            "UPDATE role_retry_queue SET next_attempt_at='2000-01-01T00:00:00Z' WHERE task_id=?",
            (task_id,),
        )


def test_role_unavailable_enqueues_one_durable_idempotent_item(app):
    task = _task(app)
    for _ in range(2):
        with pytest.raises(NoEligibleAgentError):
            app.engine.execute_task(task.task_id)

    items = app.store.list_role_retries()
    assert len(items) == 1
    assert items[0]["retry_key"] == f"role-unavailable:{task.task_id}"
    assert items[0]["status"] == "PENDING"
    assert items[0]["attempts"] == 0
    saved = app.store.get_task(task.task_id)
    assert saved.status == TaskStatus.TODO
    assert "Aucun agent disponible" in (saved.last_error or "")


def test_role_retry_processes_after_matching_agent_becomes_available(app):
    task = _task(app)
    with pytest.raises(NoEligibleAgentError):
        app.engine.execute_task(task.task_id)
    _make_due(app, task.task_id)
    app.coordinator.register_agent(
        agent_id="agent-2m", name="2M", role=AgentRole.HAND_2M,
        responsibilities="2M execution", capabilities=("analysis",),
    )

    result = app.engine.process_role_retries(limit=5)

    assert result["processed"] == 1
    assert result["items"][0]["status"] == "COMPLETED"
    assert result["items"][0]["attempts"] == 1
    saved = app.store.get_task(task.task_id)
    assert saved.status == TaskStatus.DONE
    assert saved.last_error is None
    assert app.store.list_role_retries()[0]["status"] == "COMPLETED"
    events = app.store.list_audit_events(limit=20)
    assert any(e["event_type"] == "ROLE_RETRY_ENQUEUED" for e in events)
    assert any(e["event_type"] == "ROLE_RETRY_PROCESSED" for e in events)


def test_assigned_but_busy_agent_enters_role_retry_queue(app):
    task = _task(app)
    app.coordinator.register_agent(
        agent_id="assigned-2m", name="2M", role=AgentRole.HAND_2M,
        responsibilities="2M execution", capabilities=("analysis",),
    )
    app.coordinator.assign_task(task.task_id, agent_id="assigned-2m")
    app.coordinator.set_agent_status(
        "assigned-2m", AgentStatus.BUSY,
        "already processing another task",
    )

    with pytest.raises(NoEligibleAgentError):
        app.engine.execute_task(task.task_id)
    assert app.store.list_role_retries()[0]["status"] == "PENDING"

    app.coordinator.set_agent_status(
        "assigned-2m", AgentStatus.AVAILABLE,
    )
    _make_due(app, task.task_id)
    result = app.engine.process_role_retries(limit=1)
    assert result["items"][0]["status"] == "COMPLETED"
    assert app.store.get_task(task.task_id).status == TaskStatus.DONE


def test_role_retry_uses_bounded_exponential_backoff_and_exhausts(app):
    task = _task(app)
    app.store.enqueue_role_retry(task.task_id, "no role", max_attempts=2)
    _make_due(app, task.task_id)

    first = app.store.claim_due_role_retries(limit=1)
    assert len(first) == 1
    pending = app.store.finish_role_retry(task.task_id, lease_token=first[0]["lease_token"], error="still unavailable")
    assert pending["status"] == "PENDING"
    assert pending["attempts"] == 1
    assert pending["next_attempt_at"] > "2000-01-01T00:00:00Z"

    _make_due(app, task.task_id)
    second = app.store.claim_due_role_retries(limit=1)
    assert len(second) == 1
    exhausted = app.store.finish_role_retry(task.task_id, lease_token=second[0]["lease_token"], error="still unavailable")
    assert exhausted["status"] == "EXHAUSTED"
    assert exhausted["attempts"] == 2
    assert app.store.claim_due_role_retries(limit=1) == []


def test_retry_claim_is_atomic_and_idempotent(app):
    task = _task(app)
    app.store.enqueue_role_retry(task.task_id, "no role")
    _make_due(app, task.task_id)
    results = []
    lock = threading.Lock()

    def claim():
        value = app.store.claim_due_role_retries(limit=1)
        with lock:
            results.extend(value)

    workers = [threading.Thread(target=claim) for _ in range(4)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join(timeout=5)

    assert len(results) == 1
    assert results[0]["task_id"] == task.task_id
    assert results[0]["attempts"] == 1


def test_expired_retry_lease_can_be_reclaimed_but_stale_worker_cannot_finish(app):
    task = _task(app)
    app.store.enqueue_role_retry(task.task_id, "no role")
    _make_due(app, task.task_id)
    first = app.store.claim_due_role_retries(limit=1, lease_seconds=30)
    assert len(first) == 1
    old_token = first[0]["lease_token"]

    with app.store._conn:
        app.store._conn.execute(
            "UPDATE role_retry_queue SET lease_until='2000-01-01T00:00:00Z' WHERE task_id=?",
            (task.task_id,),
        )
    second = app.store.claim_due_role_retries(limit=1, lease_seconds=30)
    assert len(second) == 1
    assert second[0]["lease_token"] != old_token
    with pytest.raises(ValueError, match="Lease"):
        app.store.finish_role_retry(task.task_id, lease_token=old_token, error="stale")
    finished = app.store.finish_role_retry(
        task.task_id, lease_token=second[0]["lease_token"], error="still unavailable",
    )
    assert finished["status"] == "PENDING"
    assert finished["attempts"] == 2


def test_expired_lease_at_attempt_limit_becomes_exhausted(app):
    task = _task(app)
    app.store.enqueue_role_retry(task.task_id, "no role", max_attempts=1)
    _make_due(app, task.task_id)
    claimed = app.store.claim_due_role_retries(limit=1, lease_seconds=30)
    assert len(claimed) == 1
    with app.store._conn:
        app.store._conn.execute(
            "UPDATE role_retry_queue SET lease_until='2000-01-01T00:00:00Z' WHERE task_id=?",
            (task.task_id,),
        )
    assert app.store.claim_due_role_retries(limit=1) == []
    item = app.store.list_role_retries()[0]
    assert item["status"] == "EXHAUSTED"
    assert item["attempts"] == 1
    assert "lease_token" not in item


def test_role_retry_queue_survives_store_reopen(tmp_path):
    config = Path(__file__).resolve().parents[1] / "config" / "aladdino.example.json"
    db = tmp_path / "durable.db"
    app = AladdinoControlApp(db, config_path=str(config))
    task = _task(app)
    app.store.enqueue_role_retry(task.task_id, "role missing", initial_delay_seconds=60)
    app.close()

    reopened = AladdinoControlApp(db, config_path=str(config))
    try:
        items = reopened.store.list_role_retries()
        assert len(items) == 1
        assert items[0]["task_id"] == task.task_id
        assert items[0]["status"] == "PENDING"
    finally:
        reopened.close()


def test_role_retry_api_lists_queue_and_requires_orchestrator_token(app):
    server = create_http_server(app, host="127.0.0.1", port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    task = _task(app)
    app.store.enqueue_role_retry(task.task_id, "role missing", initial_delay_seconds=60)
    try:
        with urllib.request.urlopen(f"{base}/api/role-retries", timeout=5) as response:
            payload = json.loads(response.read())
        assert response.status == 200
        assert payload["count"] == 1
        assert payload["items"][0]["task_id"] == task.task_id
        assert "lease_token" not in payload["items"][0]

        register = urllib.request.Request(
            f"{base}/api/nodes",
            data=json.dumps({"node_id": "retry-orchestrator", "roles": ["ORCHESTRATOR"]}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(register, timeout=5) as response:
            token = json.loads(response.read())["token"]

        request = urllib.request.Request(
            f"{base}/api/role-retries/process",
            data=b'{"limit":1}',
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(Exception) as unauthorized:
            urllib.request.urlopen(request, timeout=5)
        assert getattr(unauthorized.value, "code", None) == 401

        missing_confirm = urllib.request.Request(
            f"{base}/api/role-retries/process",
            data=b'{"limit":1}',
            headers={"Content-Type": "application/json", "X-Node-Token": token},
            method="POST",
        )
        with pytest.raises(Exception) as unconfirmed:
            urllib.request.urlopen(missing_confirm, timeout=5)
        assert getattr(unconfirmed.value, "code", None) == 400

        authorized = urllib.request.Request(
            f"{base}/api/role-retries/process",
            data=b'{"limit":1,"confirm":true}',
            headers={"Content-Type": "application/json", "X-Node-Token": token},
            method="POST",
        )
        with urllib.request.urlopen(authorized, timeout=5) as response:
            processed = json.loads(response.read())
        assert response.status == 200
        assert processed["processed"] == 0  # backoff not yet elapsed
        assert app.store.list_role_retries()[0]["status"] == "PENDING"
    finally:
        server.shutdown()
        server.server_close()


def test_lease_lost_during_batch_does_not_abort_other_retries(app, monkeypatch):
    task_a = _task(app, "task-lease-a")
    task_b = _task(app, "task-lease-b")
    for agent_id in ("agent-a", "agent-b"):
        app.coordinator.register_agent(
            agent_id=agent_id, name=agent_id, role=AgentRole.HAND_2M,
            responsibilities="2M execution", capabilities=("analysis",),
        )
    app.coordinator.assign_task(task_a.task_id, agent_id="agent-a")
    app.coordinator.assign_task(task_b.task_id, agent_id="agent-b")
    app.store.enqueue_role_retry(task_a.task_id, "no role")
    app.store.enqueue_role_retry(task_b.task_id, "no role")
    _make_due(app, task_a.task_id)
    _make_due(app, task_b.task_id)
    real_finish = app.store.finish_role_retry

    def flaky_finish(task_id, **kwargs):
        if task_id == task_a.task_id:
            raise ValueError("Lease de retry expir\u00e9 ou remplac\u00e9")
        return real_finish(task_id, **kwargs)

    monkeypatch.setattr(app.store, "finish_role_retry", flaky_finish)

    result = app.engine.process_role_retries(limit=5)

    assert result["processed"] == 2
    outcomes = {item["task_id"]: item["outcome"] for item in result["items"]}
    assert outcomes[task_a.task_id] == "LEASE_LOST"
    assert outcomes[task_b.task_id] == "COMPLETED"
    events = app.store.list_audit_events(limit=50)
    assert any(e["event_type"] == "ROLE_RETRY_LEASE_LOST" for e in events)
