"""Top-level importable handlers for built-in API operations.

DEV-010: extracted from closures in server.py so isolation="process" can pickle
them (multiprocessing.Process requires top-level importable functions).

Note: current_cancellation_event() returns None in the child process (ContextVar
is not propagated across spawn).  Process isolation relies on terminate() for
non-cooperative handlers; cooperative mode is used with isolation="thread".
"""

from __future__ import annotations

from typing import Any

from aladdino.adapters.base import AdapterCancelledError
from aladdino.domain.models import AgentRecord, TaskRecord
from aladdino.orchestration.executor import current_cancellation_event


def echo_analysis_handler(task: TaskRecord, agent: AgentRecord) -> dict[str, Any]:
    ev = current_cancellation_event()
    if ev is not None and ev.is_set():
        raise AdapterCancelledError(f"echo_analysis annulé: {task.task_id}")
    return {
        "stage": "EXECUTION",
        "summary": f"Exécuté par {agent.name} ({agent.role.value})",
        "title": task.title,
    }


def sensitive_proposal_handler(task: TaskRecord, agent: AgentRecord) -> dict[str, Any]:
    ev = current_cancellation_event()
    if ev is not None and ev.is_set():
        raise AdapterCancelledError(f"sensitive_proposal annulé: {task.task_id}")
    return {
        "stage": "EXECUTION_APPROVED",
        "approved_action": task.title,
        "executed_by": agent.agent_id,
    }


def model_invoke_handler(task: TaskRecord, agent: AgentRecord) -> dict[str, Any]:
    """Top-level handler for model_invoke, compatible with process isolation.

    Reads task.payload["model_configs"] (list of registry config dicts).
    Secrets are resolved in the child process from inherited env vars via
    configs' ``secret_env_var`` references (never serialized).
    """
    import os

    from aladdino.adapters.base import AdapterUnavailableError, ModelRequest
    from aladdino.adapters.registry import build_registry_from_configs

    payload = task.payload if isinstance(task.payload, dict) else {}
    configs = payload.get("model_configs")
    if not configs:
        raise AdapterUnavailableError(
            f"model_invoke en isolation processus requiert task.payload['model_configs'] "
            f"(task_id={task.task_id})"
        )
    cancel_ev = current_cancellation_event()  # None in process mode — expected
    model_id = str(payload.get("model_id") or agent.model_id or "")
    if not model_id:
        raise AdapterUnavailableError(f"Aucun model_id spécifié pour {task.task_id}")
    if cancel_ev is not None and cancel_ev.is_set():
        raise AdapterCancelledError(f"Tâche annulée avant invocation: {task.task_id}")
    prompt = str(payload.get("prompt") or task.description)
    fallback = tuple(payload.get("fallback_model_ids") or ())
    req = ModelRequest(
        model_id=model_id,
        prompt=prompt,
        system_prompt=str(payload.get("system_prompt") or ""),
        structured_schema=payload.get("structured_schema"),
        timeout_seconds=int(task.timeout_seconds),
    )
    registry = build_registry_from_configs(configs)
    resp = registry.invoke(req, fallback_model_ids=fallback, external_cancel_event=cancel_ev)
    if cancel_ev is not None and cancel_ev.is_set():
        raise AdapterCancelledError(f"Tâche annulée après invocation: {task.task_id}")
    result: dict[str, Any] = {
        "provider": resp.provider,
        "model_id": resp.model_id,
        "text": resp.text,
        "structured_data": resp.structured_data,
        "prompt_tokens": resp.prompt_tokens,
        "completion_tokens": resp.completion_tokens,
        "latency_ms": resp.latency_ms,
        "cost_usd": str(resp.cost_usd),
    }
    if payload.get("_debug_pid"):
        result["pid"] = os.getpid()
    return result
