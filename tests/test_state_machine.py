"""Unit tests for task state machine and dependency cycle detection."""

import pytest

from aladdino.domain.models import TaskRecord, TaskStatus
from aladdino.domain.state_machine import (
    DependencyCycleError,
    InvalidStateTransitionError,
    dependencies_satisfied,
    validate_no_dependency_cycle,
    validate_task_transition,
)


def test_valid_task_transitions():
    validate_task_transition(TaskStatus.TODO, TaskStatus.IN_PROGRESS)
    validate_task_transition(TaskStatus.TODO, TaskStatus.BLOCKED)
    validate_task_transition(TaskStatus.IN_PROGRESS, TaskStatus.DONE)
    validate_task_transition(TaskStatus.IN_PROGRESS, TaskStatus.TODO)
    validate_task_transition(TaskStatus.IN_PROGRESS, TaskStatus.BLOCKED)
    validate_task_transition(TaskStatus.BLOCKED, TaskStatus.TODO)
    validate_task_transition(TaskStatus.DONE, TaskStatus.DONE)


def test_invalid_task_transitions_raise():
    with pytest.raises(InvalidStateTransitionError):
        validate_task_transition(TaskStatus.TODO, TaskStatus.DONE)
    with pytest.raises(InvalidStateTransitionError):
        validate_task_transition(TaskStatus.DONE, TaskStatus.TODO)
    with pytest.raises(InvalidStateTransitionError):
        validate_task_transition(TaskStatus.DONE, TaskStatus.IN_PROGRESS)


def test_dependency_satisfaction_and_cycle_detection():
    t2 = TaskRecord(
        task_id="T-2",
        title="Child",
        description="",
        operation_id="op",
        depends_on=("T-1",),
    )
    assert dependencies_satisfied(t2, {"T-1": TaskStatus.IN_PROGRESS}) is False
    assert dependencies_satisfied(t2, {"T-1": TaskStatus.DONE}) is True

    with pytest.raises(DependencyCycleError):
        validate_no_dependency_cycle("T-1", ("T-1",), {})

    with pytest.raises(DependencyCycleError):
        validate_no_dependency_cycle("T-1", ("T-2",), {"T-2": ("T-3",), "T-3": ("T-1",)})
