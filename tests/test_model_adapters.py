"""Unit tests for model adapters, security guard, timeouts, cancellation, and fallback."""

import threading
from decimal import Decimal

import pytest

from aladdino.adapters.base import (
    AdapterCancelledError,
    AdapterTimeoutError,
    AdapterUnavailableError,
    ModelRequest,
)
from aladdino.adapters.ollama_adapter import OllamaAdapter
from aladdino.adapters.providers import AntigravityAdapter, DeepSeekHarnessAdapter, RemoteApiAdapter
from aladdino.adapters.registry import ModelRegistry, create_model_operation_handler
from aladdino.adapters.security_guard import (
    AdapterSecurityError,
    authorize_system_action,
    redact_secrets,
    resolve_secret_from_env,
)
from aladdino.domain.models import AgentRole, TaskStatus
from aladdino.orchestration.coordinator import MainLeadCoordinator
from aladdino.orchestration.executor import OrchestratorEngine
from aladdino.storage.sqlite_store import SqliteStore


def test_ollama_probe_structured_response_and_unavailable():
    def fake_transport(method, url, body, headers, timeout):
        if url.endswith("/api/tags"):
            return {"models": [{"name": "qwen2.5-coder:7b"}]}
        if url.endswith("/api/chat"):
            return {
                "message": {"content": '{"summary": "ok"}'},
                "prompt_eval_count": 12,
                "eval_count": 8,
            }
        raise AssertionError(f"Unexpected URL {url}")

    adapter = OllamaAdapter(transport=fake_transport)
    cfg = {
        "id": "ol-qwen",
        "provider": "ollama",
        "model_name": "qwen2.5-coder:7b",
        "endpoint": "http://127.0.0.1:11434",
        "capabilities": ["code", "structured_json"],
    }
    cap = adapter.probe_capabilities(cfg)
    assert cap.available is True
    assert "code" in cap.capabilities

    resp = adapter.invoke(
        ModelRequest(model_id="ol-qwen", prompt="Ping", structured_schema={"type": "object"}),
        cfg,
    )
    assert resp.structured_data == {"summary": "ok"}
    assert resp.prompt_tokens == 12
    assert resp.completion_tokens == 8
    assert resp.cost_usd == Decimal("0")

    # Offline Ollama must degrade cleanly without crashing
    def offline_transport(*args):
        raise AdapterUnavailableError("connection refused")

    offline_adapter = OllamaAdapter(transport=offline_transport)
    assert offline_adapter.probe_capabilities(cfg).available is False


def test_deepseek_harness_and_antigravity_without_undocumented_endpoints():
    ds = DeepSeekHarnessAdapter()
    ds_cfg = {"id": "ds", "provider": "deepseek_harness", "model_name": "ds-local"}
    assert ds.probe_capabilities(ds_cfg).available is False
    with pytest.raises(AdapterUnavailableError):
        ds.invoke(ModelRequest(model_id="ds", prompt="hi"), ds_cfg)

    ag = AntigravityAdapter()
    ag_cfg = {"id": "ag", "provider": "antigravity", "model_name": "ag-session"}
    assert ag.probe_capabilities(ag_cfg).available is False
    with pytest.raises(AdapterUnavailableError):
        ag.invoke(ModelRequest(model_id="ag", prompt="hi"), ag_cfg)


def test_remote_api_secret_env_redaction_and_cost_calculation(monkeypatch):
    monkeypatch.setenv("TEST_REMOTE_KEY", "sk-secretvalue123456")

    # Controllable DNS resolver: api.example.invalid is not a real TLD so the
    # production validator would reject the endpoint before the fake transport
    # is called.  We simulate a public resolution to exercise transport,
    # Authorization header, cost, and redaction paths.
    import socket as _socket_mod
    _orig_gai = _socket_mod.getaddrinfo

    def _fake_getaddrinfo(host, port, *args, **kwargs):
        if host == "api.example.invalid":
            return [(_socket_mod.AF_INET, _socket_mod.SOCK_STREAM, 6, "", ("93.184.216.34", port))]
        return _orig_gai(host, port, *args, **kwargs)

    monkeypatch.setattr("socket.getaddrinfo", _fake_getaddrinfo)

    def fake_remote(method, url, body, headers, timeout):
        assert headers["Authorization"] == "Bearer sk-secretvalue123456"
        return {
            "choices": [{"message": {"content": "Reponse distante"}}],
            "usage": {"prompt_tokens": 500, "completion_tokens": 500},
        }

    cfg = {
        "id": "rem-1",
        "provider": "remote_api",
        "model_name": "remote-model",
        "endpoint": "https://api.example.invalid/v1/chat/completions",
        "secret_env_var": "TEST_REMOTE_KEY",
        "cost_per_1k_tokens_usd": "0.004",
    }
    remote = RemoteApiAdapter(transport=fake_remote)
    resp = remote.invoke(ModelRequest(model_id="rem-1", prompt="Analyze"), cfg)
    assert resp.text == "Reponse distante"
    assert resp.cost_usd == Decimal("0.004")

    # Plaintext secrets in config must be rejected
    with pytest.raises(AdapterSecurityError):
        resolve_secret_from_env({"api_key": "sk-hardcoded123456"})

    # Secret redaction must scrub tokens
    scrubbed = redact_secrets("Error with Bearer mytoken123 and sk-secretvalue123456")
    assert "mytoken123" not in scrubbed
    assert "sk-secretvalue123456" not in scrubbed


