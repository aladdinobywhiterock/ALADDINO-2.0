"""PHASE-DEV-008 — multiprocessing.Process isolation PoC (opt-in flag)."""

from __future__ import annotations

import time

from aladdino.domain.models import AgentRole, AgentStatus, TaskStatus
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

def large_payload_handler(task, agent):
    """Top-level handler returning ~2 MB — exercises IPC buffer draining."""
    return {"blob": "x" * (2 * 1024 * 1024)}


def test_process_isolation_large_payload(tmp_path):
    """Large payload must not deadlock the parent/child IPC (queue drained first)."""
    store, coord, engine = _make_engine(tmp_path)
    _register_agent(coord)
    engine.register_operation("big", large_payload_handler)
    t = coord.create_task(
        title="Big",
        description="large payload stress test",
        operation_id="big",
        required_capabilities=("w",),
        timeout_seconds=30,
    )
    res = engine.execute_task(t.task_id)
    assert res.status == TaskStatus.DONE, res.last_error
    assert isinstance(res.result, dict)
    assert len(res.result["blob"]) == 2 * 1024 * 1024
    store.close()


def test_process_startup_failure_clean_state(tmp_path, monkeypatch):
    """If spawn fails, execution is FAILED, task BLOCKED, agent AVAILABLE (no residue)."""
    store, coord, engine = _make_engine(tmp_path)
    _register_agent(coord)
    engine.register_operation("quick", cooperative_quick)

    import multiprocessing as mp

    def boom(*args, **kwargs):
        raise RuntimeError("simulated spawn failure")

    monkeypatch.setattr(mp, "get_context", boom)

    t = coord.create_task(
        title="Startup fail",
        description="spawn KO",
        operation_id="quick",
        required_capabilities=("w",),
        timeout_seconds=5,
        max_retries=0,
    )
    res = engine.execute_task(t.task_id)
    assert res.status == TaskStatus.BLOCKED
    err = (res.last_error or "").lower()
    assert "spawn" in err or "start" in err or "fail" in err, res.last_error

    # No residual state: task not IN_PROGRESS, agent not BUSY
    assert store.get_task(t.task_id).status == TaskStatus.BLOCKED
    assert store.get_agent("a1").status == AgentStatus.AVAILABLE
    store.close()


def test_handler_identity_mismatch(tmp_path, monkeypatch):
    """Module attribute != registered handler → explicit rejection."""
    import sys

    this_module = sys.modules[__name__]
    store, coord, engine = _make_engine(tmp_path)
    _register_agent(coord)
    engine.register_operation("quick", cooperative_quick)

    def imposter(task, agent):
        return {"impostor": True}

    monkeypatch.setattr(this_module, "cooperative_quick", imposter)

    t = coord.create_task(
        title="Mismatch",
        description="module attribute swapped",
        operation_id="quick",
        required_capabilities=("w",),
        timeout_seconds=5,
        max_retries=0,
    )
    res = engine.execute_task(t.task_id)
    assert res.status == TaskStatus.BLOCKED
    err = (res.last_error or "").lower()
    assert "mismatch" in err or "identity" in err, res.last_error
    store.close()