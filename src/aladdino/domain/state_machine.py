"""Deterministic state machine and dependency rules for tasks."""

from __future__ import annotations

from .models import TaskRecord, TaskStatus


class InvalidStateTransitionError(ValueError):
    """Raised when a task state transition violates the FSM.

    The stable code is intended for API and audit consumers; callers must not
    branch on the human-readable exception message.
    """

    code = "INVALID_STATE_TRANSITION"

    def __init__(self, current: TaskStatus, target: TaskStatus) -> None:
        self.current_status = current
        self.target_status = target
        super().__init__(f"Transition interdite: {current.value} -> {target.value}")


class DependencyCycleError(ValueError):
    """Raised when adding task dependencies introduces a cycle."""


ALLOWED_TASK_TRANSITIONS: dict[TaskStatus, frozenset[TaskStatus]] = {
    TaskStatus.TODO: frozenset({TaskStatus.IN_PROGRESS, TaskStatus.BLOCKED}),
    TaskStatus.IN_PROGRESS: frozenset({TaskStatus.DONE, TaskStatus.BLOCKED, TaskStatus.TODO}),
    TaskStatus.BLOCKED: frozenset({TaskStatus.TODO, TaskStatus.IN_PROGRESS}),
    TaskStatus.DONE: frozenset(),
}


def validate_task_transition(current: TaskStatus, target: TaskStatus) -> None:
    """Validate a transition; repeating the current state is idempotent.

    Only enum members are accepted so malformed external values cannot leak
    incidental AttributeError or KeyError failures into API boundaries.
    """
    if not isinstance(current, TaskStatus) or not isinstance(target, TaskStatus):
        raise TypeError("current et target doivent être des TaskStatus")
    if current == target:
        return
    allowed = ALLOWED_TASK_TRANSITIONS.get(current, frozenset())
    if target not in allowed:
        raise InvalidStateTransitionError(current, target)


def dependencies_satisfied(task: TaskRecord, status_by_id: dict[str, TaskStatus]) -> bool:
    """Return True if all declared dependencies exist and have reached DONE."""
    for dep_id in task.depends_on:
        if status_by_id.get(dep_id) != TaskStatus.DONE:
            return False
    return True


def validate_no_dependency_cycle(
    task_id: str,
    depends_on: tuple[str, ...],
    existing_deps: dict[str, tuple[str, ...]],
) -> None:
    """Detect direct self-dependencies and transitive dependency cycles."""
    if task_id in depends_on:
        raise DependencyCycleError(f"Auto-dépendance interdite pour {task_id}")

    graph = dict(existing_deps)
    graph[task_id] = depends_on

    visited: set[str] = set()
    stack: list[str] = list(depends_on)
    while stack:
        node = stack.pop()
        if node == task_id:
            raise DependencyCycleError(f"Cycle de dépendances détecté impliquant {task_id}")
        if node in visited:
            continue
        visited.add(node)
        stack.extend(graph.get(node, ()))
