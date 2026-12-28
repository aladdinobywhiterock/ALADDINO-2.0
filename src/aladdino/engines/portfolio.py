"""DEV-023 — Analyse de portefeuille (roadmap §6.5).

VaR/CVaR historique, parametrique (normale) et Monte Carlo (seed deterministe),
plus stress tests par chocs additifs. Chaque fonction expose n_observations.
Aucune valeur n'est une prediction.
"""
from __future__ import annotations

import math
import random
import statistics
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence


def _sorted_returns(returns: Sequence[Decimal]) -> list[Decimal]:
    return sorted(returns)


@dataclass(frozen=True)
class VarResult:
    confidence: Decimal
    var: Decimal
    cvar: Decimal
    n_observations: int

    def to_dict(self) -> dict:
        return {
            "confidence": str(self.confidence),
            "var": str(self.var),
            "cvar": str(self.cvar),
            "n_observations": self.n_observations,
        }


def historical_var_cvar(
    returns: Sequence[Decimal], confidence: Decimal = Decimal("0.95"),
) -> VarResult:
    """VaR/CVaR historique sur une serie de rendements (positifs = gain, negatifs = perte).

    Retourne VaR et CVaR en POSITIF (perte attendue au seuil donne).
    """
    if not (Decimal(0) < confidence < Decimal(1)):
        raise ValueError("confidence doit etre dans (0, 1)")
    if not returns:
        return VarResult(confidence, Decimal(0), Decimal(0), 0)
    sorted_r = _sorted_returns(returns)
    alpha = Decimal(1) - confidence
    n = len(sorted_r)
    idx = int(alpha * Decimal(n))
    if idx >= n:
        idx = n - 1
    var = -sorted_r[idx]
    tail = sorted_r[: idx + 1]
    cvar = -(sum(tail) / Decimal(len(tail))) if tail else Decimal(0)
    return VarResult(
        confidence=confidence,
        var=max(var, Decimal(0)),
        cvar=max(cvar, Decimal(0)),
        n_observations=n,
    )


def _moments(returns: Sequence[Decimal]) -> tuple[float, float]:
    values = [float(v) for v in returns]
    mean = statistics.fmean(values)
    sigma = statistics.pstdev(values) if len(values) > 1 else 0.0
    return mean, sigma


def _to_decimal(value: float) -> Decimal:
    return Decimal(str(round(value, 6)))


def parametric_var_cvar(
    returns: Sequence[Decimal], confidence: Decimal = Decimal("0.95"),
) -> VarResult:
    """VaR/CVaR parametrique (loi normale, variance-covariance).

    Retourne VaR et CVaR en POSITIF (perte attendue au seuil donne).
    """
    if not (Decimal(0) < confidence < Decimal(1)):
        raise ValueError("confidence doit etre dans (0, 1)")
    if not returns:
        return VarResult(confidence, Decimal(0), Decimal(0), 0)
    mean, sigma = _moments(returns)
    alpha = 1.0 - float(confidence)
    z = statistics.NormalDist().inv_cdf(alpha)
    phi = math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
    var = -(mean + z * sigma)
    cvar = -mean + sigma * phi / alpha
    return VarResult(
        confidence=confidence,
        var=_to_decimal(max(var, 0.0)),
        cvar=_to_decimal(max(cvar, 0.0)),
        n_observations=len(returns),
    )


def monte_carlo_var_cvar(
    returns: Sequence[Decimal],
    confidence: Decimal = Decimal("0.95"),
    simulations: int = 1000,
    seed: int = 0,
) -> VarResult:
    """VaR/CVaR Monte Carlo (tirages normaux reproduits par `seed`).

    Retourne VaR et CVaR en POSITIF. `simulations` doit etre >= 1.
    """
    if not (Decimal(0) < confidence < Decimal(1)):
        raise ValueError("confidence doit etre dans (0, 1)")
    if simulations < 1:
        raise ValueError("simulations doit etre >= 1")
    if not returns:
        return VarResult(confidence, Decimal(0), Decimal(0), 0)
    mean, sigma = _moments(returns)
    rng = random.Random(seed)
    draws = [Decimal(str(rng.gauss(mean, sigma))) if sigma > 0 else Decimal(0)
             for _ in range(simulations)]
    result = historical_var_cvar(draws, confidence=confidence)
    return VarResult(
        confidence=confidence,
        var=result.var,
        cvar=result.cvar,
        n_observations=simulations,
    )


