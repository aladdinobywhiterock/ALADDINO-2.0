"""ORCHESTRATOR controlled execution engine (allowlisted operations, retries, recovery)."""

from __future__ import annotations

import concurrent.futures
import threading
import time
from contextvars import ContextVar
from typing import Any, Callable

from aladdino.domain.models import (
    AgentRecord,
    AgentStatus,
    ExecutionStatus,
    TaskExecution,
    TaskRecord,
    TaskStatus,
    new_id,
    utc_now_iso,
)
from aladdino.storage.sqlite_store import SqliteStore
from .coordinator import MainLeadCoordinator
from .message_bus import MessageBus

OperationHandler = Callable[[TaskRecord, AgentRecord], dict[str, Any]]

_CANCELLATION_EVENT: ContextVar[threading.Event | None] = ContextVar(
    "aladdino_cancellation_event", default=None
)


def current_cancellation_event() -> threading.Event | None:
    """Return the cooperative cancellation event for the current handler."""
    return _CANCELLATION_EVENT.get()


def _invoke_handler(
    handler: OperationHandler,
    task: TaskRecord,
    agent: AgentRecord,
    cancel_event: threading.Event,
) -> dict[str, Any]:
    token = _CANCELLATION_EVENT.set(cancel_event)
    try:
        return handler(task, agent)
    finally:
        _CANCELLATION_EVENT.reset(token)

def _process_worker(module_name: str, func_name: str, task, agent):
    """Top-level ProcessPoolExecutor entry point (picklable by construction)."""
    import importlib

    module = importlib.import_module(module_name)
    handler = getattr(module, func_name)
    return handler(task, agent)


class DisallowedOperationError(PermissionError):
    """Raised when a task requests an operation not present in the typed allowlist."""


