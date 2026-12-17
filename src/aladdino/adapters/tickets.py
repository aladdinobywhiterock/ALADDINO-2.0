"""DEV-034 — Tickets structurees (roadmap §7.10).

Un ticket MAIN-LEAD decrit objectif, portee, entrees hashees, sorties
attendues, contraintes, criteres d'acceptation, risque, deadline,
dependances et owner (1M ou 2M). DIFF_JSON exige find/replace exacts
(pas de diff unifie au runtime).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class TicketKind(str, Enum):
    CODE = "CODE"
    DIFF_JSON = "DIFF_JSON"
    DOCUMENT = "DOCUMENT"
    AUDIT = "AUDIT"
    TEST = "TEST"
    BENCHMARK = "BENCHMARK"
    SCHEMA = "SCHEMA"
    PROMPT = "PROMPT"
    RESEARCH = "RESEARCH"


class TicketError(ValueError):
    pass


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    kind: TicketKind
    objective: str
    scope: str
    input_hashes: tuple[str, ...]
    expected_outputs: tuple[str, ...]
    constraints: tuple[str, ...] = ()
    acceptance_criteria: tuple[str, ...] = ()
    risk: str = "LOW"
    deadline: str | None = None
    dependencies: tuple[str, ...] = ()
    owner: str = "1M"
    find_replace_pairs: tuple[dict, ...] = ()

    def __post_init__(self) -> None:
        if not self.ticket_id or not str(self.ticket_id).strip():
            raise TicketError("ticket_id non vide requis")
        if not self.objective or not self.objective.strip():
            raise TicketError("objective non vide requis")
        if not self.scope or not self.scope.strip():
            raise TicketError("scope non vide requis")
        if not self.input_hashes:
            raise TicketError("input_hashes non vide requis")
        if not self.expected_outputs:
            raise TicketError("expected_outputs non vide requis")
        if self.owner not in ("1M", "2M"):
            raise TicketError(f"owner doit etre '1M' ou '2M', recu {self.owner!r}")
        if self.risk not in ("LOW", "MEDIUM", "HIGH", "CRITICAL"):
            raise TicketError(f"risk invalide: {self.risk!r}")
        if self.kind is TicketKind.DIFF_JSON:
            if not self.find_replace_pairs:
                raise TicketError("DIFF_JSON exige find_replace_pairs (pas de diff unifie)")
            for i, pair in enumerate(self.find_replace_pairs):
                if not isinstance(pair, dict):
                    raise TicketError(f"find_replace_pairs[{i}]: dict requis")
                if "find" not in pair or "replace" not in pair:
                    raise TicketError(f"find_replace_pairs[{i}]: find et replace requis")
                if not isinstance(pair["find"], str) or not pair["find"]:
                    raise TicketError(f"find_replace_pairs[{i}]: find non vide str requis")
                if not isinstance(pair["replace"], str):
                    raise TicketError(f"find_replace_pairs[{i}]: replace str requis")
        if self.kind is TicketKind.CODE:
            if not self.acceptance_criteria:
                raise TicketError("CODE exige acceptance_criteria")

    def to_payload(self) -> dict[str, Any]:
        return {
            "ticket_id": self.ticket_id,
            "kind": self.kind.value,
            "objective": self.objective,
            "scope": self.scope,
            "input_hashes": list(self.input_hashes),
            "expected_outputs": list(self.expected_outputs),
            "constraints": list(self.constraints),
            "acceptance_criteria": list(self.acceptance_criteria),
            "risk": self.risk,
            "deadline": self.deadline,
            "dependencies": list(self.dependencies),
            "owner": self.owner,
            "find_replace_pairs": [dict(p) for p in self.find_replace_pairs],
        }