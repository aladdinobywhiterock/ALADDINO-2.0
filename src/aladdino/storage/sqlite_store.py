"""Durable SQLite WAL store for agents, tasks, executions, messages, approvals, and audit logs."""

from __future__ import annotations

import functools
import json
import sqlite3
import threading
from uuid import uuid4
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

from aladdino.domain.models import (
    AgentRecord,
    AgentRole,
    AgentStatus,
    ApprovalStatus,
    ExecutionStatus,
    HumanApprovalRecord,
    MessageRecord,
    MessageStatus,
    TaskExecution,
    TaskRecord,
    TaskStatus,
    utc_now_iso,
)
from aladdino.domain.state_machine import (
    validate_no_dependency_cycle,
    validate_task_transition,
)
from .migrations import apply_migrations


def _synchronized(method):
    """Serialize access to the shared SQLite connection across ThreadingHTTPServer threads."""
    @functools.wraps(method)
    def _inner(self, *args, **kwargs):
        with self._lock:
            return method(self, *args, **kwargs)
    return _inner


class SqliteStore:
    """Thread-safe SQLite repository with WAL persistence and versioned migrations.

    A reentrant ``threading.RLock`` serializes every public method that touches
    the shared ``sqlite3.Connection``.  ``check_same_thread=False`` only
    disables Python's same-thread check; it does **not** guarantee transactional
    safety across threads.
    """

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        if str(self.db_path) != ":memory:":
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self.applied_migrations = apply_migrations(self._conn)

    @_synchronized
    def close(self) -> None:
        self._conn.close()

    @_synchronized
    def schema_versions(self) -> list[int]:
        rows = self._conn.execute(
            "SELECT version FROM schema_migrations ORDER BY version ASC"
        ).fetchall()
        return [int(r["version"]) for r in rows]

    # --- Audit trail ---

    @_synchronized
    def record_audit(
        self,
        event_type: str,
        actor: str,
        detail: dict[str, Any],
        target_id: str | None = None,
    ) -> None:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO audit_events(event_type, actor, target_id, detail_json, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (event_type, actor, target_id, json.dumps(detail, sort_keys=True), utc_now_iso()),
            )

    @_synchronized
    def list_audit_events(self, limit: int = 100) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT * FROM audit_events ORDER BY event_id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [
            {
                "event_id": r["event_id"],
                "event_type": r["event_type"],
                "actor": r["actor"],
                "target_id": r["target_id"],
                "detail": json.loads(r["detail_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    # --- Agents ---

    @_synchronized
    def upsert_agent(self, agent: AgentRecord) -> AgentRecord:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO agents(
                    agent_id, name, role, responsibilities, capabilities_json,
                    status, model_id, is_local, cost_per_1k_tokens, avg_latency_ms,
                    last_error, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(agent_id) DO UPDATE SET
                    name=excluded.name,
                    role=excluded.role,
                    responsibilities=excluded.responsibilities,
                    capabilities_json=excluded.capabilities_json,
                    status=excluded.status,
                    model_id=excluded.model_id,
                    is_local=excluded.is_local,
                    cost_per_1k_tokens=excluded.cost_per_1k_tokens,
                    avg_latency_ms=excluded.avg_latency_ms,
                    last_error=excluded.last_error,
                    updated_at=excluded.updated_at
                """,
                (
                    agent.agent_id,
                    agent.name,
                    agent.role.value,
                    agent.responsibilities,
                    json.dumps(list(agent.capabilities)),
                    agent.status.value,
                    agent.model_id,
                    1 if agent.is_local else 0,
                    str(agent.cost_per_1k_tokens),
                    agent.avg_latency_ms,
                    agent.last_error,
                    agent.updated_at,
                ),
            )
        return self.get_agent(agent.agent_id)  # type: ignore[return-value]

    @_synchronized
    def get_agent(self, agent_id: str) -> AgentRecord | None:
        row = self._conn.execute(
            "SELECT * FROM agents WHERE agent_id = ?", (agent_id,)
        ).fetchone()
        return self._row_to_agent(row) if row else None

    @_synchronized
    def list_agents(self) -> list[AgentRecord]:
        rows = self._conn.execute("SELECT * FROM agents ORDER BY agent_id ASC").fetchall()
        return [self._row_to_agent(r) for r in rows]

    @_synchronized
    def try_reserve_task(self, task_id: str, agent_id: str) -> bool:
        """Atomically reserve a task for execution and lock its agent as BUSY.

        Succeeds iff task is TODO and agent is AVAILABLE.  Both transitions happen
        in one SQLite transaction; if the agent claim fails the task claim is rolled
        back.  Returns True on success, False otherwise.
        """
        with self._conn:
            cur = self._conn.execute(
                "UPDATE tasks SET status = ?, updated_at = ? "
                "WHERE task_id = ? AND status = ?",
                (TaskStatus.IN_PROGRESS.value, utc_now_iso(), task_id, TaskStatus.TODO.value),
            )
            if cur.rowcount != 1:
                return False
            cur2 = self._conn.execute(
                "UPDATE agents SET status = ?, updated_at = ? "
                "WHERE agent_id = ? AND status = ?",
                (AgentStatus.BUSY.value, utc_now_iso(), agent_id, AgentStatus.AVAILABLE.value),
            )
            if cur2.rowcount != 1:
                # Roll back the task claim so state stays coherent.
                self._conn.execute(
                    "UPDATE tasks SET status = ?, updated_at = ? "
                    "WHERE task_id = ? AND status = ?",
                    (TaskStatus.TODO.value, utc_now_iso(), task_id, TaskStatus.IN_PROGRESS.value),
                )
                return False
        return True

    @_synchronized
    def reserve_agent_for_task(
        self,
        task_id: str,
        *,
        role: AgentRole | None,
        producer_agent_id: str | None,
        required_capabilities: tuple[str, ...],
        excluded_roles: tuple[AgentRole, ...] = (),
    ) -> AgentRecord | None:
        """Atomically select and reserve the best available agent for a task.

        Selection is deterministic: filter on role, producer exclusion, and
        capabilities; sort by (cost, latency, local-first, agent_id); then
        atomically claim task TODO->IN_PROGRESS and agent AVAILABLE->BUSY in
        one transaction.  Returns the reserved agent, or None if no eligible
        candidate exists or the claim fails.  No fallback to another role.
        """
        required = set(required_capabilities)
        rows = self._conn.execute(
            "SELECT * FROM agents WHERE status = ?", (AgentStatus.AVAILABLE.value,)
        ).fetchall()
        candidates = [self._row_to_agent(r) for r in rows]
        filtered = []
        for a in candidates:
            if role is not None and a.role != role:
                continue
            if a.role in excluded_roles:
                continue
            if producer_agent_id and a.agent_id == producer_agent_id:
                continue
            if not required.issubset(set(a.capabilities)):
                continue
            filtered.append(a)
        if not filtered:
            return None
        filtered.sort(
            key=lambda a: (
                a.cost_per_1k_tokens,
                a.avg_latency_ms,
                0 if a.is_local else 1,
                a.agent_id,
            )
        )
        for chosen in filtered:
            with self._conn:
                cur = self._conn.execute(
                    "UPDATE tasks SET status = ?, updated_at = ? "
                    "WHERE task_id = ? AND status = ?",
                    (TaskStatus.IN_PROGRESS.value, utc_now_iso(), task_id, TaskStatus.TODO.value),
                )
                if cur.rowcount != 1:
                    return None
                cur2 = self._conn.execute(
                    "UPDATE agents SET status = ?, updated_at = ? "
                    "WHERE agent_id = ? AND status = ?",
                    (AgentStatus.BUSY.value, utc_now_iso(), chosen.agent_id, AgentStatus.AVAILABLE.value),
                )
                if cur2.rowcount != 1:
                    self._conn.execute(
                        "UPDATE tasks SET status = ?, updated_at = ? "
                        "WHERE task_id = ? AND status = ?",
                        (TaskStatus.TODO.value, utc_now_iso(), task_id, TaskStatus.IN_PROGRESS.value),
                    )
                    continue
            return chosen
        return None

    @_synchronized
    def update_agent_status(
        self, agent_id: str, status: AgentStatus, last_error: str | None = None
    ) -> AgentRecord:
        with self._conn:
            cur = self._conn.execute(
                """
                UPDATE agents SET status = ?, last_error = ?, updated_at = ?
                WHERE agent_id = ?
                """,
                (status.value, last_error, utc_now_iso(), agent_id),
            )
            if cur.rowcount == 0:
                raise KeyError(f"Agent inconnu: {agent_id}")
        return self.get_agent(agent_id)  # type: ignore[return-value]

    # --- DEV-039 durable ROLE_UNAVAILABLE retry queue ---

    @_synchronized
    def enqueue_role_retry(
        self, task_id: str, error: str, *, max_attempts: int = 5,
        initial_delay_seconds: int = 1,
    ) -> dict[str, Any]:
        """Idempotently enqueue one task for bounded role-availability retry."""
        if not 1 <= max_attempts <= 10:
            raise ValueError("max_attempts doit être compris entre 1 et 10")
        if not 1 <= initial_delay_seconds <= 60:
            raise ValueError("initial_delay_seconds doit être compris entre 1 et 60")
        if self.get_task(task_id) is None:
            raise KeyError(f"Tâche inconnue: {task_id}")
        now = datetime.now(timezone.utc)
        now_text = now.strftime("%Y-%m-%dT%H:%M:%SZ")
        due_text = (now + timedelta(seconds=initial_delay_seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")
        retry_key = f"role-unavailable:{task_id}"
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO role_retry_queue(
                    retry_key, task_id, status, attempts, max_attempts,
                    next_attempt_at, last_error, created_at, updated_at
                ) VALUES (?, ?, 'PENDING', 0, ?, ?, ?, ?, ?)
                ON CONFLICT(task_id) DO UPDATE SET
                    last_error=excluded.last_error,
                    updated_at=excluded.updated_at
                WHERE role_retry_queue.status IN ('PENDING','PROCESSING')
                """,
                (retry_key, task_id, max_attempts, due_text, str(error)[:1000], now_text, now_text),
            )
        row = self._conn.execute(
            "SELECT * FROM role_retry_queue WHERE task_id = ?", (task_id,)
        ).fetchone()
        return dict(row)

    @_synchronized
    def list_role_retries(self, limit: int = 100) -> list[dict[str, Any]]:
        if not 1 <= limit <= 500:
            raise ValueError("limit doit être compris entre 1 et 500")
        rows = self._conn.execute(
            "SELECT * FROM role_retry_queue ORDER BY created_at DESC, task_id ASC LIMIT ?",
            (limit,),
        ).fetchall()
        items = []
        for row in rows:
            item = dict(row)
            item.pop("lease_token", None)
            items.append(item)
        return items

    @_synchronized
    def claim_due_role_retries(self, limit: int = 10, *, lease_seconds: int = 300) -> list[dict[str, Any]]:
        """Atomically claim due rows; concurrent workers cannot claim the same retry."""
        if not 1 <= limit <= 25:
            raise ValueError("limit doit être compris entre 1 et 25")
        if not 30 <= lease_seconds <= 900:
            raise ValueError("lease_seconds doit être compris entre 30 et 900")
        now = datetime.now(timezone.utc)
        now_text = now.strftime("%Y-%m-%dT%H:%M:%SZ")
        lease_until = (now + timedelta(seconds=lease_seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")
        claimed: list[dict[str, Any]] = []
        with self._conn:
            self._conn.execute(
                """
                UPDATE role_retry_queue
                SET status='EXHAUSTED', lease_until=NULL, lease_token=NULL,
                    last_error=COALESCE(last_error, 'Lease expiré après épuisement du budget'),
                    updated_at=?
                WHERE status='PROCESSING' AND lease_until IS NOT NULL
                  AND lease_until <= ? AND attempts >= max_attempts
                """,
                (now_text, now_text),
            )
            rows = self._conn.execute(
                """
                SELECT task_id FROM role_retry_queue
                WHERE (status='PENDING' AND next_attempt_at <= ?)
                   OR (status='PROCESSING' AND lease_until IS NOT NULL AND lease_until <= ?
                       AND attempts < max_attempts)
                ORDER BY next_attempt_at ASC, created_at ASC, task_id ASC
                LIMIT ?
                """,
                (now_text, now_text, limit),
            ).fetchall()
            for row in rows:
                task_id = str(row["task_id"])
                lease_token = uuid4().hex
                cur = self._conn.execute(
                    """
                    UPDATE role_retry_queue
                    SET status='PROCESSING', attempts=attempts+1,
                        lease_until=?, lease_token=?, updated_at=?
                    WHERE task_id=? AND (
                        (status='PENDING' AND next_attempt_at <= ?)
                        OR (status='PROCESSING' AND lease_until IS NOT NULL
                            AND lease_until <= ? AND attempts < max_attempts)
                    )
                    """,
                    (lease_until, lease_token, now_text, task_id, now_text, now_text),
                )
                if cur.rowcount == 1:
                    claimed_row = self._conn.execute(
                        "SELECT * FROM role_retry_queue WHERE task_id=?", (task_id,)
                    ).fetchone()
                    claimed.append(dict(claimed_row))
        return claimed

    @_synchronized
    def finish_role_retry(
        self, task_id: str, *, succeeded: bool = False,
        error: str | None = None, terminal: bool = False,
        lease_token: str | None = None,
        base_delay_seconds: int = 1, max_delay_seconds: int = 60,
    ) -> dict[str, Any]:
        """Complete, fail, exhaust, or exponentially reschedule a claimed retry."""
        if not 1 <= base_delay_seconds <= 60 or not 1 <= max_delay_seconds <= 300:
            raise ValueError("bornes de backoff invalides")
        if not lease_token:
            raise ValueError("lease_token requis pour finaliser un retry")
        row = self._conn.execute(
            "SELECT * FROM role_retry_queue WHERE task_id=? AND status='PROCESSING' AND lease_token=?",
            (task_id, lease_token),
        ).fetchone()
        if row is None:
            raise ValueError(f"Lease de retry expiré ou remplacé: {task_id}")
        now = datetime.now(timezone.utc)
        now_text = now.strftime("%Y-%m-%dT%H:%M:%SZ")
        attempts = int(row["attempts"])
        exhausted = attempts >= int(row["max_attempts"])
        if succeeded:
            status, due = "COMPLETED", now_text
        elif terminal:
            status, due = "FAILED", now_text
        elif exhausted:
            status, due = "EXHAUSTED", now_text
        else:
            delay = min(base_delay_seconds * (2 ** max(0, attempts - 1)), max_delay_seconds)
            status = "PENDING"
            due = (now + timedelta(seconds=delay)).strftime("%Y-%m-%dT%H:%M:%SZ")
        with self._conn:
            cur = self._conn.execute(
                """
                UPDATE role_retry_queue
                SET status=?, next_attempt_at=?, lease_until=NULL, lease_token=NULL,
                    last_error=?, updated_at=?
                WHERE task_id=? AND status='PROCESSING' AND lease_token=?
                """,
                (status, due, str(error)[:1000] if error else None, now_text, task_id, lease_token),
            )
            if cur.rowcount != 1:
                raise ValueError(f"Lease de retry remplacé pendant la finalisation: {task_id}")
        updated = self._conn.execute(
            "SELECT * FROM role_retry_queue WHERE task_id=?", (task_id,)
        ).fetchone()
        return dict(updated)

    # --- Tasks ---

    @_synchronized
    def create_task(self, task: TaskRecord) -> TaskRecord:
        existing_deps = self._all_dependencies_map()
        for dep_id in task.depends_on:
            if self.get_task(dep_id) is None:
                raise KeyError(f"Dépendance introuvable: {dep_id}")
        validate_no_dependency_cycle(task.task_id, task.depends_on, existing_deps)

        with self._conn:
            self._conn.execute(
                """
                INSERT INTO tasks(
                    task_id, title, description, operation_id, priority, status,
                    required_capabilities_json, preferred_role, assigned_agent_id,
                    assigned_role, producer_agent_id, payload_json, attempt_count,
                    max_retries, timeout_seconds, requires_human_approval, is_demo,
                    last_error, result_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    task.task_id,
                    task.title,
                    task.description,
                    task.operation_id,
                    task.priority,
                    task.status.value,
                    json.dumps(list(task.required_capabilities)),
                    task.preferred_role.value if task.preferred_role else None,
                    task.assigned_agent_id,
                    task.assigned_role.value if task.assigned_role else None,
                    task.producer_agent_id,
                    json.dumps(task.payload, sort_keys=True),
                    task.attempt_count,
                    task.max_retries,
                    task.timeout_seconds,
                    1 if task.requires_human_approval else 0,
                    1 if task.is_demo else 0,
                    task.last_error,
                    json.dumps(task.result, sort_keys=True) if task.result is not None else None,
                    task.created_at,
                    task.updated_at,
                ),
            )
            for dep_id in task.depends_on:
                self._conn.execute(
                    "INSERT INTO task_dependencies(task_id, depends_on_task_id) VALUES (?, ?)",
                    (task.task_id, dep_id),
                )
        return self.get_task(task.task_id)  # type: ignore[return-value]

    @_synchronized
    def get_task(self, task_id: str) -> TaskRecord | None:
        row = self._conn.execute("SELECT * FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
        if not row:
            return None
        deps = self._get_dependencies(task_id)
        return self._row_to_task(row, deps)

    @_synchronized
    def list_tasks(self, status: TaskStatus | None = None) -> list[TaskRecord]:
        if status is not None:
            rows = self._conn.execute(
                "SELECT * FROM tasks WHERE status = ? ORDER BY priority DESC, created_at ASC",
                (status.value,),
            ).fetchall()
        else:
            rows = self._conn.execute(
                "SELECT * FROM tasks ORDER BY priority DESC, created_at ASC"
            ).fetchall()
        deps_map = self._all_dependencies_map()
        return [self._row_to_task(r, deps_map.get(r["task_id"], ())) for r in rows]

    @_synchronized
    def update_task(
        self,
        task_id: str,
        *,
        status: TaskStatus | None = None,
        assigned_agent_id: str | None = None,
        assigned_role: AgentRole | None = None,
        clear_assigned_agent: bool = False,
        attempt_count: int | None = None,
        last_error: str | None = None,
        clear_error: bool = False,
        result: dict[str, Any] | None = None,
    ) -> TaskRecord:
        current = self.get_task(task_id)
        if current is None:
            raise KeyError(f"Tâche inconnue: {task_id}")
        if status is not None:
            validate_task_transition(current.status, status)

        next_status = status or current.status
        next_agent = None if clear_assigned_agent else (
            assigned_agent_id if assigned_agent_id is not None else current.assigned_agent_id
        )
        next_role = None if clear_assigned_agent else (
            assigned_role if assigned_role is not None else current.assigned_role
        )
        next_attempts = attempt_count if attempt_count is not None else current.attempt_count
        next_error = None if clear_error else (
            last_error if last_error is not None else current.last_error
        )
        next_result = result if result is not None else current.result

        with self._conn:
            self._conn.execute(
                """
                UPDATE tasks SET
                    status = ?,
                    assigned_agent_id = ?,
                    assigned_role = ?,
                    attempt_count = ?,
                    last_error = ?,
                    result_json = ?,
                    updated_at = ?
                WHERE task_id = ?
                """,
                (
                    next_status.value,
                    next_agent,
                    next_role.value if next_role else None,
                    next_attempts,
                    next_error,
                    json.dumps(next_result, sort_keys=True) if next_result is not None else None,
                    utc_now_iso(),
                    task_id,
                ),
            )
        return self.get_task(task_id)  # type: ignore[return-value]

    # --- Executions ---

    @_synchronized
    def record_execution(self, execution: TaskExecution) -> None:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO task_executions(
                    execution_id, task_id, agent_id, attempt_number, status,
                    started_at, finished_at, duration_ms, error_detail, output_summary_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(execution_id) DO UPDATE SET
                    status=excluded.status,
                    finished_at=excluded.finished_at,
                    duration_ms=excluded.duration_ms,
                    error_detail=excluded.error_detail,
                    output_summary_json=excluded.output_summary_json
                """,
                (
                    execution.execution_id,
                    execution.task_id,
                    execution.agent_id,
                    execution.attempt_number,
                    execution.status.value,
                    execution.started_at,
                    execution.finished_at,
                    execution.duration_ms,
                    execution.error_detail,
                    json.dumps(execution.output_summary, sort_keys=True)
                    if execution.output_summary is not None
                    else None,
                ),
            )

    @_synchronized
    def list_executions(
        self,
        task_id: str | None = None,
        agent_id: str | None = None,
        limit: int | None = None,
    ) -> list[TaskExecution]:
        clauses: list[str] = []
        params: list[Any] = []
        if task_id is not None:
            clauses.append("task_id = ?")
            params.append(task_id)
        if agent_id is not None:
            clauses.append("agent_id = ?")
            params.append(agent_id)
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        order = "attempt_number ASC" if task_id is not None else "started_at DESC"
        sql = "SELECT * FROM task_executions" + where + " ORDER BY " + order
        if limit is not None:
            sql += " LIMIT ?"
            params.append(int(limit))
        rows = self._conn.execute(sql, params).fetchall()
        return [
            TaskExecution(
                execution_id=r["execution_id"],
                task_id=r["task_id"],
                agent_id=r["agent_id"],
                attempt_number=r["attempt_number"],
                status=ExecutionStatus(r["status"]),
                started_at=r["started_at"],
                finished_at=r["finished_at"],
                duration_ms=r["duration_ms"],
                error_detail=r["error_detail"],
                output_summary=json.loads(r["output_summary_json"])
                if r["output_summary_json"]
                else None,
            )
            for r in rows
        ]

    # --- Messages ---

    @_synchronized
    def save_message(self, msg: MessageRecord) -> None:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO messages(
                    message_id, correlation_id, task_id, sender_id, recipient_id,
                    message_type, payload_json, status, timeout_seconds,
                    error_detail, created_at, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(message_id) DO UPDATE SET
                    status=excluded.status,
                    error_detail=excluded.error_detail
                """,
                (
                    msg.message_id,
                    msg.correlation_id,
                    msg.task_id,
                    msg.sender_id,
                    msg.recipient_id,
                    msg.message_type,
                    json.dumps(msg.payload, sort_keys=True),
                    msg.status.value,
                    msg.timeout_seconds,
                    msg.error_detail,
                    msg.created_at,
                    msg.expires_at,
                ),
            )

    @_synchronized
    def list_messages(self, correlation_id: str | None = None) -> list[MessageRecord]:
        if correlation_id is not None:
            rows = self._conn.execute(
                "SELECT * FROM messages WHERE correlation_id = ? ORDER BY created_at ASC",
                (correlation_id,),
            ).fetchall()
        else:
            rows = self._conn.execute(
                "SELECT * FROM messages ORDER BY created_at DESC"
            ).fetchall()
        return [
            MessageRecord(
                message_id=r["message_id"],
                correlation_id=r["correlation_id"],
                task_id=r["task_id"],
                sender_id=r["sender_id"],
                recipient_id=r["recipient_id"],
                message_type=r["message_type"],
                payload=json.loads(r["payload_json"]),
                status=MessageStatus(r["status"]),
                timeout_seconds=r["timeout_seconds"],
                error_detail=r["error_detail"],
                created_at=r["created_at"],
                expires_at=r["expires_at"],
            )
            for r in rows
        ]

    # --- Human Approvals ---

    @_synchronized
    def try_decide_approval(
        self,
        approval_id: str,
        *,
        new_status: ApprovalStatus,
        decided_by: str,
        decision_note: str,
        decided_at: str,
    ) -> bool:
        """Atomically transition an approval from PENDING to new_status.

        Returns True iff the transition succeeded (approval was PENDING).
        Returns False if the approval was already decided (or does not exist).
        """
        with self._conn:
            cur = self._conn.execute(
                """
                UPDATE approvals
                   SET status = ?, decided_by = ?, decision_note = ?, decided_at = ?
                 WHERE approval_id = ? AND status = ?
                """,
                (
                    new_status.value,
                    decided_by,
                    decision_note,
                    decided_at,
                    approval_id,
                    ApprovalStatus.PENDING.value,
                ),
            )
        return cur.rowcount == 1

    @_synchronized
    def save_approval(self, approval: HumanApprovalRecord) -> HumanApprovalRecord:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO approvals(
                    approval_id, task_id, action_type, summary, requested_by,
                    status, decision_note, decided_by, created_at, decided_at, is_demo
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(approval_id) DO UPDATE SET
                    status=excluded.status,
                    decision_note=excluded.decision_note,
                    decided_by=excluded.decided_by,
                    decided_at=excluded.decided_at
                """,
                (
                    approval.approval_id,
                    approval.task_id,
                    approval.action_type,
                    approval.summary,
                    approval.requested_by,
                    approval.status.value,
                    approval.decision_note,
                    approval.decided_by,
                    approval.created_at,
                    approval.decided_at,
                    1 if approval.is_demo else 0,
                ),
            )
        return self.get_approval(approval.approval_id)  # type: ignore[return-value]

    @_synchronized
    def get_approval(self, approval_id: str) -> HumanApprovalRecord | None:
        row = self._conn.execute(
            "SELECT * FROM approvals WHERE approval_id = ?", (approval_id,)
        ).fetchone()
        return self._row_to_approval(row) if row else None

    @_synchronized
    def list_approvals(self) -> list[HumanApprovalRecord]:
        rows = self._conn.execute(
            "SELECT * FROM approvals ORDER BY created_at DESC"
        ).fetchall()
        return [self._row_to_approval(r) for r in rows]

    # --- Model Configs ---

    @_synchronized
    def upsert_model_config(self, cfg: dict[str, Any]) -> None:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO model_configs(
                    model_id, provider, model_name, endpoint, endpoint_env_var,
                    secret_env_var, capabilities_json, cost_per_1k_tokens,
                    timeout_seconds, enabled, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(model_id) DO UPDATE SET
                    provider=excluded.provider,
                    model_name=excluded.model_name,
                    endpoint=excluded.endpoint,
                    endpoint_env_var=excluded.endpoint_env_var,
                    secret_env_var=excluded.secret_env_var,
                    capabilities_json=excluded.capabilities_json,
                    cost_per_1k_tokens=excluded.cost_per_1k_tokens,
                    timeout_seconds=excluded.timeout_seconds,
                    enabled=excluded.enabled,
                    updated_at=excluded.updated_at
                """,
                (
                    cfg["id"],
                    cfg["provider"],
                    cfg["model_name"],
                    cfg.get("endpoint"),
                    cfg.get("endpoint_env_var"),
                    cfg.get("secret_env_var"),
                    json.dumps(cfg.get("capabilities", [])),
                    str(cfg.get("cost_per_1k_tokens_usd", "0")),
                    int(cfg.get("timeout_seconds", 30)),
                    1 if cfg.get("enabled", True) else 0,
                    utc_now_iso(),
                ),
            )

    @_synchronized
    def list_model_configs(self) -> list[dict[str, Any]]:
        rows = self._conn.execute("SELECT * FROM model_configs ORDER BY model_id ASC").fetchall()
        return [
            {
                "id": r["model_id"],
                "provider": r["provider"],
                "model_name": r["model_name"],
                "endpoint": r["endpoint"],
                "endpoint_env_var": r["endpoint_env_var"],
                "secret_env_var": r["secret_env_var"],
                "capabilities": json.loads(r["capabilities_json"]),
                "cost_per_1k_tokens_usd": r["cost_per_1k_tokens"],
                "timeout_seconds": r["timeout_seconds"],
                "enabled": bool(r["enabled"]),
                "updated_at": r["updated_at"],
            }
            for r in rows
        ]

    # --- Helpers ---

    @_synchronized
    def _get_dependencies(self, task_id: str) -> tuple[str, ...]:
        rows = self._conn.execute(
            "SELECT depends_on_task_id FROM task_dependencies WHERE task_id = ? ORDER BY depends_on_task_id",
            (task_id,),
        ).fetchall()
        return tuple(str(r["depends_on_task_id"]) for r in rows)

    @_synchronized
    def _all_dependencies_map(self) -> dict[str, tuple[str, ...]]:
        rows = self._conn.execute(
            "SELECT task_id, depends_on_task_id FROM task_dependencies ORDER BY depends_on_task_id"
        ).fetchall()
        result: dict[str, list[str]] = {}
        for r in rows:
            result.setdefault(r["task_id"], []).append(r["depends_on_task_id"])
        return {k: tuple(v) for k, v in result.items()}

    @staticmethod
    def _row_to_agent(row: sqlite3.Row) -> AgentRecord:
        return AgentRecord(
            agent_id=row["agent_id"],
            name=row["name"],
            role=AgentRole(row["role"]),
            responsibilities=row["responsibilities"],
            capabilities=tuple(json.loads(row["capabilities_json"])),
            status=AgentStatus(row["status"]),
            model_id=row["model_id"],
            is_local=bool(row["is_local"]),
            cost_per_1k_tokens=Decimal(row["cost_per_1k_tokens"]),
            avg_latency_ms=int(row["avg_latency_ms"]),
            last_error=row["last_error"],
            updated_at=row["updated_at"],
        )

    @staticmethod
    def _row_to_task(row: sqlite3.Row, deps: tuple[str, ...]) -> TaskRecord:
        return TaskRecord(
            task_id=row["task_id"],
            title=row["title"],
            description=row["description"],
            operation_id=row["operation_id"],
            priority=int(row["priority"]),
            status=TaskStatus(row["status"]),
            required_capabilities=tuple(json.loads(row["required_capabilities_json"])),
            preferred_role=AgentRole(row["preferred_role"]) if row["preferred_role"] else None,
            assigned_agent_id=row["assigned_agent_id"],
            assigned_role=AgentRole(row["assigned_role"]) if row["assigned_role"] else None,
            producer_agent_id=row["producer_agent_id"],
            depends_on=deps,
            payload=json.loads(row["payload_json"]),
            attempt_count=int(row["attempt_count"]),
            max_retries=int(row["max_retries"]),
            timeout_seconds=int(row["timeout_seconds"]),
            requires_human_approval=bool(row["requires_human_approval"]),
            is_demo=bool(row["is_demo"]),
            last_error=row["last_error"],
            result=json.loads(row["result_json"]) if row["result_json"] else None,
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    @staticmethod
    def _row_to_approval(row: sqlite3.Row) -> HumanApprovalRecord:
        return HumanApprovalRecord(
            approval_id=row["approval_id"],
            task_id=row["task_id"],
            action_type=row["action_type"],
            summary=row["summary"],
            requested_by=row["requested_by"],
            status=ApprovalStatus(row["status"]),
            decision_note=row["decision_note"],
            decided_by=row["decided_by"],
            created_at=row["created_at"],
            decided_at=row["decided_at"],
            is_demo=bool(row["is_demo"]),
        )
