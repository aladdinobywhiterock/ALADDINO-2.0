"""DEV-020 — Chair : synthese structuree depuis un agregat fige (roadmap §4.5)."""
from __future__ import annotations

import uuid
from typing import Iterable

from aladdino.domain.board import (
    BoardStatus,
    Challenge,
    FactCheck,
    Opinion,
    RiskReview,
    Stance,
    Synthesis,
)
from aladdino.orchestration.board_aggregation import aggregate_deliberation


def build_synthesis(
    deliberation_id: str,
    opinions: Iterable[Opinion],
    challenges: Iterable[Challenge] = (),
    fact_checks: Iterable[FactCheck] = (),
    risk_reviews: Iterable[RiskReview] = (),
    *,
    min_analysts: int = 3,
    quorum: int = 3,
) -> Synthesis:
    """Produit une synthese Chair a partir de l'agregat deterministe.

    Les opinions sources ne sont jamais modifiees ; la synthese les reference
    par ID (roadmap §4.5).
    """
    all_opinions = list(opinions)
    all_challenges = list(challenges)
    fact_checks = list(fact_checks)
    risk_reviews = list(risk_reviews)

    agg = aggregate_deliberation(
        deliberation_id,
        all_opinions,
        all_challenges,
        min_analysts=min_analysts,
        quorum=quorum,
    )

    fc_summary = _fact_check_summary(fact_checks)
    rr_summary = _risk_review_summary(risk_reviews)

    convergent, divergent = _evidence_split(all_opinions)

    status = agg.status
    if any(fc.status.value == "REFUTED" for fc in fact_checks):
        status = BoardStatus.SYNTHESIS_WITH_RESERVATIONS

    base = agg
    return Synthesis(
        synthesis_id=f"syn-{uuid.uuid4().hex[:12]}",
        deliberation_id=deliberation_id,
        status=status,
        distribution=base.distribution,
        disagreement=base.disagreement,
        convergent_evidence=convergent,
        divergent_evidence=divergent,
        uncertainties=_uncertainties(base, all_opinions),
        open_challenges=base.open_challenges,
        fact_check_summary=fc_summary,
        risk_review_summary=rr_summary,
        invalidation_conditions=_invalidation_conditions(all_opinions),
        calibration_note=_calibration_note(all_opinions),
        dissent_record=base.dissent_record,
        source_opinion_ids=base.source_opinion_ids,
        not_concluded=base.not_concluded,
    )


def _fact_check_summary(fact_checks: list[FactCheck]) -> dict[str, int]:
    out: dict[str, int] = {}
    for fc in fact_checks:
        key = fc.status.value
        out[key] = out.get(key, 0) + 1
    return out


def _risk_review_summary(risk_reviews: list[RiskReview]) -> dict[str, int]:
    out: dict[str, int] = {}
    for rr in risk_reviews:
        key = rr.severity.value
        out[key] = out.get(key, 0) + 1
    return out


def _evidence_split(opinions: list[Opinion]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    from aladdino.domain.board import EvidenceStatus

    verified: set[str] = set()
    unverified: set[str] = set()
    for o in opinions:
        for c in o.key_claims:
            text = f"{c.claim_id}: {c.text}"
            if c.evidence_status is EvidenceStatus.VERIFIED:
                verified.add(text)
            else:
                unverified.add(text)
        for ce in o.counter_evidence:
            text = f"counter: {ce.text}"
            if ce.evidence_status is EvidenceStatus.VERIFIED:
                verified.add(text)
            else:
                unverified.add(text)
    return tuple(sorted(verified)), tuple(sorted(unverified))


def _uncertainties(base, opinions: list[Opinion]) -> tuple[str, ...]:
    notes: list[str] = []
    if base.disagreement.sample_size < 3:
        notes.append("Moins de 3 opinions disponibles")
    if base.disagreement.insufficient_count:
        notes.append(
            f"{base.disagreement.insufficient_count} opinion(s) INSUFFICIENT_DATA"
        )
    if base.disagreement.total >= 0.60:
        notes.append(
            f"Desaccord majeur ({base.disagreement.total:.2f}) : conclusion ferme bloquee"
        )
    if any(o.confidence is None for o in opinions if o.stance != Stance.INSUFFICIENT_DATA):
        notes.append("Au moins une opinion sans confidence declaree")
    return tuple(notes)


def _invalidation_conditions(opinions: list[Opinion]) -> tuple[str, ...]:
    out: set[str] = set()
    for o in opinions:
        for c in o.invalidation_conditions:
            out.add(c.description)
    return tuple(sorted(out))


def _calibration_note(opinions: list[Opinion]) -> str:
    has_forecast = sum(
        1 for o in opinions
        if o.stance != Stance.INSUFFICIENT_DATA and o.forecast is not None
    )
    total = len(opinions)
    if total == 0:
        return "Aucune opinion"
    return f"{has_forecast}/{total} opinions portent une prevision probabiliste"