"""Unit tests for SQLite migrations and persistent restart recovery."""

from decimal import Decimal
import sqlite3

from aladdino.domain.models import AgentRecord, AgentRole, TaskRecord, TaskStatus
from aladdino.orchestration.executor import OrchestratorEngine
from aladdino.storage.sqlite_store import SqliteStore
from aladdino.storage.migrations import apply_migrations


def test_migrations_and_wal_mode(tmp_path):
    db_path = tmp_path / "aladdino.db"
    store = SqliteStore(db_path)
    assert store.schema_versions() == [1, 2, 3, 4, 5]
    mode = store._conn.execute("PRAGMA journal_mode;").fetchone()[0]
    assert mode.lower() == "wal"
    store.close()

    # Re-opening must be idempotent
    store2 = SqliteStore(db_path)
    assert store2.applied_migrations == []
    assert store2.schema_versions() == [1, 2, 3, 4, 5]
    store2.close()


def test_restart_recovery_resets_interrupted_tasks_and_busy_agents(tmp_path):
    db_path = tmp_path / "recovery.db"
    store = SqliteStore(db_path)
    store.upsert_agent(
        AgentRecord(
            agent_id="a1",
            name="Agent 1",
            role=AgentRole.HAND_1M,
            responsibilities="Dev",
            capabilities=("code",),
            cost_per_1k_tokens=Decimal("0"),
        )
    )
    store.create_task(
        TaskRecord(
            task_id="T-CRASH",
            title="Interrupted task",
            description="Simulates crash mid-execution",
            operation_id="echo",
            status=TaskStatus.IN_PROGRESS,
            assigned_agent_id="a1",
            attempt_count=1,
            max_retries=2,
        )
    )
    store.close()

    # Reopen in a fresh process/instance and recover
    store_reopened = SqliteStore(db_path)
    engine = OrchestratorEngine(store_reopened)
    recovered = engine.recover_interrupted_tasks()

    assert len(recovered) == 1
    assert recovered[0].task_id == "T-CRASH"
    assert recovered[0].status == TaskStatus.TODO
    assert recovered[0].assigned_agent_id is None
    assert "redémarrage" in (recovered[0].last_error or "")
    events = store_reopened.list_audit_events()
    assert any(e["event_type"] == "TASK_RECOVERED" for e in events)
    store_reopened.close()


def test_v5_adds_retry_lease_columns_to_existing_v4_queue(tmp_path):
    db_path = tmp_path / "v4.db"
    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE schema_migrations (version INTEGER PRIMARY KEY, name TEXT NOT NULL, "
        "applied_at TEXT NOT NULL DEFAULT '2000-01-01T00:00:00Z')"
    )
    conn.executemany(
        "INSERT INTO schema_migrations(version, name) VALUES (?, ?)",
        [(1, "initial"), (2, "models"), (3, "assigned_role"), (4, "role_retry_queue")],
    )
    conn.execute(
        """
        CREATE TABLE role_retry_queue (
            retry_key TEXT PRIMARY KEY, task_id TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL, attempts INTEGER NOT NULL,
            max_attempts INTEGER NOT NULL, next_attempt_at TEXT NOT NULL,
            last_error TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        )
        """
    )
    conn.commit()

    assert apply_migrations(conn) == [5]
    columns = {row[1] for row in conn.execute("PRAGMA table_info(role_retry_queue)")}
    assert {"lease_until", "lease_token"}.issubset(columns)
    indexes = {row[1] for row in conn.execute("PRAGMA index_list(role_retry_queue)")}
    assert "idx_role_retry_lease" in indexes
    conn.close()
