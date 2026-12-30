"""DEV-052 — Mapping tickets DEV-034 vers messages ALADDINO LINK TASK/RESULT.

Couche pure et offline (roadmap PHASE 9). Elle convertit un ``Ticket`` validé
en enveloppe ``TASK`` signée par hash de payload, et un retour de producteur en
enveloppe ``RESULT`` soumise à validation de sortie. Aucun transport n'est
implémenté : seules la conversion, la validation et les invariants de
gouvernance le sont.

Invariants de gouvernance :

- un ``RESULT`` de 1M/2M est un ``self_report`` et ne peut jamais déclencher
  directement l'exécuteur ;
- ``DIFF_JSON`` refuse tout diff unifié et n'accepte que des paires
  ``find``/``replace`` exactes ;
- les types de messages interdits et les types de tickets inconnus sont
  rejetés avant toute construction d'enveloppe.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from aladdino.adapters.tickets import Ticket, TicketKind
from aladdino.protocol.envelope import Endpoint, MessageEnvelope, build_envelope
from aladdino.protocol.message_types import MessageType

RESULT_SOURCE = "SELF_REPORT"
MAIN_LEAD_VERIFIED = "MAIN_LEAD_VERIFIED"


class TaskMappingError(ValueError):
    """Ticket ou retour refusé par le mapping TASK/RESULT."""


@dataclass(frozen=True)
class MappedResult:
    """Retour de producteur validé, distinct de la vérification MAIN-LEAD."""

    ticket_id: str
    task_id: str
    status: str
    verified_by: str
    self_report: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "ticket_id": self.ticket_id,
            "task_id": self.task_id,
            "status": self.status,
            "verified_by": self.verified_by,
            "self_report": self.self_report,
        }


def _require_ticket(ticket: Ticket) -> Ticket:
    if not isinstance(ticket, Ticket):
        raise TaskMappingError("Ticket attendu")
    if not isinstance(ticket.kind, TicketKind):
        raise TaskMappingError(f"type de ticket inconnu: {ticket.kind!r}")
    return ticket


def task_payload(ticket: Ticket) -> dict[str, Any]:
    """Payload TASK : ticket complet + enum task_kind + référence source."""
    _require_ticket(ticket)
    payload = ticket.to_payload()
    payload["task_kind"] = ticket.kind.value
    payload["source_ref"] = {
        "system": "TASKS.md",
        "ticket_id": ticket.ticket_id,
    }
    return payload


def map_ticket_to_task(
    ticket: Ticket,
    *,
    message_id: str,
    idempotency_key: str,
    sender: Endpoint,
    recipient: Endpoint,
    created_at: str,
    expires_at: str,
) -> MessageEnvelope:
    """Convertit un ticket en enveloppe TASK, sans I/O."""
    payload = task_payload(ticket)
    return build_envelope(
        message_id=message_id,
        idempotency_key=idempotency_key,
        sender=sender,
        recipient=recipient,
        message_type=MessageType.TASK,
        created_at=created_at,
        expires_at=expires_at,
        payload=payload,
    )


def _validate_outputs(
    ticket: Ticket, claimed_outputs: Iterable[str]
) -> tuple[str, ...]:
    claimed = [item for item in claimed_outputs]
    if any(not isinstance(item, str) or not item.strip() for item in claimed):
        raise TaskMappingError("sortie declaree invalide")
    expected = set(ticket.expected_outputs)
    missing = sorted(expected - set(claimed))
    if missing:
        raise TaskMappingError(f"sorties manquantes: {', '.join(missing)}")
    extra = sorted(set(claimed) - expected)
    if extra:
        raise TaskMappingError(f"sorties hors perimetre: {', '.join(extra)}")
    return tuple(claimed)


def _validate_diff_json(ticket: Ticket, self_report: dict[str, Any]) -> None:
    unified = self_report.get("unified_diff")
    if unified not in (None, ""):
        raise TaskMappingError("DIFF_JSON refuse un diff unifie")
    pairs = self_report.get("find_replace_pairs")
    if not isinstance(pairs, list) or not pairs:
        raise TaskMappingError("DIFF_JSON exige find_replace_pairs dans le resultat")
    expected = list(ticket.find_replace_pairs)
    if pairs != expected:
        raise TaskMappingError(
            "les paires find/replace du resultat divergent du ticket"
        )
    for index, pair in enumerate(pairs):
        if set(pair) - {"find", "replace"}:
            raise TaskMappingError(
                f"find_replace_pairs[{index}]: champs inconnus"
            )


def validate_result(
    ticket: Ticket,
    *,
    task_id: str,
    status: str,
    self_report: dict[str, Any] | None,
) -> MappedResult:
    """Valide un retour de producteur ; n'accorde jamais la verification finale."""
    _require_ticket(ticket)
    if not task_id or not str(task_id).strip():
        raise TaskMappingError("task_id requis")
    if not isinstance(status, str) or not status.strip():
        raise TaskMappingError("status requis")
    if self_report is None:
        raise TaskMappingError("self_report absent")
    if not isinstance(self_report, dict):
        raise TaskMappingError("self_report doit etre un objet")
    if "verified_by" in self_report:
        raise TaskMappingError(
            "un producteur ne peut pas auto-declarer MAIN_LEAD_VERIFIED"
        )
    if status not in ("DONE", "COMPLETED"):
        raise TaskMappingError(f"retour non terminal: {status}")

    outputs = _validate_outputs(ticket, self_report.get("outputs", ()))
    if ticket.kind is TicketKind.CODE and not ticket.acceptance_criteria:
        raise TaskMappingError("CODE exige des criteres d'acceptation")
    if ticket.kind is TicketKind.DIFF_JSON:
        _validate_diff_json(ticket, self_report)
    if ticket.kind is TicketKind.DOCUMENT:
        content = self_report.get("content")
        if not isinstance(content, str) or not content.strip():
            raise TaskMappingError("DOCUMENT exige un contenu non vide")

    return MappedResult(
        ticket_id=ticket.ticket_id,
        task_id=task_id,
        status=status,
        verified_by=RESULT_SOURCE,
        self_report={
            "outputs": list(outputs),
            "acceptance_criteria": list(ticket.acceptance_criteria),
        },
    )


