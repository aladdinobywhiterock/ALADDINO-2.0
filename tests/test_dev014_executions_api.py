"""PHASE-DEV-014 — /api/executions observability endpoint + store list_executions."""

from __future__ import annotations

import json
import threading
import urllib.request

from aladdino.api.server import AladdinoControlApp
from aladdino.domain.models import AgentRole


def _app(tmp_path):
    return AladdinoControlApp(db_path=tmp_path / "a.db")


def _register_agent(app):
    app.coordinator.register_agent(
        agent_id="a1",
        name="A1",
        role=AgentRole.HAND_1M,
        responsibilities="r",
        capabilities=("w",),
    )


def _run_echo(app, title="Echo"):
    t = app.coordinator.create_task(
        title=title,
        description="d",
        operation_id="echo_analysis",
        required_capabilities=("w",),
        timeout_seconds=15,
    )
    app.engine.execute_task(t.task_id)
    return t


def test_store_list_executions_returns_rows(tmp_path):
    app = _app(tmp_path)
    try:
        _register_agent(app)
        t = _run_echo(app)
        rows = app.store.list_executions()
        assert len(rows) >= 1
        assert any(r.task_id == t.task_id for r in rows)
    finally:
        app.close()


def test_store_list_executions_filter_task_id(tmp_path):
    app = _app(tmp_path)
    try:
        _register_agent(app)
        t1 = _run_echo(app, "T1")
        t2 = _run_echo(app, "T2")
        rows = app.store.list_executions(task_id=t1.task_id)
        assert all(r.task_id == t1.task_id for r in rows)
        assert len(rows) >= 1
        assert not any(r.task_id == t2.task_id for r in rows)
    finally:
        app.close()


def test_store_list_executions_filter_agent_id(tmp_path):
    app = _app(tmp_path)
    try:
        _register_agent(app)
        _run_echo(app)
        rows = app.store.list_executions(agent_id="a1")
        assert all(r.agent_id == "a1" for r in rows)
        assert len(rows) >= 1
    finally:
        app.close()


def test_store_list_executions_limit(tmp_path):
    app = _app(tmp_path)
    try:
        _register_agent(app)
        for i in range(3):
            _run_echo(app, f"T{i}")
        rows = app.store.list_executions(limit=2)
        assert len(rows) == 2
    finally:
        app.close()
