"""PHASE-DEV-007 — cooperative cancellation wired through registry and API handlers."""

from __future__ import annotations

import threading
from decimal import Decimal
from typing import Any

import pytest

from aladdino.adapters.base import (
    AdapterCancelledError,
    ModelAdapter,
    ModelCapability,
    ModelRequest,
    ModelResponse,
)
from aladdino.adapters.registry import ModelRegistry, create_model_operation_handler
from aladdino.domain.models import (
    AgentRecord,
    AgentRole,
    AgentStatus,
    TaskRecord,
    TaskStatus,
)
from aladdino.orchestration.executor import _CANCELLATION_EVENT


class _StubAdapter(ModelAdapter):
    provider_name = "stub"

    def __init__(self, on_invoke=None) -> None:
        self._on_invoke = on_invoke
        self.calls = 0

    def probe_capabilities(self, config: dict[str, Any]) -> ModelCapability:
        return ModelCapability(
            model_id=str(config.get("id", "stub")),
            provider=self.provider_name,
            model_name=str(config.get("model_name", "stub")),
            available=True,
            capabilities=(),
            supports_cancellation=True,
            detail="ok",
        )

    def invoke(self, request, config, cancel_event=None) -> ModelResponse:
        self.calls += 1
        if self._on_invoke is not None:
            self._on_invoke(request, config, cancel_event)
        if cancel_event is not None and cancel_event.is_set():
            raise AdapterCancelledError(f"annulé: {request.request_id}")
        return ModelResponse(
            request_id=request.request_id,
            provider=self.provider_name,
            model_id=request.model_id,
            model_name=str(config.get("model_name", "stub")),
            text="ok",
            structured_data=None,
            prompt_tokens=1,
            completion_tokens=1,
            latency_ms=1,
            cost_usd=Decimal("0"),
        )


def _make_registry(adapter: _StubAdapter) -> ModelRegistry:
    reg = ModelRegistry()
    reg.register_adapter(adapter.provider_name, adapter)
    reg.register_model_config(
        {"id": "m-stub", "provider": adapter.provider_name, "model_name": "stub", "enabled": True}
    )
    return reg


def _make_task(agent_model_id: str | None = None) -> TaskRecord:
    return TaskRecord(
        task_id="t-1",
        title="Test",
        description="desc",
        status=TaskStatus.TODO,
        operation_id="model_invoke",
        required_capabilities=(),
        payload={"model_id": "m-stub", "prompt": "ping"},
        timeout_seconds=5,
        max_retries=0,
        created_at="2026-01-01T00:00:00Z",
        updated_at="2026-01-01T00:00:00Z",
    )


def _make_agent(model_id: str | None = None) -> AgentRecord:
    return AgentRecord(
        agent_id="a-1",
        name="Agent",
        role=AgentRole.HAND_1M,
        status=AgentStatus.AVAILABLE,
        model_id=model_id,
        responsibilities="",
        capabilities=(),
    )


def test_registry_invoke_honors_external_cancel_event():
    adapter = _StubAdapter()
    reg = _make_registry(adapter)
    ev = threading.Event()
    ev.set()
    with pytest.raises(AdapterCancelledError):
        reg.invoke(
            ModelRequest(model_id="m-stub", prompt="ping"),
            external_cancel_event=ev,
        )


def test_model_handler_raises_when_event_already_set():
    adapter = _StubAdapter()
    reg = _make_registry(adapter)
    handler = create_model_operation_handler(reg)
    ev = threading.Event()
    ev.set()
    token = _CANCELLATION_EVENT.set(ev)
    try:
        with pytest.raises(AdapterCancelledError):
            handler(_make_task(), _make_agent())
    finally:
        _CANCELLATION_EVENT.reset(token)
    assert adapter.calls == 0


def test_model_handler_propagates_event_to_registry():
    seen = {"set_during_invoke": False}

    def _on_invoke(request, config, cancel_event):
        if cancel_event is not None:
            seen["set_during_invoke"] = cancel_event.is_set()
            cancel_event.set()

    adapter = _StubAdapter(on_invoke=_on_invoke)
    reg = _make_registry(adapter)
    handler = create_model_operation_handler(reg)
    ev = threading.Event()
    token = _CANCELLATION_EVENT.set(ev)
    try:
        with pytest.raises(AdapterCancelledError):
            handler(_make_task(), _make_agent())
    finally:
        _CANCELLATION_EVENT.reset(token)
    assert seen["set_during_invoke"] is False
    assert ev.is_set()


def test_echo_and_sensitive_handlers_raise_when_event_set():
    """Handlers registered by AladdinoControlApp must consult the event."""
    from pathlib import Path

    from aladdino.api.server import AladdinoControlApp

    tmp = Path.cwd() / ".tmp_dev007_test.sqlite3"
    if tmp.exists():
        tmp.unlink()
    app = AladdinoControlApp(db_path=tmp)
    try:
        echo = app.engine._handlers["echo_analysis"]
        sensitive = app.engine._handlers["sensitive_proposal"]
        for h in (echo, sensitive):
            ev = threading.Event()
            ev.set()
            token = _CANCELLATION_EVENT.set(ev)
            try:
                with pytest.raises(AdapterCancelledError):
                    h(_make_task(), _make_agent())
            finally:
                _CANCELLATION_EVENT.reset(token)
    finally:
        app.close()
        if tmp.exists():
            tmp.unlink()