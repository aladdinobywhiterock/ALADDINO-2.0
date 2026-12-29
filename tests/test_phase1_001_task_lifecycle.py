"""PHASE1-001 — task lifecycle transition contract tests."""

import pytest

from aladdino.domain.models import TaskRecord, TaskStatus
from aladdino.domain.state_machine import (
    DependencyCycleError,
    InvalidStateTransitionError,
    dependencies_satisfied,
    validate_no_dependency_cycle,
    validate_task_transition,
)


def test_allowed_task_transitions_are_explicit():
    validate_task_transition(TaskStatus.TODO, TaskStatus.IN_PROGRESS)
    validate_task_transition(TaskStatus.IN_PROGRESS, TaskStatus.DONE)
    validate_task_transition(TaskStatus.IN_PROGRESS, TaskStatus.BLOCKED)
    validate_task_transition(TaskStatus.BLOCKED, TaskStatus.TODO)


def test_repeating_current_status_is_idempotent():
    for status in TaskStatus:
        validate_task_transition(status, status)


def test_invalid_transition_has_stable_normalized_error():
    with pytest.raises(InvalidStateTransitionError) as caught:
        validate_task_transition(TaskStatus.TODO, TaskStatus.DONE)

    assert caught.value.code == "INVALID_STATE_TRANSITION"
    assert caught.value.current_status is TaskStatus.TODO
    assert caught.value.target_status is TaskStatus.DONE


def test_invalid_status_input_is_rejected_at_boundary():
    with pytest.raises(TypeError, match="TaskStatus"):
        validate_task_transition("TODO", TaskStatus.DONE)  # type: ignore[arg-type]


def test_retry_after_failure_returns_to_todo():
    validate_task_transition(TaskStatus.IN_PROGRESS, TaskStatus.TODO)
    with pytest.raises(InvalidStateTransitionError):
        validate_task_transition(TaskStatus.DONE, TaskStatus.TODO)


def test_dependencies_require_every_parent_to_be_done():
    task = TaskRecord(
        task_id="child",
        title="Child",
        description="",
        operation_id="noop",
        depends_on=("parent-a", "parent-b"),
    )
    assert not dependencies_satisfied(
        task, {"parent-a": TaskStatus.DONE, "parent-b": TaskStatus.IN_PROGRESS}
    )
    assert dependencies_satisfied(
        task, {"parent-a": TaskStatus.DONE, "parent-b": TaskStatus.DONE}
    )


def test_direct_and_transitive_dependency_cycles_are_rejected():
    with pytest.raises(DependencyCycleError):
        validate_no_dependency_cycle("a", ("a",), {})
    with pytest.raises(DependencyCycleError):
        validate_no_dependency_cycle("a", ("b",), {"b": ("c",), "c": ("a",)})
