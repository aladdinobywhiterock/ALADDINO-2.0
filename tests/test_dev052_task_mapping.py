"""DEV-052 — Mapping tickets vers TASK/RESULT LINK (offline, PHASE 9)."""
from __future__ import annotations

import pytest

from aladdino.adapters.task_mapping import (
    MAIN_LEAD_VERIFIED,
    RESULT_SOURCE,
    TaskMappingError,
    map_result_to_envelope,
    map_ticket_to_task,
    result_can_trigger_execution,
    validate_result,
    verified_by,
)
from aladdino.adapters.tickets import Ticket, TicketKind
from aladdino.protocol.envelope import Endpoint
from aladdino.protocol.message_types import MessageType

NOW = "2026-12-30T16:00:00Z"
LATER = "2026-12-30T17:00:00Z"
HASH = "sha256:" + "a" * 64

SENDER = Endpoint("main-lead", "MAIN-LEAD")
RECIPIENT = Endpoint("node-a", "1M")
RESULT_SENDER = Endpoint("node-a", "1M")
RESULT_RECIPIENT = Endpoint("main-lead", "MAIN-LEAD")


def _code_ticket(**changes) -> Ticket:
    values = dict(
        ticket_id="t-1",
        kind=TicketKind.CODE,
        objective="obj",
        scope="scope",
        input_hashes=(HASH,),
        expected_outputs=("a.py",),
        acceptance_criteria=("pytest pass",),
        owner="1M",
    )
    values.update(changes)
    return Ticket(**values)


def _task(ticket: Ticket):
    return map_ticket_to_task(
        ticket,
        message_id="msg-task-1",
        idempotency_key="delib:t-1:TASK",
        sender=SENDER,
        recipient=RECIPIENT,
        created_at=NOW,
        expires_at=LATER,
    )


def test_ticket_maps_to_task_envelope_with_task_kind_and_source_ref():
    envelope = _task(_code_ticket())
    assert envelope.message_type is MessageType.TASK
    assert envelope.payload["task_kind"] == "CODE"
    assert envelope.payload["source_ref"]["ticket_id"] == "t-1"
    assert envelope.payload["ticket_id"] == "t-1"
    assert envelope.payload_sha256.startswith("sha256:")


def test_task_payload_preserves_acceptance_criteria():
    envelope = _task(_code_ticket())
    assert envelope.payload["acceptance_criteria"] == ["pytest pass"]


def test_mapping_rejects_unknown_message_type_for_result():
    envelope = _task(_code_ticket())
    with pytest.raises(TaskMappingError):
        verified_by(envelope)


def _result(ticket: Ticket, **changes):
    values = dict(
        task_id="task-1",
        task_message_id="msg-task-1",
        status="DONE",
        self_report={"outputs": list(ticket.expected_outputs)},
        message_id="msg-result-1",
        idempotency_key="delib:t-1:RESULT",
        sender=RESULT_SENDER,
        recipient=RESULT_RECIPIENT,
        created_at=NOW,
        expires_at=LATER,
    )
    values.update(changes)
    return map_result_to_envelope(ticket, **values)


def test_valid_result_is_self_report_only():
    ticket = _code_ticket()
    envelope = _result(ticket)
    assert envelope.message_type is MessageType.RESULT
    assert envelope.payload["verified_by"] == RESULT_SOURCE
    assert envelope.payload["verified_by"] != MAIN_LEAD_VERIFIED
    assert verified_by(envelope) == RESULT_SOURCE


def test_producer_cannot_self_declare_main_lead_verified():
    ticket = _code_ticket()
    with pytest.raises(TaskMappingError, match="MAIN_LEAD_VERIFIED"):
        validate_result(
            ticket,
            task_id="task-1",
            status="DONE",
            self_report={
                "outputs": list(ticket.expected_outputs),
                "verified_by": MAIN_LEAD_VERIFIED,
            },
        )


def test_result_never_triggers_executor_directly():
    envelope = _result(_code_ticket())
    assert result_can_trigger_execution(envelope) is False


def test_missing_or_extra_outputs_are_rejected():
    ticket = _code_ticket()
    with pytest.raises(TaskMappingError, match="manquantes"):
        validate_result(
            ticket, task_id="task-1", status="DONE", self_report={"outputs": []}
        )
    with pytest.raises(TaskMappingError, match="hors perimetre"):
        validate_result(
            ticket,
            task_id="task-1",
            status="DONE",
            self_report={"outputs": ["a.py", "b.py"]},
        )


def test_non_terminal_status_is_rejected():
    ticket = _code_ticket()
    with pytest.raises(TaskMappingError, match="non terminal"):
        validate_result(
            ticket,
            task_id="task-1",
            status="RUNNING",
            self_report={"outputs": ["a.py"]},
        )


def test_diff_json_rejects_unified_diff():
    ticket = Ticket(
        ticket_id="t-diff",
        kind=TicketKind.DIFF_JSON,
        objective="o",
        scope="s",
        input_hashes=(HASH,),
        expected_outputs=("a.py",),
        find_replace_pairs=({"find": "x", "replace": "y"},),
        owner="2M",
    )
    with pytest.raises(TaskMappingError, match="diff unifie"):
        validate_result(
            ticket,
            task_id="task-2",
            status="DONE",
            self_report={
                "outputs": ["a.py"],
                "unified_diff": "--- a\n+++ b\n",
                "find_replace_pairs": [{"find": "x", "replace": "y"}],
            },
        )


def test_diff_json_requires_identical_pairs():
    ticket = Ticket(
        ticket_id="t-diff",
        kind=TicketKind.DIFF_JSON,
        objective="o",
        scope="s",
        input_hashes=(HASH,),
        expected_outputs=("a.py",),
        find_replace_pairs=({"find": "x", "replace": "y"},),
        owner="2M",
    )
    with pytest.raises(TaskMappingError, match="divergent"):
        validate_result(
            ticket,
            task_id="task-2",
            status="DONE",
            self_report={
                "outputs": ["a.py"],
                "find_replace_pairs": [{"find": "x", "replace": "z"}],
            },
        )
    ok = validate_result(
        ticket,
        task_id="task-2",
        status="DONE",
        self_report={
            "outputs": ["a.py"],
            "find_replace_pairs": [{"find": "x", "replace": "y"}],
        },
    )
    assert ok.verified_by == RESULT_SOURCE


def test_document_requires_content_or_output():
    ticket = Ticket(
        ticket_id="t-doc",
        kind=TicketKind.DOCUMENT,
        objective="o",
        scope="s",
        input_hashes=(HASH,),
        expected_outputs=("doc.md",),
        owner="1M",
    )
    with pytest.raises(TaskMappingError, match="DOCUMENT"):
        validate_result(
            ticket, task_id="task-3", status="DONE", self_report={"outputs": ["doc.md"]}
        )
    ok = validate_result(
        ticket,
        task_id="task-3",
        status="DONE",
        self_report={"outputs": ["doc.md"], "content": "texte"},
    )
    assert ok.ticket_id == "t-doc"


def test_task_mapping_rejects_non_ticket_input():
    with pytest.raises(TaskMappingError):
        map_ticket_to_task(
            {"ticket_id": "fake"},  # type: ignore[arg-type]
            message_id="m",
            idempotency_key="k:1",
            sender=SENDER,
            recipient=RECIPIENT,
            created_at=NOW,
            expires_at=LATER,
        )
