"""DEV-044 — integrity regression tests for Board aggregation."""
from __future__ import annotations

import pytest

from aladdino.domain.board import Challenge, ChallengeSeverity, Conviction, Forecast, ForecastIssue, Opinion, Stance
from aladdino.orchestration.board_aggregation import aggregate_deliberation, select_active_opinions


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


def test_revision_chain_uses_only_latest_opinion_for_quorum_and_synthesis():
    first = _opinion("a1")
    revised = _opinion("a1")
    revised.opinion_id = "op-a1-v2"
    revised.supersedes_opinion_id = first.opinion_id
    peer_one, peer_two = _opinion("a2"), _opinion("a3")

    active = select_active_opinions([first, peer_one, revised, peer_two])
    assert [item.opinion_id for item in active] == [
        "op-a1-v2", "op-a2", "op-a3"
    ]
    synthesis = aggregate_deliberation(
        "del-1", [first, peer_one, revised, peer_two]
    )
    assert synthesis.source_opinion_ids == ("op-a1-v2", "op-a2", "op-a3")


def test_revision_requires_existing_parent_from_same_analyst():
    revised = _opinion("a2")
    revised.supersedes_opinion_id = "missing"
    with pytest.raises(ValueError, match="does not exist"):
        select_active_opinions([revised])


def test_revision_cannot_branch():
    first = _opinion("a1")
    left, right = _opinion("a1"), _opinion("a1")
    left.opinion_id, right.opinion_id = "left", "right"
    left.supersedes_opinion_id = first.opinion_id
    right.supersedes_opinion_id = first.opinion_id
    with pytest.raises(ValueError, match="branches"):
        select_active_opinions([first, left, right])


def test_revision_cannot_cross_analyst_identity():
    first = _opinion("a1")
    revised = _opinion("a2")
    revised.supersedes_opinion_id = first.opinion_id
    with pytest.raises(ValueError, match="same analyst"):
        select_active_opinions([first, revised])


def test_independent_roots_for_same_analyst_are_rejected():
    first, second = _opinion("a1"), _opinion("a1")
    second.opinion_id = "op-a1-independent"
    with pytest.raises(ValueError, match="multiple active opinion chains"):
        select_active_opinions([first, second])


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


def test_revision_cycle_is_rejected():
    first, second = _opinion("a1"), _opinion("a1")
    first.opinion_id, second.opinion_id = "cycle-a", "cycle-b"
    first.supersedes_opinion_id = second.opinion_id
    second.supersedes_opinion_id = first.opinion_id
    with pytest.raises(ValueError, match="cycle detected"):
        select_active_opinions([first, second])
