"""DEV-018 — Domaine Board ALADDINO 2.0 (opinions, challenges, synthese, statuts).

Isole volontairement du reste de `aladdino.domain` (TaskStatus, etc.) pour
respecter la separation des statuts exigee par la roadmap (§8.1) : tache,
tests, preuves, Board, securite, decision humaine et deploiement ne se
melangent pas. Aucune dependance hors stdlib.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional


class Stance(str, Enum):
    LONG = "LONG"
    SHORT = "SHORT"
    NEUTRAL = "NEUTRAL"
    AVOID = "AVOID"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"


class Conviction(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class BoardStatus(str, Enum):
    DELIBERATION_VALIDATED = "DELIBERATION_VALIDATED"
    SYNTHESIS_VALIDATED = "SYNTHESIS_VALIDATED"
    SYNTHESIS_WITH_RESERVATIONS = "SYNTHESIS_WITH_RESERVATIONS"
    BOARD_INCOMPLETE = "BOARD_INCOMPLETE"
    BOARD_BLOCKED = "BOARD_BLOCKED"


class EvidenceStatus(str, Enum):
    VERIFIED = "VERIFIED"
    UNVERIFIED = "UNVERIFIED"
    REFUTED = "REFUTED"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class ChallengeSeverity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class TestStatus(str, Enum):
    TESTS_PASS = "TESTS_PASS"
    TESTS_FAIL = "TESTS_FAIL"
    TESTS_INCOMPLETE = "TESTS_INCOMPLETE"
    NOT_RUN = "NOT_RUN"


class EvidenceCheckStatus(str, Enum):
    EVIDENCE_VERIFIED = "EVIDENCE_VERIFIED"
    EVIDENCE_INCOMPLETE = "EVIDENCE_INCOMPLETE"
    EVIDENCE_INVALID = "EVIDENCE_INVALID"


class HumanDecisionStatus(str, Enum):
    HUMAN_APPROVAL_PENDING = "HUMAN_APPROVAL_PENDING"
    HUMAN_APPROVED = "HUMAN_APPROVED"
    HUMAN_REJECTED = "HUMAN_REJECTED"
    HUMAN_REVOKED = "HUMAN_REVOKED"
    HUMAN_EXPIRED = "HUMAN_EXPIRED"


class MergeDeployStatus(str, Enum):
    MERGE_READY = "MERGE_READY"
    MERGE_EXECUTED = "MERGE_EXECUTED"
    DEPLOY_READY = "DEPLOY_READY"
    DEPLOYED = "DEPLOYED"
    ROLLED_BACK = "ROLLED_BACK"


PROBABILITY_SUM_TOLERANCE = 1e-6


@dataclass(frozen=True)
class ForecastIssue:
    label: str
    probability: float

    def __post_init__(self) -> None:
        if not self.label or not self.label.strip():
            raise ValueError("ForecastIssue.label must be non-empty")
        if not (0.0 <= self.probability <= 1.0):
            raise ValueError(
                f"ForecastIssue.probability out of [0,1]: {self.probability!r}"
            )


@dataclass(frozen=True)
class Forecast:
    issues: tuple[ForecastIssue, ...]
    horizon: str
    resolution_date: str
    resolution_rule: str = ""

    def __post_init__(self) -> None:
        if len(self.issues) < 2:
            raise ValueError("Forecast requires at least 2 mutually exclusive issues")
        labels = [i.label for i in self.issues]
        if len(set(labels)) != len(labels):
            raise ValueError("Forecast issue labels must be unique")
        total = sum(i.probability for i in self.issues)
        if abs(total - 1.0) > PROBABILITY_SUM_TOLERANCE:
            raise ValueError(
                f"Forecast probabilities must sum to 1 (got {total:.9f})"
            )

    def probability_of(self, label: str) -> float:
        for issue in self.issues:
            if issue.label == label:
                return issue.probability
        raise KeyError(f"Unknown forecast issue: {label!r}")

    def labels(self) -> tuple[str, ...]:
        return tuple(i.label for i in self.issues)

    def to_distribution(self) -> dict[str, float]:
        return {i.label: i.probability for i in self.issues}


@dataclass(frozen=True)
class KeyClaim:
    claim_id: str
    text: str
    source: str
    evidence_status: EvidenceStatus = EvidenceStatus.UNVERIFIED
    weight: Optional[float] = None


@dataclass(frozen=True)
class CounterEvidence:
    text: str
    source: str
    impact: str
    evidence_status: EvidenceStatus = EvidenceStatus.UNVERIFIED


@dataclass(frozen=True)
class InvalidationCondition:
    description: str
    threshold: Optional[str] = None
    deadline: Optional[str] = None


@dataclass(frozen=True)
class RiskFactor:
    name: str
    severity: ChallengeSeverity
    description: str
    mitigation: Optional[str] = None


@dataclass(frozen=True)
class DataSnapshotRef:
    snapshot_id: str
    sha256: str
    as_of: str
    schema_version: str

    def __post_init__(self) -> None:
        if not self.snapshot_id:
            raise ValueError("DataSnapshotRef.snapshot_id must be non-empty")
        if not self.sha256.startswith("sha256:") or len(self.sha256) != 71:
            raise ValueError("DataSnapshotRef.sha256 must be 'sha256:<64 hex>'")
        try:
            int(self.sha256.split(":", 1)[1], 16)
        except ValueError as exc:
            raise ValueError("DataSnapshotRef.sha256 must be hex") from exc


@dataclass(frozen=True)
class ModelProvenance:
    provider: str
    model: str
    version: str
    runtime: str
    prompt_template: str
    prompt_version: str
    tools: tuple[str, ...] = ()
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


@dataclass(frozen=True)
class ConflictOfInterest:
    declared: tuple[str, ...] = ()
    checked: bool = False
    status: str = "UNREVIEWED"


@dataclass
class Opinion:
    opinion_id: str
    schema_version: str
    deliberation_id: str
    analyst_id: str
    analyst_role: str
    subject: str
    stance: Stance
    conviction: Conviction
    thesis: str
    forecast: Optional[Forecast]
    key_claims: tuple[KeyClaim, ...] = ()
    counter_evidence: tuple[CounterEvidence, ...] = ()
    invalidation_conditions: tuple[InvalidationCondition, ...] = ()
    risk_factors: tuple[RiskFactor, ...] = ()
    data_snapshot: Optional[DataSnapshotRef] = None
    model_provenance: Optional[ModelProvenance] = None
    conflicts_of_interest: ConflictOfInterest = field(default_factory=ConflictOfInterest)
    independence_attestation: bool = False
    confidence: Optional[float] = None
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    expires_at: Optional[str] = None
    supersedes_opinion_id: Optional[str] = None

    def __post_init__(self) -> None:
        if self.confidence is not None and not (0.0 <= self.confidence <= 1.0):
            raise ValueError("Opinion.confidence must be in [0,1]")
        if self.stance == Stance.INSUFFICIENT_DATA and self.forecast is not None:
            raise ValueError(
                "INSUFFICIENT_DATA stance must not carry a probabilistic forecast"
            )
        if self.stance != Stance.INSUFFICIENT_DATA and self.forecast is None:
            raise ValueError(
                "Non-INSUFFICIENT_DATA stance requires a Forecast "
                "(probabilities over issues) for calibration"
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "opinion_id": self.opinion_id,
            "schema_version": self.schema_version,
            "deliberation_id": self.deliberation_id,
            "analyst_id": self.analyst_id,
            "analyst_role": self.analyst_role,
            "subject": self.subject,
            "stance": self.stance.value,
            "conviction": self.conviction.value,
            "thesis": self.thesis,
            "forecast": None if self.forecast is None else self.forecast.to_distribution(),
            "confidence": self.confidence,
            "key_claims": [
                {
                    "claim_id": c.claim_id,
                    "text": c.text,
                    "source": c.source,
                    "evidence_status": c.evidence_status.value,
                }
                for c in self.key_claims
            ],
            "counter_evidence": [
                {
                    "text": item.text, "source": item.source,
                    "impact": item.impact, "evidence_status": item.evidence_status.value,
                }
                for item in self.counter_evidence
            ],
            "invalidation_conditions": [
                {"description": item.description, "threshold": item.threshold, "deadline": item.deadline}
                for item in self.invalidation_conditions
            ],
            "risk_factors": [
                {
                    "name": item.name, "severity": item.severity.value,
                    "description": item.description, "mitigation": item.mitigation,
                }
                for item in self.risk_factors
            ],
            "independence_attestation": self.independence_attestation,
            "created_at": self.created_at,
            "expires_at": self.expires_at,
            "supersedes_opinion_id": self.supersedes_opinion_id,
        }


@dataclass(frozen=True)
class Challenge:
    challenge_id: str
    opinion_id: str
    attack_family: str
    severity: ChallengeSeverity
    justification: str
    evidence: tuple[str, ...] = ()
    status: str = "OPEN"
    reviewer: Optional[str] = None
    resolution: Optional[str] = None


@dataclass(frozen=True)
class FactCheck:
    fact_check_id: str
    claim_id: str
    status: EvidenceStatus
    primary_source: str
    accessed_at: str
    evidence_ref: str
    limits: str = ""
    reviewer: Optional[str] = None
    confidence: Optional[float] = None


@dataclass(frozen=True)
class RiskReview:
    risk_review_id: str
    opinion_id: str
    factors: tuple[RiskFactor, ...]
    severity: ChallengeSeverity
    rule: str
    evidence: tuple[str, ...] = ()
    proposed_action: str = ""
    resolution: Optional[str] = None


@dataclass(frozen=True)
class PolicyViolation:
    violation_id: str
    rule: str
    category: str
    severity: ChallengeSeverity
    target: str
    blocking: bool = True
    response_action: str = ""


@dataclass(frozen=True)
class DisagreementBreakdown:
    stance_dispersion: float
    confidence_dispersion: float
    evidence_divergence: float
    challenge_severity: float
    total: float
    sample_size: int
    insufficient_count: int
    components_used: tuple[str, ...] = (
        "stance_dispersion",
        "confidence_dispersion",
        "evidence_divergence",
        "challenge_severity",
    )


@dataclass(frozen=True)
class CalibrationRecord:
    opinion_id: str
    forecast: Forecast
    resolved_issue: str
    resolved_at: str
    category: str = ""
    horizon: str = ""
    model_version: str = ""


@dataclass
class Synthesis:
    synthesis_id: str
    deliberation_id: str
    status: BoardStatus
    distribution: dict[str, float]
    disagreement: DisagreementBreakdown
    convergent_evidence: tuple[str, ...] = ()
    divergent_evidence: tuple[str, ...] = ()
    uncertainties: tuple[str, ...] = ()
    open_challenges: tuple[str, ...] = ()
    fact_check_summary: dict[str, int] = field(default_factory=dict)
    risk_review_summary: dict[str, int] = field(default_factory=dict)
    invalidation_conditions: tuple[str, ...] = ()
    calibration_note: str = ""
    dissent_record: tuple[str, ...] = ()
    source_opinion_ids: tuple[str, ...] = ()
    not_concluded: tuple[str, ...] = ()