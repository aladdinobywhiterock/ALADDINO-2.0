"""PHASE-DEV-008 — ProcessPoolExecutor isolation PoC (opt-in flag)."""

from __future__ import annotations

import time

from aladdino.domain.models import AgentRole, TaskStatus
from aladdino.orchestration.coordinator import MainLeadCoordinator
from aladdino.orchestration.executor import OrchestratorEngine
from aladdino.orchestration.message_bus import MessageBus
from aladdino.storage.sqlite_store import SqliteStore


def sleep_forever(task, agent):
    """Top-level picklable handler — sleeps without cooperation."""
    time.sleep(30)
    return {"slept": True}


def cooperative_quick(task, agent):
    """Top-level picklable handler — returns immediately."""
    return {"ok": True}


def _make_engine(tmp_path, isolation="process"):
    store = SqliteStore(tmp_path / "p.db")
    bus = MessageBus(store)
    coord = MainLeadCoordinator(store, bus=bus)
    engine = OrchestratorEngine(store, coordinator=coord, bus=bus, isolation=isolation)
    return store, coord, engine


def _register_agent(coord):
    coord.register_agent(
        agent_id="a1",
        name="A1",
        role=AgentRole.HAND_1M,
        responsibilities="r",
        capabilities=("w",),
    )


def test_process_isolation_success(tmp_path):
    store, coord, engine = _make_engine(tmp_path)
    _register_agent(coord)
    engine.register_operation("quick", cooperative_quick)
    t = coord.create_task(
        title="Quick",
        description="d",
        operation_id="quick",
        required_capabilities=("w",),
        timeout_seconds=15,
    )
    res = engine.execute_task(t.task_id)
    assert res.status == TaskStatus.DONE, res.last_error
    assert res.result == {"ok": True}
    store.close()


def test_process_isolation_terminates_uncooperative_handler(tmp_path):
    store, coord, engine = _make_engine(tmp_path)
    _register_agent(coord)
    engine.register_operation("sleep", sleep_forever)
    t = coord.create_task(
        title="Sleep",
        description="d",
        operation_id="sleep",
        required_capabilities=("w",),
        timeout_seconds=0.3,
        max_retries=0,
    )
    t0 = time.monotonic()
    res = engine.execute_task(t.task_id)
    elapsed = time.monotonic() - t0
    assert res.status == TaskStatus.BLOCKED
    assert "Timeout" in (res.last_error or "")
    # The whole execute_task must finish well before the 30s sleep.
    assert elapsed < 5.0, f"process was not terminated: elapsed={elapsed:.2f}s"
    store.close()


def test_process_isolation_rejects_unpicklable_lambda(tmp_path):
    store, coord, engine = _make_engine(tmp_path)
    _register_agent(coord)
    engine.register_operation("lam", lambda task, agent: {"ok": True})
    t = coord.create_task(
        title="Lambda",
        description="d",
        operation_id="lam",
        required_capabilities=("w",),
        timeout_seconds=5,
        max_retries=0,
    )
    res = engine.execute_task(t.task_id)
    assert res.status == TaskStatus.BLOCKED
    err = (res.last_error or "").lower()
    assert "picklable" in err or "lambda" in err, res.last_error
    store.close()

def test_process_isolation_rejects_closure(tmp_path):
    store, coord, engine = _make_engine(tmp_path)
    _register_agent(coord)

    def make_closure():
        captured = 42

        def inner(task, agent):
            return {"captured": captured}

        return inner

    engine.register_operation("clo", make_closure())
    t = coord.create_task(
        title="Closure",
        description="d",
        operation_id="clo",
        required_capabilities=("w",),
        timeout_seconds=5,
        max_retries=0,
    )
    res = engine.execute_task(t.task_id)
    assert res.status == TaskStatus.BLOCKED
    err = (res.last_error or "").lower()
    assert "closure" in err or "picklable" in err, res.last_error
    store.close()