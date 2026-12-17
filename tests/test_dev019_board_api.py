"""Tests DEV-019 — BoardStore + aggregation + endpoints /api/deliberations."""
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
    Forecast,
    ForecastIssue,
    Opinion,
    Stance,
)
from aladdino.orchestration.board_aggregation import aggregate_deliberation
from aladdino.storage.board_store import BoardStore


def _forecast(a=0.7, b=0.3):
    return Forecast(
        issues=(ForecastIssue("YES", a), ForecastIssue("NO", b)),
        horizon="7d",
        resolution_date="2027-01-01T00:00:00Z",
    )


def _opinion(analyst, stance=Stance.LONG, conf=None, delib="del-1"):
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
        confidence=conf,
    )


def test_board_store_roundtrip(tmp_path):
    store = BoardStore(tmp_path / "board.db")
    try:
        store.add_opinion(_opinion("a1"))
        store.add_opinion(_opinion("a2"))
        ops = store.list_opinions("del-1")
        assert [o.opinion_id for o in ops] == ["op-a1", "op-a2"]
        assert ops[0].stance is Stance.LONG
        assert ops[0].forecast is not None
        assert ops[0].forecast.probability_of("YES") == pytest.approx(0.7)
    finally:
        store.close()


def test_board_store_challenges(tmp_path):
    store = BoardStore(tmp_path / "board.db")
    try:
        store.add_opinion(_opinion("a1"))
        ch = Challenge(
            challenge_id="ch-1",
            opinion_id="op-a1",
            attack_family="BIAS",
            severity=ChallengeSeverity.HIGH,
            justification="j",
            status="OPEN",
        )
        store.add_challenge(ch, "del-1", "2026-12-17T00:00:00Z")
        out = store.list_challenges("del-1")
        assert len(out) == 1
        assert out[0].severity is ChallengeSeverity.HIGH
    finally:
        store.close()


def test_aggregate_validated_when_3_agree():
    ops = [_opinion(f"a{i}") for i in range(3)]
    syn = aggregate_deliberation("del-1", ops)
    assert syn.status is BoardStatus.SYNTHESIS_VALIDATED
    assert syn.distribution["YES"] == pytest.approx(0.7)
    assert syn.disagreement.total == 0.0


def test_aggregate_incomplete_when_quorum_missed():
    ops = [_opinion("a1"), _opinion("a2")]
    syn = aggregate_deliberation("del-1", ops)
    assert syn.status is BoardStatus.BOARD_INCOMPLETE
    assert any("Quorum" in n for n in syn.not_concluded)


def test_aggregate_blocked_when_disagreement_high():
    ops = [
        _opinion("a1", Stance.LONG, conf=0.9),
        _opinion("a2", Stance.SHORT, conf=0.0),
        _opinion("a3", Stance.SHORT, conf=0.0),
    ]
    syn = aggregate_deliberation("del-1", ops)
    assert syn.status is BoardStatus.BOARD_BLOCKED
    assert syn.disagreement.total >= 0.6


def test_aggregate_with_reservations_when_insufficient_present():
    ops = [
        _opinion("a1"),
        _opinion("a2"),
        _opinion("a3"),
        _opinion("a4", Stance.INSUFFICIENT_DATA),
    ]
    syn = aggregate_deliberation("del-1", ops)
    assert syn.status is BoardStatus.SYNTHESIS_WITH_RESERVATIONS
    assert syn.disagreement.insufficient_count == 1


# --- HTTP endpoints ---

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


def _post(url, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="POST"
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


def test_api_opinions_and_aggregate(server_url):
    payload = {
        "opinion_id": "op-a1",
        "schema_version": "1.0.0",
        "deliberation_id": "del-http",
        "analyst_id": "a1",
        "analyst_role": "ANALYST",
        "subject": "market-x",
        "stance": "LONG",
        "conviction": "MEDIUM",
        "thesis": "t",
        "forecast": {"YES": 0.7, "NO": 0.3},
        "horizon": "7d",
        "resolution_date": "2027-01-01T00:00:00Z",
    }
    s, body = _post(f"{server_url}/api/opinions", payload)
    assert s == 201
    assert body["opinion_id"] == "op-a1"

    for aid in ("a2", "a3"):
        p = dict(payload, opinion_id=f"op-{aid}", analyst_id=aid)
        s, _ = _post(f"{server_url}/api/opinions", p)
        assert s == 201

    s, body = _get(f"{server_url}/api/deliberations/del-http")
    assert s == 200
    assert body["opinion_count"] == 3
    assert body["synthesis"]["status"] == "SYNTHESIS_VALIDATED"

    s, body = _post(f"{server_url}/api/deliberations/aggregate", {"deliberation_id": "del-http"})
    assert s == 200
    assert body["status"] == "SYNTHESIS_VALIDATED"


def test_api_unknown_deliberation_404(server_url):
    s, body = _get(f"{server_url}/api/deliberations/does-not-exist")
    assert s == 404


def test_api_invalid_forecast_400(server_url):
    payload = {
        "opinion_id": "op-bad",
        "deliberation_id": "del-bad",
        "analyst_id": "a1",
        "subject": "s",
        "stance": "LONG",
        "conviction": "MEDIUM",
        "forecast": {"YES": 0.6, "NO": 0.3},
    }
    s, body = _post(f"{server_url}/api/opinions", payload)
    assert s == 400
    assert "sum" in body["error"].lower()