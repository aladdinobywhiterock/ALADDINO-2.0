"""DEV-048 — Retry borné et DLQ locale ALADDINO LINK (roadmap §7, offline).

Composants purs et stockage SQLite local uniquement : aucune I/O réseau, aucun
socket, aucun TLS. Les paramètres reprennent ceux de la spécification
PHASE0-006 §12.7 (5 tentatives, backoff 1 s → 30 s, jitter 0–25 %, rétention
7 jours, 10 000 entrées). La DLQ ne conserve jamais le payload ni un secret ;
seules des métadonnées et un code d'erreur fermé sont persistés.
"""
from __future__ import annotations

import random
import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Callable

DEFAULT_MAX_ATTEMPTS = 5
BACKOFF_INITIAL_SECONDS = 1
BACKOFF_CAP_SECONDS = 30
JITTER_FRACTION = 0.25
DLQ_RETENTION_DAYS = 7
DLQ_MAX_ENTRIES = 10_000
MAX_TOTAL_RETRY_SECONDS = 3600


class LinkErrorCode(str, Enum):
    """Enum local fermé des codes d'erreur LINK (spécification §12.9)."""

    TEMPORARY_UNAVAILABLE = "TEMPORARY_UNAVAILABLE"
    TIMEOUT = "TIMEOUT"
    STORAGE_BUSY = "STORAGE_BUSY"
    AUTH_FAILED = "AUTH_FAILED"
    ACL_DENIED = "ACL_DENIED"
    SCHEMA_INVALID = "SCHEMA_INVALID"
    EXPIRED = "EXPIRED"
    IDEMPOTENCY_CONFLICT = "IDEMPOTENCY_CONFLICT"
    CERTIFICATE_INVALID = "CERTIFICATE_INVALID"
    REVOKED = "REVOKED"
    POLICY_DENIED = "POLICY_DENIED"
    INTERNAL_REDACTED = "INTERNAL_REDACTED"


_RETRYABLE_ERROR_CODES = frozenset({
    LinkErrorCode.TEMPORARY_UNAVAILABLE,
    LinkErrorCode.TIMEOUT,
    LinkErrorCode.STORAGE_BUSY,
})


def normalize_error_code(code: str | LinkErrorCode | None) -> LinkErrorCode:
    """Ramène toute erreur inconnue ou brute à ``INTERNAL_REDACTED``."""
    if isinstance(code, LinkErrorCode):
        return code
    if isinstance(code, str):
        try:
            return LinkErrorCode(code.strip().upper())
        except ValueError:
            return LinkErrorCode.INTERNAL_REDACTED
    return LinkErrorCode.INTERNAL_REDACTED


def is_retryable(code: str | LinkErrorCode | None) -> bool:
    return normalize_error_code(code) in _RETRYABLE_ERROR_CODES


@dataclass(frozen=True)
class RetryDecision:
    retry: bool
    next_attempt_at: str | None
    error_code: LinkErrorCode
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "retry": self.retry,
            "next_attempt_at": self.next_attempt_at,
            "error_code": self.error_code.value,
            "reason": self.reason,
        }


@dataclass(frozen=True)
class RetryContext:
    attempts: int
    first_attempt_at: str
    expires_at: str | None
    max_attempts: int = DEFAULT_MAX_ATTEMPTS
    base_delay_seconds: int = BACKOFF_INITIAL_SECONDS
    max_delay_seconds: int = BACKOFF_CAP_SECONDS
    jitter_fraction: float = JITTER_FRACTION
    max_total_seconds: int = MAX_TOTAL_RETRY_SECONDS


def _parse_utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("horodatage sans fuseau")
    return parsed.astimezone(timezone.utc)


def _format_utc(value: datetime) -> str:
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def compute_backoff_seconds(
    attempts: int,
    *,
    base_delay_seconds: int = BACKOFF_INITIAL_SECONDS,
    max_delay_seconds: int = BACKOFF_CAP_SECONDS,
    jitter_fraction: float = JITTER_FRACTION,
    rng: random.Random | None = None,
) -> float:
    """Backoff exponentiel borné : min(base * 2^(n-1), plafond) + jitter."""
    if attempts < 1:
        raise ValueError("attempts doit être >= 1")
    if base_delay_seconds < 1 or max_delay_seconds < base_delay_seconds:
        raise ValueError("bornes de backoff invalides")
    if not 0.0 <= jitter_fraction <= 1.0:
        raise ValueError("jitter_fraction invalide")
    delay = min(base_delay_seconds * (2 ** (attempts - 1)), max_delay_seconds)
    if jitter_fraction == 0.0:
        return float(delay)
    generator = rng or random.Random()
    return delay + generator.uniform(0.0, delay * jitter_fraction)


