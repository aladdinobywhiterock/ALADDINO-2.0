"""DEV-029 — Registre d'identites de noeuds (Phase 3 roadmap).

Chaque noeud a un node_id unique, une instance, des roles autorises, une
empreinte de certificat (optionnelle) et un secret de token retourne a
l'enregistrement (stocke hashe en base). Un noeud revoque ou expire est refuse.
"""
from __future__ import annotations

import hashlib
import secrets
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path


class NodeRole(str, Enum):
    HUMAIN = "HUMAIN"
    MAIN_LEAD = "MAIN-LEAD"
    ORCHESTRATOR = "ORCHESTRATOR"
    ONE_M = "1M"
    TWO_M = "2M"
    MAIN_AUDIT = "MAIN-AUDIT"
    ANALYST = "ANALYST"
    CHAIR = "CHAIR"
    RED_TEAM = "RED TEAM"
    FACT_CHECKER = "FACT-CHECKER"
    RISK_OFFICER = "RISK OFFICER"


class NodeRegistryError(ValueError):
    pass


_KNOWN_ROLE_VALUES = frozenset(r.value for r in NodeRole)


def _parse_iso(ts: str) -> datetime:
    if not isinstance(ts, str) or not ts:
        raise NodeRegistryError("timestamp vide")
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError as exc:
        raise NodeRegistryError(f"timestamp invalide: {ts!r}") from exc


def _hash_secret(secret: str) -> str:
    return hashlib.sha256(secret.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class NodeRecord:
    node_id: str
    instance_id: str | None
    roles: tuple[str, ...]
    token_hash: str
    certificate_fingerprint: str | None
    created_at: str
    expires_at: str | None = None
    revoked_at: str | None = None
    revoked_reason: str | None = None

    def __post_init__(self) -> None:
        if not self.node_id or not self.node_id.strip():
            raise NodeRegistryError("node_id non vide requis")
        if not self.roles:
            raise NodeRegistryError("roles non vide requis")
        for r in self.roles:
            if r not in _KNOWN_ROLE_VALUES:
                raise NodeRegistryError(f"role inconnu: {r!r}")

    def is_revoked(self) -> bool:
        return self.revoked_at is not None

    def is_expired(self, now: datetime | None = None) -> bool:
        if self.expires_at is None:
            return False
        now = now or datetime.now(timezone.utc)
        return now >= _parse_iso(self.expires_at)

    def is_active(self, now: datetime | None = None) -> bool:
        return not self.is_revoked() and not self.is_expired(now)


_SCHEMA = """
CREATE TABLE IF NOT EXISTS nodes (
    node_id TEXT PRIMARY KEY,
    instance_id TEXT,
    roles_json TEXT NOT NULL,
    token_hash TEXT NOT NULL UNIQUE,
    certificate_fingerprint TEXT,
    created_at TEXT NOT NULL,
    expires_at TEXT,
    revoked_at TEXT,
    revoked_reason TEXT
);
"""

_SELECT_COLS = (
    "node_id, instance_id, roles_json, token_hash, "
    "certificate_fingerprint, created_at, expires_at, revoked_at, revoked_reason"
)


def _row_to_record(row: tuple) -> NodeRecord:
    import json as _json
    return NodeRecord(
        node_id=row[0],
        instance_id=row[1],
        roles=tuple(_json.loads(row[2])),
        token_hash=row[3],
        certificate_fingerprint=row[4],
        created_at=row[5],
        expires_at=row[6],
        revoked_at=row[7],
        revoked_reason=row[8],
    )


class NodeRegistryStore:
    def __init__(self, db_path: str | Path) -> None:
        self._path = Path(db_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self._path), check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def register(
        self,
        *,
        node_id: str,
        roles: tuple[str, ...],
        instance_id: str | None = None,
        certificate_fingerprint: str | None = None,
        expires_at: str | None = None,
    ) -> tuple[NodeRecord, str]:
        """Enregistre un noeud. Retourne (record, token_secret).

        Le secret du token n'est retourne qu'UNE fois (stocke hashe ensuite).
        """
        import json as _json
        if not node_id or not node_id.strip():
            raise NodeRegistryError("node_id non vide requis")
        if not roles:
            raise NodeRegistryError("roles non vide requis")
        for r in roles:
            if r not in _KNOWN_ROLE_VALUES:
                raise NodeRegistryError(f"role inconnu: {r!r}")
        created_dt = datetime.now(timezone.utc)
        if expires_at is not None and _parse_iso(expires_at) <= created_dt:
            raise NodeRegistryError("expires_at doit etre > maintenant")
        secret = secrets.token_urlsafe(24)
        token_hash = _hash_secret(secret)
        created_at = created_dt.isoformat()
        try:
            self._conn.execute(
                "INSERT INTO nodes (node_id, instance_id, roles_json, token_hash, "
                "certificate_fingerprint, created_at, expires_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    node_id, instance_id, _json.dumps(list(roles)),
                    token_hash, certificate_fingerprint, created_at, expires_at,
                ),
            )
            self._conn.commit()
        except sqlite3.IntegrityError as exc:
            raise NodeRegistryError(f"noeud deja existant: {node_id}") from exc
        record = NodeRecord(
            node_id=node_id,
            instance_id=instance_id,
            roles=tuple(roles),
            token_hash=token_hash,
            certificate_fingerprint=certificate_fingerprint,
            created_at=created_at,
            expires_at=expires_at,
        )
        return record, secret

    def get(self, node_id: str) -> NodeRecord | None:
        row = self._conn.execute(
            f"SELECT {_SELECT_COLS} FROM nodes WHERE node_id = ?", (node_id,),
        ).fetchone()
        return _row_to_record(row) if row else None

    def get_by_token_hash(self, token_hash: str) -> NodeRecord | None:
        row = self._conn.execute(
            f"SELECT {_SELECT_COLS} FROM nodes WHERE token_hash = ?", (token_hash,),
        ).fetchone()
        return _row_to_record(row) if row else None

    def revoke(self, node_id: str, reason: str) -> bool:
        if not reason or not reason.strip():
            raise NodeRegistryError("raison de revocation non vide requise")
        ts = datetime.now(timezone.utc).isoformat()
        cur = self._conn.execute(
            "UPDATE nodes SET revoked_at = ?, revoked_reason = ? "
            "WHERE node_id = ? AND revoked_at IS NULL",
            (ts, reason, node_id),
        )
        self._conn.commit()
        return cur.rowcount > 0

    def list_nodes(self) -> list[NodeRecord]:
        rows = self._conn.execute(
            f"SELECT {_SELECT_COLS} FROM nodes ORDER BY created_at ASC"
        ).fetchall()
        return [_row_to_record(r) for r in rows]

    def count(self) -> int:
        return int(self._conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0])


def verify_token(
    store: NodeRegistryStore,
    token: str,
    required_role: str | None = None,
    now: datetime | None = None,
) -> tuple[bool, str, NodeRecord | None]:
    """Verifie un token. Retourne (ok, reason, record).

    Reasons : OK, MISSING, UNKNOWN, REVOKED, EXPIRED, ROLE_FORBIDDEN.
    """
    if not token:
        return False, "MISSING", None
    token_hash = _hash_secret(token)
    record = store.get_by_token_hash(token_hash)
    if record is None:
        return False, "UNKNOWN", None
    if record.is_revoked():
        return False, "REVOKED", record
    if record.is_expired(now):
        return False, "EXPIRED", record
    if required_role is not None and required_role not in record.roles:
        return False, "ROLE_FORBIDDEN", record
    return True, "OK", record