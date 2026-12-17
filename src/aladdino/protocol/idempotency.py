"""DEV-022 — Idempotence durable (SQLite) pour ALADDINO LINK (roadmap §7.4)."""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


class IdempotencyConflict(ValueError):
    """Meme cle + hash different -> rejet E_IDEMPOTENCY_CONFLICT."""


@dataclass(frozen=True)
class IdempotencyRecord:
    key: str
    payload_sha256: str
    message_id: str
    created_at: str
    result_json: str | None = None
    ack_at: str | None = None


_SCHEMA = """
CREATE TABLE IF NOT EXISTS idempotency (
    key TEXT PRIMARY KEY,
    payload_sha256 TEXT NOT NULL,
    message_id TEXT NOT NULL,
    result_json TEXT,
    ack_at TEXT,
    created_at TEXT NOT NULL
);
"""


class IdempotencyStore:
    """Stockage durable des cles d'idempotence + ACK.

    Regles :
    - meme cle + meme hash -> (created=False, record existant), pas de re-effet ;
    - meme cle + hash different -> IdempotencyConflict ;
    - ACK n'est enregistre qu'apres insertion durable (record_ack apres accept).
    """

    def __init__(self, db_path: str | Path) -> None:
        self._path = Path(db_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self._path), check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def accept(
        self,
        *,
        key: str,
        payload_sha256: str,
        message_id: str,
        created_at: str | None = None,
    ) -> tuple[bool, IdempotencyRecord]:
        row = self._conn.execute(
            "SELECT key, payload_sha256, message_id, created_at, result_json, ack_at "
            "FROM idempotency WHERE key = ?",
            (key,),
        ).fetchone()
        if row:
            record = IdempotencyRecord(*row)
            if record.payload_sha256 != payload_sha256:
                raise IdempotencyConflict(
                    f"meme cle {key!r} avec hash different: "
                    f"{payload_sha256} vs {record.payload_sha256}"
                )
            return False, record
        ts = created_at or datetime.now(timezone.utc).isoformat()
        self._conn.execute(
            "INSERT INTO idempotency (key, payload_sha256, message_id, created_at) "
            "VALUES (?, ?, ?, ?)",
            (key, payload_sha256, message_id, ts),
        )
        self._conn.commit()
        return True, IdempotencyRecord(key, payload_sha256, message_id, ts, None, None)

    def record_ack(self, key: str, result: str | None = None) -> bool:
        ts = datetime.now(timezone.utc).isoformat()
        cur = self._conn.execute(
            "UPDATE idempotency SET ack_at = ?, result_json = ? WHERE key = ?",
            (ts, result, key),
        )
        self._conn.commit()
        return cur.rowcount > 0

    def get(self, key: str) -> IdempotencyRecord | None:
        row = self._conn.execute(
            "SELECT key, payload_sha256, message_id, created_at, result_json, ack_at "
            "FROM idempotency WHERE key = ?",
            (key,),
        ).fetchone()
        return IdempotencyRecord(*row) if row else None

    def count(self) -> int:
        row = self._conn.execute("SELECT COUNT(*) FROM idempotency").fetchone()
        return int(row[0])