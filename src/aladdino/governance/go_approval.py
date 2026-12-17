"""DEV-024 — GO humain : contrat de decision hors bande (roadmap §8.3).

Un GO est lie a un manifeste EXACT (repo, branche, commit parent, fichiers,
action, portee). Il est a usage unique (nonce consomme atomiquement) et
expire. Toute reutilisation ou tout ecart de manifeste est refuse.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class GoError(ValueError):
    pass


def _parse_iso(ts: str) -> datetime:
    if not isinstance(ts, str) or not ts:
        raise GoError("timestamp vide")
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError as exc:
        raise GoError(f"timestamp invalide: {ts!r}") from exc


@dataclass(frozen=True)
class GoApproval:
    go_id: str
    manifest_hash: str
    repo: str
    branch: str
    parent_commit: str
    files: tuple[str, ...]
    action: str
    scope: str
    approver: str
    created_at: str
    expires_at: str
    nonce: str
    justification: str
    consumed_at: str | None = None

    def __post_init__(self) -> None:
        if not self.go_id:
            raise GoError("go_id non vide requis")
        if not self.manifest_hash.startswith("sha256:") or len(self.manifest_hash) != 71:
            raise GoError("manifest_hash doit etre 'sha256:<64 hex>'")
        try:
            int(self.manifest_hash.split(":", 1)[1], 16)
        except ValueError as exc:
            raise GoError("manifest_hash doit etre hex") from exc
        for name, v in (
            ("repo", self.repo),
            ("branch", self.branch),
            ("parent_commit", self.parent_commit),
            ("action", self.action),
            ("scope", self.scope),
            ("approver", self.approver),
            ("nonce", self.nonce),
            ("justification", self.justification),
        ):
            if not v or not str(v).strip():
                raise GoError(f"{name} non vide requis")
        if not self.files:
            raise GoError("files non vide requis (binding au manifeste)")
        created = _parse_iso(self.created_at)
        expires = _parse_iso(self.expires_at)
        if expires <= created:
            raise GoError("expires_at doit etre > created_at")

    def is_expired(self, now: datetime | None = None) -> bool:
        now = now or datetime.now(timezone.utc)
        return now >= _parse_iso(self.expires_at)

    def matches(self, manifest: "ManifestCheck") -> bool:
        return (
            self.manifest_hash == manifest.manifest_hash
            and self.repo == manifest.repo
            and self.branch == manifest.branch
            and self.parent_commit == manifest.parent_commit
            and tuple(self.files) == tuple(manifest.files)
            and self.action == manifest.action
            and self.scope == manifest.scope
        )


@dataclass(frozen=True)
class ManifestCheck:
    manifest_hash: str
    repo: str
    branch: str
    parent_commit: str
    files: tuple[str, ...]
    action: str
    scope: str


_SCHEMA = """
CREATE TABLE IF NOT EXISTS go_approvals (
    go_id TEXT PRIMARY KEY,
    manifest_hash TEXT NOT NULL,
    repo TEXT NOT NULL,
    branch TEXT NOT NULL,
    parent_commit TEXT NOT NULL,
    files_json TEXT NOT NULL,
    action TEXT NOT NULL,
    scope TEXT NOT NULL,
    approver TEXT NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    nonce TEXT NOT NULL UNIQUE,
    justification TEXT NOT NULL,
    consumed_at TEXT
);
"""


def _row_to_approval(row: tuple) -> GoApproval:
    import json as _json
    return GoApproval(
        go_id=row[0],
        manifest_hash=row[1],
        repo=row[2],
        branch=row[3],
        parent_commit=row[4],
        files=tuple(_json.loads(row[5])),
        action=row[6],
        scope=row[7],
        approver=row[8],
        created_at=row[9],
        expires_at=row[10],
        nonce=row[11],
        justification=row[12],
        consumed_at=row[13],
    )


class GoStore:
    """Stockage durable des GO humains. Consommation atomique du nonce."""

    def __init__(self, db_path: str | Path) -> None:
        self._path = Path(db_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self._path), check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def create(self, approval: GoApproval) -> None:
        import json as _json
        try:
            self._conn.execute(
                "INSERT INTO go_approvals (go_id, manifest_hash, repo, branch, "
                "parent_commit, files_json, action, scope, approver, created_at, "
                "expires_at, nonce, justification, consumed_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    approval.go_id, approval.manifest_hash, approval.repo,
                    approval.branch, approval.parent_commit,
                    _json.dumps(list(approval.files)),
                    approval.action, approval.scope, approval.approver,
                    approval.created_at, approval.expires_at, approval.nonce,
                    approval.justification, approval.consumed_at,
                ),
            )
            self._conn.commit()
        except sqlite3.IntegrityError as exc:
            raise GoError(f"GO deja existant (go_id ou nonce): {exc}") from exc

    def get(self, go_id: str) -> GoApproval | None:
        row = self._conn.execute(
            "SELECT go_id, manifest_hash, repo, branch, parent_commit, files_json, "
            "action, scope, approver, created_at, expires_at, nonce, justification, consumed_at "
            "FROM go_approvals WHERE go_id = ?",
            (go_id,),
        ).fetchone()
        return _row_to_approval(row) if row else None

    def get_by_nonce(self, nonce: str) -> GoApproval | None:
        row = self._conn.execute(
            "SELECT go_id, manifest_hash, repo, branch, parent_commit, files_json, "
            "action, scope, approver, created_at, expires_at, nonce, justification, consumed_at "
            "FROM go_approvals WHERE nonce = ?",
            (nonce,),
        ).fetchone()
        return _row_to_approval(row) if row else None

    def consume(
        self,
        nonce: str,
        manifest: ManifestCheck,
        now: datetime | None = None,
    ) -> tuple[bool, str]:
        """Tente de consommer un GO. Retourne (ok, reason).

        Ordre des verifications : existence -> non deja consomme -> non expire ->
        manifeste identique. La consommation est atomique : UPDATE WHERE consumed_at IS NULL.
        """
        now = now or datetime.now(timezone.utc)
        approval = self.get_by_nonce(nonce)
        if approval is None:
            return False, "NOT_FOUND"
        if approval.consumed_at is not None:
            return False, "ALREADY_CONSUMED"
        if approval.is_expired(now):
            return False, "EXPIRED"
        if not approval.matches(manifest):
            return False, "MANIFEST_MISMATCH"
        ts = now.isoformat()
        cur = self._conn.execute(
            "UPDATE go_approvals SET consumed_at = ? "
            "WHERE nonce = ? AND consumed_at IS NULL",
            (ts, nonce),
        )
        self._conn.commit()
        if cur.rowcount == 0:
            return False, "ALREADY_CONSUMED"
        return True, "OK"

    def count(self) -> int:
        row = self._conn.execute("SELECT COUNT(*) FROM go_approvals").fetchone()
        return int(row[0])