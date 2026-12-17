"""DEV-018 — Indice de desaccord (formule provisoire, roadmap §4.6).

Hypothese de depart, non validee statistiquement :
    total = 0.40 * stance_dispersion
          + 0.30 * confidence_dispersion
          + 0.20 * evidence_divergence
          + 0.10 * challenge_severity

INSUFFICIENT_DATA n'est JAMAIS assimile a un vote NEUTRAL : un Board dont
moins de 2 opinions sont exploitables ne produit pas de dispersion.
"""
from __future__ import annotations

from typing import Iterable, Optional

from aladdino.domain.board import (
    Challenge,
    ChallengeSeverity,
    DisagreementBreakdown,
    EvidenceStatus,
    Opinion,
    Stance,
)

DISAGREEMENT_BLOCK_THRESHOLD = 0.60
WEIGHT_STANCE = 0.40
WEIGHT_CONFIDENCE = 0.30
WEIGHT_EVIDENCE = 0.20
WEIGHT_CHALLENGE = 0.10

_STANCE_COORD = {
    Stance.LONG: 1.0,
    Stance.SHORT: -1.0,
    Stance.NEUTRAL: 0.0,
    Stance.AVOID: 0.0,
}

_SEVERITY_SCORE = {
    ChallengeSeverity.LOW: 0.25,
    ChallengeSeverity.MEDIUM: 0.50,
    ChallengeSeverity.HIGH: 0.75,
    ChallengeSeverity.CRITICAL: 1.0,
}


def _variance(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    return sum((v - mean) ** 2 for v in values) / len(values)


def _stance_dispersion(opinions: list[Opinion]) -> float:
    values = [_STANCE_COORD[o.stance] for o in opinions if o.stance in _STANCE_COORD]
    # variance max = 1.0 (moitie -1 / moitie +1)
    return max(0.0, min(1.0, _variance(values)))


def _confidence_dispersion(opinions: list[Opinion]) -> float:
    values = [o.confidence for o in opinions if o.confidence is not None]
    if len(values) < 2:
        return 0.0
    stdev = _variance(values) ** 0.5
    # stdev max pour [0,1] = 0.5 -> normalise sur [0,1]
    return max(0.0, min(1.0, stdev / 0.5))


def _evidence_divergence(opinions: list[Opinion]) -> float:
    total = 0
    divergent = 0
    for o in opinions:
        for c in o.key_claims:
            total += 1
            if c.evidence_status != EvidenceStatus.VERIFIED:
                divergent += 1
        for ce in o.counter_evidence:
            total += 1
            if ce.evidence_status != EvidenceStatus.VERIFIED:
                divergent += 1
    if total == 0:
        return 0.0
    return divergent / total


def _challenge_severity(challenges: Iterable[Challenge]) -> float:
    unresolved = [c for c in challenges if c.status != "RESOLVED"]
    if not unresolved:
        return 0.0
    return max(_SEVERITY_SCORE[c.severity] for c in unresolved)


def compute_disagreement_index(
    opinions: Iterable[Opinion],
    challenges: Optional[Iterable[Challenge]] = None,
) -> DisagreementBreakdown:
    all_opinions = list(opinions)
    insufficient_count = sum(
        1 for o in all_opinions if o.stance == Stance.INSUFFICIENT_DATA
    )
    valid = [o for o in all_opinions if o.stance != Stance.INSUFFICIENT_DATA]
    challenges_list = list(challenges or ())

    if len(valid) < 2:
        return DisagreementBreakdown(
            stance_dispersion=0.0,
            confidence_dispersion=0.0,
            evidence_divergence=_evidence_divergence(valid),
            challenge_severity=_challenge_severity(challenges_list),
            total=0.0,
            sample_size=len(all_opinions),
            insufficient_count=insufficient_count,
        )

    sd = _stance_dispersion(valid)
    cd = _confidence_dispersion(valid)
    ed = _evidence_divergence(valid)
    cs = _challenge_severity(challenges_list)
    total = (
        WEIGHT_STANCE * sd
        + WEIGHT_CONFIDENCE * cd
        + WEIGHT_EVIDENCE * ed
        + WEIGHT_CHALLENGE * cs
    )
    return DisagreementBreakdown(
        stance_dispersion=sd,
        confidence_dispersion=cd,
        evidence_divergence=ed,
        challenge_severity=cs,
        total=round(total, 6),
        sample_size=len(all_opinions),
        insufficient_count=insufficient_count,
    )


def blocks_firm_conclusion(breakdown: DisagreementBreakdown) -> bool:
    return breakdown.total >= DISAGREEMENT_BLOCK_THRESHOLD