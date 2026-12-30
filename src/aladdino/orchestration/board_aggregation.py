"""DEV-019/044 — Deterministic Board aggregation with integrity checks."""
from __future__ import annotations

import uuid
from typing import Iterable

from aladdino.domain.board import BoardStatus, Challenge, Opinion, Stance, Synthesis
from aladdino.domain.disagreement import blocks_firm_conclusion, compute_disagreement_index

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
    """Aggregate one deliberation without allowing malformed inputs to inflate quorum."""
    if not deliberation_id or not deliberation_id.strip():
        raise ValueError("deliberation_id must be non-empty")
    if min_analysts < 1 or quorum < 1:
        raise ValueError("min_analysts and quorum must be >= 1")

    all_opinions = list(opinions)
    all_challenges = list(challenges)

    analyst_ids = [o.analyst_id for o in all_opinions]
    if len(set(analyst_ids)) != len(analyst_ids):
        raise ValueError("duplicate analyst_id in deliberation opinions")
    mismatched = [o.opinion_id for o in all_opinions if o.deliberation_id != deliberation_id]
    if mismatched:
        raise ValueError(
            f"opinions belong to a different deliberation: {', '.join(mismatched)}"
        )

    forecast_spaces = {
        frozenset(o.forecast.labels())
        for o in all_opinions
        if o.forecast is not None
    }
    if len(forecast_spaces) > 1:
        raise ValueError("all forecasts in a deliberation must use the same outcome labels")

    valid = [o for o in all_opinions if o.stance != Stance.INSUFFICIENT_DATA]
    insufficient = [o for o in all_opinions if o.stance == Stance.INSUFFICIENT_DATA]
    breakdown = compute_disagreement_index(all_opinions, all_challenges)

    if len(all_opinions) < quorum or len(valid) < min_analysts:
        status = BoardStatus.BOARD_INCOMPLETE
    elif blocks_firm_conclusion(breakdown):
        status = BoardStatus.BOARD_BLOCKED
    elif insufficient:
        status = BoardStatus.SYNTHESIS_WITH_RESERVATIONS
    else:
        status = BoardStatus.SYNTHESIS_VALIDATED

    distribution = _aggregate_distribution(valid)
    open_challenges = tuple(c.challenge_id for c in all_challenges if c.status != "RESOLVED")
    dissent_record = tuple(
        f"{o.analyst_id}:{o.stance.value}"
        for o in all_opinions if o.stance != Stance.NEUTRAL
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
    for opinion in valid:
        if opinion.forecast is None:
            continue
        for label, probability in opinion.forecast.to_distribution().items():
            totals[label] = totals.get(label, 0.0) + probability
        count += 1
    if count == 0:
        return {}
    return {label: round(probability / count, 6) for label, probability in totals.items()}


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
