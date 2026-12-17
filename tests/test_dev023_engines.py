"""Tests DEV-023 — moteurs quant : scoring, portefeuille, backtest."""
from __future__ import annotations

from decimal import Decimal

import pytest

from aladdino.engines.backtest import (
    BacktestConfig,
    buy_and_hold_baseline,
    walk_forward,
)
from aladdino.engines.portfolio import (
    concentration,
    correlation_matrix,
    historical_var_cvar,
    max_drawdown,
)
from aladdino.engines.scoring import (
    ClusterInputs,
    MIN_OBSERVATIONS,
    RiskInputs,
    ScoreStatus,
    TimingInputs,
    TraderInputs,
    score_cluster,
    score_risk,
    score_timing,
    score_trader,
)


# --- trader score ---

def test_trader_score_insufficient_data():
    r = score_trader(TraderInputs(
        n_resolved=5, n_wins=3, total_pnl=Decimal("100"),
        total_staked=Decimal("1000"),
    ))
    assert r.status is ScoreStatus.INSUFFICIENT_DATA
    assert r.value == Decimal(0)
    assert r.n_observations == 5
    assert "n_resolved" in r.notes[0]


def test_trader_score_ok():
    r = score_trader(TraderInputs(
        n_resolved=50, n_wins=30, total_pnl=Decimal("200"),
        total_staked=Decimal("1000"),
        equity_curve=tuple(Decimal(1) + Decimal(i) / Decimal(100) for i in range(50)),
    ))
    assert r.status is ScoreStatus.OK
    assert r.n_observations == 50
    assert Decimal(0) <= r.value <= Decimal(1)
    assert "edge_normalise" in r.components


def test_trader_score_exposes_n_observations():
    r = score_trader(TraderInputs(
        n_resolved=100, n_wins=60, total_pnl=Decimal("300"),
        total_staked=Decimal("1000"),
    ))
    assert r.n_observations == 100


def test_trader_score_winrate_one_dominates():
    high = score_trader(TraderInputs(
        n_resolved=100, n_wins=90, total_pnl=Decimal("500"),
        total_staked=Decimal("1000"),
    ))
    low = score_trader(TraderInputs(
        n_resolved=100, n_wins=40, total_pnl=Decimal("100"),
        total_staked=Decimal("1000"),
    ))
    assert high.value > low.value


def test_trader_score_no_fraud_claim():
    r = score_trader(TraderInputs(
        n_resolved=50, n_wins=40, total_pnl=Decimal("200"),
        total_staked=Decimal("1000"),
    ))
    assert any("preuve" in n.lower() for n in r.notes)


# --- cluster score ---

def test_cluster_score_too_small():
    r = score_cluster(ClusterInputs(
        n_wallets=2, n_edges=1, avg_time_delta_minutes=Decimal(5),
        position_similarity=Decimal("0.8"), common_flow_ratio=Decimal("0.5"),
        aggregate_pnl=Decimal("0.2"), pattern_repetition=Decimal("0.3"),
    ))
    assert r.status is ScoreStatus.INSUFFICIENT_DATA
    assert r.value == Decimal(0)


def test_cluster_score_ok():
    r = score_cluster(ClusterInputs(
        n_wallets=10, n_edges=20, avg_time_delta_minutes=Decimal(10),
        position_similarity=Decimal("0.7"), common_flow_ratio=Decimal("0.6"),
        aggregate_pnl=Decimal("0.5"), pattern_repetition=Decimal("0.4"),
    ))
    assert r.status is ScoreStatus.OK
    assert r.n_observations == 10
    assert Decimal(0) <= r.value <= Decimal(1)
    assert "hypothese" in " ".join(r.notes).lower()


def test_cluster_density_capped():
    inp = ClusterInputs(
        n_wallets=5, n_edges=100, avg_time_delta_minutes=Decimal(0),
        position_similarity=Decimal(1), common_flow_ratio=Decimal(1),
        aggregate_pnl=Decimal(1), pattern_repetition=Decimal(1),
    )
    assert inp.density() == Decimal(1)


def test_cluster_high_similarity_higher_score():
    hi = score_cluster(ClusterInputs(
        n_wallets=10, n_edges=10, avg_time_delta_minutes=Decimal(5),
        position_similarity=Decimal("0.9"), common_flow_ratio=Decimal("0.8"),
        aggregate_pnl=Decimal("0.5"), pattern_repetition=Decimal("0.5"),
    ))
    lo = score_cluster(ClusterInputs(
        n_wallets=10, n_edges=10, avg_time_delta_minutes=Decimal(5),
        position_similarity=Decimal("0.1"), common_flow_ratio=Decimal("0.2"),
        aggregate_pnl=Decimal("0.5"), pattern_repetition=Decimal("0.1"),
    ))
    assert hi.value > lo.value


# --- timing score ---

def test_timing_insufficient():
    r = score_timing(TimingInputs(
        n_events=5, n_pre_announce_trades=4, base_rate=Decimal("0.1"),
        minutes_before_announce=(Decimal(5),),
    ))
    assert r.status is ScoreStatus.INSUFFICIENT_DATA


def test_timing_ok_exposes_base_rate():
    r = score_timing(TimingInputs(
        n_events=50, n_pre_announce_trades=20, base_rate=Decimal("0.1"),
        minutes_before_announce=tuple(Decimal(5) for _ in range(20)),
    ))
    assert r.status is ScoreStatus.OK
    assert r.components["base_rate"] == Decimal("0.1")
    assert r.components["observed_rate"] > r.components["base_rate"]


# --- risk score ---

