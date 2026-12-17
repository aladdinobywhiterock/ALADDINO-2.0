"""Tests DEV-018 — domaine Board, indice de desaccord, calibration."""
from __future__ import annotations

import math

import pytest

from aladdino.domain.board import (
    CalibrationRecord,
    Challenge,
    ChallengeSeverity,
    Conviction,
    DataSnapshotRef,
    DisagreementBreakdown,
    EvidenceStatus,
    Forecast,
    ForecastIssue,
    KeyClaim,
    Opinion,
    Stance,
)
from aladdino.domain.calibration import (
    aggregate_calibration,
    brier_multiclass,
    log_loss_multiclass,
    reliability_bins,
)
from aladdino.domain.disagreement import (
    DISAGREEMENT_BLOCK_THRESHOLD,
    blocks_firm_conclusion,
    compute_disagreement_index,
)


def _forecast(a: float = 0.7, b: float = 0.3) -> Forecast:
    return Forecast(
        issues=(ForecastIssue("YES", a), ForecastIssue("NO", b)),
        horizon="7d",
        resolution_date="2027-01-01T00:00:00Z",
    )


def _opinion(analyst_id: str, stance: Stance, confidence=None, claims=()) -> Opinion:
    forecast = None if stance is Stance.INSUFFICIENT_DATA else _forecast()
    return Opinion(
        opinion_id=f"op-{analyst_id}",
        schema_version="1.0.0",
        deliberation_id="del-1",
        analyst_id=analyst_id,
        analyst_role="ANALYST",
        subject="market-x",
        stance=stance,
        conviction=Conviction.MEDIUM,
        thesis="t",
        forecast=forecast,
        key_claims=tuple(claims),
        confidence=confidence,
    )


def test_forecast_must_sum_to_one():
    with pytest.raises(ValueError):
        Forecast(
            issues=(ForecastIssue("YES", 0.6), ForecastIssue("NO", 0.3)),
            horizon="7d",
            resolution_date="2027-01-01T00:00:00Z",
        )


def test_forecast_requires_two_issues():
    with pytest.raises(ValueError):
        Forecast(
            issues=(ForecastIssue("YES", 1.0),),
            horizon="7d",
            resolution_date="2027-01-01T00:00:00Z",
        )


def test_forecast_rejects_duplicate_labels():
    with pytest.raises(ValueError):
        Forecast(
            issues=(ForecastIssue("YES", 0.5), ForecastIssue("YES", 0.5)),
            horizon="7d",
            resolution_date="2027-01-01T00:00:00Z",
        )


def test_insufficient_data_has_no_forecast():
    op = _opinion("a1", Stance.INSUFFICIENT_DATA)
    assert op.forecast is None


def test_insufficient_data_with_forecast_rejected():
    with pytest.raises(ValueError):
        Opinion(
            opinion_id="op-x",
            schema_version="1.0.0",
            deliberation_id="del-1",
            analyst_id="a1",
            analyst_role="ANALYST",
            subject="s",
            stance=Stance.INSUFFICIENT_DATA,
            conviction=Conviction.LOW,
            thesis="t",
            forecast=_forecast(),
        )


def test_non_insufficient_requires_forecast():
    with pytest.raises(ValueError):
        Opinion(
            opinion_id="op-x",
            schema_version="1.0.0",
            deliberation_id="del-1",
            analyst_id="a1",
            analyst_role="ANALYST",
            subject="s",
            stance=Stance.LONG,
            conviction=Conviction.LOW,
            thesis="t",
            forecast=None,
        )


def test_snapshot_ref_requires_sha256_prefix():
    with pytest.raises(ValueError):
        DataSnapshotRef(
            snapshot_id="snap-1",
            sha256="deadbeef",
            as_of="2026-12-17T00:00:00Z",
            schema_version="1.0.0",
        )
    ok = DataSnapshotRef(
        snapshot_id="snap-1",
        sha256="sha256:" + "a" * 64,
        as_of="2026-12-17T00:00:00Z",
        schema_version="1.0.0",
    )
    assert ok.sha256.startswith("sha256:")


def test_disagreement_all_insufficient_is_flagged():
    ops = [
        _opinion("a1", Stance.INSUFFICIENT_DATA),
        _opinion("a2", Stance.INSUFFICIENT_DATA),
        _opinion("a3", Stance.INSUFFICIENT_DATA),
    ]
    b = compute_disagreement_index(ops)
    assert b.total == 0.0
    assert b.insufficient_count == 3
    assert b.sample_size == 3