def map_result_to_envelope(
    ticket: Ticket,
    *,
    task_id: str,
    task_message_id: str,
    status: str,
    self_report: dict[str, Any] | None,
    message_id: str,
    idempotency_key: str,
    sender: Endpoint,
    recipient: Endpoint,
    created_at: str,
    expires_at: str,
) -> MessageEnvelope:
    """Convertit un retour validé en enveloppe RESULT, sans I/O."""
    mapped = validate_result(
        ticket, task_id=task_id, status=status, self_report=self_report
    )
    payload: dict[str, Any] = {
        "task_kind": ticket.kind.value,
        "task_id": task_id,
        "task_message_id": task_message_id,
        "ticket_id": ticket.ticket_id,
        "source_ref": {"system": "TASKS.md", "ticket_id": ticket.ticket_id},
        "status": status,
        "verified_by": mapped.verified_by,
        "self_report": mapped.self_report,
    }
    return build_envelope(
        message_id=message_id,
        idempotency_key=idempotency_key,
        sender=sender,
        recipient=recipient,
        message_type=MessageType.RESULT,
        created_at=created_at,
        expires_at=expires_at,
        payload=payload,
    )


def result_can_trigger_execution(envelope: MessageEnvelope) -> bool:
    """Un RESULT de producteur ne déclenche jamais l'exécuteur.

    Seule une décision MAIN-LEAD vérifiée (``MAIN_LEAD_VERIFIED``), hors de ce
    message, peut mener à une opération ORCHESTRATOR en allowlist.
    """
    if envelope.message_type is not MessageType.RESULT:
        return False
    return False


def verified_by(envelope: MessageEnvelope) -> str:
    """Retourne la qualification d'un message RESULT (jamais promu par lui-même)."""
    if envelope.message_type is not MessageType.RESULT:
        raise TaskMappingError("enveloppe RESULT attendue")
    return str(envelope.payload.get("verified_by", RESULT_SOURCE))
