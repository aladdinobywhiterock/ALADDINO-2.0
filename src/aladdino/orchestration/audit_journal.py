"""DEV-033 — Journal d'audit pour les operations ORCHESTRATOR."""
from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path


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
        self._conn.execute(
            "INSERT INTO audit_events (event_id, ts, operation_id, role, go_id, "
            "target, outcome, detail_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (event_id, ts, operation_id, role, go_id, target, outcome,
             json.dumps(detail or {})),
        )
        self._conn.commit()
        return event_id

    def list(self, limit: int = 200) -> list[dict]:
        rows = self._conn.execute(
            "SELECT event_id, ts, operation_id, role, go_id, target, outcome, "
            "detail_json FROM audit_events ORDER BY ts DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [
            {
                "event_id": r[0], "ts": r[1], "operation_id": r[2],
                "role": r[3], "go_id": r[4], "target": r[5],
                "outcome": r[6], "detail": r[7],
            }
            for r in rows
        ]

    def count(self) -> int:
        return int(self._conn.execute("SELECT COUNT(*) FROM audit_events").fetchone()[0])