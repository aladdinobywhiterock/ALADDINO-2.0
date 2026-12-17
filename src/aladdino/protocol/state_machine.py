"""DEV-022 — Machine a etats de tache ALADDINO LINK (roadmap §7.3)."""
from __future__ import annotations

from enum import Enum


class TaskState(str, Enum):
    CREATED = "CREATED"
    AUTHORIZED = "AUTHORIZED"
    QUEUED = "QUEUED"
    DISPATCHED = "DISPATCHED"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    RUNNING = "RUNNING"
    RESULT_READY = "RESULT_READY"
    VALIDATING = "VALIDATING"
    VERIFIED = "VERIFIED"
    CLOSED = "CLOSED"
    CANCEL_REQUESTED = "CANCEL_REQUESTED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"
    REJECTED = "REJECTED"
    ERROR = "ERROR"
    INCOMPLETE = "INCOMPLETE"
    BLOCKED = "BLOCKED"
    QUARANTINED = "QUARANTINED"


TERMINAL_STATES = frozenset({
    TaskState.CLOSED,
    TaskState.CANCELLED,
    TaskState.EXPIRED,
    TaskState.REJECTED,
    TaskState.ERROR,
    TaskState.INCOMPLETE,
    TaskState.BLOCKED,
    TaskState.QUARANTINED,
})

VALID_TRANSITIONS: dict[TaskState, set[TaskState]] = {
    TaskState.CREATED: {TaskState.AUTHORIZED, TaskState.REJECTED, TaskState.EXPIRED},
    TaskState.AUTHORIZED: {
        TaskState.QUEUED, TaskState.CANCEL_REQUESTED, TaskState.EXPIRED,
    },
    TaskState.QUEUED: {
        TaskState.DISPATCHED, TaskState.CANCELLED, TaskState.CANCEL_REQUESTED,
        TaskState.EXPIRED,
    },
    TaskState.DISPATCHED: {
        TaskState.ACKNOWLEDGED, TaskState.ERROR, TaskState.CANCELLED,
        TaskState.EXPIRED,
    },
    TaskState.ACKNOWLEDGED: {
        TaskState.RUNNING, TaskState.ERROR, TaskState.CANCEL_REQUESTED,
        TaskState.CANCELLED,
    },
    TaskState.RUNNING: {
        TaskState.RESULT_READY, TaskState.ERROR, TaskState.CANCELLED,
        TaskState.INCOMPLETE, TaskState.CANCEL_REQUESTED,
    },
    TaskState.RESULT_READY: {TaskState.VALIDATING, TaskState.ERROR},
    TaskState.VALIDATING: {
        TaskState.VERIFIED, TaskState.REJECTED, TaskState.INCOMPLETE,
        TaskState.ERROR,
    },
    TaskState.VERIFIED: {TaskState.CLOSED},
    TaskState.CANCEL_REQUESTED: {TaskState.CANCELLED, TaskState.RUNNING},
    TaskState.CLOSED: set(),
    TaskState.CANCELLED: set(),
    TaskState.EXPIRED: set(),
    TaskState.REJECTED: set(),
    TaskState.ERROR: set(),
    TaskState.INCOMPLETE: set(),
    TaskState.BLOCKED: set(),
    TaskState.QUARANTINED: set(),
}


class TransitionError(ValueError):
    pass


def can_transition(from_state: TaskState, to_state: TaskState) -> bool:
    if from_state in TERMINAL_STATES:
        return False
    return to_state in VALID_TRANSITIONS.get(from_state, set())


def assert_transition(from_state: TaskState, to_state: TaskState) -> None:
    if not can_transition(from_state, to_state):
        raise TransitionError(
            f"transition interdite: {from_state.value} -> {to_state.value}"
        )