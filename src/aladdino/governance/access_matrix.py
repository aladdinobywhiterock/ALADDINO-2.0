"""DEV-029 — Matrice d'acces RBAC/ABAC (Phase 3 roadmap §2.3, §3.3).

Regles :
- HUMAIN : toutes les actions, toutes les zones.
- Separation stricte par role (incompatibilites verifiees).
- Une zone n'est accessible qu'au(x) role(s) explicitement autorise(s).
"""
from __future__ import annotations

from enum import Enum


class Action(str, Enum):
    REGISTER_NODE = "REGISTER_NODE"
    REVOKE_NODE = "REVOKE_NODE"
    READ_NODES = "READ_NODES"
    READ_OPINIONS = "READ_OPINIONS"
    WRITE_OPINION = "WRITE_OPINION"
    CLOSE_DELIBERATION = "CLOSE_DELIBERATION"
    SYNTHESIZE = "SYNTHESIZE"
    WRITE_CHALLENGE = "WRITE_CHALLENGE"
    WRITE_FACT_CHECK = "WRITE_FACT_CHECK"
    WRITE_RISK_REVIEW = "WRITE_RISK_REVIEW"
    READ_SNAPSHOT = "READ_SNAPSHOT"
    WRITE_SNAPSHOT = "WRITE_SNAPSHOT"
    READ_AUDIT = "READ_AUDIT"
    WRITE_AUDIT = "WRITE_AUDIT"
    CREATE_GO = "CREATE_GO"
    CONSUME_GO = "CONSUME_GO"
    EXECUTE_ALLOWLISTED = "EXECUTE_ALLOWLISTED"
    MANAGE_KILL_SWITCH = "MANAGE_KILL_SWITCH"
    WRITE_CANONICAL = "WRITE_CANONICAL"


class Zone(str, Enum):
    INGEST_RAW = "INGEST_RAW"
    NORMALIZED = "NORMALIZED"
    ANALYTIC = "ANALYTIC"
    SNAPSHOT = "SNAPSHOT"
    STAGING_1M = "STAGING_1M"
    STAGING_2M = "STAGING_2M"
    STAGING_BOARD = "STAGING_BOARD"
    ARTIFACT_STORE = "ARTIFACT_STORE"
    AUDIT_LOG = "AUDIT_LOG"
    CANONICAL = "CANONICAL"


_MATRIX: dict[str, set[tuple[Action, Zone]]] = {
    "HUMAIN": set(),
    "MAIN-LEAD": {
        (Action.REGISTER_NODE, Zone.CANONICAL),
        (Action.REVOKE_NODE, Zone.CANONICAL),
        (Action.READ_NODES, Zone.CANONICAL),
        (Action.READ_OPINIONS, Zone.ANALYTIC),
        (Action.CLOSE_DELIBERATION, Zone.ANALYTIC),
        (Action.SYNTHESIZE, Zone.ANALYTIC),
        (Action.READ_SNAPSHOT, Zone.SNAPSHOT),
        (Action.WRITE_SNAPSHOT, Zone.SNAPSHOT),
        (Action.READ_AUDIT, Zone.AUDIT_LOG),
        (Action.WRITE_AUDIT, Zone.AUDIT_LOG),
        (Action.CREATE_GO, Zone.CANONICAL),
    },
    "ORCHESTRATOR": {
        (Action.EXECUTE_ALLOWLISTED, Zone.CANONICAL),
        (Action.READ_AUDIT, Zone.AUDIT_LOG),
        (Action.CONSUME_GO, Zone.CANONICAL),
    },
    "1M": {
        (Action.READ_SNAPSHOT, Zone.SNAPSHOT),
        (Action.WRITE_SNAPSHOT, Zone.STAGING_1M),
        (Action.READ_AUDIT, Zone.AUDIT_LOG),
    },
    "2M": {
        (Action.READ_SNAPSHOT, Zone.SNAPSHOT),
        (Action.WRITE_SNAPSHOT, Zone.STAGING_2M),
        (Action.READ_AUDIT, Zone.AUDIT_LOG),
    },
    "MAIN-AUDIT": {
        (Action.READ_OPINIONS, Zone.ANALYTIC),
        (Action.READ_SNAPSHOT, Zone.SNAPSHOT),
        (Action.READ_AUDIT, Zone.AUDIT_LOG),
        (Action.WRITE_AUDIT, Zone.AUDIT_LOG),
        (Action.READ_NODES, Zone.CANONICAL),
    },
    "ANALYST": {
        (Action.READ_SNAPSHOT, Zone.SNAPSHOT),
        (Action.WRITE_OPINION, Zone.STAGING_BOARD),
        (Action.READ_AUDIT, Zone.AUDIT_LOG),
    },
    "CHAIR": {
        (Action.READ_OPINIONS, Zone.ANALYTIC),
        (Action.WRITE_OPINION, Zone.ANALYTIC),
        (Action.READ_AUDIT, Zone.AUDIT_LOG),
    },
    "RED TEAM": {
        (Action.READ_OPINIONS, Zone.ANALYTIC),
        (Action.WRITE_CHALLENGE, Zone.ANALYTIC),
        (Action.READ_AUDIT, Zone.AUDIT_LOG),
    },
    "FACT-CHECKER": {
        (Action.READ_OPINIONS, Zone.ANALYTIC),
        (Action.WRITE_FACT_CHECK, Zone.ANALYTIC),
        (Action.READ_AUDIT, Zone.AUDIT_LOG),
    },
    "RISK OFFICER": {
        (Action.READ_OPINIONS, Zone.ANALYTIC),
        (Action.WRITE_RISK_REVIEW, Zone.ANALYTIC),
        (Action.READ_AUDIT, Zone.AUDIT_LOG),
    },
}


def check_access(role: str, action: Action, zone: Zone) -> tuple[bool, str]:
    if role not in _MATRIX:
        return False, f"role inconnu: {role}"
    if role == "HUMAIN":
        return True, "OK"
    if (action, zone) in _MATRIX[role]:
        return True, "OK"
    return False, f"acces refuse: role={role} action={action.value} zone={zone.value}"


INCOMPATIBLE_PAIRS: set[frozenset[str]] = {
    frozenset({"ANALYST", "CHAIR"}),
    frozenset({"ANALYST", "RED TEAM"}),
    frozenset({"ANALYST", "FACT-CHECKER"}),
    frozenset({"ANALYST", "RISK OFFICER"}),
    frozenset({"MAIN-LEAD", "ANALYST"}),
    frozenset({"MAIN-LEAD", "CHAIR"}),
    frozenset({"MAIN-LEAD", "RED TEAM"}),
    frozenset({"ORCHESTRATOR", "ANALYST"}),
    frozenset({"ORCHESTRATOR", "CHAIR"}),
    frozenset({"1M", "2M"}),
}


def check_role_incompatibility(roles: set[str]) -> tuple[bool, str]:
    roles_set = set(roles)
    for pair in INCOMPATIBLE_PAIRS:
        if pair.issubset(roles_set):
            a, b = sorted(pair)
            return False, f"roles incompatibles: {a} + {b}"
    return True, "OK"