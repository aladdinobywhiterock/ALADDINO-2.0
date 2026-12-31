"""DEV-054 — Bail d'écriture et quotas de staging (roadmap PHASE 9, offline).

Chaque livrable de staging est protégé par un bail (`lease`) unique portant un
jeton de fencing. Un seul titulaire peut écrire à la fois ; un bail expiré est
repris par un nouveau titulaire avec un jeton supérieur, ce qui invalide toute
écriture tardive de l'ancien titulaire. Le stockage est SQLite local et le
composant n'effectue aucune I/O réseau.

Quotas configurables (taille, profondeur, nombre de fichiers, durée) :
voir `StagingQuota`. Les valeurs par défaut restent modestes et ne remplacent
pas les contrôles déjà présents dans la sandbox DEV-033.
"""
from __future__ import annotations

import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable


class StagingLeaseError(ValueError):
    """Bail refusé : déjà détenu, expiré, quota dépassé ou jeton invalide."""


@dataclass(frozen=True)
class StagingQuota:
    """Quotas par livrable (tailles en octets, profondeur en niveaux)."""

    max_bytes: int = 16 * 1024 * 1024
    max_files: int = 200
    max_depth: int = 8
    lease_ttl_seconds: int = 300

    def __post_init__(self) -> None:
        for name in ("max_bytes", "max_files", "max_depth", "lease_ttl_seconds"):
            value = getattr(self, name)
            if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                raise StagingLeaseError(f"{name} doit etre un entier >= 1")


@dataclass(frozen=True)
class StagingLease:
    deliverable: str
    scope: str
    task_id: str
    role: str
    holder: str
    fencing_token: int
    acquired_at: str
    expires_at: str

    def is_expired(self, now: datetime) -> bool:
        return now >= datetime.fromisoformat(self.expires_at.replace("Z", "+00:00"))

    def to_dict(self) -> dict[str, Any]:
        return {
            "deliverable": self.deliverable,
            "scope": self.scope,
            "task_id": self.task_id,
            "role": self.role,
            "holder": self.holder,
            "fencing_token": self.fencing_token,
            "acquired_at": self.acquired_at,
            "expires_at": self.expires_at,
        }


def _format_utc(value: datetime) -> str:
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise StagingLeaseError("horodatage sans fuseau")
    return parsed.astimezone(timezone.utc)


_SCHEMA = """
CREATE TABLE IF NOT EXISTS staging_leases (
    deliverable TEXT PRIMARY KEY,
    scope TEXT NOT NULL,
    task_id TEXT NOT NULL,
    role TEXT NOT NULL,
    holder TEXT NOT NULL,
    fencing_token INTEGER NOT NULL,
    acquired_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS staging_lease_tokens (
    deliverable TEXT PRIMARY KEY,
    last_token INTEGER NOT NULL
);
"""


