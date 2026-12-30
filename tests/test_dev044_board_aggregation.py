"""DEV-044 — integrity regression tests for Board aggregation."""
from __future__ import annotations

import pytest

from aladdino.domain.board import Challenge, ChallengeSeverity, Conviction, Forecast, ForecastIssue, Opinion, Stance
from aladdino.orchestration.board_aggregation import aggregate_deliberation


def _forecast(labels=("YES", "NO")):
    probability = 1 / len(labels)
    return Forecast(
        issues=tuple(ForecastIssue(label, probability) for label in labels),
        horizon="7d",
        resolution_date="2027-01-01T00:00:00Z",
    )


def _opinion(analyst, *, deliberation="del-1", labels=("YES", "NO")):
    return Opinion(
        opinion_id=f"op-{analyst}",
        schema_version="1.0.0",
        deliberation_id=deliberation,
        analyst_id=analyst,
        analyst_role="ANALYST",
        subject="market-x",
        stance=Stance.LONG,
        conviction=Conviction.MEDIUM,
        thesis="test",
        forecast=_forecast(labels),
    )


def test_duplicate_analyst_cannot_inflate_quorum():
    with pytest.raises(ValueError, match="duplicate analyst_id"):
        aggregate_deliberation("del-1", [_opinion("a1"), _opinion("a1"), _opinion("a1")])


def test_opinion_from_another_deliberation_is_rejected():
    with pytest.raises(ValueError, match="different deliberation"):
        aggregate_deliberation("del-1", [_opinion("a1"), _opinion("a2", deliberation="del-2")])


def test_forecast_outcome_spaces_must_match():
    with pytest.raises(ValueError, match="same outcome labels"):
        aggregate_deliberation("del-1", [_opinion("a1"), _opinion("a2", labels=("UP", "DOWN"))])


def test_challenge_generator_is_preserved_in_synthesis():
    challenge = Challenge(
        challenge_id="challenge-1",
        opinion_id="op-a1",
        attack_family="BIAS",
        severity=ChallengeSeverity.HIGH,
        justification="Unresolved challenge",
        status="OPEN",
    )
    synthesis = aggregate_deliberation(
        "del-1", [_opinion("a1"), _opinion("a2"), _opinion("a3")],
        (item for item in [challenge]),
    )
    assert synthesis.open_challenges == ("challenge-1",)
    assert synthesis.disagreement.challenge_severity == pytest.approx(0.75)


@pytest.mark.parametrize("min_analysts,quorum", [(0, 3), (3, 0), (-1, 2)])
def test_invalid_quorum_configuration_is_rejected(min_analysts, quorum):
    with pytest.raises(ValueError, match="must be >= 1"):
        aggregate_deliberation("del-1", [], min_analysts=min_analysts, quorum=quorum)


def test_aggregated_probabilities_remain_normalized():
    synthesis = aggregate_deliberation(
        "del-1", [_opinion("a1"), _opinion("a2"), _opinion("a3")]
    )
    assert sum(synthesis.distribution.values()) == pytest.approx(1.0)
