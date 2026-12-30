"""DEV-033/037 — Journal d'audit SQLite avec recherche paginée bornée."""
from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from aladdino.adapters.security_guard import redact_sensitive_data


_SCHEMA = """
CREATE TABLE IF NOT EXISTS audit_events (
    event_id TEXT PRIMARY KEY,
    ts TEXT NOT NULL,
    operation_id TEXT NOT NULL,
    role TEXT,
    go_id TEXT,
    target TEXT,
    outcome TEXT NOT NULL,
    detail_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_audit_ts_event ON audit_events(ts DESC, event_id DESC);
CREATE INDEX IF NOT EXISTS idx_audit_operation ON audit_events(operation_id);
CREATE INDEX IF NOT EXISTS idx_audit_outcome ON audit_events(outcome);
CREATE INDEX IF NOT EXISTS idx_audit_role ON audit_events(role);
"""


class AuditJournal:
    def __init__(self, db_path: str | Path) -> None:
        self._path = Path(db_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self._path), check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def record(
        self,
        *,
        operation_id: str,
        outcome: str,
        role: str | None = None,
        go_id: str | None = None,
        target: str | None = None,
        detail: dict | None = None,
    ) -> str:
        event_id = f"evt-{uuid.uuid4().hex[:12]}"
        ts = datetime.now(timezone.utc).isoformat()
        safe_fields = redact_sensitive_data({
            "operation_id": operation_id,
            "role": role,
            "go_id": go_id,
            "target": target,
            "outcome": outcome,
            "detail": detail or {},
        })
        self._conn.execute(
            "INSERT INTO audit_events (event_id, ts, operation_id, role, go_id, "
            "target, outcome, detail_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                event_id, ts, safe_fields["operation_id"], safe_fields["role"],
                safe_fields["go_id"], safe_fields["target"], safe_fields["outcome"],
                json.dumps(safe_fields["detail"], ensure_ascii=False),
            ),
        )
        self._conn.commit()
        return event_id

    @staticmethod
    def _where(
        *,
        operation_id: str | None = None,
        outcome: str | None = None,
        role: str | None = None,
        target: str | None = None,
        since: str | None = None,
        until: str | None = None,
    ) -> tuple[str, list[Any]]:
        clauses: list[str] = []
        values: list[Any] = []
        for column, value in (
            ("operation_id", operation_id),
            ("outcome", outcome),
            ("role", role),
            ("target", target),
        ):
            if value:
                clauses.append(f"{column} = ?")
                values.append(value)
        if since:
            clauses.append("ts >= ?")
            values.append(since)
        if until:
            clauses.append("ts <= ?")
            values.append(until)
        return (" WHERE " + " AND ".join(clauses) if clauses else ""), values

    def list(
        self,
        limit: int = 200,
        *,
        offset: int = 0,
        operation_id: str | None = None,
        outcome: str | None = None,
        role: str | None = None,
        target: str | None = None,
        since: str | None = None,
        until: str | None = None,
    ) -> list[dict[str, Any]]:
        where, values = self._where(
            operation_id=operation_id, outcome=outcome, role=role,
            target=target, since=since, until=until,
        )
        rows = self._conn.execute(
            "SELECT event_id, ts, operation_id, role, go_id, target, outcome, "
            "detail_json FROM audit_events" + where
            + " ORDER BY ts DESC, event_id DESC LIMIT ? OFFSET ?",
            (*values, limit, offset),
        ).fetchall()
        return [
            {
                "event_id": r[0], "ts": r[1], "operation_id": r[2],
                "role": r[3], "go_id": r[4], "target": r[5],
                "outcome": r[6], "detail": r[7],
            }
            for r in rows
        ]

    def count(
        self,
        *,
        operation_id: str | None = None,
        outcome: str | None = None,
        role: str | None = None,
        target: str | None = None,
        since: str | None = None,
        until: str | None = None,
    ) -> int:
        where, values = self._where(
            operation_id=operation_id, outcome=outcome, role=role,
            target=target, since=since, until=until,
        )
        row = self._conn.execute(
            "SELECT COUNT(*) FROM audit_events" + where, values
        ).fetchone()
        return int(row[0])
