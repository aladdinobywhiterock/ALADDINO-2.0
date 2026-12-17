"""PHASE-DEV-010 — echo_analysis and sensitive_proposal work with process isolation."""

from __future__ import annotations

from aladdino.domain.models import AgentRole, TaskStatus
from aladdino.orchestration.builtin_handlers import (
    echo_analysis_handler,
    sensitive_proposal_handler,
)
from aladdino.orchestration.coordinator import MainLeadCoordinator
from aladdino.orchestration.executor import OrchestratorEngine
from aladdino.orchestration.message_bus import MessageBus
from aladdino.storage.sqlite_store import SqliteStore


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


def test_echo_analysis_works_in_process_isolation(tmp_path):
    store, coord, engine = _make_engine(tmp_path)
    _register_agent(coord)
    engine.register_operation("echo_analysis", echo_analysis_handler)
    t = coord.create_task(
        title="Echo",
        description="d",
        operation_id="echo_analysis",
        required_capabilities=("w",),
        timeout_seconds=15,
    )
    res = engine.execute_task(t.task_id)
    assert res.status == TaskStatus.DONE, res.last_error
    assert res.result["title"] == "Echo"
    assert res.result["stage"] == "EXECUTION"
    store.close()


def test_sensitive_proposal_works_in_process_isolation(tmp_path):
    store, coord, engine = _make_engine(tmp_path)
    _register_agent(coord)
    engine.register_operation("sensitive_proposal", sensitive_proposal_handler)
    t = coord.create_task(
        title="Sensitive",
        description="d",
        operation_id="sensitive_proposal",
        required_capabilities=("w",),
        timeout_seconds=15,
    )
    res = engine.execute_task(t.task_id)
    assert res.status == TaskStatus.DONE, res.last_error
    assert res.result["approved_action"] == "Sensitive"
    assert res.result["stage"] == "EXECUTION_APPROVED"
    store.close()


def test_server_app_registers_top_level_handlers(tmp_path):
    """AladdinoControlApp must register top-level functions (picklable)."""
    from aladdino.api.server import AladdinoControlApp

    app = AladdinoControlApp(db_path=tmp_path / "app.db")
    try:
        echo = app.engine._handlers["echo_analysis"]
        sensitive = app.engine._handlers["sensitive_proposal"]
        assert echo is echo_analysis_handler
        assert sensitive is sensitive_proposal_handler
        for h in (echo, sensitive):
            assert h.__module__ == "aladdino.orchestration.builtin_handlers"
            assert "<locals>" not in h.__qualname__
    finally:
        app.close()
