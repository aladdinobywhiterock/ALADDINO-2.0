"""DEV-023 — Backtest walk-forward (roadmap §6.6).

Aucune donnee future n'entre dans une prediction passee. Frais et slippage
parametrables. Une baseline est toujours requise pour comparaison.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Callable, Sequence

SignalFn = Callable[[Sequence[Decimal]], Decimal]
"""Fonction de prediction : recoit l'historique (fenetre) et renvoie une position [-1, 1]."""


@dataclass(frozen=True)
class BacktestConfig:
    window: int = 20
    fee: Decimal = Decimal("0.001")
    slippage: Decimal = Decimal("0.0005")


@dataclass(frozen=True)
class BacktestResult:
    n_trades: int
    total_return: Decimal
    sharpe: Decimal
    max_drawdown: Decimal
    win_rate: Decimal

    def to_dict(self) -> dict:
        return {
            "n_trades": self.n_trades,
            "total_return": str(self.total_return),
            "sharpe": str(self.sharpe),
            "max_drawdown": str(self.max_drawdown),
            "win_rate": str(self.win_rate),
        }


def walk_forward(
    returns: Sequence[Decimal],
    signal: SignalFn,
    config: BacktestConfig,
) -> BacktestResult:
    """Backtest walk-forward : la position t est calculee avec les rendements < t.

    Rendements en POSITIF = gain. Aucune donnee de la periode [t, N] n'entre
    dans le signal au temps t.
    """
    if config.window < 1:
        raise ValueError("window doit etre >= 1")
    n = len(returns)
    if n <= config.window:
        return BacktestResult(0, Decimal(0), Decimal(0), Decimal(0), Decimal(0))

    equity = [Decimal(1)]
    wins = 0
    trades = 0

    for t in range(config.window, n):
        window_data = returns[:t]
        position = signal(window_data)
        if position == 0:
            continue
        gross = position * returns[t]
        cost = (abs(position) * (config.fee + config.slippage))
        net = gross - cost
        equity.append(equity[-1] * (Decimal(1) + net))
        trades += 1
        if net > 0:
            wins += 1

    if trades == 0:
        return BacktestResult(0, Decimal(0), Decimal(0), Decimal(0), Decimal(0))

    total_return = equity[-1] - Decimal(1)

    # Sharpe approx : moyenne / ecart-type des rendements par trade
    per_trade: list[Decimal] = []
    for i in range(1, len(equity)):
        prev = equity[i - 1]
        if prev != 0:
            per_trade.append((equity[i] - prev) / prev)
    if len(per_trade) < 2:
        sharpe = Decimal(0)
    else:
        mean = sum(per_trade) / Decimal(len(per_trade))
        var = sum((x - mean) ** 2 for x in per_trade) / Decimal(len(per_trade))
        std = var.sqrt() if var > 0 else Decimal(0)
        sharpe = (mean / std) if std > 0 else Decimal(0)

    # drawdown
    peak = equity[0]
    max_dd = Decimal(0)
    for v in equity:
        if v > peak:
            peak = v
        if peak > 0:
            dd = (peak - v) / peak
            if dd > max_dd:
                max_dd = dd

    return BacktestResult(
        n_trades=trades,
        total_return=total_return,
        sharpe=sharpe,
        max_drawdown=max_dd,
        win_rate=Decimal(wins) / Decimal(trades),
    )


def buy_and_hold_baseline(
    returns: Sequence[Decimal], fee: Decimal = Decimal("0.001"),
) -> BacktestResult:
    """Baseline naive : position = +1 sur toute la periode."""
    if not returns:
        return BacktestResult(0, Decimal(0), Decimal(0), Decimal(0), Decimal(0))
    total = Decimal(1)
    for r in returns:
        total *= (Decimal(1) + r - fee)
    return BacktestResult(
        n_trades=len(returns),
        total_return=total - Decimal(1),
        sharpe=Decimal(0),
        max_drawdown=Decimal(0),
        win_rate=Decimal(0),
    )