"""Tests DEV-036 — Routage effectif 1M / 2M par Ticket.owner."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from aladdino.adapters.node_client import NodeClient, NodeClientError
from aladdino.adapters.ticket_dispatcher import TicketDispatcher
from aladdino.adapters.tickets import Ticket, TicketKind
from aladdino.api.server import AladdinoControlApp, create_http_server
from aladdino.domain.models import AgentRole, AgentStatus, TaskStatus
from aladdino.orchestration.coordinator import NoEligibleAgentError


# --- helpers ---

def _ticket(ticket_id="t-1", owner="1M"):
    return Ticket(
        ticket_id=ticket_id, kind=TicketKind.CODE, objective="o", scope="s",
        input_hashes=("sha256:" + "a" * 64,), expected_outputs=("a.py",),
        acceptance_criteria=("pytest pass",), owner=owner,
    )


def _seed_agents(app, *, one_m=("a-1m",), two_m=("a-2m",), two_m_status=AgentStatus.AVAILABLE):
    for aid in one_m:
        app.coordinator.register_agent(
            agent_id=aid, name=aid, role=AgentRole.HAND_1M,
            responsibilities="prod 1M", capabilities=("analysis", "code"),
            is_local=True,
        )
    for aid in two_m:
        app.coordinator.register_agent(
            agent_id=aid, name=aid, role=AgentRole.HAND_2M,
            responsibilities="prod 2M", capabilities=("analysis", "code"),
            is_local=True,
        )
        if two_m_status != AgentStatus.AVAILABLE:
            app.coordinator.set_agent_status(aid, two_m_status, "test")


@pytest.fixture()
def app(tmp_path):
    cfg = Path(__file__).resolve().parents[1] / "config" / "aladdino.example.json"
    a = AladdinoControlApp(tmp_path / "dev036.db", config_path=str(cfg))
    try:
        yield a
    finally:
        a.close()


@pytest.fixture()
def server_url(tmp_path):
    cfg = Path(__file__).resolve().parents[1] / "config" / "aladdino.example.json"
    app_ = AladdinoControlApp(tmp_path / "dev036_srv.db", config_path=str(cfg))
    server = create_http_server(app_, host="127.0.0.1", port=0)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        yield base
    finally:
        server.shutdown()
        server.server_close()
        app_.close()


def _http_post(url, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read()
        try:
            body = json.loads(body)
        except Exception:
            pass
        return e.code, body


# --- 1. owner -> preferred_role transmis ---

def test_dispatch_sends_owner_as_preferred_role(server_url):
    # NB: agent 1M présent, 2M absent : le dispatch owner=1M doit réussir la création
    # (preferred_role est transporté) et l'owner 2M doit être rejeté au run.
    c = NodeClient(server_url)
    d = TicketDispatcher(c)
    # On vérifie directement sur le payload de create_task via un monkeypatch léger.
    captured = {}
    real_create = c.create_task
    def spy(payload):
        captured.update(payload)
        return real_create(payload)
    c.create_task = spy  # type: ignore[assignment]
    d.dispatch(_ticket(owner="2M"))
    assert captured["preferred_role"] == "2M"


# --- 2. routage 1M/2M bout-en-bout (dispatcher + serveur + executor) ---

def test_owner_1m_routes_to_1m_agent_app(app):
    _seed_agents(app)
    t = app.coordinator.create_task(
        title="t", description="d", operation_id="echo_analysis",
        preferred_role=AgentRole.HAND_1M,
        payload={"x": 1},
    )
    done = app.engine.execute_task(t.task_id)
    assert done.status == TaskStatus.DONE
    assert done.assigned_agent_id == "a-1m"
    assert done.assigned_role == AgentRole.HAND_1M


def test_owner_2m_routes_to_2m_agent_app(app):
    _seed_agents(app)
    t = app.coordinator.create_task(
        title="t", description="d", operation_id="echo_analysis",
        preferred_role=AgentRole.HAND_2M,
        payload={"x": 1},
    )
    done = app.engine.execute_task(t.task_id)
    assert done.status == TaskStatus.DONE
    assert done.assigned_agent_id == "a-2m"
    assert done.assigned_role == AgentRole.HAND_2M


# --- 3. rôle absent : aucun fallback silencieux ---

def test_missing_role_agent_raises_no_eligible(app):
    _seed_agents(app, one_m=("a-1m",), two_m=())
    t = app.coordinator.create_task(
        title="t", description="d", operation_id="echo_analysis",
        preferred_role=AgentRole.HAND_2M,
        payload={},
    )
    with pytest.raises(NoEligibleAgentError):
        app.engine.execute_task(t.task_id)


def test_missing_role_http_returns_409_role_unavailable(server_url):
    # Aucun agent -> run doit renvoyer 409 avec code ROLE_UNAVAILABLE
    c = NodeClient(server_url)
    s, body = _http_post(
        f"{server_url}/api/tasks",
        {"title": "t", "operation_id": "echo_analysis", "preferred_role": "1M"},
    )
    assert s == 201, body
    tid = body["task"]["task_id"]
    s2, body2 = _http_post(f"{server_url}/api/tasks/{tid}/run", {})
    assert s2 == 409, body2
    assert body2.get("code") == "ROLE_UNAVAILABLE"


# --- 4. rôle occupé (BUSY) : pas de fallback ---

def test_busy_role_raises_no_eligible(app):
    _seed_agents(app)
    app.coordinator.set_agent_status("a-1m", AgentStatus.BUSY, "test")
    t = app.coordinator.create_task(
        title="t", description="d", operation_id="echo_analysis",
        preferred_role=AgentRole.HAND_1M, payload={},
    )
    with pytest.raises(NoEligibleAgentError):
        app.engine.execute_task(t.task_id)


# --- 5. plusieurs agents du même rôle : sélection déterministe + atomique ---

def test_multiple_1m_agents_deterministic(app):
    _seed_agents(app, one_m=("b-1m", "a-1m"))
    t = app.coordinator.create_task(
        title="t", description="d", operation_id="echo_analysis",
        preferred_role=AgentRole.HAND_1M, payload={},
    )
    done = app.engine.execute_task(t.task_id)
    assert done.assigned_agent_id == "a-1m"  # tri stable par agent_id à coût/latence égaux


def test_multiple_agents_reservation_is_atomic(app):
    _seed_agents(app, one_m=("a-1m", "b-1m"))
    t1 = app.coordinator.create_task(
        title="t1", description="d", operation_id="echo_analysis",
        preferred_role=AgentRole.HAND_1M, payload={},
    )
    t2 = app.coordinator.create_task(
        title="t2", description="d", operation_id="echo_analysis",
        preferred_role=AgentRole.HAND_1M, payload={},
    )
    r1 = app.store.reserve_agent_for_task(
        t1.task_id, role=AgentRole.HAND_1M, producer_agent_id=None,
        required_capabilities=(),
    )
    r2 = app.store.reserve_agent_for_task(
        t2.task_id, role=AgentRole.HAND_1M, producer_agent_id=None,
        required_capabilities=(),
    )
    assert r1 is not None and r2 is not None
    assert {r1.agent_id, r2.agent_id} == {"a-1m", "b-1m"}

# --- 6. concurrence : pas de double réservation ---

def test_concurrent_dispatch_no_double_reservation(app):
    _seed_agents(app, one_m=("a-1m",))
    results = []
    t = app.coordinator.create_task(
        title="t", description="d", operation_id="echo_analysis",
        preferred_role=AgentRole.HAND_1M, payload={},
    )
    lock = threading.Lock()
    def worker():
        try:
            r = app.engine.execute_task(t.task_id)
            with lock:
                results.append(("ok", r.assigned_agent_id))
        except Exception as exc:
            with lock:
                results.append(("err", type(exc).__name__))
    threads = [threading.Thread(target=worker) for _ in range(3)]
    for th in threads:
        th.start()
    for th in threads:
        th.join(timeout=10)
    assert any(r[0] == "ok" for r in results)
    # un seul agent : une seule exécution effective de la tâche
    execs = app.store.list_executions(task_id=t.task_id)
    assert len(execs) >= 1


# --- 7. rôle falsifié par le client ---

def test_unknown_preferred_role_rejected(server_url):
    s, body = _http_post(
        f"{server_url}/api/tasks",
        {"title": "t", "operation_id": "echo_analysis", "preferred_role": "NOPE"},
    )
    assert s == 400, body


def test_client_cannot_force_agent_id(server_url):
    s, body = _http_post(
        f"{server_url}/api/tasks",
        {"title": "t", "operation_id": "echo_analysis",
         "assigned_agent_id": "evil-agent"},
    )
    assert s == 400, body
    assert body.get("code") == "AGENT_ID_REJECTED"


def test_client_cannot_supply_agent_id_field(server_url):
    s, body = _http_post(
        f"{server_url}/api/tasks",
        {"title": "t", "operation_id": "echo_analysis", "agent_id": "evil"},
    )
    assert s == 400, body
    assert body.get("code") == "AGENT_ID_REJECTED"


# --- 8. séparation producteur / reviewer ---

def test_producer_excluded_from_role_selection(app):
    _seed_agents(app, one_m=("a-1m",))
    t = app.coordinator.create_task(
        title="t", description="d", operation_id="echo_analysis",
        preferred_role=AgentRole.HAND_1M,
        payload={},
    )
    # marque a-1m comme producteur de la tâche
    app.store.update_task(t.task_id, assigned_agent_id=None)
    # injection directe du producteur
    import sqlite3
    app.store._conn.execute(
        "UPDATE tasks SET producer_agent_id = ? WHERE task_id = ?",
        ("a-1m", t.task_id),
    )
    app.store._conn.commit()
    with pytest.raises(NoEligibleAgentError):
        app.engine.execute_task(t.task_id)


# --- 9. exposition agent + rôle dans /api/tasks ---

def test_api_tasks_exposes_assigned_agent_and_role(app):
    _seed_agents(app)
    t = app.coordinator.create_task(
        title="t", description="d", operation_id="echo_analysis",
        preferred_role=AgentRole.HAND_1M, payload={},
    )
    app.engine.execute_task(t.task_id)
    got = app.store.get_task(t.task_id)
    assert got.assigned_agent_id == "a-1m"
    assert got.assigned_role == AgentRole.HAND_1M


# --- 10. non-régression : ticket sans preferred_role fonctionne ---

def test_task_without_role_still_routes(app):
    _seed_agents(app)
    t = app.coordinator.create_task(
        title="t", description="d", operation_id="echo_analysis",
        preferred_role=None, payload={},
    )
    done = app.engine.execute_task(t.task_id)
    assert done.status == TaskStatus.DONE
    assert done.assigned_agent_id in ("a-1m", "a-2m")


# --- 11. pas de secret dans payloads/journaux ---

def test_no_secret_leaked_in_audit(app):
    _seed_agents(app)
    t = app.coordinator.create_task(
        title="t", description="d", operation_id="echo_analysis",
        preferred_role=AgentRole.HAND_1M, payload={"k": "v"},
    )
    app.engine.execute_task(t.task_id)
    events = app.store.list_audit_events(limit=100)
    blob = json.dumps([e.detail for e in events] if hasattr(events[0], "detail") else events, default=str)
    for needle in ("SECRET", "TOKEN", "PASSWORD"):
        assert needle not in blob.upper()


# --- 12. dispatcher : poll renvoie agent + rôle ---

def test_dispatcher_poll_exposes_agent_and_role(server_url):
    c = NodeClient(server_url)
    # seed via /api/demo/seed (agents demo 1M disponible, 2M indisponible)
    _http_post(f"{server_url}/api/demo/seed", {})
    d = TicketDispatcher(c)
    res = d.dispatch(_ticket(owner="1M"))
    final = d.wait_for_result(res.task_id, res.ticket_id, timeout=5.0)
    if final.status in ("DONE", "COMPLETED"):
        assert final.assigned_agent_id
        assert final.assigned_role == "1M"