def stress_test(
    returns: Sequence[Decimal],
    shocks: dict[str, Decimal],
    confidence: Decimal = Decimal("0.95"),
) -> dict[str, VarResult]:
    """Stress tests parametres : choc additif applique a chaque rendement.

    Retourne, par scenario, le VaR/CVaR historique de la serie choquee.
    """
    if not (Decimal(0) < confidence < Decimal(1)):
        raise ValueError("confidence doit etre dans (0, 1)")
    out: dict[str, VarResult] = {}
    for name, shock in shocks.items():
        shocked = [r + shock for r in returns]
        result = historical_var_cvar(shocked, confidence=confidence)
        out[name] = VarResult(
            confidence=confidence,
            var=result.var,
            cvar=result.cvar,
            n_observations=len(returns),
        )
    return out


def max_drawdown(equity_curve: Sequence[Decimal]) -> Decimal:
    """Retourne le drawdown max en ratio [0,1]."""
    if len(equity_curve) < 2:
        return Decimal(0)
    peak = equity_curve[0]
    max_dd = Decimal(0)
    for v in equity_curve:
        if v > peak:
            peak = v
        if peak > 0:
            dd = (peak - v) / peak
            if dd > max_dd:
                max_dd = dd
    return max_dd


@dataclass(frozen=True)
class ConcentrationResult:
    top5: Decimal
    top10: Decimal
    top20: Decimal
    n_positions: int

    def to_dict(self) -> dict:
        return {
            "top5": str(self.top5),
            "top10": str(self.top10),
            "top20": str(self.top20),
            "n_positions": self.n_positions,
        }


def concentration(exposures: Sequence[Decimal]) -> ConcentrationResult:
    """Part du top N dans l'exposition totale (ratios [0,1])."""
    positive = [e for e in exposures if e > 0]
    if not positive:
        return ConcentrationResult(Decimal(0), Decimal(0), Decimal(0), 0)
    total = sum(positive)
    sorted_e = sorted(positive, reverse=True)

    def _top(n: int) -> Decimal:
        if total <= 0:
            return Decimal(0)
        return sum(sorted_e[:n]) / total

    return ConcentrationResult(
        top5=_top(5), top10=_top(10), top20=_top(20), n_positions=len(positive),
    )


def correlation_matrix(
    series: dict[str, Sequence[Decimal]],
) -> dict[tuple[str, str], Decimal]:
    """Correlation de Pearson par paires. Ne renvoie que les paires valides."""
    keys = list(series.keys())
    out: dict[tuple[str, str], Decimal] = {}
    for i in range(len(keys)):
        for j in range(i, len(keys)):
            a, b = keys[i], keys[j]
            sa, sb = series[a], series[b]
            n = min(len(sa), len(sb))
            if n < 2:
                continue
            xa = [float(v) for v in sa[:n]]
            xb = [float(v) for v in sb[:n]]
            mx = sum(xa) / n
            my = sum(xb) / n
            num = sum((x - mx) * (y - my) for x, y in zip(xa, xb))
            dx = sum((x - mx) ** 2 for x in xa) ** 0.5
            dy = sum((y - my) ** 2 for y in xb) ** 0.5
            if dx == 0 or dy == 0:
                continue
            out[(a, b)] = Decimal(str(round(num / (dx * dy), 6)))
            if i != j:
                out[(b, a)] = out[(a, b)]
    return out