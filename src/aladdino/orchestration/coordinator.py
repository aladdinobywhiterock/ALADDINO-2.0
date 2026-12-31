"""MAIN-LEAD logical coordinator: agent registry, task lifecycle, and routing."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from aladdino.domain.models import (
    AgentRecord,
    AgentRole,
    AgentStatus,
    ApprovalStatus,
    HumanApprovalRecord,
    TaskRecord,
    TaskStatus,
    new_id,
    utc_now_iso,
)
from aladdino.domain.state_machine import dependencies_satisfied
from aladdino.storage.sqlite_store import SqliteStore
from .message_bus import MessageBus


class NoEligibleAgentError(RuntimeError):
    """Raised when no registered available agent matches task constraints."""


class ApprovalAlreadyDecidedError(RuntimeError):
    """Raised when a decision targets a non-PENDING approval."""


class MainLeadCoordinator:
    """Logical coordinator managing agents, task priorities, dependencies, and routing."""

    def __init__(self, store: SqliteStore, bus: MessageBus | None = None) -> None:
        self.store = store
        self.bus = bus or MessageBus(store)

    # --- Agent management ---

    def register_agent(
        self,
        *,
        agent_id: str,
        name: str,
        role: AgentRole,
        responsibilities: str,
        capabilities: tuple[str, ...] = (),
        model_id: str | None = None,
        is_local: bool = True,
        cost_per_1k_tokens: Decimal = Decimal("0"),
        avg_latency_ms: int = 100,
    ) -> AgentRecord:
        agent = AgentRecord(
            agent_id=agent_id,
            name=name,
            role=role,
            responsibilities=responsibilities,
            capabilities=tuple(sorted(set(capabilities))),
            status=AgentStatus.AVAILABLE,
            model_id=model_id,
            is_local=is_local,
            cost_per_1k_tokens=cost_per_1k_tokens,
            avg_latency_ms=avg_latency_ms,
        )
        saved = self.store.upsert_agent(agent)
        self.store.record_audit(
            "AGENT_REGISTERED",
            "MAIN-LEAD",
            {"role": role.value, "capabilities": list(saved.capabilities), "is_local": is_local},
            target_id=agent_id,
        )
        return saved

    def set_agent_status(
        self, agent_id: str, status: AgentStatus, error_detail: str | None = None
    ) -> AgentRecord:
        updated = self.store.update_agent_status(agent_id, status, last_error=error_detail)
        self.store.record_audit(
            "AGENT_STATUS_CHANGED",
            "MAIN-LEAD",
            {"status": status.value, "error": error_detail},
            target_id=agent_id,
        )
        return updated

    # --- Task management ---

    def create_task(
        self,
        *,
        title: str,
        description: str,
        operation_id: str,
        priority: int = 50,
        required_capabilities: tuple[str, ...] = (),
        preferred_role: AgentRole | None = None,
        producer_agent_id: str | None = None,
        depends_on: tuple[str, ...] = (),
        payload: dict[str, Any] | None = None,
        max_retries: int = 2,
        timeout_seconds: int = 30,
        requires_human_approval: bool = False,
        is_demo: bool = False,
        task_id: str | None = None,
    ) -> TaskRecord:
        tid = task_id or new_id("TASK")
        status_map = {t.task_id: t.status for t in self.store.list_tasks()}
        initial_status = TaskStatus.TODO
        for dep in depends_on:
            if status_map.get(dep) != TaskStatus.DONE:
                initial_status = TaskStatus.BLOCKED
                break

        if requires_human_approval:
            initial_status = TaskStatus.BLOCKED

        task = TaskRecord(
            task_id=tid,
            title=title,
            description=description,
            operation_id=operation_id,
            priority=priority,
            status=initial_status,
            required_capabilities=tuple(required_capabilities),
            preferred_role=preferred_role,
            producer_agent_id=producer_agent_id,
            depends_on=depends_on,
            payload=payload or {},
            max_retries=max_retries,
            timeout_seconds=timeout_seconds,
            requires_human_approval=requires_human_approval,
            is_demo=is_demo,
        )
        created = self.store.create_task(task)
        self.store.record_audit(
            "TASK_CREATED",
            "MAIN-LEAD",
            {
                "operation_id": operation_id,
                "priority": priority,
                "status": created.status.value,
                "depends_on": list(depends_on),
                "requires_human_approval": requires_human_approval,
            },
            target_id=tid,
        )
        if requires_human_approval:
            approval = HumanApprovalRecord(
                approval_id=new_id("APR"),
                task_id=tid,
                action_type=operation_id,
                summary=f"Approbation humaine requise pour '{title}'",
                requested_by="MAIN-LEAD",
                is_demo=is_demo,
            )
            self.store.save_approval(approval)
        return created

    def select_agent_for_task(self, task: TaskRecord) -> AgentRecord:
        """Select best available agent by role, capabilities, 1M/2M separation, cost, and latency."""
        required = set(task.required_capabilities)
        candidates: list[AgentRecord] = []
        for agent in self.store.list_agents():
            if agent.status != AgentStatus.AVAILABLE:
                continue
            if task.preferred_role is not None and agent.role != task.preferred_role:
                continue
            if task.producer_agent_id and agent.agent_id == task.producer_agent_id:
                continue
            if not required.issubset(set(agent.capabilities)):
                continue
            candidates.append(agent)

        if not candidates:
            raise NoEligibleAgentError(
                f"Aucun agent disponible pour {task.task_id} "
                f"(role={task.preferred_role}, caps={task.required_capabilities})"
            )

        # Prefer lower cost, then lower latency, then local over remote, then stable ID
        candidates.sort(
            key=lambda a: (
                a.cost_per_1k_tokens,
                a.avg_latency_ms,
                0 if a.is_local else 1,
                a.agent_id,
            )
        )
        return candidates[0]

    def assign_task(self, task_id: str, agent_id: str | None = None) -> TaskRecord:
        task = self.store.get_task(task_id)
        if task is None:
            raise KeyError(f"Tâche inconnue: {task_id}")

        status_map = {t.task_id: t.status for t in self.store.list_tasks()}
        if not dependencies_satisfied(task, status_map):
            raise RuntimeError(f"Dépendances non satisfaites pour {task_id}")

        if task.requires_human_approval and not self._has_approved_gate(task_id):
            raise PermissionError(f"Approbation humaine en attente pour {task_id}")

        if agent_id is not None:
            agent = self.store.get_agent(agent_id)
            if agent is None:
                raise KeyError(f"Agent inconnu: {agent_id}")
            if agent.status != AgentStatus.AVAILABLE:
                raise NoEligibleAgentError(f"Agent {agent_id} indisponible ({agent.status.value})")
            if task.producer_agent_id and agent.agent_id == task.producer_agent_id:
                raise PermissionError("Séparation 1M/2M violée: le producteur ne peut pas relire")
            chosen = agent
        else:
            chosen = self.select_agent_for_task(task)

        updated = self.store.update_task(
            task_id, assigned_agent_id=chosen.agent_id, assigned_role=chosen.role
        )
        self.bus.send(
            sender_id="MAIN-LEAD",
            recipient_id=chosen.agent_id,
            message_type="TASK_ASSIGNED",
            task_id=task_id,
            payload={"operation_id": task.operation_id, "priority": task.priority},
            timeout_seconds=task.timeout_seconds,
        )
        self.store.record_audit(
            "TASK_ASSIGNED",
            "MAIN-LEAD",
            {"agent_id": chosen.agent_id, "role": chosen.role.value},
            target_id=task_id,
        )
        return updated

    def select_and_reserve_task(self, task_id: str, *, excluded_roles: tuple[AgentRole, ...] = ()) -> TaskRecord:
        """Atomically select and reserve an agent for an unassigned task.

        Unlike ``assign_task``, this claims task TODO->IN_PROGRESS and agent
        AVAILABLE->BUSY in one store transaction, preventing concurrent
        double-reservation when several agents share a role.
        """
        task = self.store.get_task(task_id)
        if task is None:
            raise KeyError(f"Tâche inconnue: {task_id}")
        status_map = {t.task_id: t.status for t in self.store.list_tasks()}
        if not dependencies_satisfied(task, status_map):
            raise RuntimeError(f"Dépendances non satisfaites pour {task_id}")
        if task.requires_human_approval and not self._has_approved_gate(task_id):
            raise PermissionError(f"Approbation humaine en attente pour {task_id}")

        chosen = self.store.reserve_agent_for_task(
            task_id,
            role=task.preferred_role,
            producer_agent_id=task.producer_agent_id,
            required_capabilities=task.required_capabilities,
            excluded_roles=excluded_roles,
        )
        if chosen is None:
            raise NoEligibleAgentError(
                f"Aucun agent disponible pour {task_id} "
                f"(role={task.preferred_role}, caps={task.required_capabilities})"
            )
        updated = self.store.update_task(
            task_id, assigned_agent_id=chosen.agent_id, assigned_role=chosen.role
        )
        self.bus.send(
            sender_id="MAIN-LEAD",
            recipient_id=chosen.agent_id,
            message_type="TASK_ASSIGNED",
            task_id=task_id,
            payload={"operation_id": task.operation_id, "priority": task.priority},
            timeout_seconds=task.timeout_seconds,
        )
        self.store.record_audit(
            "TASK_ASSIGNED",
            "MAIN-LEAD",
            {"agent_id": chosen.agent_id, "role": chosen.role.value},
            target_id=task_id,
        )
        return updated

    def refresh_blocked_tasks(self) -> list[TaskRecord]:
        """Unblock tasks whose dependencies are all DONE and whose human approval (if any) is granted."""
        all_tasks = self.store.list_tasks()
        status_map = {t.task_id: t.status for t in all_tasks}
        unblocked: list[TaskRecord] = []
        for task in all_tasks:
            if task.status != TaskStatus.BLOCKED:
                continue
            if task.attempt_count > task.max_retries:
                continue
            if task.last_error and not dependencies_satisfied(task, status_map):
                continue
            if not dependencies_satisfied(task, status_map):
                continue
            if task.requires_human_approval and not self._has_approved_gate(task.task_id):
                continue
            # Only unblock tasks blocked due to dependencies or approval (not exhausted errors)
            if task.last_error and task.attempt_count >= task.max_retries:
                continue
            updated = self.store.update_task(task.task_id, status=TaskStatus.TODO, clear_error=True)
            unblocked.append(updated)
        return unblocked

    def decide_approval(
        self, approval_id: str, *, approved: bool, decided_by: str, note: str = ""
    ) -> HumanApprovalRecord:
        existing = self.store.get_approval(approval_id)
        if existing is None:
            raise KeyError(f"Demande d'approbation inconnue: {approval_id}")
        if existing.status != ApprovalStatus.PENDING:
            raise ApprovalAlreadyDecidedError(
                f"Approbation déjà traitée: {approval_id} (statut actuel: {existing.status.value})"
            )
        next_status = ApprovalStatus.APPROVED if approved else ApprovalStatus.REJECTED
        decided_at = utc_now_iso()
        transitioned = self.store.try_decide_approval(
            approval_id,
            new_status=next_status,
            decided_by=decided_by,
            decision_note=note,
            decided_at=decided_at,
        )
        if not transitioned:
            raise ApprovalAlreadyDecidedError(
                f"Approbation déjà traitée en concurrence: {approval_id}"
            )
        updated = HumanApprovalRecord(
            **{
                **existing.__dict__,
                "status": next_status,
                "decided_by": decided_by,
                "decision_note": note,
                "decided_at": decided_at,
            }
        )
        self.store.record_audit(
            "HUMAN_APPROVAL_DECIDED",
            decided_by,
            {"approval_id": approval_id, "status": next_status.value, "note": note},
            target_id=existing.task_id,
        )
        if approved:
            self.refresh_blocked_tasks()
        return updated

    def _has_approved_gate(self, task_id: str) -> bool:
        for apr in self.store.list_approvals():
            if apr.task_id == task_id and apr.status == ApprovalStatus.APPROVED:
                return True
        return False
