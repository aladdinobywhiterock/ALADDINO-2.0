"""Versioned SQLite schema migrations for ALADDINO 2.0."""

from __future__ import annotations

import sqlite3
from typing import Callable

MigrationFn = Callable[[sqlite3.Connection], None]


def _migrate_v1(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS agents (
            agent_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            responsibilities TEXT NOT NULL,
            capabilities_json TEXT NOT NULL,
            status TEXT NOT NULL,
            model_id TEXT,
            is_local INTEGER NOT NULL DEFAULT 1,
            cost_per_1k_tokens TEXT NOT NULL DEFAULT '0',
            avg_latency_ms INTEGER NOT NULL DEFAULT 100,
            last_error TEXT,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS tasks (
            task_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            operation_id TEXT NOT NULL,
            priority INTEGER NOT NULL,
            status TEXT NOT NULL,
            required_capabilities_json TEXT NOT NULL,
            preferred_role TEXT,
            assigned_agent_id TEXT,
            producer_agent_id TEXT,
            payload_json TEXT NOT NULL,
            attempt_count INTEGER NOT NULL DEFAULT 0,
            max_retries INTEGER NOT NULL DEFAULT 2,
            timeout_seconds INTEGER NOT NULL DEFAULT 30,
            requires_human_approval INTEGER NOT NULL DEFAULT 0,
            is_demo INTEGER NOT NULL DEFAULT 0,
            last_error TEXT,
            result_json TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (assigned_agent_id) REFERENCES agents(agent_id)
        );

        CREATE TABLE IF NOT EXISTS task_dependencies (
            task_id TEXT NOT NULL,
            depends_on_task_id TEXT NOT NULL,
            PRIMARY KEY (task_id, depends_on_task_id),
            FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE CASCADE,
            FOREIGN KEY (depends_on_task_id) REFERENCES tasks(task_id)
        );

        CREATE TABLE IF NOT EXISTS task_executions (
            execution_id TEXT PRIMARY KEY,
            task_id TEXT NOT NULL,
            agent_id TEXT NOT NULL,
            attempt_number INTEGER NOT NULL,
            status TEXT NOT NULL,
            started_at TEXT NOT NULL,
            finished_at TEXT,
            duration_ms INTEGER,
            error_detail TEXT,
            output_summary_json TEXT,
            FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS messages (
            message_id TEXT PRIMARY KEY,
            correlation_id TEXT NOT NULL,
            task_id TEXT,
            sender_id TEXT NOT NULL,
            recipient_id TEXT NOT NULL,
            message_type TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            status TEXT NOT NULL,
            timeout_seconds INTEGER NOT NULL DEFAULT 30,
            error_detail TEXT,
            created_at TEXT NOT NULL,
            expires_at TEXT
        );

        CREATE TABLE IF NOT EXISTS approvals (
            approval_id TEXT PRIMARY KEY,
            task_id TEXT,
            action_type TEXT NOT NULL,
            summary TEXT NOT NULL,
            requested_by TEXT NOT NULL,
            status TEXT NOT NULL,
            decision_note TEXT,
            decided_by TEXT,
            created_at TEXT NOT NULL,
            decided_at TEXT,
            is_demo INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS audit_events (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            actor TEXT NOT NULL,
            target_id TEXT,
            detail_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_tasks_status_priority
            ON tasks(status, priority DESC);
        CREATE INDEX IF NOT EXISTS idx_messages_correlation
            ON messages(correlation_id);
        CREATE INDEX IF NOT EXISTS idx_executions_task
            ON task_executions(task_id, attempt_number);
        """
    )


def _migrate_v2(conn: sqlite3.Connection) -> None:
    """Add model_configs table for dynamic adapter configuration."""
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS model_configs (
            model_id TEXT PRIMARY KEY,
            provider TEXT NOT NULL,
            model_name TEXT NOT NULL,
            endpoint TEXT,
            endpoint_env_var TEXT,
            secret_env_var TEXT,
            capabilities_json TEXT NOT NULL,
            cost_per_1k_tokens TEXT NOT NULL DEFAULT '0',
            timeout_seconds INTEGER NOT NULL DEFAULT 30,
            enabled INTEGER NOT NULL DEFAULT 1,
            updated_at TEXT NOT NULL
        );
        """
    )


def _migrate_v3(conn: sqlite3.Connection) -> None:
    """Add assigned_role column to tasks for role routing (DEV-036)."""
    cols = {r[1] for r in conn.execute("PRAGMA table_info(tasks)").fetchall()}
    if "assigned_role" not in cols:
        conn.execute("ALTER TABLE tasks ADD COLUMN assigned_role TEXT")


def _migrate_v4_role_retry_queue(conn: sqlite3.Connection) -> None:
    """Add durable, bounded retry queue for ROLE_UNAVAILABLE (DEV-039)."""
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS role_retry_queue (
            retry_key TEXT PRIMARY KEY,
            task_id TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL CHECK(status IN ('PENDING','PROCESSING','COMPLETED','EXHAUSTED','FAILED')),
            attempts INTEGER NOT NULL DEFAULT 0 CHECK(attempts >= 0),
            max_attempts INTEGER NOT NULL DEFAULT 5 CHECK(max_attempts BETWEEN 1 AND 10),
            next_attempt_at TEXT NOT NULL,
            lease_until TEXT,
            lease_token TEXT,
            last_error TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_role_retry_due
            ON role_retry_queue(status, next_attempt_at, created_at);
        """
    )
    columns = {row[1] for row in conn.execute("PRAGMA table_info(role_retry_queue)").fetchall()}
    if "lease_until" not in columns:
        conn.execute("ALTER TABLE role_retry_queue ADD COLUMN lease_until TEXT")
    if "lease_token" not in columns:
        conn.execute("ALTER TABLE role_retry_queue ADD COLUMN lease_token TEXT")


def _migrate_v5_role_retry_leases(conn: sqlite3.Connection) -> None:
    """Add recoverable lease metadata to retry queue workers."""
    columns = {row[1] for row in conn.execute("PRAGMA table_info(role_retry_queue)").fetchall()}
    if "lease_until" not in columns:
        conn.execute("ALTER TABLE role_retry_queue ADD COLUMN lease_until TEXT")
    if "lease_token" not in columns:
        conn.execute("ALTER TABLE role_retry_queue ADD COLUMN lease_token TEXT")


MIGRATIONS: tuple[tuple[int, str, MigrationFn], ...] = (
    (1, "initial_orchestration_schema", _migrate_v1),
    (2, "model_configs_table", _migrate_v2),
    (3, "task_assigned_role", _migrate_v3),
    (4, "role_retry_queue", _migrate_v4_role_retry_queue),
    (5, "role_retry_leases", _migrate_v5_role_retry_leases),
)


def apply_migrations(conn: sqlite3.Connection) -> list[int]:
    """Apply all pending SQLite schema migrations in order."""
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            applied_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
        );
        """
    )
    rows = conn.execute("SELECT version FROM schema_migrations").fetchall()
    applied = {int(r[0]) for r in rows}
    newly_applied: list[int] = []

    for version, name, fn in MIGRATIONS:
        if version in applied:
            continue
        with conn:
            fn(conn)
            conn.execute(
                "INSERT INTO schema_migrations(version, name) VALUES (?, ?)",
                (version, name),
            )
        newly_applied.append(version)
    return newly_applied