class StagingLeaseStore:
    """Baux de staging persistants avec jeton de fencing monotone."""

    def __init__(self, db_path: str | Path, *, quota: StagingQuota | None = None) -> None:
        self._path = Path(db_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self.quota = quota or StagingQuota()
        self._conn = sqlite3.connect(str(self._path), check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    @staticmethod
    def _scope(scope: str | None) -> str:
        if scope is None or not scope.strip():
            raise StagingLeaseError("scope (chantier) requis")
        return scope.strip()

    @staticmethod
    def _deliverable_path(deliverable: str) -> str:
        if not deliverable or not str(deliverable).strip():
            raise StagingLeaseError("livrable requis")
        path_text = str(deliverable).replace("\\", "/")
        if path_text.startswith("/") or ".." in path_text.split("/"):
            raise StagingLeaseError(f"livrable hors perimetre: {deliverable!r}")
        return path_text

    def _next_token(self, deliverable: str) -> int:
        row = self._conn.execute(
            "SELECT last_token FROM staging_lease_tokens WHERE deliverable = ?",
            (deliverable,),
        ).fetchone()
        token = (row[0] if row else 0) + 1
        self._conn.execute(
            "INSERT INTO staging_lease_tokens (deliverable, last_token) VALUES (?, ?) "
            "ON CONFLICT(deliverable) DO UPDATE SET last_token = excluded.last_token",
            (deliverable, token),
        )
        return token

    def acquire(
        self,
        *,
        deliverable: str,
        scope: str,
        task_id: str,
        role: str,
        holder: str,
        now: datetime | None = None,
        ttl_seconds: int | None = None,
    ) -> StagingLease:
        """Acquiert le bail ou refuse si un autre titulaire le détient encore."""
        for name, value in (("task_id", task_id), ("role", role), ("holder", holder)):
            if not isinstance(value, str) or not value.strip():
                raise StagingLeaseError(f"{name} requis")
        path_text = self._deliverable_path(deliverable)
        scope_value = self._scope(scope)
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            raise StagingLeaseError("now doit inclure un fuseau horaire")
        current = current.astimezone(timezone.utc)
        ttl = self.quota.lease_ttl_seconds if ttl_seconds is None else ttl_seconds
        if not isinstance(ttl, int) or isinstance(ttl, bool) or ttl < 1:
            raise StagingLeaseError("ttl_seconds invalide")
        row = self._conn.execute(
            "SELECT holder, expires_at FROM staging_leases WHERE deliverable = ?",
            (path_text,),
        ).fetchone()
        if row is not None:
            existing_expires = _parse_utc(row[1])
            if existing_expires > current and row[0] != holder:
                raise StagingLeaseError(
                    f"livrable deja reserve par {row[0]} jusqu'a {row[1]}"
                )
            if existing_expires > current and row[0] == holder:
                # Renouvellement idempotent du meme titulaire.
                expires = current + timedelta(seconds=ttl)
                token = self._next_token(path_text)
                self._conn.execute(
                    "UPDATE staging_leases SET scope=?, task_id=?, role=?, "
                    "fencing_token=?, expires_at=? WHERE deliverable=?",
                    (scope_value, task_id, role, token, _format_utc(expires), path_text),
                )
                self._conn.commit()
                return StagingLease(
                    deliverable=path_text, scope=scope_value, task_id=task_id,
                    role=role, holder=holder, fencing_token=token,
                    acquired_at=_format_utc(current),
                    expires_at=_format_utc(expires),
                )
        expires = current + timedelta(seconds=ttl)
        token = self._next_token(path_text)
        with self._conn:
            self._conn.execute(
                "INSERT INTO staging_leases (deliverable, scope, task_id, role, holder, "
                "fencing_token, acquired_at, expires_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?) "
                "ON CONFLICT(deliverable) DO UPDATE SET scope=excluded.scope, "
                "task_id=excluded.task_id, role=excluded.role, holder=excluded.holder, "
                "fencing_token=excluded.fencing_token, acquired_at=excluded.acquired_at, "
                "expires_at=excluded.expires_at",
                (
                    path_text, scope_value, task_id, role, holder, token,
                    _format_utc(current), _format_utc(expires),
                ),
            )
        return StagingLease(
            deliverable=path_text, scope=scope_value, task_id=task_id, role=role,
            holder=holder, fencing_token=token,
            acquired_at=_format_utc(current), expires_at=_format_utc(expires),
        )

    def get(self, deliverable: str) -> StagingLease | None:
        path_text = self._deliverable_path(deliverable)
        row = self._conn.execute(
            "SELECT deliverable, scope, task_id, role, holder, fencing_token, "
            "acquired_at, expires_at FROM staging_leases WHERE deliverable = ?",
            (path_text,),
        ).fetchone()
        return StagingLease(*row) if row else None

    def validate_write(
        self,
        *,
        deliverable: str,
        holder: str,
        fencing_token: int,
        now: datetime | None = None,
    ) -> None:
        """Refuse une écriture si le bail a expiré ou si le jeton est périmé."""
        lease = self.get(deliverable)
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            raise StagingLeaseError("now doit inclure un fuseau horaire")
        current = current.astimezone(timezone.utc)
        if lease is None:
            raise StagingLeaseError("aucun bail pour ce livrable")
        if lease.holder != holder or lease.fencing_token != fencing_token:
            raise StagingLeaseError("jeton de fencing perime")
        if lease.is_expired(current):
            raise StagingLeaseError("bail expire")

    def release(
        self, *, deliverable: str, holder: str, fencing_token: int
    ) -> None:
        lease = self.get(deliverable)
        if lease is None:
            raise StagingLeaseError("aucun bail pour ce livrable")
        if lease.holder != holder or lease.fencing_token != fencing_token:
            raise StagingLeaseError("jeton de fencing perime")
        with self._conn:
            self._conn.execute(
                "DELETE FROM staging_leases WHERE deliverable = ?", (lease.deliverable,)
            )

    def purge_expired(self, *, now: datetime | None = None) -> int:
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            raise StagingLeaseError("now doit inclure un fuseau horaire")
        cutoff = _format_utc(current.astimezone(timezone.utc))
        cur = self._conn.execute(
            "DELETE FROM staging_leases WHERE expires_at <= ?", (cutoff,)
        )
        self._conn.commit()
        return int(cur.rowcount)

    def check_quota(self, files: Iterable[tuple[str, int]]) -> None:
        """Vérifie taille totale, nombre de fichiers et profondeur des chemins."""
        total = 0
        count = 0
        for name, size in files:
            if not isinstance(size, int) or isinstance(size, bool) or size < 0:
                raise StagingLeaseError(f"taille invalide pour {name!r}")
            path_text = self._deliverable_path(name)
            depth = len([part for part in path_text.split("/") if part])
            if depth > self.quota.max_depth:
                raise StagingLeaseError(
                    f"profondeur depassee pour {name!r}: {depth}"
                )
            total += size
            count += 1
            if count > self.quota.max_files:
                raise StagingLeaseError("quota de fichiers depasse")
            if total > self.quota.max_bytes:
                raise StagingLeaseError("quota d'octets depasse")
