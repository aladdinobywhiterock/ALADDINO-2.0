"""DEV-020 — Runtime Board aveugle : verrouillage de phase et visibilite.

Pendant la phase de collecte (status OPEN ou COLLECTING), un analyste ne peut
voir que ses propres opinions. Apres la cloture (status CLOSED ou AGGREGATED),
toutes les opinions deviennent visibles (pour Chair, Red Team, etc.).
"""
from __future__ import annotations

from enum import Enum
from typing import Iterable

from aladdino.domain.board import Opinion


class Phase(str, Enum):
    OPEN = "OPEN"
    COLLECTING = "COLLECTING"
    CLOSED = "CLOSED"
    AGGREGATED = "AGGREGATED"


_OPEN_PHASES = {Phase.OPEN.value, Phase.COLLECTING.value}


def is_blind_phase(status: str) -> bool:
    return status in _OPEN_PHASES


def visible_opinions_for(
    analyst_id: str,
    status: str,
    opinions: Iterable[Opinion],
) -> list[Opinion]:
    """Retourne uniquement les opinions de l'analyste si la phase est aveugle."""
    all_ops = list(opinions)
    if is_blind_phase(status):
        return [o for o in all_ops if o.analyst_id == analyst_id]
    return all_ops


def can_submit_opinion(status: str) -> bool:
    return status in _OPEN_PHASES


def assert_submit_allowed(status: str) -> None:
    if not can_submit_opinion(status):
        raise ValueError(
            f"Phase {status!r} fermee : soumission d'opinion interdite"
        )