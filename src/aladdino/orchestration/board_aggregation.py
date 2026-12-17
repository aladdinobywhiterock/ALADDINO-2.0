"""DEV-019 — Agregation deterministe d'un Board (roadmap §4.2, §4.6, §4.7)."""
from __future__ import annotations

import uuid
from typing import Iterable

from aladdino.domain.board import (
    BoardStatus,
    Challenge,
    Opinion,
    Stance,
    Synthesis,
)
from aladdino.domain.disagreement import (
    blocks_firm_conclusion,
    compute_disagreement_index,
)

DEFAULT_MIN_ANALYSTS = 3
DEFAULT_QUORUM = 3


def aggregate_deliberation(
    deliberation_id: str,
    opinions: Iterable[Opinion],
    challenges: Iterable[Challenge] = (),
    *,
    min_analysts: int = DEFAULT_MIN_ANALYSTS,
    quorum: int = DEFAULT_QUORUM,
) -> Synthesis:
    all_opinions = list(opinions)
    valid = [o for o in all_opinions if o.stance != Stance.INSUFFICIENT_DATA]
    insufficient = [o for o in all_opinions if o.stance == Stance.INSUFFICIENT_DATA]

    breakdown = compute_disagreement_index(all_opinions, challenges)

    if len(all_opinions) < quorum:
        status = BoardStatus.BOARD_INCOMPLETE
    elif len(valid) < min_analysts:
        status = BoardStatus.BOARD_INCOMPLETE
    elif blocks_firm_conclusion(breakdown):
        status = BoardStatus.BOARD_BLOCKED
    elif insufficient:
        status = BoardStatus.SYNTHESIS_WITH_RESERVATIONS
    else:
        status = BoardStatus.SYNTHESIS_VALIDATED

    distribution = _aggregate_distribution(valid)

    open_challenges = tuple(
        c.challenge_id for c in challenges if c.status != "RESOLVED"
    )

    dissent_record = tuple(
        f"{o.analyst_id}:{o.stance.value}" for o in all_opinions if o.stance != Stance.NEUTRAL
    )

    return Synthesis(
        synthesis_id=f"syn-{uuid.uuid4().hex[:12]}",
        deliberation_id=deliberation_id,
        status=status,
        distribution=distribution,
        disagreement=breakdown,
        open_challenges=open_challenges,
        dissent_record=dissent_record,
        source_opinion_ids=tuple(o.opinion_id for o in all_opinions),
        not_concluded=_not_concluded(valid, breakdown, status),
    )


def _aggregate_distribution(valid: list[Opinion]) -> dict[str, float]:
    if not valid:
        return {}
    totals: dict[str, float] = {}
    count = 0
    for o in valid:
        if o.forecast is None:
            continue
        for label, p in o.forecast.to_distribution().items():
            totals[label] = totals.get(label, 0.0) + p
        count += 1
    if count == 0:
        return {}
    return {label: round(p / count, 6) for label, p in totals.items()}


def _not_concluded(valid: list[Opinion], breakdown, status: BoardStatus) -> tuple[str, ...]:
    notes: list[str] = []
    if status == BoardStatus.BOARD_INCOMPLETE:
        notes.append("Quorum ou nombre minimal d'analystes non atteint")
    if status == BoardStatus.BOARD_BLOCKED:
        notes.append(
            f"Indice de desaccord {breakdown.total:.2f} >= 0.60 : conclusion ferme bloquee"
        )
    if breakdown.insufficient_count:
        notes.append(
            f"{breakdown.insufficient_count} opinion(s) INSUFFICIENT_DATA non transformees en vote"
        )
    if not valid:
        notes.append("Aucune opinion exploitable")
    return tuple(notes)