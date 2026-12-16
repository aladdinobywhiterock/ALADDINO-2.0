"""Unit tests for orchestration routing, dependencies, retries, timeouts, and message bus."""

import threading
import time
from decimal import Decimal

import pytest

from aladdino.domain.models import AgentRole, AgentStatus, MessageStatus, TaskStatus
from aladdino.orchestration.coordinator import MainLeadCoordinator, NoEligibleAgentError
from aladdino.orchestration.executor import DisallowedOperationError, OrchestratorEngine, current_cancellation_event
from aladdino.orchestration.message_bus import MessageBus
from aladdino.storage.sqlite_store import SqliteStore


def _make_stack(tmp_path):
    store = SqliteStore(tmp_path / "orch.db")
    bus = MessageBus(store)
    coord = MainLeadCoordinator(store, bus=bus)
    engine = OrchestratorEngine(store, coordinator=coord, bus=bus)
    return store, bus, coord, engine


def test_routing_by_capability_cost_latency_and_availability(tmp_path):
    store, _, coord, _ = _make_stack(tmp_path)
    coord.register_agent(
        agent_id="remote-expensive",
        name="Remote",
        role=AgentRole.ANALYST,
        responsibilities="Analysis",
        capabilities=("analysis",),
        is_local=False,
        cost_per_1k_tokens=Decimal("0.010"),
        avg_latency_ms=50,
    )
    coord.register_agent(
        agent_id="local-fast",
        name="Local Fast",
        role=AgentRole.ANALYST,
        responsibilities="Analysis",
        capabilities=("analysis",),
        is_local=True,
        cost_per_1k_tokens=Decimal("0"),
        avg_latency_ms=80,
    )
    coord.register_agent(
        agent_id="local-slow",
        name="Local Slow",
        role=AgentRole.ANALYST,
        responsibilities="Analysis",
        capabilities=("analysis",),
        is_local=True,
        cost_per_1k_tokens=Decimal("0"),
        avg_latency_ms=300,
    )

    task = coord.create_task(
        title="Analyze",
        description="Test routing",
        operation_id="analyze",
        required_capabilities=("analysis",),
    )
    assigned = coord.assign_task(task.task_id)
    assert assigned.assigned_agent_id == "local-fast"

    # Mark local-fast unavailable -> falls back to local-slow (lower cost than remote)
    coord.set_agent_status("local-fast", AgentStatus.UNAVAILABLE, "offline")
    t2 = coord.create_task(
        title="Analyze 2",
        description="Fallback routing",
        operation_id="analyze",
        required_capabilities=("analysis",),
    )
    assert coord.assign_task(t2.task_id).assigned_agent_id == "local-slow"
    store.close()


def test_1m_2m_separation_enforced(tmp_path):
    store, _, coord, _ = _make_stack(tmp_path)
    coord.register_agent(
        agent_id="hand-1m",
        name="1M",
        role=AgentRole.HAND_1M,
        responsibilities="Produce",
        capabilities=("review",),
    )
    task = coord.create_task(
        title="Cross review",
        description="Cannot be reviewed by producer",
        operation_id="review",
        required_capabilities=("review",),
        producer_agent_id="hand-1m",
    )
    with pytest.raises(NoEligibleAgentError):
        coord.assign_task(task.task_id)
    with pytest.raises(PermissionError):
        coord.assign_task(task.task_id, agent_id="hand-1m")
    store.close()


def test_dependencies_priority_and_unblocking(tmp_path):
    store, _, coord, engine = _make_stack(tmp_path)
    coord.register_agent(
        agent_id="worker",
        name="Worker",
        role=AgentRole.HAND_1M,
        responsibilities="Work",
        capabilities=("build",),
    )
    order: list[str] = []
    engine.register_operation("step", lambda t, a: order.append(t.task_id) or {"ok": True})

    t1 = coord.create_task(
        title="Step 1",
        description="First",
        operation_id="step",
        priority=10,
        required_capabilities=("build",),
        task_id="T-1",
    )
    t2 = coord.create_task(
        title="Step 2",
        description="Depends on Step 1",
        operation_id="step",
        priority=100,
        required_capabilities=("build",),
        depends_on=(t1.task_id,),
        task_id="T-2",
    )
    assert store.get_task("T-2").status == TaskStatus.BLOCKED

    # run_next executes T-1 first, which automatically unblocks T-2
    res1 = engine.run_next()
    assert res1.task_id == "T-1"
    assert res1.status == TaskStatus.DONE
    assert store.get_task("T-2").status == TaskStatus.TODO

    res2 = engine.run_next()
    assert res2.task_id == "T-2"
    assert res2.status == TaskStatus.DONE
    assert order == ["T-1", "T-2"]
    store.close()


