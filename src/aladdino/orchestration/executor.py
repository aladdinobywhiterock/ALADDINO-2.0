"""ORCHESTRATOR controlled execution engine (allowlisted operations, retries, recovery)."""

from __future__ import annotations

import concurrent.futures
import importlib
import multiprocessing as mp
import threading
import time
from contextvars import ContextVar
from typing import Any, Callable

from aladdino.domain.models import (
    AgentRecord,
    AgentRole,
    AgentStatus,
    ExecutionStatus,
    TaskExecution,
    TaskRecord,
    TaskStatus,
    new_id,
    utc_now_iso,
)
from aladdino.storage.sqlite_store import SqliteStore
from aladdino.governance.kill_switch import KillSwitch
from .coordinator import MainLeadCoordinator, NoEligibleAgentError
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

def _process_worker_q(module_name, func_name, task, agent, queue):
    """Top-level worker that pushes (ok, payload) onto the multiprocessing queue."""
    try:
        module = importlib.import_module(module_name)
        handler = getattr(module, func_name)
        result = handler(task, agent)
        queue.put((True, result))
    except Exception as exc:
        queue.put((False, f"{type(exc).__name__}: {exc}"))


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
        kill_switch: KillSwitch | None = None,
    ) -> None:
        if isolation not in ("thread", "process"):
            raise ValueError(f"isolation invalide: {isolation!r} (attendu: 'thread' ou 'process')")
        self.store = store
        self.bus = bus or MessageBus(store)
        self.coordinator = coordinator or MainLeadCoordinator(store, bus=self.bus)
        self._handlers: dict[str, OperationHandler] = {}
        self.isolation = isolation
        self.kill_switch = kill_switch or KillSwitch(store.db_path)

    def close(self) -> None:
        self.kill_switch.close()

    def _assert_not_stopped(self, task_id: str, role: AgentRole | None = None) -> None:
        blocked, reason = self.kill_switch.is_blocked(
            task_id=task_id, role=role.value if role is not None else None
        )
        if blocked:
            self.store.record_audit(
                "TASK_BLOCKED_BY_KILL_SWITCH", "ORCHESTRATOR",
                {"reason": reason, "role": role.value if role is not None else None},
                target_id=task_id,
            )
            raise PermissionError(f"Kill switch actif pour {task_id}: {reason}")

    def register_operation(self, operation_id: str, handler: OperationHandler) -> None:
        """Register an explicitly allowed typed operation handler."""
        if not operation_id or any(ch.isspace() for ch in operation_id):
            raise ValueError(f"operation_id invalide: {operation_id!r}")
        self._handlers[operation_id] = handler

    def registered_operations(self) -> tuple[str, ...]:
        return tuple(sorted(self._handlers))

    def _enqueue_role_retry(self, task: TaskRecord, error: NoEligibleAgentError) -> dict[str, Any]:
        queued = self.store.enqueue_role_retry(task.task_id, str(error))
        self.store.update_task(task.task_id, last_error=str(error))
        self.store.record_audit(
            "ROLE_RETRY_ENQUEUED",
            "ORCHESTRATOR",
            {
                "retry_key": queued["retry_key"],
                "preferred_role": task.preferred_role.value if task.preferred_role else None,
                "status": queued["status"],
                "attempts": queued["attempts"],
            },
            target_id=task.task_id,
        )
        return queued

    def execute_task(self, task_id: str) -> TaskRecord:
        """Execute a single eligible task through its assigned or routed agent."""
        task = self.store.get_task(task_id)
        if task is None:
            raise KeyError(f"Tâche inconnue: {task_id}")
        if task.status == TaskStatus.DONE:
            return task
        if task.status == TaskStatus.BLOCKED:
            raise RuntimeError(f"Tâche {task_id} bloquée: {task.last_error or 'dépendances/approbation'}")
        if task.status == TaskStatus.IN_PROGRESS:
            raise RuntimeError(f"Tâche {task_id} déjà en cours d'exécution (IN_PROGRESS)")

        self._assert_not_stopped(task_id)
        blocked_roles = tuple(
            role for role in AgentRole
            if self.kill_switch.is_blocked(role=role.value)[0]
        )
        if task.preferred_role in blocked_roles:
            self._assert_not_stopped(task_id, task.preferred_role)

        if task.operation_id not in self._handlers:
            raise DisallowedOperationError(
                f"Opération non autorisée (hors allowlist): {task.operation_id}"
            )

        if task.requires_human_approval and not self.coordinator._has_approved_gate(task_id):
            raise PermissionError(f"Approbation humaine requise pour {task_id}")

        if task.assigned_agent_id is None:
            # Atomic select + reserve (task TODO->IN_PROGRESS, agent AVAILABLE->BUSY).
            try:
                self.coordinator.select_and_reserve_task(task_id, excluded_roles=blocked_roles)
            except NoEligibleAgentError as exc:
                self._enqueue_role_retry(task, exc)
                raise
            task = self.store.get_task(task_id)
            agent = self.store.get_agent(task.assigned_agent_id)  # type: ignore[arg-type]
            if agent is None:
                raise KeyError(f"Agent assigné introuvable: {task.assigned_agent_id}")
        else:
            agent = self.store.get_agent(task.assigned_agent_id)
            if agent is None:
                raise KeyError(f"Agent assigné introuvable: {task.assigned_agent_id}")
            self._assert_not_stopped(task_id, agent.role)
            if agent.status != AgentStatus.AVAILABLE:
                error = NoEligibleAgentError(
                    f"Agent assigné {agent.agent_id} indisponible ({agent.status.value})"
                )
                self._enqueue_role_retry(task, error)
                raise error
            if not self.store.try_reserve_task(task_id, agent.agent_id):
                raise RuntimeError(
                    f"Réservation concurrente échouée pour task={task_id} / agent={agent.agent_id} "
                    "(tâche déjà IN_PROGRESS ou agent déjà BUSY)"
                )

        attempt = task.attempt_count + 1
        exec_id = new_id("EXE")
        started_at = utc_now_iso()
        t0 = time.perf_counter()

        self.store.update_task(task_id, attempt_count=attempt, clear_error=True)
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
            try:
                exec_status, error_msg, output = self._run_in_process(handler, task, agent)
            except Exception as exc:
                exec_status = ExecutionStatus.FAILED
                error_msg = f"process isolation error: {type(exc).__name__}: {exc}"
                output = None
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

    def _run_and_finish_role_retry(self, task_id: str, lease_token: str) -> dict[str, Any]:
        """Run one claimed retry and persist its outcome under the fencing lease."""
        try:
            result = self.execute_task(task_id)
        except NoEligibleAgentError as exc:
            return self.store.finish_role_retry(task_id, lease_token=lease_token, error=str(exc))
        except Exception as exc:
            return self.store.finish_role_retry(
                task_id, lease_token=lease_token,
                error=f"{type(exc).__name__}: {exc}", terminal=True,
            )
        succeeded = result.status == TaskStatus.DONE
        return self.store.finish_role_retry(
            task_id,
            lease_token=lease_token,
            succeeded=succeeded,
            terminal=not succeeded,
            error=None if succeeded else (result.last_error or "T\u00e2che non termin\u00e9e"),
        )

    def process_role_retries(self, limit: int = 10) -> dict[str, Any]:
        """Process due ROLE_UNAVAILABLE retries once; retries remain bounded and auditable.

        A lease lost to a newer worker (fencing) is recorded as ROLE_RETRY_LEASE_LOST
        and skipped: it never aborts the rest of the batch.
        """
        claimed = self.store.claim_due_role_retries(limit=limit)
        items: list[dict[str, Any]] = []
        for queued in claimed:
            task_id = str(queued["task_id"])
            lease_token = queued["lease_token"]
            try:
                updated = self._run_and_finish_role_retry(task_id, lease_token)
            except ValueError as exc:
                self.store.record_audit(
                    "ROLE_RETRY_LEASE_LOST",
                    "ORCHESTRATOR",
                    {"retry_key": queued["retry_key"], "error": str(exc)},
                    target_id=task_id,
                )
                items.append({
                    "task_id": task_id,
                    "retry_key": queued["retry_key"],
                    "status": "LEASE_LOST",
                    "attempts": queued["attempts"],
                    "next_attempt_at": queued["next_attempt_at"],
                    "outcome": "LEASE_LOST",
                })
                continue
            outcome = "RESCHEDULED" if updated["status"] == "PENDING" else updated["status"]
            self.store.record_audit(
                "ROLE_RETRY_PROCESSED",
                "ORCHESTRATOR",
                {
                    "retry_key": queued["retry_key"],
                    "attempt": updated["attempts"],
                    "status": updated["status"],
                    "outcome": outcome,
                },
                target_id=task_id,
            )
            items.append({
                "task_id": task_id,
                "retry_key": updated["retry_key"],
                "status": updated["status"],
                "attempts": updated["attempts"],
                "next_attempt_at": updated["next_attempt_at"],
                "outcome": outcome,
            })
        return {"processed": len(items), "items": items}

    def _run_in_process(
        self, handler: OperationHandler, task: TaskRecord, agent: AgentRecord
    ) -> tuple[ExecutionStatus, str | None, dict[str, Any] | None]:
        """Run a handler in a child process (multiprocessing.Process) so it can be terminated.

        - Public multiprocessing API only (no ProcessPoolExecutor internals).
        - Rejects lambdas, closures, non-importable or identity-mismatched handlers upfront.
        - Reads queue first (before join) to avoid IPC deadlock on large payloads.
        - Termination in three tiers: terminate() -> join(2s) -> kill() -> join(1s).
        - Any start/IPC exception becomes FAILED (caller guarantees terminal state).
        """
        module_name = getattr(handler, "__module__", None)
        func_name = getattr(handler, "__name__", None)
        qualname = getattr(handler, "__qualname__", "") or ""
        if not module_name or not func_name:
            return (
                ExecutionStatus.FAILED,
                f"Handler sans __module__/__name__ (non picklable): module={module_name!r}, name={func_name!r}",
                None,
            )
        if func_name == "<lambda>" or "<locals>" in qualname:
            return (
                ExecutionStatus.FAILED,
                f"Handler non picklable (lambda ou closure): qualname={qualname!r}; "
                "utiliser une fonction top-level importable.",
                None,
            )
        try:
            module = importlib.import_module(module_name)
        except Exception as exc:
            return (ExecutionStatus.FAILED, f"Import module échoué: {exc}", None)
        resolved = getattr(module, func_name, None)
        if resolved is None:
            return (
                ExecutionStatus.FAILED,
                f"Handler introuvable: {module_name}.{func_name}",
                None,
            )
        if resolved is not handler:
            return (
                ExecutionStatus.FAILED,
                f"Handler identity mismatch: {module_name}.{func_name} n'est pas le handler enregistré "
                "(attribut module ≠ objet enregistré).",
                None,
            )

        try:
            ctx = mp.get_context("spawn")
            queue = ctx.Queue()
            proc = ctx.Process(
                target=_process_worker_q,
                args=(module_name, func_name, task, agent, queue),
                daemon=True,
            )
            proc.start()
        except Exception as exc:
            # Best-effort cleanup of a partially created queue.
            try:
                queue.close()  # type: ignore[has-type]
            except Exception:
                pass
            return (
                ExecutionStatus.FAILED,
                f"process start failed: {type(exc).__name__}: {exc}",
                None,
            )

        try:
            # Read queue FIRST: draining unblocks the child's feeder thread so it can exit
            # even when the payload exceeds the pipe buffer (deadlock fix).
            result = None
            try:
                result = queue.get(timeout=task.timeout_seconds)
            except Exception:
                result = None

            if result is None:
                if proc.is_alive():
                    proc.terminate()
                    proc.join(timeout=2.0)
                    if proc.is_alive():
                        try:
                            proc.kill()
                        except Exception:
                            pass
                        proc.join(timeout=1.0)
                    return (
                        ExecutionStatus.TIMED_OUT,
                        f"Timeout après {task.timeout_seconds}s (processus tué)",
                        None,
                    )
                return (
                    ExecutionStatus.FAILED,
                    f"Worker terminé sans résultat (exitcode={proc.exitcode})",
                    None,
                )

            # Result received — reap the child cleanly.
            proc.join(timeout=2.0)
            if proc.is_alive():
                proc.terminate()
                proc.join(timeout=1.0)
                if proc.is_alive():
                    try:
                        proc.kill()
                    except Exception:
                        pass
                    proc.join(timeout=1.0)

            ok, payload = result
            if ok:
                return (ExecutionStatus.SUCCEEDED, None, payload)
            return (ExecutionStatus.FAILED, str(payload), None)
        finally:
            # Explicit lifecycle: cancel any pending feeder then close the queue so FDs
            # don't accumulate across repeated executions.
            try:
                queue.cancel_join_thread()
            except Exception:
                pass
            try:
                queue.close()
            except Exception:
                pass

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
