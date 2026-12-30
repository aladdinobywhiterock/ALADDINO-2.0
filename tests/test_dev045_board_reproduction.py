"""DEV-045 — Reproduction déterministe d'une délibération archivée."""
from __future__ import annotations

from aladdino.domain.board import (
    Challenge,
    ChallengeSeverity,
    Conviction,
    Forecast,
    ForecastIssue,
    KeyClaim,
    Opinion,
    Stance,
)
from aladdino.orchestration.board_reproduction import (
    STATUS_MISMATCH,
    STATUS_NO_DATA,
    STATUS_NOT_PERSISTED,
    STATUS_REPRODUCED,
    reproduce_deliberation,
)
from aladdino.orchestration.chair import build_synthesis
from aladdino.storage.board_store import BoardStore


def _forecast():
    return Forecast(
        issues=(ForecastIssue("YES", 0.7), ForecastIssue("NO", 0.3)),
        horizon="7d",
        resolution_date="2027-01-01T00:00:00Z",
    )


def _opinion(analyst: str) -> Opinion:
    return Opinion(
        opinion_id=f"op-{analyst}",
        schema_version="1.0.0",
        deliberation_id="del-1",
        analyst_id=analyst,
        analyst_role="ANALYST",
        subject="market-x",
        stance=Stance.LONG,
        conviction=Conviction.MEDIUM,
        thesis="t",
        forecast=_forecast(),
        key_claims=(KeyClaim("c1", "claim", "source"),),
    )


def _persisted_store(tmp_path) -> BoardStore:
    store = BoardStore(tmp_path / "board.db")
    for analyst in ("a1", "a2", "a3"):
        store.add_opinion(_opinion(analyst))
    challenge = Challenge(
        challenge_id="ch-1",
        opinion_id="op-a1",
        attack_family="BIAS",
        severity=ChallengeSeverity.HIGH,
        justification="j",
    )
    store.add_challenge(challenge, "del-1", "2026-12-30T00:00:00Z")
    synthesis = build_synthesis(
        "del-1",
        store.list_opinions("del-1"),
        store.list_challenges("del-1"),
    )
    store.save_synthesis(synthesis, "2026-12-30T00:00:00Z")
    return store


def test_reproduce_matches_persisted_synthesis(tmp_path):
    store = _persisted_store(tmp_path)
    try:
        result = reproduce_deliberation(store, "del-1")
        assert result.status == STATUS_REPRODUCED
        assert result.differences == ()
        assert result.matched_synthesis_id
        assert result.input_hash.startswith("sha256:")
        assert result.synthesis_hash.startswith("sha256:")
    finally:
        store.close()


def test_reproduction_is_deterministic(tmp_path):
    store = _persisted_store(tmp_path)
    try:
        first = reproduce_deliberation(store, "del-1")
        second = reproduce_deliberation(store, "del-1")
        assert first.input_hash == second.input_hash
        assert first.synthesis_hash == second.synthesis_hash
        assert first.status == second.status == STATUS_REPRODUCED
    finally:
        store.close()


def test_unknown_deliberation_is_no_data(tmp_path):
    store = BoardStore(tmp_path / "board.db")
    try:
        result = reproduce_deliberation(store, "del-missing")
        assert result.status == STATUS_NO_DATA
        assert result.synthesis_hash == ""
        assert result.matched_synthesis_id is None
    finally:
        store.close()


def test_opinions_without_persisted_synthesis_are_not_persisted(tmp_path):
    store = BoardStore(tmp_path / "board.db")
    try:
        store.add_opinion(_opinion("a1"))
        result = reproduce_deliberation(store, "del-1")
        assert result.status == STATUS_NOT_PERSISTED
        assert result.synthesis_hash.startswith("sha256:")
    finally:
        store.close()


def test_tampered_synthesis_is_reported_as_mismatch(tmp_path):
    store = _persisted_store(tmp_path)
    try:
        store._conn.execute(
            "UPDATE syntheses SET payload_json = replace(payload_json, "
            "'\"status\": \"SYNTHESIS_VALIDATED\"', '\"status\": \"BOARD_BLOCKED\"')"
        )
        store._conn.commit()
        result = reproduce_deliberation(store, "del-1")
        assert result.status == STATUS_MISMATCH
        assert "status" in result.differences
    finally:
        store.close()


def test_reproduction_exposes_deterministic_view(tmp_path):
    store = _persisted_store(tmp_path)
    try:
        stored = store.list_syntheses("del-1")[-1]
        result = reproduce_deliberation(store, "del-1")
        assert result.deliberation_id == "del-1"
        assert stored["deliberation_id"] == "del-1"
        assert stored["distribution"] == {"YES": 0.7, "NO": 0.3}
    finally:
        store.close()