def decide_retry(
    context: RetryContext,
    error_code: str | LinkErrorCode | None,
    *,
    now: datetime | None = None,
    rng: random.Random | None = None,
) -> RetryDecision:
    """Décide d'un retry ou d'un envoi en DLQ à partir d'un code d'erreur fermé."""
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        raise ValueError("now doit inclure un fuseau horaire")
    current = current.astimezone(timezone.utc)
    if context.max_total_seconds < 1:
        raise ValueError("max_total_seconds doit être >= 1")
    normalized = normalize_error_code(error_code)
    if not is_retryable(normalized):
        return RetryDecision(
            retry=False,
            next_attempt_at=None,
            error_code=normalized,
            reason=f"erreur terminale: {normalized.value}",
        )
    if context.attempts >= context.max_attempts:
        return RetryDecision(
            retry=False,
            next_attempt_at=None,
            error_code=normalized,
            reason="tentatives epuisees",
        )
    elapsed_cap = timedelta(seconds=context.max_total_seconds)
    if context.expires_at is not None:
        expires = _parse_utc(context.expires_at)
        if current >= expires:
            return RetryDecision(
                retry=False,
                next_attempt_at=None,
                error_code=normalized,
                reason="message expire avant la prochaine tentative",
            )
    if current - _parse_utc(context.first_attempt_at) > elapsed_cap:
        return RetryDecision(
            retry=False,
            next_attempt_at=None,
            error_code=normalized,
            reason="duree totale maximale depassee",
        )
    delay = compute_backoff_seconds(
        context.attempts,
        base_delay_seconds=context.base_delay_seconds,
        max_delay_seconds=context.max_delay_seconds,
        jitter_fraction=context.jitter_fraction,
        rng=rng,
    )
    candidate = current + timedelta(seconds=delay)
    if context.expires_at is not None:
        expires = _parse_utc(context.expires_at)
        if candidate >= expires:
            return RetryDecision(
                retry=False,
                next_attempt_at=None,
                error_code=normalized,
                reason="prochaine tentative apres expiration",
            )
    return RetryDecision(
        retry=True,
        next_attempt_at=_format_utc(candidate),
        error_code=normalized,
        reason=f"tentative {context.attempts} retryable",
    )


class DeadLetterQueueError(ValueError):
    """Opération DLQ refusée (capacité, doublon, entrée inconnue)."""


_SCHEMA = """
CREATE TABLE IF NOT EXISTS link_dlq (
    entry_id TEXT PRIMARY KEY,
    message_id TEXT NOT NULL,
    idempotency_key TEXT NOT NULL,
    canonical_hash TEXT NOT NULL,
    node_id TEXT NOT NULL,
    message_type TEXT NOT NULL,
    created_at TEXT NOT NULL,
    attempt_count INTEGER NOT NULL,
    last_error_code TEXT NOT NULL,
    next_attempt_at TEXT,
    status TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_link_dlq_message
    ON link_dlq(message_id, idempotency_key);
CREATE INDEX IF NOT EXISTS idx_link_dlq_status ON link_dlq(status);
"""