def test_retries_then_blocked_and_allowlist_rejection(tmp_path):
    store, _, coord, engine = _make_stack(tmp_path)
    coord.register_agent(
        agent_id="worker",
        name="Worker",
        role=AgentRole.HAND_1M,
        responsibilities="Work",
        capabilities=("op",),
    )

    def flaky(task, agent):
        raise RuntimeError("transient error")

    engine.register_operation("flaky_op", flaky)

    t = coord.create_task(
        title="Flaky",
        description="Fails twice then blocks",
        operation_id="flaky_op",
        required_capabilities=("op",),
        max_retries=1,
    )
    after_1 = engine.execute_task(t.task_id)
    assert after_1.status == TaskStatus.TODO
    assert after_1.attempt_count == 1

    after_2 = engine.execute_task(t.task_id)
    assert after_2.status == TaskStatus.BLOCKED
    assert after_2.attempt_count == 2
    assert len(store.list_executions(t.task_id)) == 2

    forbidden = coord.create_task(
        title="Forbidden",
        description="Not in allowlist",
        operation_id="arbitrary_shell",
    )
    with pytest.raises(DisallowedOperationError):
        engine.execute_task(forbidden.task_id)
    store.close()


def test_execution_timeout_and_message_bus_errors(tmp_path):
    store, bus, coord, engine = _make_stack(tmp_path)
    coord.register_agent(
        agent_id="slow-worker",
        name="Slow",
        role=AgentRole.HAND_1M,
        responsibilities="Slow work",
        capabilities=("slow",),
    )

    def slow_op(task, agent):
        time.sleep(0.3)
        return {"ok": True}

    engine.register_operation("slow_op", slow_op)
    t = coord.create_task(
        title="Timeout test",
        description="Should time out",
        operation_id="slow_op",
        required_capabilities=("slow",),
        timeout_seconds=0.05,  # type: ignore[arg-type]
        max_retries=0,
    )
    res = engine.execute_task(t.task_id)
    assert res.status == TaskStatus.BLOCKED
    assert "Timeout" in (res.last_error or "")

    # Message bus timeout & communication error handling
    def broken_handler(msg):
        raise ConnectionError("socket lost")

    bus.register_handler("broken-target", broken_handler)
    msg_err = bus.send(
        sender_id="MAIN-LEAD",
        recipient_id="broken-target",
        message_type="PING",
        payload={"seq": 1},
        correlation_id="CORR-TEST",
    )
    assert msg_err.status == MessageStatus.FAILED
    assert "socket lost" in (msg_err.error_detail or "")

    msg_pending = bus.send(
        sender_id="MAIN-LEAD",
        recipient_id="offline-target",
        message_type="PING",
        payload={"seq": 2},
        correlation_id="CORR-TEST",
        timeout_seconds=1,
    )
    assert msg_pending.status == MessageStatus.SENT
    expired = bus.expire_timed_out_messages(now_iso="2099-01-01T00:00:00Z")
    assert any(m.message_id == msg_pending.message_id and m.status == MessageStatus.TIMED_OUT for m in expired)
    store.close()


def test_timeout_uses_cooperative_cancellation_and_quarantines_agent(tmp_path):
    store, _, coord, engine = _make_stack(tmp_path)
    coord.register_agent(
        agent_id="slow-coop",
        name="Slow Cooperative",
        role=AgentRole.HAND_1M,
        responsibilities="Slow cooperative work",
        capabilities=("slow",),
    )
    started = threading.Event()
    finished = threading.Event()
    observed = {"event_set": False}

    def cooperative(task, agent):
        started.set()
        ev = current_cancellation_event()
        assert ev is not None
        observed["event_set"] = ev.wait(timeout=1.0)
        finished.set()
        return {"ok": True}

    engine.register_operation("coop_slow", cooperative)
    t = coord.create_task(
        title="Cooperative timeout",
        description="Should receive cancellation event",
        operation_id="coop_slow",
        required_capabilities=("slow",),
        timeout_seconds=0.05,
        max_retries=3,
    )
    res = engine.execute_task(t.task_id)
    assert res.status == TaskStatus.BLOCKED
    assert "Timeout" in (res.last_error or "")
    assert started.wait(1.0)
    assert finished.wait(1.0)
    assert observed["event_set"] is True
    assert store.get_agent("slow-coop").status == AgentStatus.ERROR
    store.close()


def test_timed_out_non_cooperative_handler_quarantines_agent(tmp_path):
    store, _, coord, engine = _make_stack(tmp_path)
    coord.register_agent(
        agent_id="stubborn-worker",
        name="Stubborn",
        role=AgentRole.HAND_1M,
        responsibilities="Non cooperative work",
        capabilities=("slow",),
    )
    release = threading.Event()
    finished = threading.Event()

    def stubborn(task, agent):
        release.wait(timeout=2.0)
        finished.set()
        return {"ok": True}

    engine.register_operation("stubborn_slow", stubborn)
    t = coord.create_task(
        title="Stubborn timeout",
        description="Thread continues after timeout",
        operation_id="stubborn_slow",
        required_capabilities=("slow",),
        timeout_seconds=0.05,
        max_retries=0,
    )
    res = engine.execute_task(t.task_id)
    assert res.status == TaskStatus.BLOCKED
    assert not finished.is_set()
    assert store.get_agent("stubborn-worker").status == AgentStatus.ERROR

    t2 = coord.create_task(
        title="Cannot reuse timed-out agent",
        description="Agent must remain quarantined",
        operation_id="stubborn_slow",
        required_capabilities=("slow",),
    )
    with pytest.raises(NoEligibleAgentError):
        coord.assign_task(t2.task_id)

    release.set()
    assert finished.wait(1.0)
    assert store.get_agent("stubborn-worker").status == AgentStatus.ERROR
    store.close()