def test_risk_score_validation_bounds():
    with pytest.raises(ValueError):
        RiskInputs(
            concentration=Decimal("1.5"), liquidity_score=Decimal("0.5"),
            volatility=Decimal("0.3"), correlation_avg=Decimal("0.3"),
            drawdown_observed=Decimal("0.2"),
        )


def test_risk_score_high_exposure_higher():
    hi = score_risk(RiskInputs(
        concentration=Decimal("0.9"), liquidity_score=Decimal("0.1"),
        volatility=Decimal("0.9"), correlation_avg=Decimal("0.8"),
        drawdown_observed=Decimal("0.5"),
    ), n_observations=50)
    lo = score_risk(RiskInputs(
        concentration=Decimal("0.1"), liquidity_score=Decimal("0.9"),
        volatility=Decimal("0.1"), correlation_avg=Decimal("0.1"),
        drawdown_observed=Decimal("0.05"),
    ), n_observations=50)
    assert hi.value > lo.value


def test_risk_score_status_by_n_observations():
    r = score_risk(RiskInputs(
        concentration=Decimal("0.5"), liquidity_score=Decimal("0.5"),
        volatility=Decimal("0.5"), correlation_avg=Decimal("0.5"),
        drawdown_observed=Decimal("0.1"),
    ), n_observations=5)
    assert r.status is ScoreStatus.INSUFFICIENT_DATA


# --- portfolio ---

def test_var_cvar_basic():
    returns = [Decimal("-0.10"), Decimal("-0.05"), Decimal("0.02"),
               Decimal("0.03"), Decimal("0.01")]
    r = historical_var_cvar(returns, confidence=Decimal("0.95"))
    assert r.n_observations == 5
    assert r.var >= 0
    assert r.cvar >= r.var


def test_var_cvar_empty():
    r = historical_var_cvar([], confidence=Decimal("0.95"))
    assert r.n_observations == 0
    assert r.var == 0 and r.cvar == 0


def test_var_cvar_invalid_confidence():
    with pytest.raises(ValueError):
        historical_var_cvar([Decimal("0.1")], confidence=Decimal("1.5"))


def test_max_drawdown_simple():
    curve = [Decimal("1.0"), Decimal("1.1"), Decimal("0.9"),
             Decimal("1.0"), Decimal("1.2")]
    dd = max_drawdown(curve)
    # peak 1.1 -> 0.9 = 18.18 %
    assert Decimal("0.18") < dd < Decimal("0.19")


def test_max_drawdown_empty():
    assert max_drawdown([]) == Decimal(0)


def test_concentration_top5():
    exposures = [Decimal(100 - i) for i in range(20)]
    r = concentration(exposures)
    assert r.n_positions == 20
    assert Decimal("0.25") < r.top5 < Decimal("0.35")


def test_concentration_empty():
    r = concentration([])
    assert r.n_positions == 0
    assert r.top5 == 0


def test_correlation_matrix_shape():
    s = {
        "a": [Decimal(1), Decimal(2), Decimal(3)],
        "b": [Decimal(2), Decimal(4), Decimal(6)],
    }
    m = correlation_matrix(s)
    assert ("a", "b") in m
    assert ("b", "a") in m
    assert Decimal("0.99") < m[("a", "b")] <= Decimal("1")


# --- backtest ---

def test_walk_forward_basic():
    # signal naif : toujours LONG
    returns = [Decimal("0.01") for _ in range(50)]
    def signal(window):
        return Decimal(1)
    r = walk_forward(
        returns, signal, BacktestConfig(window=10, fee=Decimal(0), slippage=Decimal(0)),
    )
    assert r.n_trades == 40
    assert r.total_return > 0


def test_walk_forward_no_lookahead():
    # signal qui ne depend que de la window ; verifions qu'il n'utilise pas le futur
    seen_lengths = []
    def signal(window):
        seen_lengths.append(len(window))
        return Decimal(1)
    returns = [Decimal("0.01") for _ in range(15)]
    walk_forward(
        returns, signal,
        BacktestConfig(window=5, fee=Decimal(0), slippage=Decimal(0)),
    )
    # au temps t, la window ne contient que les rendements < t
    assert seen_lengths == list(range(5, 15))


def test_walk_forward_fees_reduce_return():
    returns = [Decimal("0.01") for _ in range(20)]
    def signal(window):
        return Decimal(1)
    no_fee = walk_forward(
        returns, signal,
        BacktestConfig(window=10, fee=Decimal(0), slippage=Decimal(0)),
    )
    with_fee = walk_forward(
        returns, signal,
        BacktestConfig(window=10, fee=Decimal("0.01"), slippage=Decimal("0.005")),
    )
    assert no_fee.total_return > with_fee.total_return


def test_walk_forward_zero_signal_no_trades():
    returns = [Decimal("0.01") for _ in range(20)]
    def signal(window):
        return Decimal(0)
    r = walk_forward(returns, signal, BacktestConfig(window=5))
    assert r.n_trades == 0


def test_walk_forward_window_too_big():
    returns = [Decimal("0.01") for _ in range(5)]
    def signal(window):
        return Decimal(1)
    r = walk_forward(returns, signal, BacktestConfig(window=10))
    assert r.n_trades == 0


def test_buy_and_hold_baseline():
    returns = [Decimal("0.01")] * 10
    r = buy_and_hold_baseline(returns, fee=Decimal(0))
    assert r.n_trades == 10
    assert r.total_return > 0


def test_buy_and_hold_empty():
    r = buy_and_hold_baseline([])
    assert r.n_trades == 0