class DeadLetterQueue:
    """DLQ locale durable et bornée ; aucune donnée sensible n'est conservée."""

    def __init__(self, db_path: str | Path, *, max_entries: int = DLQ_MAX_ENTRIES) -> None:
        if max_entries < 1:
            raise ValueError("max_entries doit être >= 1")
        self._path = Path(db_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._max_entries = max_entries
        self._conn = sqlite3.connect(str(self._path), check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def enqueue(
        self,
        *,
        message_id: str,
        idempotency_key: str,
        canonical_hash: str,
        node_id: str,
        message_type: str,
        attempt_count: int,
        last_error_code: str | LinkErrorCode,
        created_at: str,
        next_attempt_at: str | None = None,
    ) -> dict[str, Any]:
        for field_name, value in (
            ("message_id", message_id),
            ("idempotency_key", idempotency_key),
            ("node_id", node_id),
            ("message_type", message_type),
        ):
            if not isinstance(value, str) or not value.strip():
                raise DeadLetterQueueError(f"{field_name} requis")
        if not canonical_hash.startswith("sha256:") or len(canonical_hash) != 71:
            raise DeadLetterQueueError("canonical_hash invalide")
        if attempt_count < 1:
            raise DeadLetterQueueError("attempt_count doit être >= 1")
        if self.count(status="PENDING") >= self._max_entries:
            raise DeadLetterQueueError("capacite DLQ atteinte")
        existing = self._conn.execute(
            "SELECT entry_id FROM link_dlq WHERE message_id=? AND idempotency_key=?",
            (message_id, idempotency_key),
        ).fetchone()
        if existing:
            raise DeadLetterQueueError(f"entree DLQ deja presente: {message_id}")
        entry_id = f"dlq-{uuid.uuid4().hex[:12]}"
        self._conn.execute(
            "INSERT INTO link_dlq (entry_id, message_id, idempotency_key, canonical_hash,"
            " node_id, message_type, created_at, attempt_count, last_error_code,"
            " next_attempt_at, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PENDING')",
            (
                entry_id, message_id, idempotency_key, canonical_hash, node_id,
                message_type, created_at, attempt_count,
                normalize_error_code(last_error_code).value, next_attempt_at,
            ),
        )
        self._conn.commit()
        return self.get(entry_id)  # type: ignore[return-value]

    def get(self, entry_id: str) -> dict[str, Any] | None:
        row = self._conn.execute(
            "SELECT * FROM link_dlq WHERE entry_id=?", (entry_id,)
        ).fetchone()
        if row is None:
            return None
        columns = [item[0] for item in self._conn.execute(
            "SELECT * FROM link_dlq LIMIT 0"
        ).description]
        return dict(zip(columns, row))

    def list(self, *, status: str | None = None, limit: int = 200) -> list[dict[str, Any]]:
        if limit < 1 or limit > DLQ_MAX_ENTRIES:
            raise DeadLetterQueueError("limite invalide")
        columns = [item[0] for item in self._conn.execute(
            "SELECT * FROM link_dlq LIMIT 0"
        ).description]
        if status is None:
            rows = self._conn.execute(
                "SELECT * FROM link_dlq ORDER BY created_at ASC, entry_id ASC LIMIT ?",
                (limit,),
            ).fetchall()
        else:
            rows = self._conn.execute(
                "SELECT * FROM link_dlq WHERE status=? "
                "ORDER BY created_at ASC, entry_id ASC LIMIT ?",
                (status, limit),
            ).fetchall()
        return [dict(zip(columns, row)) for row in rows]

    def count(self, *, status: str | None = None) -> int:
        if status is None:
            row = self._conn.execute("SELECT COUNT(*) FROM link_dlq").fetchone()
        else:
            row = self._conn.execute(
                "SELECT COUNT(*) FROM link_dlq WHERE status=?", (status,)
            ).fetchone()
        return int(row[0])

    def purge_expired(self, *, now: datetime | None = None) -> int:
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            raise ValueError("now doit inclure un fuseau horaire")
        cutoff = current.astimezone(timezone.utc) - timedelta(days=DLQ_RETENTION_DAYS)
        cur = self._conn.execute(
            "UPDATE link_dlq SET status='EXPIRED' WHERE status='PENDING' AND created_at <= ?",
            (_format_utc(cutoff),),
        )
        self._conn.commit()
        return int(cur.rowcount)

    def replay(
        self,
        entry_id: str,
        *,
        authorized: bool,
        on_audit: Callable[[dict[str, Any]], None] | None = None,
    ) -> dict[str, Any]:
        """Rejoue une entrée uniquement via opération typée explicitement autorisée."""
        if not authorized:
            raise DeadLetterQueueError("REPLAY_DLQ_ENTRY non autorise")
        entry = self.get(entry_id)
        if entry is None:
            raise DeadLetterQueueError("entree DLQ inconnue")
        if entry["status"] == "REPLAYED":
            raise DeadLetterQueueError("entree DLQ deja rejouee")
        cur = self._conn.execute(
            "UPDATE link_dlq SET status='REPLAYED' WHERE entry_id=? AND status='PENDING'",
            (entry_id,),
        )
        self._conn.commit()
        if cur.rowcount != 1:
            raise DeadLetterQueueError(f"transition DLQ refusee pour {entry_id}")
        updated = self.get(entry_id)
        if on_audit is not None:
            on_audit({
                "event": "REPLAY_DLQ_ENTRY",
                "entry_id": entry_id,
                "message_id": entry["message_id"],
                "idempotency_key": entry["idempotency_key"],
                "canonical_hash": entry["canonical_hash"],
            })
        return updated  # type: ignore[return-value]
