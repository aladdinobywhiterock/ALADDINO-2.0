"""Tests DEV-020 — Board aveugle (runtime), Chair (synthese), endpoints."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from aladdino.api.server import AladdinoControlApp, create_http_server
from aladdino.domain.board import (
    BoardStatus,
    Challenge,
    ChallengeSeverity,
    Conviction,
    FactCheck,
    EvidenceStatus,
    Forecast,
    ForecastIssue,
    KeyClaim,
    Opinion,
    RiskFactor,
    RiskReview,
    Stance,
)
from aladdino.orchestration.board_runtime import (
    Phase,
    assert_submit_allowed,
    can_submit_opinion,
    is_blind_phase,
    visible_opinions_for,
)
from aladdino.orchestration.chair import build_synthesis


def _forecast(a=0.7, b=0.3):
    return Forecast(
        issues=(ForecastIssue("YES", a), ForecastIssue("NO", b)),
        horizon="7d",
        resolution_date="2027-01-01T00:00:00Z",
    )


def _opinion(analyst, stance=Stance.LONG, conf=None, delib="del-1", claims=()):
    return Opinion(
        opinion_id=f"op-{analyst}",
        schema_version="1.0.0",
        deliberation_id=delib,
        analyst_id=analyst,
        analyst_role="ANALYST",
        subject="market-x",
        stance=stance,
        conviction=Conviction.MEDIUM,
        thesis="t",
        forecast=None if stance is Stance.INSUFFICIENT_DATA else _forecast(),
        key_claims=tuple(claims),
        confidence=conf,
    )


# --- runtime aveugle ---

def test_is_blind_phase():
    assert is_blind_phase("OPEN")
    assert is_blind_phase("COLLECTING")
    assert not is_blind_phase("CLOSED")
    assert not is_blind_phase("AGGREGATED")


def test_visible_opinions_for_hides_during_open():
    ops = [_opinion("a1"), _opinion("a2"), _opinion("a3")]
    visible = visible_opinions_for("a1", "OPEN", ops)
    assert [o.analyst_id for o in visible] == ["a1"]


def test_visible_opinions_for_shows_all_after_close():
    ops = [_opinion("a1"), _opinion("a2"), _opinion("a3")]
    visible = visible_opinions_for("a1", "CLOSED", ops)
    assert len(visible) == 3


def test_can_submit_opinion():
    assert can_submit_opinion("OPEN")
    assert can_submit_opinion("COLLECTING")
    assert not can_submit_opinion("CLOSED")
    assert not can_submit_opinion("AGGREGATED")


def test_assert_submit_allowed_raises_after_close():
    assert_submit_allowed("OPEN")
    with pytest.raises(ValueError):
        assert_submit_allowed("CLOSED")


# --- Chair ---

def test_build_synthesis_validated():
    ops = [_opinion(f"a{i}") for i in range(3)]
    syn = build_synthesis("del-1", ops)
    assert syn.status is BoardStatus.SYNTHESIS_VALIDATED
    assert syn.source_opinion_ids == ("op-a0", "op-a1", "op-a2")
    assert syn.distribution["YES"] == pytest.approx(0.7)


def test_build_synthesis_with_fact_check_refuted_degrades():
    ops = [_opinion(f"a{i}") for i in range(3)]
    fc = FactCheck(
        fact_check_id="fc-1",
        claim_id="c1",
        status=EvidenceStatus.REFUTED,
        primary_source="src",
        accessed_at="2026-12-17T00:00:00Z",
        evidence_ref="ref",
    )
    syn = build_synthesis("del-1", ops, fact_checks=[fc])
    assert syn.status is BoardStatus.SYNTHESIS_WITH_RESERVATIONS
    assert syn.fact_check_summary.get("REFUTED") == 1


def test_build_synthesis_evidence_split():
    ops = [
        _opinion("a1", claims=[KeyClaim("c1", "x", "s", EvidenceStatus.VERIFIED)]),
        _opinion("a2", claims=[KeyClaim("c2", "y", "s", EvidenceStatus.UNVERIFIED)]),
        _opinion("a3"),
    ]
    syn = build_synthesis("del-1", ops)
    assert any("c1" in e for e in syn.convergent_evidence)
    assert any("c2" in e for e in syn.divergent_evidence)


def test_build_synthesis_risk_review_summary():
    ops = [_opinion(f"a{i}") for i in range(3)]
    rr = RiskReview(
        risk_review_id="rr-1",
        opinion_id="op-a1",
        factors=(RiskFactor("f", ChallengeSeverity.HIGH, "d"),),
        severity=ChallengeSeverity.HIGH,
        rule="R1",
    )
    syn = build_synthesis("del-1", ops, risk_reviews=[rr])
    assert syn.risk_review_summary.get("HIGH") == 1


def test_build_synthesis_uncertainties_noted():
    ops = [_opinion("a1", conf=None), _opinion("a2", conf=None), _opinion("a3", conf=None)]
    syn = build_synthesis("del-1", ops)
    assert any("confidence declaree" in u for u in syn.uncertainties)


def test_build_synthesis_dissent_record():
    ops = [_opinion("a1", Stance.LONG), _opinion("a2", Stance.SHORT), _opinion("a3", Stance.NEUTRAL)]
    syn = build_synthesis("del-1", ops)
    assert "a1:LONG" in syn.dissent_record
    assert "a2:SHORT" in syn.dissent_record
    assert "a3:NEUTRAL" not in syn.dissent_record


def test_build_synthesis_insufficient_marks_reservations():
    ops = [
        _opinion("a1"), _opinion("a2"), _opinion("a3"),
        _opinion("a4", Stance.INSUFFICIENT_DATA),
    ]
    syn = build_synthesis("del-1", ops)
    assert syn.status is BoardStatus.SYNTHESIS_WITH_RESERVATIONS
    assert any("INSUFFICIENT_DATA" in u for u in syn.uncertainties)


# --- HTTP ---

@pytest.fixture()
def server_url(tmp_path):
    cfg = Path(__file__).resolve().parents[1] / "config" / "aladdino.example.json"
    app = AladdinoControlApp(tmp_path / "ui_test.db", config_path=str(cfg))
    server = create_http_server(app, host="127.0.0.1", port=0)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()


def _post(url, payload=None):
    data = b"" if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def _get(url):
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def _seed_opinion(base_url, delib_id, analyst_id):
    payload = {
        "opinion_id": f"op-{analyst_id}-{delib_id}",
        "schema_version": "1.0.0",
        "deliberation_id": delib_id,
        "analyst_id": analyst_id,
        "analyst_role": "ANALYST",
        "subject": "market-x",
        "stance": "LONG",
        "conviction": "MEDIUM",
        "thesis": "t",
        "forecast": {"YES": 0.7, "NO": 0.3},
        "horizon": "7d",
        "resolution_date": "2027-01-01T00:00:00Z",
    }
    return _post(f"{base_url}/api/opinions", payload)


def test_api_blind_view_during_open(server_url):
    for aid in ("a1", "a2", "a3"):
        s, _ = _seed_opinion(server_url, "del-blind", aid)
        assert s == 201
    s, body = _get(f"{server_url}/api/deliberations/del-blind/for-analyst/a1")
    assert s == 200
    assert body["blind"] is True
    assert body["visible_count"] == 1
    assert body["opinions"][0]["analyst_id"] == "a1"


def test_api_close_makes_all_visible(server_url):
    for aid in ("a1", "a2", "a3"):
        _seed_opinion(server_url, "del-closed", aid)
    s, body = _post(f"{server_url}/api/deliberations/del-closed/close")
    assert s == 200
    assert body["status"] == "CLOSED"
    s, body = _get(f"{server_url}/api/deliberations/del-closed/for-analyst/a1")
    assert s == 200
    assert body["blind"] is False
    assert body["visible_count"] == 3


def test_api_synthesize(server_url):
    for aid in ("a1", "a2", "a3"):
        _seed_opinion(server_url, "del-syn", aid)
    _post(f"{server_url}/api/deliberations/del-syn/close")
    s, body = _post(f"{server_url}/api/deliberations/del-syn/synthesize")
    assert s == 200
    assert body["status"] == "SYNTHESIS_VALIDATED"
    assert body["distribution"]["YES"] == pytest.approx(0.7)
    assert len(body["source_opinion_ids"]) == 3


def test_api_opinion_rejected_after_close(server_url):
    _seed_opinion(server_url, "del-post-close", "a1")
    _post(f"{server_url}/api/deliberations/del-post-close/close")
    s, body = _seed_opinion(server_url, "del-post-close", "a2")
    assert s == 400
    assert "fermee" in body["error"].lower() or "interdite" in body["error"].lower()