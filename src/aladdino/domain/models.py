"""Domain entities and enumerations for ALADDINO 2.0."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import uuid4


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def new_id(prefix: str) -> str:
    """Generate a unique readable identifier."""
    return f"{prefix}-{uuid4().hex[:12]}"


class AgentRole(str, Enum):
    MAIN_LEAD = "MAIN_LEAD"
    ORCHESTRATOR = "ORCHESTRATOR"
    HAND_1M = "1M"
    HAND_2M = "2M"
    ANALYST = "ANALYST"
    CHAIR = "CHAIR"
    RED_TEAM = "RED_TEAM"
    FACT_CHECKER = "FACT_CHECKER"
    RISK_OFFICER = "RISK_OFFICER"


class AgentStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    BUSY = "BUSY"
    UNAVAILABLE = "UNAVAILABLE"
    ERROR = "ERROR"


class TaskStatus(str, Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    BLOCKED = "BLOCKED"
    DONE = "DONE"


class ExecutionStatus(str, Enum):
    RUNNING = "RUNNING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    TIMED_OUT = "TIMED_OUT"
    CANCELLED = "CANCELLED"


class MessageStatus(str, Enum):
    SENT = "SENT"
    DELIVERED = "DELIVERED"
    TIMED_OUT = "TIMED_OUT"
    FAILED = "FAILED"


class ApprovalStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


@dataclass(frozen=True)
class AgentRecord:
    agent_id: str
    name: str
    role: AgentRole
    responsibilities: str
    capabilities: tuple[str, ...] = ()
    status: AgentStatus = AgentStatus.AVAILABLE
    model_id: str | None = None
    is_local: bool = True
    cost_per_1k_tokens: Decimal = Decimal("0")
    avg_latency_ms: int = 100
    last_error: str | None = None
    updated_at: str = field(default_factory=utc_now_iso)


@dataclass(frozen=True)
class TaskRecord:
    task_id: str
    title: str
    description: str
    operation_id: str
    priority: int = 50
    status: TaskStatus = TaskStatus.TODO
    required_capabilities: tuple[str, ...] = ()
    preferred_role: AgentRole | None = None
    assigned_agent_id: str | None = None
    assigned_role: AgentRole | None = None
    producer_agent_id: str | None = None
    depends_on: tuple[str, ...] = ()
    payload: dict[str, Any] = field(default_factory=dict)
    attempt_count: int = 0
    max_retries: int = 2
    timeout_seconds: int = 30
    requires_human_approval: bool = False
    is_demo: bool = False
    last_error: str | None = None
    result: dict[str, Any] | None = None
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)


@dataclass(frozen=True)
class TaskExecution:
    execution_id: str
    task_id: str
    agent_id: str
    attempt_number: int
    status: ExecutionStatus
    started_at: str = field(default_factory=utc_now_iso)
    finished_at: str | None = None
    duration_ms: int | None = None
    error_detail: str | None = None
    output_summary: dict[str, Any] | None = None


@dataclass(frozen=True)
class MessageRecord:
    message_id: str
    correlation_id: str
    sender_id: str
    recipient_id: str
    message_type: str
    task_id: str | None = None
    payload: dict[str, Any] = field(default_factory=dict)
    status: MessageStatus = MessageStatus.SENT
    timeout_seconds: int = 30
    error_detail: str | None = None
    created_at: str = field(default_factory=utc_now_iso)
    expires_at: str | None = None


@dataclass(frozen=True)
class HumanApprovalRecord:
    approval_id: str
    task_id: str | None
    action_type: str
    summary: str
    requested_by: str
    status: ApprovalStatus = ApprovalStatus.PENDING
    decision_note: str | None = None
    decided_by: str | None = None
    created_at: str = field(default_factory=utc_now_iso)
    decided_at: str | None = None
    is_demo: bool = False
