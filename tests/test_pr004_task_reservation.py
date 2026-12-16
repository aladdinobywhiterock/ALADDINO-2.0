"""P1 — atomic task/agent reservation."""

from __future__ import annotations

import threading
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from aladdino.domain.models import AgentRole, AgentStatus, TaskStatus
from aladdino.orchestration.coordinator import MainLeadCoordinator, NoEligibleAgentError
from aladdino.orchestration.executor import OrchestratorEngine
from aladdino.orchestration.message_bus import MessageBus
from aladdino.storage.sqlite_store import SqliteStore


def _stack(tmp_path, isolation="thread"):
    store = SqliteStore(tmp_path / "res.db")
    bus = MessageBus(store)
    coord = MainLeadCoordinator(store, bus=bus)
    engine = OrchestratorEngine(store, coordinator=coord, bus=bus, isolation=isolation)
    return store, bus, coord, engine


def _register_agent(coord, agent_id="a1", caps=("w",)):
    coord.register_agent(
        agent_id=agent_id,
        name=agent_id,
        role=AgentRole.HAND_1M,
        responsibilities="r",
        capabilities=caps,
    )


def test_concurrent_execute_same_task_only_one_wins(tmp_path):
    store, _, coord, engine = _stack(tmp_path)
    _register_agent(coord)
    started = threading.Event()
    release = threading.Event()

    def slow(task, agent):
        started.set()
        release.wait(timeout=3.0)
        return {"ok": True}

    engine.register_operation("slow", slow)
    t = coord.create_task(
        title="Same task",
        description="d",
        operation_id="slow",
        required_capabilities=("w",),
        timeout_seconds=5,
        max_retries=0,
    )

    results = {"ok": 0, "errors": []}

    def run():
        try:
            res = engine.execute_task(t.task_id)
            if res.status == TaskStatus.DONE:
                results["ok"] += 1
        except Exception as exc:
            results["errors"].append(str(exc))

    with ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(run)
        assert started.wait(2.0), "handler never started"
        f2 = pool.submit(run)
        time.sleep(0.2)
        release.set()
        f1.result(timeout=5)
        f2.result(timeout=5)

    assert results["ok"] == 1, f"expected 1 success, got {results}"
    assert results["errors"], "expected at least one rejection"
    execs = store.list_executions(task_id=t.task_id)
    # Only one execution attempt (max_retries=0 means one execution total)
    assert len(execs) == 1
    store.close()


def test_two_tasks_one_agent_no_double_reservation(tmp_path):
    store, _, coord, engine = _stack(tmp_path)
    _register_agent(coord)  # single agent

    started = threading.Event()
    release = threading.Event()

    def slow(task, agent):
        started.set()
        release.wait(timeout=3.0)
        return {"ok": True}

    engine.register_operation("slow", slow)
    t1 = coord.create_task(
        title="T1", description="d", operation_id="slow",
        required_capabilities=("w",), timeout_seconds=5, max_retries=0,
    )
    t2 = coord.create_task(
        title="T2", description="d", operation_id="slow",
        required_capabilities=("w",), timeout_seconds=5, max_retries=0,
    )

    outcomes = {"done": 0, "errors": []}

    def run(tid):
        try:
            res = engine.execute_task(tid)
            if res.status == TaskStatus.DONE:
                outcomes["done"] += 1
        except Exception as exc:
            outcomes["errors"].append(str(exc))

    with ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(run, t1.task_id)
        assert started.wait(2.0)
        f2 = pool.submit(run, t2.task_id)
        time.sleep(0.2)
        release.set()
        f1.result(timeout=5)
        f2.result(timeout=5)

    assert outcomes["done"] == 1, f"expected 1 done, got {outcomes}"
    assert outcomes["errors"], "second task must fail (no agent)"

    # Agent must not be BUSY after completion (either AVAILABLE or ERROR)
    agent = store.get_agent("a1")
    assert agent.status in (AgentStatus.AVAILABLE, AgentStatus.ERROR)
    store.close()


def test_in_progress_task_rejected(tmp_path):
    store, _, coord, engine = _stack(tmp_path)
    _register_agent(coord)
    engine.register_operation("q", lambda task, agent: {"ok": True})
    t = coord.create_task(
        title="X", description="d", operation_id="q",
        required_capabilities=("w",), timeout_seconds=5, max_retries=0,
    )
    # Manually force IN_PROGRESS (simulating another worker that has claimed it)
    store.update_task(t.task_id, status=TaskStatus.IN_PROGRESS)
    with pytest.raises(RuntimeError, match="IN_PROGRESS"):
        engine.execute_task(t.task_id)
    store.close()


def test_reservation_rolls_back_on_agent_conflict(tmp_path):
    """try_reserve_task must roll back task claim if agent is not AVAILABLE."""
    store, _, coord, engine = _stack(tmp_path)
    _register_agent(coord)
    engine.register_operation("q", lambda task, agent: {"ok": True})
    t = coord.create_task(
        title="X", description="d", operation_id="q",
        required_capabilities=("w",), timeout_seconds=5, max_retries=0,
    )
    # Force agent BUSY directly
    store.update_agent_status("a1", AgentStatus.BUSY)
    ok = store.try_reserve_task(t.task_id, "a1")
    assert ok is False
    # Task must be back to TODO (rolled back), agent still BUSY
    assert store.get_task(t.task_id).status == TaskStatus.TODO
    assert store.get_agent("a1").status == AgentStatus.BUSY
    store.close()