"""PHASE-DEV-012 — AladdinoControlApp wiring for process isolation."""

from __future__ import annotations

from aladdino.api.server import AladdinoControlApp
from aladdino.domain.models import AgentRole, TaskStatus
from aladdino.orchestration.builtin_handlers import model_invoke_handler


def _app(tmp_path, isolation="process"):
    return AladdinoControlApp(db_path=tmp_path / "a.db", isolation=isolation)


def test_app_default_isolation_is_thread(tmp_path):
    app = AladdinoControlApp(db_path=tmp_path / "a.db")
    try:
        assert app.engine.isolation == "thread"
        assert app.engine._handlers["model_invoke"].__name__ == "_handler"
    finally:
        app.close()


def test_app_process_mode_registers_top_level_model_handler(tmp_path):
    app = _app(tmp_path)
    try:
        assert app.engine.isolation == "process"
        assert app.engine._handlers["model_invoke"] is model_invoke_handler
    finally:
        app.close()


def test_prepare_payload_injects_configs_in_process_mode(tmp_path):
    app = _app(tmp_path)
    try:
        app.registry.register_model_config(
            {"id": "m1", "provider": "ollama", "model_name": "x", "enabled": True}
        )
        p = app._prepare_task_payload("model_invoke", {"model_id": "m1"})
        assert "model_configs" in p
        assert p["model_configs"][0]["id"] == "m1"
    finally:
        app.close()


def test_prepare_payload_noop_in_thread_mode(tmp_path):
    app = _app(tmp_path, isolation="thread")
    try:
        p = app._prepare_task_payload("model_invoke", {"model_id": "m1"})
        assert "model_configs" not in p
    finally:
        app.close()


def test_prepare_payload_noop_for_non_model_ops(tmp_path):
    app = _app(tmp_path)
    try:
        p = app._prepare_task_payload("echo_analysis", {"x": 1})
        assert "model_configs" not in p
    finally:
        app.close()


def test_process_mode_runs_echo_analysis_end_to_end(tmp_path):
    app = _app(tmp_path)
    try:
        app.coordinator.register_agent(
            agent_id="a1",
            name="A1",
            role=AgentRole.HAND_1M,
            responsibilities="r",
            capabilities=("w",),
        )
        t = app.coordinator.create_task(
            title="Echo",
            description="d",
            operation_id="echo_analysis",
            required_capabilities=("w",),
            timeout_seconds=15,
        )
        res = app.engine.execute_task(t.task_id)
        assert res.status == TaskStatus.DONE, res.last_error
    finally:
        app.close()
