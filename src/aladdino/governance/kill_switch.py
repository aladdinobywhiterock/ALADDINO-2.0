"""DEV-056 — Kill switch local et STOP global (roadmap PHASE 11, offline).

Un interrupteur d'arrêt persistant et fail-closed :

- scopes fermés : ``GLOBAL`` (toute exécution), ``ROLE`` (un rôle), ``TASK``
  (une tâche) ;
- l'engagement et la libération exigent un acteur et un motif non vides ;
- la lecture est fail-closed : une base illisible ou un état inconnu est traité
  comme « arrêté » ;
- toute transition est journalisée (acteur, motif, horodatage) dans la même
  base que l'état, sans secret ni payload.

Aucune I/O réseau : uniquement SQLite local.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any


class KillSwitchError(ValueError):
    """Transition refusée (acteur/motif manquant, scope inconnu)."""


class StopScope(str, Enum):
    GLOBAL = "GLOBAL"
    ROLE = "ROLE"
    TASK = "TASK"


@dataclass(frozen=True)
class StopState:
    scope: StopScope
    target: str | None
    engaged: bool
    actor: str | None
    reason: str | None
    updated_at: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "scope": self.scope.value,
            "target": self.target,
            "engaged": self.engaged,
            "actor": self.actor,
            "reason": self.reason,
            "updated_at": self.updated_at,
        }


_SCHEMA = """
CREATE TABLE IF NOT EXISTS kill_switch (
    scope TEXT NOT NULL,
    target TEXT NOT NULL DEFAULT '',
    engaged INTEGER NOT NULL,
    actor TEXT NOT NULL,
    reason TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (scope, target)
);
CREATE TABLE IF NOT EXISTS kill_switch_journal (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scope TEXT NOT NULL,
    target TEXT NOT NULL DEFAULT '',
    action TEXT NOT NULL,
    actor TEXT NOT NULL,
    reason TEXT NOT NULL,
    at TEXT NOT NULL
);
"""


def _format_utc(value: datetime) -> str:
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class KillSwitch:
    """Interrupteur d'arrêt persistant, fail-closed à la lecture."""

    def __init__(self, db_path: str | Path) -> None:
        self._path = Path(db_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self._path), check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()
        self._unavailable = False

    def close(self) -> None:
        self._conn.close()

    def _normalize(self, scope: StopScope, target: str | None) -> tuple[str, str]:
        if not isinstance(scope, StopScope):
            raise KillSwitchError(f"scope inconnu: {scope!r}")
        if scope is StopScope.GLOBAL:
            if target not in (None, ""):
                raise KillSwitchError("GLOBAL n'accepte pas de cible")
            return scope.value, ""
        if not isinstance(target, str) or not target.strip():
            raise KillSwitchError(f"{scope.value} exige une cible non vide")
        return scope.value, target.strip()

    def _require_text(self, value: str, field: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise KillSwitchError(f"{field} non vide requis")
        return value.strip()

    def engage(
        self,
        scope: StopScope,
        *,
        actor: str,
        reason: str,
        target: str | None = None,
        now: datetime | None = None,
    ) -> StopState:
        actor = self._require_text(actor, "actor")
        reason = self._require_text(reason, "reason")
        scope_value, target_value = self._normalize(scope, target)
        at = _format_utc(now or datetime.now(timezone.utc))
        with self._conn:
            self._conn.execute(
                "INSERT INTO kill_switch (scope, target, engaged, actor, reason, updated_at)"
                " VALUES (?, ?, 1, ?, ?, ?) ON CONFLICT(scope, target) DO UPDATE SET"
                " engaged=1, actor=excluded.actor, reason=excluded.reason,"
                " updated_at=excluded.updated_at",
                (scope_value, target_value, actor, reason, at),
            )
            self._conn.execute(
                "INSERT INTO kill_switch_journal (scope, target, action, actor, reason, at)"
                " VALUES (?, ?, 'ENGAGE', ?, ?, ?)",
                (scope_value, target_value, actor, reason, at),
            )
        return StopState(
            scope=scope, target=target_value or None, engaged=True,
            actor=actor, reason=reason, updated_at=at,
        )

    def release(
        self,
        scope: StopScope,
        *,
        actor: str,
        reason: str,
        target: str | None = None,
        now: datetime | None = None,
    ) -> StopState:
        actor = self._require_text(actor, "actor")
        reason = self._require_text(reason, "reason")
        scope_value, target_value = self._normalize(scope, target)
        at = _format_utc(now or datetime.now(timezone.utc))
        with self._conn:
            self._conn.execute(
                "INSERT INTO kill_switch (scope, target, engaged, actor, reason, updated_at)"
                " VALUES (?, ?, 0, ?, ?, ?) ON CONFLICT(scope, target) DO UPDATE SET"
                " engaged=0, actor=excluded.actor, reason=excluded.reason,"
                " updated_at=excluded.updated_at",
                (scope_value, target_value, actor, reason, at),
            )
            self._conn.execute(
                "INSERT INTO kill_switch_journal (scope, target, action, actor, reason, at)"
                " VALUES (?, ?, 'RELEASE', ?, ?, ?)",
                (scope_value, target_value, actor, reason, at),
            )
        return StopState(
            scope=scope, target=target_value or None, engaged=False,
            actor=actor, reason=reason, updated_at=at,
        )

    def state(
        self, scope: StopScope, target: str | None = None
    ) -> StopState:
        scope_value, target_value = self._normalize(scope, target)
        row = self._conn.execute(
            "SELECT engaged, actor, reason, updated_at FROM kill_switch"
            " WHERE scope = ? AND target = ?",
            (scope_value, target_value),
        ).fetchone()
        if row is None:
            return StopState(
                scope=scope,
                target=target_value or None,
                engaged=False,
                actor=None,
                reason=None,
                updated_at="",
            )
        return StopState(
            scope=scope,
            target=target_value or None,
            engaged=bool(row[0]),
            actor=row[1],
            reason=row[2],
            updated_at=row[3],
        )

    def is_blocked(
        self,
        *,
        task_id: str | None = None,
        role: str | None = None,
    ) -> tuple[bool, str]:
        """Retourne (bloqué, motif). Fail-closed si la lecture échoue."""
        try:
            rows = self._conn.execute(
                "SELECT scope, target, engaged, reason FROM kill_switch"
            ).fetchall()
        except sqlite3.Error:
            return True, "kill switch illisible: arret par defaut"
        engaged = {(scope, target): reason for scope, target, on, reason in rows if on}
        if (StopScope.GLOBAL.value, "") in engaged:
            return True, engaged[(StopScope.GLOBAL.value, "")]
        if role is not None and (StopScope.ROLE.value, role) in engaged:
            return True, engaged[(StopScope.ROLE.value, role)]
        if task_id is not None and (StopScope.TASK.value, task_id) in engaged:
            return True, engaged[(StopScope.TASK.value, task_id)]
        return False, ""

    def active_stops(self) -> list[StopState]:
        rows = self._conn.execute(
            "SELECT scope, target, actor, reason, updated_at FROM kill_switch"
            " WHERE engaged = 1 ORDER BY scope, target"
        ).fetchall()
        return [
            StopState(
                scope=StopScope(row[0]),
                target=row[1] or None,
                engaged=True,
                actor=row[2],
                reason=row[3],
                updated_at=row[4],
            )
            for row in rows
        ]

    def journal(self, limit: int = 200) -> list[dict[str, Any]]:
        if limit < 1 or limit > 10_000:
            raise KillSwitchError("limite invalide")
        rows = self._conn.execute(
            "SELECT scope, target, action, actor, reason, at FROM kill_switch_journal"
            " ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [
            {
                "scope": row[0], "target": row[1] or None, "action": row[2],
                "actor": row[3], "reason": row[4], "at": row[5],
            }
            for row in rows
        ]
