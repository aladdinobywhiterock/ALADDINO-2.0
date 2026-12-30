"""DEV-049 — Anti-rejeu HELLO persistant pour ALADDINO LINK (offline).

Implémente la section 12.8 de la spécification PHASE0-006 : unicité globale du
nonce HELLO par paire `(node_id, instance_id)`, enregistrement atomique avant
acceptation, TTL 120 s, purge des nonces expirés et survie au redémarrage.
Aucune I/O réseau, aucun socket, aucun TLS : uniquement un stockage SQLite
local. L'empreinte SHA-256 du nonce est persistée, jamais le nonce en clair.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import re
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

NONCE_TTL_SECONDS = 120
_NONCE_RE = re.compile(r"[A-Za-z0-9_-]{43}\Z", re.ASCII)


class HelloReplayError(ValueError):
    """HELLO refusé : nonce rejoué, expiré ou mal formé."""


def _parse_utc(value: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise HelloReplayError("timestamp vide")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise HelloReplayError(f"timestamp invalide: {value!r}") from exc
    if parsed.tzinfo is None:
        raise HelloReplayError("timestamp sans fuseau")
    return parsed.astimezone(timezone.utc)


def _format_utc(value: datetime) -> str:
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def nonce_hash(nonce: str) -> str:
    """Valide un nonce base64url 256 bits et retourne son empreinte SHA-256."""
    if not isinstance(nonce, str) or not _NONCE_RE.fullmatch(nonce):
        raise HelloReplayError("nonce doit être un base64url canonique de 256 bits")
    try:
        decoded = base64.urlsafe_b64decode(nonce + "=")
    except (ValueError, binascii.Error) as exc:
        raise HelloReplayError("nonce base64url invalide") from exc
    if len(decoded) != 32 or base64.urlsafe_b64encode(decoded).decode("ascii").rstrip("=") != nonce:
        raise HelloReplayError("nonce doit encoder exactement 256 bits")
    return hashlib.sha256(decoded).hexdigest()


@dataclass(frozen=True)
class NonceRecord:
    nonce_hash: str
    node_id: str
    instance_id: str
    seen_at: str
    expires_at: str

    def to_dict(self) -> dict[str, str]:
        return {
            "nonce_hash": self.nonce_hash,
            "node_id": self.node_id,
            "instance_id": self.instance_id,
            "seen_at": self.seen_at,
            "expires_at": self.expires_at,
        }


_SCHEMA = """
CREATE TABLE IF NOT EXISTS link_hello_nonces (
    nonce_hash TEXT PRIMARY KEY,
    node_id TEXT NOT NULL,
    instance_id TEXT NOT NULL,
    seen_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_link_hello_nonces_pair
    ON link_hello_nonces(node_id, instance_id);
CREATE INDEX IF NOT EXISTS idx_link_hello_nonces_expiry
    ON link_hello_nonces(expires_at);
"""


def _validate_identifier(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise HelloReplayError(f"{field} non vide requis")
    return value


class HelloNonceStore:
    """Registre local des nonces HELLO ; fail-closed si le stockage est indisponible."""

    def __init__(self, db_path: str | Path) -> None:
        self._path = Path(db_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self._path), check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def purge_expired(self, *, now: datetime | None = None) -> int:
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            raise ValueError("now doit inclure un fuseau horaire")
        cur = self._conn.execute(
            "DELETE FROM link_hello_nonces WHERE expires_at <= ?",
            (_format_utc(current.astimezone(timezone.utc)),),
        )
        self._conn.commit()
        return int(cur.rowcount)

    def register(
        self,
        *,
        nonce: str,
        node_id: str,
        instance_id: str,
        issued_at: str,
        now: datetime | None = None,
    ) -> NonceRecord:
        """Enregistre un nonce atomiquement ; refuse rejeu et expiration.

        - TTL = ``expires_at`` du contrat, plafonné à 120 s après ``issued_at`` ;
        - un nonce encore valide pour le même couple ``(node_id, instance_id)``
          est un rejeu (refus) ;
        - l'insertion est faite avant acceptation (un seul gagnant en concurrence).
        """
        node_id = _validate_identifier(node_id, "node_id")
        if not isinstance(instance_id, str):
            raise HelloReplayError("instance_id requis")
        digest = nonce_hash(nonce)
        issued = _parse_utc(issued_at)
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            raise ValueError("now doit inclure un fuseau horaire")
        current = current.astimezone(timezone.utc)
        expires = issued + timedelta(seconds=NONCE_TTL_SECONDS)
        if issued > current + timedelta(seconds=30):
            raise HelloReplayError("issued_at trop éloigné dans le futur")
        if expires <= current:
            raise HelloReplayError("nonce expiré")

        existing = self._conn.execute(
            "SELECT node_id, instance_id, expires_at FROM link_hello_nonces "
            "WHERE nonce_hash = ?",
            (digest,),
        ).fetchone()
        if existing is not None:
            raise HelloReplayError(
                f"nonce rejoué pour ({existing[0]}, {existing[1]})"
            )
        with self._conn:
            self._conn.execute(
                "INSERT INTO link_hello_nonces "
                "(nonce_hash, node_id, instance_id, seen_at, expires_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (digest, node_id, instance_id, _format_utc(current), _format_utc(expires)),
            )
        return NonceRecord(
            nonce_hash=digest,
            node_id=node_id,
            instance_id=instance_id,
            seen_at=_format_utc(current),
            expires_at=_format_utc(expires),
        )

    def is_seen(self, nonce: str) -> bool:
        digest = nonce_hash(nonce)
        row = self._conn.execute(
            "SELECT 1 FROM link_hello_nonces WHERE nonce_hash = ?", (digest,)
        ).fetchone()
        return row is not None

    def count(self) -> int:
        row = self._conn.execute("SELECT COUNT(*) FROM link_hello_nonces").fetchone()
        return int(row[0])

    def get(self, nonce: str) -> NonceRecord | None:
        digest = nonce_hash(nonce)
        row = self._conn.execute(
            "SELECT nonce_hash, node_id, instance_id, seen_at, expires_at "
            "FROM link_hello_nonces WHERE nonce_hash = ?",
            (digest,),
        ).fetchone()
        return NonceRecord(*row) if row else None
