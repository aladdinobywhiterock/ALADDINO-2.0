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
