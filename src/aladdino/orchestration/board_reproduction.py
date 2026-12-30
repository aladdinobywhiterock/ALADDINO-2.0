"""DEV-045 — Reproduction d'une délibération passée depuis l'état archivé.

La fonction ``reproduce_deliberation`` relit les opinions, challenges,
fact-checks et risk reviews persistés dans ``BoardStore`` puis reconstruit la
synthèse via la chaîne Chair (``build_synthesis``). Elle compare le résultat
aux champs archivés de la dernière synthèse.

Objectifs (roadmap §4, « Tester reproduction d'une délibération passée ») :
- reconstruction déterministe : deux appels produisent le même empreinte ;
- détection d'écart : toute divergence entre la synthèse persistée et la
  reconstruction est rapportée champ par champ ;
- aucune I/O réseau, aucun secret : uniquement la base SQLite locale.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from aladdino.domain.board import (
    Challenge,
    FactCheck,
    RiskReview,
    Synthesis,
)
from aladdino.orchestration.chair import build_synthesis
from aladdino.protocol.canonical import payload_hash

SYNTHESIS_VIEW_FIELDS: tuple[str, ...] = (
    "deliberation_id",
    "status",
    "distribution",
    "disagreement",
    "dissent_record",
    "source_opinion_ids",
    "not_concluded",
)

STATUS_REPRODUCED = "REPRODUCED"
STATUS_MISMATCH = "MISMATCH"
STATUS_NOT_PERSISTED = "NOT_PERSISTED"
STATUS_NO_DATA = "NO_DATA"


@dataclass(frozen=True)
class ReproductionResult:
    """Résultat d'une reproduction de délibération.

    ``synthesis_hash`` est l'empreinte canonique de la vue persistée ; il ne
    dépend pas du ``synthesis_id`` aléatoire. ``input_hash`` couvre les données
    archivées réellement utilisées pour la reconstruction.
    """

    deliberation_id: str
    status: str
    input_hash: str
    synthesis_hash: str
    matched_synthesis_id: str | None = None
    differences: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "deliberation_id": self.deliberation_id,
            "status": self.status,
            "input_hash": self.input_hash,
            "synthesis_hash": self.synthesis_hash,
            "matched_synthesis_id": self.matched_synthesis_id,
            "differences": list(self.differences),
        }


def _challenge_view(challenge: Challenge) -> dict[str, Any]:
    return {
        "challenge_id": challenge.challenge_id,
        "opinion_id": challenge.opinion_id,
        "attack_family": challenge.attack_family,
        "severity": challenge.severity.value,
        "justification": challenge.justification,
        "evidence": list(challenge.evidence),
        "status": challenge.status,
        "reviewer": challenge.reviewer,
        "resolution": challenge.resolution,
    }


def _fact_check_view(record: FactCheck) -> dict[str, Any]:
    return {
        "fact_check_id": record.fact_check_id,
        "claim_id": record.claim_id,
        "status": record.status.value,
        "primary_source": record.primary_source,
        "accessed_at": record.accessed_at,
        "evidence_ref": record.evidence_ref,
        "limits": record.limits,
        "reviewer": record.reviewer,
        "confidence": record.confidence,
    }


def _risk_review_view(record: RiskReview) -> dict[str, Any]:
    return {
        "risk_review_id": record.risk_review_id,
        "opinion_id": record.opinion_id,
        "factors": [
            {
                "name": factor.name,
                "severity": factor.severity.value,
                "description": factor.description,
                "mitigation": factor.mitigation,
            }
            for factor in record.factors
        ],
        "severity": record.severity.value,
        "rule": record.rule,
        "evidence": list(record.evidence),
        "proposed_action": record.proposed_action,
        "resolution": record.resolution,
    }


def _synthesis_view(synthesis: Synthesis) -> dict[str, Any]:
    return {
        "deliberation_id": synthesis.deliberation_id,
        "status": synthesis.status.value,
        "distribution": synthesis.distribution,
        "disagreement": {
            "total": synthesis.disagreement.total,
            "stance_dispersion": synthesis.disagreement.stance_dispersion,
            "confidence_dispersion": synthesis.disagreement.confidence_dispersion,
            "evidence_divergence": synthesis.disagreement.evidence_divergence,
            "challenge_severity": synthesis.disagreement.challenge_severity,
            "sample_size": synthesis.disagreement.sample_size,
            "insufficient_count": synthesis.disagreement.insufficient_count,
        },
        "dissent_record": list(synthesis.dissent_record),
        "source_opinion_ids": list(synthesis.source_opinion_ids),
        "not_concluded": list(synthesis.not_concluded),
    }


def _inputs_view(
    opinions,
    challenges,
    fact_checks,
    risk_reviews,
) -> dict[str, Any]:
    return {
        "opinions": [opinion.to_dict() for opinion in opinions],
        "challenges": [_challenge_view(item) for item in challenges],
        "fact_checks": [_fact_check_view(item) for item in fact_checks],
        "risk_reviews": [_risk_review_view(item) for item in risk_reviews],
    }


def reproduce_deliberation(store, deliberation_id: str) -> ReproductionResult:
    """Reconstruit et compare la dernière synthèse archivée d'une délibération.

    La fonction ne lève pas pour un état incomplet : elle renvoie un statut
    stable (``NO_DATA``, ``NOT_PERSISTED``, ``MISMATCH``, ``REPRODUCED``).
    """
    opinions = store.list_opinions(deliberation_id)
    challenges = store.list_challenges(deliberation_id)
    fact_checks = store.list_fact_checks(deliberation_id)
    risk_reviews = store.list_risk_reviews(deliberation_id)

    inputs = _inputs_view(opinions, challenges, fact_checks, risk_reviews)
    input_hash = payload_hash(inputs)

    if not opinions:
        return ReproductionResult(
            deliberation_id=deliberation_id,
            status=STATUS_NO_DATA,
            input_hash=input_hash,
            synthesis_hash="",
        )

    rebuilt = build_synthesis(
        deliberation_id,
        opinions,
        challenges,
        fact_checks,
        risk_reviews,
    )
    view = _synthesis_view(rebuilt)
    synthesis_hash = payload_hash(view)

    stored_list = store.list_syntheses(deliberation_id)
    if not stored_list:
        return ReproductionResult(
            deliberation_id=deliberation_id,
            status=STATUS_NOT_PERSISTED,
            input_hash=input_hash,
            synthesis_hash=synthesis_hash,
        )

    stored = stored_list[-1]
    differences = tuple(
        field for field in SYNTHESIS_VIEW_FIELDS
        if stored.get(field) != view[field]
    )
    if differences:
        return ReproductionResult(
            deliberation_id=deliberation_id,
            status=STATUS_MISMATCH,
            input_hash=input_hash,
            synthesis_hash=synthesis_hash,
            differences=differences,
        )
    return ReproductionResult(
        deliberation_id=deliberation_id,
        status=STATUS_REPRODUCED,
        input_hash=input_hash,
        synthesis_hash=synthesis_hash,
        matched_synthesis_id=stored.get("synthesis_id"),
    )
