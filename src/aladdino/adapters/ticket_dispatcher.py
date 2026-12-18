"""DEV-034 — Dispatch de tickets MAIN-LEAD vers 1M/2M (Phase 9 roadmap)."""
from __future__ import annotations

import time
from dataclasses import dataclass

from aladdino.adapters.node_client import NodeClient, NodeClientError
from aladdino.adapters.tickets import Ticket


@dataclass(frozen=True)
class DispatchResult:
    ticket_id: str
    task_id: str
    status: str
    self_report: object | None = None
    error: str | None = None
    assigned_agent_id: str | None = None
    assigned_role: str | None = None


def _extract_task_id(resp: dict) -> str:
    if isinstance(resp, dict):
        for k in ("task_id", "id", "taskId"):
            if k in resp and resp[k]:
                return str(resp[k])
        if "task" in resp and isinstance(resp["task"], dict):
            inner = resp["task"]
            for k in ("task_id", "id", "taskId"):
                if k in inner and inner[k]:
                    return str(inner[k])
    raise NodeClientError(f"impossible d'extraire task_id de: {resp!r}")


def _extract_task(obj: dict) -> dict:
    if isinstance(obj, dict) and isinstance(obj.get("task"), dict):
        return obj["task"]
    return obj


class TicketDispatcher:
    """MAIN-LEAD dispatche des tickets structures vers 1M/2M (via le serveur local)."""

    def __init__(self, client: NodeClient) -> None:
        self.client = client

    def dispatch(self, ticket: Ticket) -> DispatchResult:
        payload = {
            "title": f"[{ticket.kind.value}] {ticket.ticket_id}",
            "description": ticket.objective,
            "operation_id": "echo_analysis",
            "payload": {"ticket": ticket.to_payload()},
            "preferred_role": ticket.owner,
            "priority": 50,
        }
        resp = self.client.create_task(payload)
        task_id = _extract_task_id(resp)
        return DispatchResult(
            ticket_id=ticket.ticket_id,
            task_id=task_id,
            status="CREATED",
        )

    def poll(self, task_id: str, ticket_id: str) -> DispatchResult:
        task = _extract_task(self.client.get_task(task_id))
        return DispatchResult(
            ticket_id=ticket_id,
            task_id=task_id,
            status=str(task.get("status", "UNKNOWN")),
            self_report=task.get("result"),
            assigned_agent_id=task.get("assigned_agent_id"),
            assigned_role=task.get("assigned_role"),
        )

    def wait_for_result(
        self, task_id: str, ticket_id: str, timeout: float = 5.0,
    ) -> DispatchResult:
        # Declenche l'execution cote serveur (task creee = TODO)
        run_error = None
        try:
            self.client.run_task(task_id)
        except NodeClientError as exc:
            run_error = str(exc)
        deadline = time.time() + timeout
        last = self.poll(task_id, ticket_id)
        while time.time() < deadline:
            if last.status in ("DONE", "COMPLETED", "ERROR", "FAILED", "BLOCKED"):
                return last
            time.sleep(0.05)
            last = self.poll(task_id, ticket_id)
        if run_error and last.status not in ("DONE", "COMPLETED"):
            return DispatchResult(
                ticket_id=last.ticket_id, task_id=last.task_id,
                status=last.status, self_report=last.self_report,
                error=run_error,
            )
        return last

    def verify(self, task_id: str, ticket_id: str) -> dict:
        """Verification MAIN-LEAD (distincte de SELF_REPORT emis par le producteur)."""
        r = self.poll(task_id, ticket_id)
        if r.status not in ("DONE", "COMPLETED"):
            return {"verified": False, "reason": f"status={r.status}"}
        if r.self_report is None:
            return {"verified": False, "reason": "self_report absent"}
        return {"verified": True, "reason": "OK", "self_report": r.self_report}