"""Config-driven model registry with capability probing, cancellation, fallback, and engine binding."""

from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any

from aladdino.domain.models import AgentRecord, TaskRecord
from .base import (
    AdapterError,
    AdapterUnavailableError,
    ModelAdapter,
    ModelCapability,
    ModelRequest,
    ModelResponse,
)
from .ollama_adapter import OllamaAdapter
from .providers import AntigravityAdapter, DeepSeekHarnessAdapter, RemoteApiAdapter
from .security_guard import reject_raw_shell_from_ai, resolve_secret_from_env


class ModelRegistry:
    """Manages provider adapters and model configurations without modifying engine core."""

    def __init__(self) -> None:
        self._adapters: dict[str, ModelAdapter] = {
            "ollama": OllamaAdapter(),
            "deepseek_harness": DeepSeekHarnessAdapter(),
            "antigravity": AntigravityAdapter(),
            "remote_api": RemoteApiAdapter(),
        }
        self._configs: dict[str, dict[str, Any]] = {}
        self._cancel_events: dict[str, threading.Event] = {}

    def register_adapter(self, provider: str, adapter: ModelAdapter) -> None:
        self._adapters[provider] = adapter

    def register_model_config(self, config: dict[str, Any]) -> None:
        # Validate no plaintext secrets in config at registration time
        resolve_secret_from_env(config, required=False)
        model_id = str(config["id"])
        self._configs[model_id] = dict(config)

    def load_from_json_file(self, path: str | Path) -> int:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        count = 0
        for cfg in data.get("models", []):
            self.register_model_config(cfg)
            count += 1
        return count

    def list_configs(self) -> list[dict[str, Any]]:
        return [dict(self._configs[k]) for k in sorted(self._configs)]

    def probe_all(self) -> list[ModelCapability]:
        results: list[ModelCapability] = []
        for model_id in sorted(self._configs):
            cfg = self._configs[model_id]
            if not cfg.get("enabled", True):
                results.append(
                    ModelCapability(
                        model_id=model_id,
                        provider=str(cfg["provider"]),
                        model_name=str(cfg["model_name"]),
                        available=False,
                        capabilities=tuple(cfg.get("capabilities", ())),
                        detail="disabled_in_config",
                    )
                )
                continue
            adapter = self._adapters.get(str(cfg["provider"]))
            if adapter is None:
                results.append(
                    ModelCapability(
                        model_id=model_id,
                        provider=str(cfg["provider"]),
                        model_name=str(cfg["model_name"]),
                        available=False,
                        detail=f"Adaptateur inconnu: {cfg['provider']}",
                    )
                )
                continue
            results.append(adapter.probe_capabilities(cfg))
        return results

    def invoke(
        self,
        request: ModelRequest,
        *,
        fallback_model_ids: tuple[str, ...] = (),
        external_cancel_event: threading.Event | None = None,
    ) -> ModelResponse:
        cancel_ev = external_cancel_event if external_cancel_event is not None else threading.Event()
        self._cancel_events[request.request_id] = cancel_ev
        candidates = (request.model_id,) + fallback_model_ids
        last_error: Exception | None = None

        try:
            for candidate_id in candidates:
                cfg = self._configs.get(candidate_id)
                if cfg is None or not cfg.get("enabled", True):
                    last_error = AdapterUnavailableError(
                        f"Modèle absent ou désactivé: {candidate_id}"
                    )
                    continue
                adapter = self._adapters.get(str(cfg["provider"]))
                if adapter is None:
                    last_error = AdapterUnavailableError(
                        f"Adaptateur non enregistré: {cfg['provider']}"
                    )
                    continue
                try:
                    sub_req = ModelRequest(
                        model_id=candidate_id,
                        prompt=request.prompt,
                        system_prompt=request.system_prompt,
                        structured_schema=request.structured_schema,
                        timeout_seconds=request.timeout_seconds,
                        request_id=request.request_id,
                        metadata=request.metadata,
                    )
                    resp = adapter.invoke(sub_req, cfg, cancel_event=cancel_ev)
                    reject_raw_shell_from_ai(resp.text, resp.structured_data)
                    return resp
                except AdapterUnavailableError as exc:
                    last_error = exc
                    continue
            raise last_error or AdapterError("Aucun modèle disponible")
        finally:
            self._cancel_events.pop(request.request_id, None)

    def cancel_request(self, request_id: str) -> bool:
        ev = self._cancel_events.get(request_id)
        if ev is not None:
            ev.set()
            return True
        return False


def create_model_operation_handler(registry: ModelRegistry):
    """Create a typed OrchestratorEngine handler delegating safely to ModelRegistry."""

    def _handler(task: TaskRecord, agent: AgentRecord) -> dict[str, Any]:
        from aladdino.adapters.base import AdapterCancelledError
        from aladdino.orchestration.executor import current_cancellation_event

        cancel_ev = current_cancellation_event()
        model_id = str(task.payload.get("model_id") or agent.model_id or "")
        if not model_id:
            raise AdapterUnavailableError(f"Aucun model_id spécifié pour {task.task_id}")
        if cancel_ev is not None and cancel_ev.is_set():
            raise AdapterCancelledError(f"Tâche annulée avant invocation: {task.task_id}")
        prompt = str(task.payload.get("prompt") or task.description)
        fallback = tuple(task.payload.get("fallback_model_ids") or ())
        req = ModelRequest(
            model_id=model_id,
            prompt=prompt,
            system_prompt=str(task.payload.get("system_prompt") or ""),
            structured_schema=task.payload.get("structured_schema"),
            timeout_seconds=int(task.timeout_seconds),
        )
        resp = registry.invoke(req, fallback_model_ids=fallback, external_cancel_event=cancel_ev)
        if cancel_ev is not None and cancel_ev.is_set():
            raise AdapterCancelledError(f"Tâche annulée après invocation: {task.task_id}")
        return {
            "provider": resp.provider,
            "model_id": resp.model_id,
            "text": resp.text,
            "structured_data": resp.structured_data,
            "prompt_tokens": resp.prompt_tokens,
            "completion_tokens": resp.completion_tokens,
            "latency_ms": resp.latency_ms,
            "cost_usd": str(resp.cost_usd),
        }

    return _handler

def build_registry_from_configs(configs: list[dict[str, Any]]) -> ModelRegistry:
    """Rebuild a fresh ModelRegistry from serializable config dicts.

    Used for process isolation: adapters are recreated (defaults), configs
    registered.  No secrets are serialized — configs only reference env var
    names via ``secret_env_var``, resolved in the child from inherited env.
    """
    reg = ModelRegistry()
    for cfg in configs:
        reg.register_model_config(cfg)
    return reg