class OrchestratorEngine:
    """Bounded local execution engine enforcing operation allowlist, timeouts, retries, and recovery."""

    def __init__(
        self,
        store: SqliteStore,
        coordinator: MainLeadCoordinator | None = None,
        bus: MessageBus | None = None,
        isolation: str = "thread",
    ) -> None:
        if isolation not in ("thread", "process"):
            raise ValueError(f"isolation invalide: {isolation!r} (attendu: 'thread' ou 'process')")
        self.store = store
        self.bus = bus or MessageBus(store)
        self.coordinator = coordinator or MainLeadCoordinator(store, bus=self.bus)
        self._handlers: dict[str, OperationHandler] = {}
        self.isolation = isolation

    def register_operation(self, operation_id: str, handler: OperationHandler) -> None:
        """Register an explicitly allowed typed operation handler."""
        if not operation_id or any(ch.isspace() for ch in operation_id):
            raise ValueError(f"operation_id invalide: {operation_id!r}")
        self._handlers[operation_id] = handler

    def registered_operations(self) -> tuple[str, ...]:
        return tuple(sorted(self._handlers))

    def execute_task(self, task_id: str) -> TaskRecord:
        """Execute a single eligible task through its assigned or routed agent."""
        task = self.store.get_task(task_id)
        if task is None:
            raise KeyError(f"Tâche inconnue: {task_id}")
        if task.status == TaskStatus.DONE:
            return task
        if task.status == TaskStatus.BLOCKED:
            raise RuntimeError(f"Tâche {task_id} bloquée: {task.last_error or 'dépendances/approbation'}")

        if task.operation_id not in self._handlers:
            raise DisallowedOperationError(
                f"Opération non autorisée (hors allowlist): {task.operation_id}"
            )

        if task.requires_human_approval and not self.coordinator._has_approved_gate(task_id):
            raise PermissionError(f"Approbation humaine requise pour {task_id}")

        if task.assigned_agent_id is None:
            task = self.coordinator.assign_task(task_id)

        agent = self.store.get_agent(task.assigned_agent_id)  # type: ignore[arg-type]
        if agent is None:
            raise KeyError(f"Agent assigné introuvable: {task.assigned_agent_id}")
        if agent.status != AgentStatus.AVAILABLE:
            raise RuntimeError(f"Agent {agent.agent_id} indisponible ({agent.status.value})")

        attempt = task.attempt_count + 1
        exec_id = new_id("EXE")
        started_at = utc_now_iso()
        t0 = time.perf_counter()

        self.store.update_agent_status(agent.agent_id, AgentStatus.BUSY)
        self.store.update_task(
            task_id, status=TaskStatus.IN_PROGRESS, attempt_count=attempt, clear_error=True
        )
        self.store.record_execution(
            TaskExecution(
                execution_id=exec_id,
                task_id=task_id,
                agent_id=agent.agent_id,
                attempt_number=attempt,
                status=ExecutionStatus.RUNNING,
                started_at=started_at,
            )
        )

        handler = self._handlers[task.operation_id]
        exec_status = ExecutionStatus.SUCCEEDED
        error_msg: str | None = None
        output: dict[str, Any] | None = None

        if self.isolation == "process":
            exec_status, error_msg, output = self._run_in_process(handler, task, agent)
        else:
            cancel_event = threading.Event()
            pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)
            try:
                future = pool.submit(_invoke_handler, handler, task, agent, cancel_event)
                output = future.result(timeout=task.timeout_seconds)
            except concurrent.futures.TimeoutError:
                cancel_event.set()
                future.cancel()
                pool.shutdown(wait=False)
                exec_status = ExecutionStatus.TIMED_OUT
                error_msg = f"Timeout après {task.timeout_seconds}s"
            except Exception as exc:
                pool.shutdown(wait=True)
                exec_status = ExecutionStatus.FAILED
                error_msg = str(exc)
            else:
                pool.shutdown(wait=True)

        duration_ms = int((time.perf_counter() - t0) * 1000)

        self.store.record_execution(
            TaskExecution(
                execution_id=exec_id,
                task_id=task_id,
                agent_id=agent.agent_id,
                attempt_number=attempt,
                status=exec_status,
                started_at=started_at,
                finished_at=utc_now_iso(),
                duration_ms=duration_ms,
                error_detail=error_msg,
                output_summary=output if isinstance(output, dict) else {"value": output},
            )
        )

        if exec_status == ExecutionStatus.TIMED_OUT:
            self.store.update_agent_status(
                agent.agent_id,
                AgentStatus.ERROR,
                f"Timeout après {task.timeout_seconds}s; handler peut encore s'exécuter",
            )
        else:
            self.store.update_agent_status(agent.agent_id, AgentStatus.AVAILABLE)

        if exec_status == ExecutionStatus.SUCCEEDED:
            done_task = self.store.update_task(
                task_id,
                status=TaskStatus.DONE,
                clear_error=True,
                result=output if isinstance(output, dict) else {"value": output},
            )
            self.bus.send(
                sender_id=agent.agent_id,
                recipient_id="MAIN-LEAD",
                message_type="TASK_RESULT",
                task_id=task_id,
                payload={"execution_id": exec_id, "status": "SUCCEEDED"},
            )
            self.store.record_audit(
                "TASK_SUCCEEDED",
                "ORCHESTRATOR",
                {"execution_id": exec_id, "agent_id": agent.agent_id, "duration_ms": duration_ms},
                target_id=task_id,
            )
            self.coordinator.refresh_blocked_tasks()
            return done_task

        # Failure or timeout: retry if attempts remain, otherwise BLOCKED
        can_retry = (attempt <= task.max_retries) and (exec_status != ExecutionStatus.TIMED_OUT)
        next_status = TaskStatus.TODO if can_retry else TaskStatus.BLOCKED
        failed_task = self.store.update_task(
            task_id,
            status=next_status,
            clear_assigned_agent=can_retry,
            last_error=error_msg,
        )
        self.bus.send(
            sender_id=agent.agent_id,
            recipient_id="MAIN-LEAD",
            message_type="TASK_ERROR",
            task_id=task_id,
            payload={"execution_id": exec_id, "error": error_msg, "will_retry": can_retry},
        )
        self.store.record_audit(
            "TASK_FAILED",
            "ORCHESTRATOR",
            {
                "execution_id": exec_id,
                "agent_id": agent.agent_id,
                "error": error_msg,
                "next_status": next_status.value,
            },
            target_id=task_id,
        )
        return failed_task

    def _run_in_process(
        self, handler: OperationHandler, task: TaskRecord, agent: AgentRecord
    ) -> tuple[ExecutionStatus, str | None, dict[str, Any] | None]:
        """Run a handler in a child process so it can be terminated on timeout.

        Only top-level, picklable handlers are supported.  Lambdas, closures and
        bound methods are rejected with a clear FAILED status instead of trying
        to serialise.
        """
        module_name = getattr(handler, "__module__", None)
        func_name = getattr(handler, "__name__", None)
        if not module_name or not func_name or func_name == "<lambda>":
            return (
                ExecutionStatus.FAILED,
                "Handler non picklable pour isolation=process "
                f"(module={module_name!r}, name={func_name!r}); utiliser une fonction top-level.",
                None,
            )
        pool = concurrent.futures.ProcessPoolExecutor(max_workers=1)
        try:
            future = pool.submit(_process_worker, module_name, func_name, task, agent)
            output = future.result(timeout=task.timeout_seconds)
            pool.shutdown(wait=True)
            return ExecutionStatus.SUCCEEDED, None, output
        except concurrent.futures.TimeoutError:
            for proc in list(getattr(pool, "_processes", {}).values()):
                try:
                    proc.terminate()
                except Exception:
                    pass
            try:
                future.cancel()
            except Exception:
                pass
            pool.shutdown(wait=False)
            return (
                ExecutionStatus.TIMED_OUT,
                f"Timeout après {task.timeout_seconds}s (processus tué)",
                None,
            )
        except Exception as exc:
            pool.shutdown(wait=True)
            return ExecutionStatus.FAILED, str(exc), None

    def run_next(self) -> TaskRecord | None:
        """Pick the highest-priority TODO task and execute it."""
        self.coordinator.refresh_blocked_tasks()
        todo = self.store.list_tasks(status=TaskStatus.TODO)
        if not todo:
            return None
        return self.execute_task(todo[0].task_id)

    def recover_interrupted_tasks(self) -> list[TaskRecord]:
        """Recover tasks left IN_PROGRESS after an unexpected process restart."""
        recovered: list[TaskRecord] = []
        for task in self.store.list_tasks(status=TaskStatus.IN_PROGRESS):
            next_status = (
                TaskStatus.TODO if task.attempt_count <= task.max_retries else TaskStatus.BLOCKED
            )
            updated = self.store.update_task(
                task.task_id,
                status=next_status,
                clear_assigned_agent=True,
                last_error="Reprise après redémarrage: exécution interrompue",
            )
            self.store.record_audit(
                "TASK_RECOVERED",
                "ORCHESTRATOR",
                {"previous_status": "IN_PROGRESS", "next_status": next_status.value},
                target_id=task.task_id,
            )
            recovered.append(updated)
        for agent in self.store.list_agents():
            if agent.status == AgentStatus.BUSY:
                self.store.update_agent_status(agent.agent_id, AgentStatus.AVAILABLE)
        return recovered
