"""DEV-040 — formal FactCheck and RiskReview persistence."""
from __future__ import annotations

import sqlite3

import pytest

from aladdino.domain.board import (
    ChallengeSeverity, EvidenceStatus, FactCheck, RiskFactor, RiskReview,
)
from aladdino.storage.board_store import BoardStore


def test_fact_checks_round_trip_after_reopen(tmp_path):
    path = tmp_path / "board.db"
    store = BoardStore(path)
    store.ensure_deliberation("del-1", "subject", "2026-12-18T00:00:00Z")
    record = FactCheck(
        fact_check_id="fc-1", claim_id="claim-1",
        status=EvidenceStatus.VERIFIED, primary_source="official source",
        accessed_at="2026-12-18T10:00:00Z", evidence_ref="sha256:abc",
        limits="scope limitation", reviewer="fact-checker-1", confidence=0.9,
    )
    store.add_fact_check("del-1", record)
    store.close()

    reopened = BoardStore(path)
    try:
        assert reopened.list_fact_checks("del-1") == [record]
        assert reopened.review_record_counts("del-1") == {
            "fact_checks": 1, "risk_reviews": 0,
        }
    finally:
        reopened.close()


def test_risk_reviews_round_trip_with_factors_and_evidence(tmp_path):
    path = tmp_path / "board.db"
    store = BoardStore(path)
    store.ensure_deliberation("del-2", "subject", "2026-12-18T00:00:00Z")
    record = RiskReview(
        risk_review_id="rr-1", opinion_id="op-1",
        factors=(RiskFactor(
            name="liquidity", severity=ChallengeSeverity.HIGH,
            description="Thin market", mitigation="Limit exposure",
        ),),
        severity=ChallengeSeverity.CRITICAL, rule="RISK-07",
        evidence=("source://risk",), proposed_action="BLOCK",
        resolution="Await independent evidence",
    )
    store.add_risk_review("del-2", record, "2026-12-18T10:01:00Z")
    store.close()

    reopened = BoardStore(path)
    try:
        assert reopened.list_risk_reviews("del-2") == [record]
        assert reopened.review_record_counts("del-2") == {
            "fact_checks": 0, "risk_reviews": 1,
        }
    finally:
        reopened.close()


def test_formal_review_ids_are_append_only_and_unique(tmp_path):
    store = BoardStore(tmp_path / "board.db")
    store.ensure_deliberation("del-3", "subject", "2026-12-18T00:00:00Z")
    record = FactCheck(
        fact_check_id="fc-duplicate", claim_id="claim-1",
        status=EvidenceStatus.UNVERIFIED, primary_source="source",
        accessed_at="2026-12-18T10:00:00Z", evidence_ref="ref",
    )
    store.add_fact_check("del-3", record)
    with pytest.raises(sqlite3.IntegrityError):
        store.add_fact_check("del-3", record)
    assert store.list_fact_checks("del-3") == [record]
    store.close()


def test_fact_check_confidence_is_bounded(tmp_path):
    store = BoardStore(tmp_path / "board.db")
    store.ensure_deliberation("del-4", "subject", "2026-12-18T00:00:00Z")
    record = FactCheck(
        fact_check_id="fc-invalid", claim_id="claim-1",
        status=EvidenceStatus.VERIFIED, primary_source="source",
        accessed_at="2026-12-18T10:00:00Z", evidence_ref="ref",
        confidence=1.1,
    )
    with pytest.raises(ValueError, match="confidence"):
        store.add_fact_check("del-4", record)
    store.close()


def test_fact_check_rejects_boolean_confidence(tmp_path):
    store = BoardStore(tmp_path / "board.db")
    store.ensure_deliberation("del-bool", "subject", "2026-12-18T00:00:00Z")
    record = FactCheck(
        fact_check_id="fc-bool", claim_id="claim-1",
        status=EvidenceStatus.VERIFIED, primary_source="source",
        accessed_at="2026-12-18T10:00:00Z", evidence_ref="ref",
        confidence=True,
    )
    with pytest.raises(ValueError, match="confidence"):
        store.add_fact_check("del-bool", record)
    store.close()


def test_risk_review_requires_stable_identity_and_rule(tmp_path):
    store = BoardStore(tmp_path / "board.db")
    store.ensure_deliberation("del-risk-invalid", "subject", "2026-12-18T00:00:00Z")
    record = RiskReview(
        risk_review_id="", opinion_id="op-1", factors=(),
        severity=ChallengeSeverity.HIGH, rule="RISK-1",
    )
    with pytest.raises(ValueError, match="identifiers"):
        store.add_risk_review("del-risk-invalid", record, "2026-12-18T10:00:00Z")
    store.close()
