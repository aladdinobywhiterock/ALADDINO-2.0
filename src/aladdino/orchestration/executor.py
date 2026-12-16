"""ORCHESTRATOR controlled execution engine (allowlisted operations, retries, recovery)."""

from __future__ import annotations

import concurrent.futures
import time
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


class DisallowedOperationError(PermissionError):
    """Raised when a task requests an operation not present in the typed allowlist."""


class OrchestratorEngine:
    """Bounded local execution engine enforcing operation allowlist, timeouts, retries, and recovery."""

    def __init__(
        self,
        store: SqliteStore,
        coordinator: MainLeadCoordinator | None = None,
        bus: MessageBus | None = None,
    ) -> None:
        self.store = store
        self.bus = bus or MessageBus(store)
        self.coordinator = coordinator or MainLeadCoordinator(store, bus=self.bus)
        self._handlers: dict[str, OperationHandler] = {}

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

        pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        try:
            future = pool.submit(handler, task, agent)
            output = future.result(timeout=task.timeout_seconds)
        except concurrent.futures.TimeoutError:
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
        finally:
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

        # Free agent unless handler crashed because agent itself is unavailable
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