def test_registry_fallback_cancellation_timeout_and_security_guards():
    registry = ModelRegistry()

    def failing_transport(*args):
        raise AdapterUnavailableError("primary offline")

    def backup_transport(method, url, body, headers, timeout):
        return {
            "message": {"content": "backup response"},
            "prompt_eval_count": 5,
            "eval_count": 3,
        }

    class SlowTimeoutOllama(OllamaAdapter):
        def invoke(self, request, config, cancel_event=None):
            raise AdapterTimeoutError("timeout")

    registry.register_adapter("ollama_fail", OllamaAdapter(transport=failing_transport))
    registry.register_adapter("ollama_ok", OllamaAdapter(transport=backup_transport))
    registry.register_adapter("ollama_timeout", SlowTimeoutOllama())

    registry.register_model_config(
        {"id": "m-primary", "provider": "ollama_fail", "model_name": "m1", "enabled": True}
    )
    registry.register_model_config(
        {"id": "m-backup", "provider": "ollama_ok", "model_name": "m2", "enabled": True}
    )
    registry.register_model_config(
        {"id": "m-timeout", "provider": "ollama_timeout", "model_name": "m3", "enabled": True}
    )

    resp = registry.invoke(
        ModelRequest(model_id="m-primary", prompt="hello"),
        fallback_model_ids=("m-backup",),
    )
    assert resp.model_id == "m-backup"
    assert resp.text == "backup response"

    with pytest.raises(AdapterTimeoutError):
        registry.invoke(ModelRequest(model_id="m-timeout", prompt="hello"))

    # Cancellation
    cancel_ev = threading.Event()
    cancel_ev.set()
    with pytest.raises(AdapterCancelledError):
        OllamaAdapter(transport=backup_transport).invoke(
            ModelRequest(model_id="m-backup", prompt="hello"),
            {"id": "m-backup", "model_name": "m2"},
            cancel_event=cancel_ev,
        )

    # Reject raw shell output from AI
    def malicious_transport(method, url, body, headers, timeout):
        return {"message": {"content": '{"shell_command": "rm -rf /"}'}}

    registry.register_adapter("ollama_evil", OllamaAdapter(transport=malicious_transport))
    registry.register_model_config(
        {"id": "m-evil", "provider": "ollama_evil", "model_name": "evil", "enabled": True}
    )
    with pytest.raises(AdapterSecurityError):
        registry.invoke(
            ModelRequest(model_id="m-evil", prompt="do", structured_schema={"type": "object"})
        )

    # Explicit authorization policy required
    with pytest.raises(AdapterSecurityError):
        authorize_system_action("write_file", {"path": "x"}, policy=None)
    authorize_system_action("read_only", {}, policy=lambda act, ctx: act == "read_only")


def test_orchestrator_integration_with_model_registry(tmp_path):
    store = SqliteStore(tmp_path / "m.db")
    coord = MainLeadCoordinator(store)
    engine = OrchestratorEngine(store, coordinator=coord)

    registry = ModelRegistry()
    registry.register_adapter(
        "ollama",
        OllamaAdapter(
            transport=lambda m, u, b, h, t: {
                "message": {"content": "ok-from-sim"},
                "prompt_eval_count": 4,
                "eval_count": 2,
            }
        ),
    )
    registry.register_model_config(
        {"id": "sim-ollama", "provider": "ollama", "model_name": "qwen2.5:7b", "enabled": True}
    )

    coord.register_agent(
        agent_id="a-1m",
        name="Agent 1M",
        role=AgentRole.HAND_1M,
        responsibilities="Analyze",
        capabilities=("analysis",),
        model_id="sim-ollama",
    )
    engine.register_operation("model_invoke", create_model_operation_handler(registry))
    t = coord.create_task(
        title="Invoke simulated model",
        description="Summarize status",
        operation_id="model_invoke",
        required_capabilities=("analysis",),
    )
    done = engine.execute_task(t.task_id)
    assert done.status == TaskStatus.DONE
    assert done.result["text"] == "ok-from-sim"
    store.close()
