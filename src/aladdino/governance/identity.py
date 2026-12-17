"""DEV-029 — Verification combinee identite + acces (Phase 3)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from aladdino.governance.access_matrix import Action, Zone, check_access
from aladdino.governance.node_registry import (
    NodeRecord,
    NodeRegistryStore,
    verify_token,
)


@dataclass(frozen=True)
class IdentityDecision:
    ok: bool
    reason: str
    record: NodeRecord | None = None
    role: str | None = None

    def to_dict(self) -> dict:
        return {
            "ok": self.ok,
            "reason": self.reason,
            "node_id": self.record.node_id if self.record else None,
            "role": self.role,
        }


def verify_request(
    store: NodeRegistryStore,
    token: str,
    *,
    action: Action,
    zone: Zone,
    required_role: str | None = None,
    now: datetime | None = None,
) -> IdentityDecision:
    """Verifie token + actif (non revoque/expire) + role optionnel + acces."""
    ok, reason, record = verify_token(
        store, token, required_role=required_role, now=now,
    )
    if not ok or record is None:
        return IdentityDecision(False, reason, record)
    for role in record.roles:
        allowed, _ = check_access(role, action, zone)
        if allowed:
            return IdentityDecision(True, "OK", record, role)
    return IdentityDecision(
        False,
        "ACCESS_DENIED",
        record,
    )