def test_disagreement_single_valid_not_neutralised():
    ops = [
        _opinion("a1", Stance.LONG),
        _opinion("a2", Stance.INSUFFICIENT_DATA),
    ]
    b = compute_disagreement_index(ops)
    assert b.total == 0.0
    assert b.insufficient_count == 1


def test_disagreement_opposite_stances():
    b = compute_disagreement_index(
        [_opinion("a1", Stance.LONG), _opinion("a2", Stance.SHORT)]
    )
    assert b.stance_dispersion == pytest.approx(1.0)
    assert b.total == pytest.approx(0.40)


def test_disagreement_confidence_dispersion():
    b = compute_disagreement_index(
        [
            _opinion("a1", Stance.LONG, confidence=0.1),
            _opinion("a2", Stance.LONG, confidence=0.9),
        ]
    )
    assert b.stance_dispersion == 0.0
    assert b.confidence_dispersion == pytest.approx(0.8)
    assert b.total == pytest.approx(0.24)


def test_disagreement_evidence_divergence():
    ops = [
        _opinion(
            "a1",
            Stance.LONG,
            claims=[
                KeyClaim("c1", "x", "src", EvidenceStatus.VERIFIED),
                KeyClaim("c2", "y", "src", EvidenceStatus.UNVERIFIED),
            ],
        ),
        _opinion(
            "a2",
            Stance.LONG,
            claims=[
                KeyClaim("c3", "z", "src", EvidenceStatus.REFUTED),
                KeyClaim("c4", "w", "src", EvidenceStatus.VERIFIED),
            ],
        ),
    ]
    b = compute_disagreement_index(ops)
    assert b.evidence_divergence == pytest.approx(0.5)
    assert b.total == pytest.approx(0.10)


def test_disagreement_open_critical_challenge():
    ops = [_opinion("a1", Stance.LONG), _opinion("a2", Stance.SHORT)]
    ch = Challenge(
        challenge_id="ch-1",
        opinion_id="op-a1",
        attack_family="BIAS",
        severity=ChallengeSeverity.CRITICAL,
        justification="j",
        status="OPEN",
    )
    b = compute_disagreement_index(ops, challenges=[ch])
    assert b.challenge_severity == pytest.approx(1.0)
    assert b.total == pytest.approx(0.40 + 0.10)


def test_disagreement_threshold_blocks():
    assert DISAGREEMENT_BLOCK_THRESHOLD == pytest.approx(0.60)
    b = DisagreementBreakdown(
        stance_dispersion=1.0,
        confidence_dispersion=1.0,
        evidence_divergence=0.5,
        challenge_severity=1.0,
        total=0.60,
        sample_size=3,
        insufficient_count=0,
    )
    assert blocks_firm_conclusion(b) is True
    b2 = DisagreementBreakdown(
        stance_dispersion=0.0,
        confidence_dispersion=0.0,
        evidence_divergence=0.0,
        challenge_severity=0.0,
        total=0.59,
        sample_size=3,
        insufficient_count=0,
    )
    assert blocks_firm_conclusion(b2) is False


def test_brier_and_log_loss():
    dist = {"YES": 0.7, "NO": 0.3}
    assert brier_multiclass(dist, "YES") == pytest.approx(0.18)
    assert log_loss_multiclass(dist, "YES") == pytest.approx(-math.log(0.7))
    with pytest.raises(ValueError):
        brier_multiclass(dist, "MAYBE")


def test_aggregate_calibration():
    r1 = CalibrationRecord(
        opinion_id="op-a1",
        forecast=_forecast(0.7, 0.3),
        resolved_issue="YES",
        resolved_at="2027-01-02T00:00:00Z",
    )
    r2 = CalibrationRecord(
        opinion_id="op-a2",
        forecast=_forecast(0.3, 0.7),
        resolved_issue="YES",
        resolved_at="2027-01-02T00:00:00Z",
    )
    agg = aggregate_calibration([r1, r2])
    assert agg["n"] == 2
    assert agg["accuracy"] == pytest.approx(0.5)
    assert agg["brier_mean"] == pytest.approx((0.18 + 0.98) / 2)


def test_reliability_bins_shape():
    r = CalibrationRecord(
        opinion_id="op-a1",
        forecast=_forecast(0.7, 0.3),
        resolved_issue="YES",
        resolved_at="2027-01-02T00:00:00Z",
    )
    bins = reliability_bins([r], bins=10)
    assert len(bins) == 10
    assert sum(int(b["count"]) for b in bins) == 2