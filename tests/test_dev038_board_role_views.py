"""Tests DEV-038 — données de revue Board spécialisées et vues read-only."""
from __future__ import annotations

import json
import threading
import urllib.request
from pathlib import Path

from aladdino.api.server import AladdinoControlApp, create_http_server
from aladdino.domain.board import (
    Challenge, ChallengeSeverity, Conviction, CounterEvidence, EvidenceStatus,
    Forecast, ForecastIssue, InvalidationCondition, KeyClaim, Opinion, RiskFactor, Stance,
)
from aladdino.storage.board_store import BoardStore


def _get(url: str):
    with urllib.request.urlopen(url, timeout=5) as response:
        return response.status, json.loads(response.read())


def test_board_detail_exposes_traceable_review_evidence(tmp_path):
    config = Path(__file__).resolve().parents[1] / "config" / "aladdino.example.json"
    app = AladdinoControlApp(tmp_path / "dev038.db", config_path=str(config))
    server = create_http_server(app, host="127.0.0.1", port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    store = BoardStore(tmp_path / "board.db")
    try:
        opinion = Opinion(
            opinion_id="op-review-1", schema_version="1.0.0",
            deliberation_id="del-review-1", analyst_id="analyst-1",
            analyst_role="ANALYST", subject="pilot review", stance=Stance.LONG,
            conviction=Conviction.MEDIUM, thesis="Thèse à examiner",
            forecast=Forecast(
                issues=(ForecastIssue("YES", 0.7), ForecastIssue("NO", 0.3)),
                horizon="7d", resolution_date="2027-01-01T00:00:00Z",
            ),
            key_claims=(KeyClaim("claim-1", "Affirmation vérifiable", "source://primary",
                                 EvidenceStatus.UNVERIFIED),),
            counter_evidence=(CounterEvidence("Signal contraire", "source://counter", "HIGH",
                                              EvidenceStatus.VERIFIED),),
            invalidation_conditions=(InvalidationCondition("Seuil invalidant", "0.2", "2027-01-01"),),
            risk_factors=(RiskFactor("liquidity", ChallengeSeverity.HIGH,
                                     "Liquidité insuffisante", "Réduire l'exposition"),),
        )
        store.add_opinion(opinion)
        store.add_challenge(
            Challenge(
                challenge_id="challenge-1", opinion_id="op-review-1",
                attack_family="CONFIRMATION_BIAS", severity=ChallengeSeverity.HIGH,
                justification="Hypothèse non falsifiée", evidence=("source://counter",),
                status="OPEN", reviewer="red-team-1", resolution=None,
            ),
            "del-review-1", opinion.created_at,
        )
        status, result = _get(f"http://127.0.0.1:{server.server_port}/api/deliberations/del-review-1")
        assert status == 200
        assert result["opinion_count"] == 1
        assert result["challenge_count"] == 1
        opinion_payload = result["opinions"][0]
        assert opinion_payload["key_claims"][0]["claim_id"] == "claim-1"
        assert opinion_payload["counter_evidence"][0]["text"] == "Signal contraire"
        assert opinion_payload["risk_factors"][0]["severity"] == "HIGH"
        assert opinion_payload["invalidation_conditions"][0]["description"] == "Seuil invalidant"
        assert result["challenges"][0]["reviewer"] == "red-team-1"
        assert result["review_traceability"]["red_team"]["records"] == 1
        assert result["review_traceability"]["fact_checker"]["fact_check_records_persisted"] is True
        assert result["review_traceability"]["fact_checker"]["fact_check_records"] == 0
        assert result["fact_checks"] == []
        assert result["review_traceability"]["risk_officer"]["risk_review_records_persisted"] is True
        assert result["review_traceability"]["risk_officer"]["risk_review_records"] == 0
        assert result["risk_reviews"] == []
    finally:
        store.close()
        server.shutdown()
        server.server_close()
        app.close()


def test_board_review_evidence_round_trips_through_store(tmp_path):
    store = BoardStore(tmp_path / "board.db")
    try:
        opinion = Opinion(
            opinion_id="op-roundtrip", schema_version="1.0.0",
            deliberation_id="del-roundtrip", analyst_id="analyst-2",
            analyst_role="ANALYST", subject="roundtrip", stance=Stance.LONG,
            conviction=Conviction.MEDIUM, thesis="test",
            forecast=Forecast(
                issues=(ForecastIssue("YES", 0.6), ForecastIssue("NO", 0.4)),
                horizon="7d", resolution_date="2027-01-01T00:00:00Z",
            ),
            risk_factors=(RiskFactor("counterparty", ChallengeSeverity.CRITICAL,
                                     "Concentration", "Diversifier"),),
        )
        store.add_opinion(opinion)
        restored = store.list_opinions("del-roundtrip")[0]
        assert restored.risk_factors[0].severity is ChallengeSeverity.CRITICAL
        assert restored.risk_factors[0].mitigation == "Diversifier"
    finally:
        store.close()


def test_board_review_panels_are_read_only_and_render_untrusted_text():
    root = Path(__file__).resolve().parents[1] / "src" / "aladdino" / "ui" / "static"
    html = (root / "index.html").read_text(encoding="utf-8")
    script = (root / "app.js").read_text(encoding="utf-8")
    assert 'id="board-review-red-team"' in html
    assert 'id="board-review-fact-check"' in html
    assert 'id="board-review-risk"' in html
    assert "/api/deliberations/" in script
    assert "textContent" in script
    assert "innerHTML" not in script[script.index("/* --- DEV-038"):]


