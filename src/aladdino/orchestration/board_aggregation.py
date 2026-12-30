"""DEV-019/044 — Deterministic Board aggregation with integrity checks."""
from __future__ import annotations

import uuid
from dataclasses import replace
from typing import Iterable

from aladdino.domain.board import BoardStatus, Challenge, Opinion, Stance, Synthesis
from aladdino.domain.disagreement import blocks_firm_conclusion, compute_disagreement_index

DEFAULT_MIN_ANALYSTS = 3
DEFAULT_QUORUM = 3


def resolve_challenge(
    challenge: Challenge, *, reviewer: str, resolution: str
) -> Challenge:
    """Resolve an open challenge without mutating its recorded history."""
    if challenge.status != "OPEN":
        raise ValueError("only OPEN challenges can be resolved")
    if not reviewer or not reviewer.strip():
        raise ValueError("challenge reviewer must be non-empty")
    if not resolution or not resolution.strip():
        raise ValueError("challenge resolution must be non-empty")
    return replace(
        challenge,
        status="RESOLVED",
        reviewer=reviewer.strip(),
        resolution=resolution.strip(),
    )


def _validate_challenges(challenges: list[Challenge]) -> None:
    seen: set[str] = set()
    for challenge in challenges:
        if not challenge.challenge_id or challenge.challenge_id in seen:
            raise ValueError("challenge_id values must be non-empty and unique")
        seen.add(challenge.challenge_id)
        if challenge.status not in {"OPEN", "RESOLVED"}:
            raise ValueError(f"unsupported challenge status: {challenge.status}")


def select_active_opinions(opinions: Iterable[Opinion]) -> list[Opinion]:
    """Return the latest opinion in each valid analyst revision chain."""
    history = list(opinions)
    by_id: dict[str, Opinion] = {}
    for opinion in history:
        if not opinion.opinion_id or opinion.opinion_id in by_id:
            raise ValueError("opinion_id values must be non-empty and unique")
        by_id[opinion.opinion_id] = opinion

    successors: dict[str, str] = {}
    for opinion in history:
        parent_id = opinion.supersedes_opinion_id
        if parent_id is None:
            continue
        parent = by_id.get(parent_id)
        if parent is None:
            raise ValueError(f"superseded opinion does not exist: {parent_id}")
        if parent.analyst_id != opinion.analyst_id:
            raise ValueError("an opinion can only supersede the same analyst's opinion")
        if parent.deliberation_id != opinion.deliberation_id:
            raise ValueError("a revision must remain in the same deliberation")
        if parent_id in successors:
            raise ValueError(f"revision chain branches from opinion: {parent_id}")
        successors[parent_id] = opinion.opinion_id

    for opinion in history:
        seen: set[str] = set()
        current = opinion.opinion_id
        while current in successors:
            if current in seen:
                raise ValueError("opinion revision cycle detected")
            seen.add(current)
            current = successors[current]

    active = [o for o in history if o.opinion_id not in successors]
    active_by_analyst: set[str] = set()
    for opinion in active:
        if opinion.analyst_id in active_by_analyst:
            raise ValueError(
                f"multiple active opinion chains for analyst: {opinion.analyst_id}"
            )
        active_by_analyst.add(opinion.analyst_id)
    return active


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
    _validate_challenges(all_challenges)

    mismatched = [o.opinion_id for o in all_opinions if o.deliberation_id != deliberation_id]
    if mismatched:
        raise ValueError(
            f"opinions belong to a different deliberation: {', '.join(mismatched)}"
        )

    all_opinions = select_active_opinions(all_opinions)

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
    open_challenges = tuple(c.challenge_id for c in all_challenges if c.status == "OPEN")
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
