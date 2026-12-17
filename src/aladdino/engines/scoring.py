"""DEV-023 — Scoring quantitatif (roadmap §6.2–6.4).

ATTENTION : toutes les formules sont des HYPOTHESES a calibrer.
Aucun score n'est une preuve de fraude, d'initie ou de causalite.
Tout score expose n_observations (taille d'echantillon) ; sous MIN_OBSERVATIONS
le score est marque INSUFFICIENT.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Iterable


class ScoreStatus(str, Enum):
    OK = "OK"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"
    INVALID = "INVALID"


MIN_OBSERVATIONS = 10


def _clamp01(x: Decimal) -> Decimal:
    if x < 0:
        return Decimal(0)
    if x > 1:
        return Decimal(1)
    return x


@dataclass(frozen=True)
class TraderInputs:
    n_resolved: int
    n_wins: int
    total_pnl: Decimal
    total_staked: Decimal
    equity_curve: tuple[Decimal, ...] = ()

    def winrate(self) -> Decimal:
        if self.n_resolved <= 0:
            return Decimal(0)
        return Decimal(self.n_wins) / Decimal(self.n_resolved)

    def roi(self) -> Decimal:
        if self.total_staked <= 0:
            return Decimal(0)
        return self.total_pnl / self.total_staked


@dataclass(frozen=True)
class ScoreResult:
    name: str
    value: Decimal
    status: ScoreStatus
    n_observations: int
    components: dict[str, Decimal]
    notes: tuple[str, ...] = ()

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "value": str(self.value),
            "status": self.status.value,
            "n_observations": self.n_observations,
            "components": {k: str(v) for k, v in self.components.items()},
            "notes": list(self.notes),
        }


def _stability(equity_curve: tuple[Decimal, ...]) -> Decimal:
    """1 - max_drawdown_ratio ; entre 0 et 1."""
    if len(equity_curve) < 2:
        return Decimal(0)
    peak = equity_curve[0]
    max_dd = Decimal(0)
    for value in equity_curve:
        if value > peak:
            peak = value
        if peak > 0:
            dd = (peak - value) / peak
            if dd > max_dd:
                max_dd = dd
    return _clamp01(Decimal(1) - max_dd)


def score_trader(inp: TraderInputs) -> ScoreResult:
    """Formule §6.2 — hypothese, non validee.

    score_trader = 0.30 * edge_normalise
                 + 0.25 * roi_normalise
                 + 0.20 * pnl_normalise
                 + 0.15 * stabilite
                 + 0.10 * qualite_echantillon
    """
    if inp.n_resolved < MIN_OBSERVATIONS:
        return ScoreResult(
            name="trader",
            value=Decimal(0),
            status=ScoreStatus.INSUFFICIENT_DATA,
            n_observations=inp.n_resolved,
            components={},
            notes=(f"n_resolved={inp.n_resolved} < {MIN_OBSERVATIONS}",),
        )

    winrate = inp.winrate()
    # edge_normalise : ecart du winrate vs 0.5, ramene sur [0,1]
    edge_norm = _clamp01((winrate - Decimal("0.5")) * 2)
    # roi_normalise : ROI borne a +/- 100 %
    roi_norm = _clamp01((inp.roi() + Decimal(1)) / Decimal(2))
    # pnl_normalise : PnL / staked borne
    pnl_norm = _clamp01((inp.total_pnl / inp.total_staked + Decimal(1)) / Decimal(2)) if inp.total_staked > 0 else Decimal(0)
    stability = _stability(inp.equity_curve) if inp.equity_curve else Decimal("0.5")
    # qualite_echantillon : saturation a 100 observations
    quality = _clamp01(Decimal(inp.n_resolved) / Decimal(100))

    total = (
        Decimal("0.30") * edge_norm
        + Decimal("0.25") * roi_norm
        + Decimal("0.20") * pnl_norm
        + Decimal("0.15") * stability
        + Decimal("0.10") * quality
    )
    return ScoreResult(
        name="trader",
        value=_clamp01(total),
        status=ScoreStatus.OK,
        n_observations=inp.n_resolved,
        components={
            "edge_normalise": edge_norm,
            "roi_normalise": roi_norm,
            "pnl_normalise": pnl_norm,
            "stabilite": stability,
            "qualite_echantillon": quality,
        },
        notes=("hypothese a calibrer, pas une preuve",),
    )


@dataclass(frozen=True)
class ClusterInputs:
    n_wallets: int
    n_edges: int
    avg_time_delta_minutes: Decimal
    position_similarity: Decimal
    common_flow_ratio: Decimal
    aggregate_pnl: Decimal
    pattern_repetition: Decimal

    def density(self) -> Decimal:
        if self.n_wallets < 2:
            return Decimal(0)
        max_edges = self.n_wallets * (self.n_wallets - 1) / 2
        if max_edges <= 0:
            return Decimal(0)
        return _clamp01(Decimal(self.n_edges) / Decimal(max_edges))


def score_cluster(inp: ClusterInputs) -> ScoreResult:
    """Formule §6.3 — hypothese, non validee. Sortie HYPOTHESIS, jamais accusation."""
    if inp.n_wallets < 3:
        return ScoreResult(
            name="cluster",
            value=Decimal(0),
            status=ScoreStatus.INSUFFICIENT_DATA,
            n_observations=inp.n_wallets,
            components={},
            notes=("cluster < 3 wallets : signal non significatif",),
        )

    density = inp.density()
    # proximite temporelle : decroit avec delta ; 60 min = 0.5, 5 min = ~0.92
    td = max(inp.avg_time_delta_minutes, Decimal(0))
    temporal = _clamp01(Decimal(1) / (Decimal(1) + td / Decimal(60)))

    total = (
        Decimal("0.25") * density
        + Decimal("0.20") * temporal
        + Decimal("0.20") * _clamp01(inp.position_similarity)
        + Decimal("0.15") * _clamp01(inp.common_flow_ratio)
        + Decimal("0.10") * _clamp01((inp.aggregate_pnl + Decimal(1)) / Decimal(2))
        + Decimal("0.10") * _clamp01(inp.pattern_repetition)
    )
    return ScoreResult(
        name="cluster",
        value=_clamp01(total),
        status=ScoreStatus.OK,
        n_observations=inp.n_wallets,
        components={
            "densite_des_liens": density,
            "proximite_temporelle": temporal,
            "similarite_des_positions": _clamp01(inp.position_similarity),
            "flux_communs": _clamp01(inp.common_flow_ratio),
            "rentabilite_agregee": _clamp01((inp.aggregate_pnl + Decimal(1)) / Decimal(2)),
            "repetition_du_schema": _clamp01(inp.pattern_repetition),
        },
        notes=("hypothese, pas preuve d'identite ni de fraude",),
    )


@dataclass(frozen=True)
class TimingInputs:
    n_events: int
    n_pre_announce_trades: int
    base_rate: Decimal
    minutes_before_announce: tuple[Decimal, ...]

    def observed_rate(self) -> Decimal:
        if self.n_events <= 0:
            return Decimal(0)
        return Decimal(self.n_pre_announce_trades) / Decimal(self.n_events)


def score_timing(inp: TimingInputs) -> ScoreResult:
    """Signal de timing — toujours expose base rate + ecart."""
    if inp.n_events < MIN_OBSERVATIONS:
        return ScoreResult(
            name="timing",
            value=Decimal(0),
            status=ScoreStatus.INSUFFICIENT_DATA,
            n_observations=inp.n_events,
            components={},
            notes=(f"n_events={inp.n_events} < {MIN_OBSERVATIONS}",),
        )
    observed = inp.observed_rate()
    excess = _clamp01(observed - inp.base_rate + Decimal("0.5"))
    if inp.minutes_before_announce:
        avg_min = sum(inp.minutes_before_announce) / Decimal(len(inp.minutes_before_announce))
        # fenetre courte (proche de 0) -> signal plus fort
        proximity = _clamp01(Decimal(1) / (Decimal(1) + avg_min / Decimal(60)))
    else:
        proximity = Decimal(0)
    total = Decimal("0.6") * excess + Decimal("0.4") * proximity
    return ScoreResult(
        name="timing",
        value=_clamp01(total),
        status=ScoreStatus.OK,
        n_observations=inp.n_events,
        components={
            "observed_rate": observed,
            "base_rate": inp.base_rate,
            "excess": excess,
            "proximity": proximity,
        },
        notes=("signal d'investigation ; alternatives non exclues",),
    )


@dataclass(frozen=True)
class RiskInputs:
    concentration: Decimal  # 0..1
    liquidity_score: Decimal  # 0..1 (1 = liquide)
    volatility: Decimal  # 0..1
    correlation_avg: Decimal  # 0..1
    drawdown_observed: Decimal  # 0..1

    def __post_init__(self) -> None:
        for name, v in (
            ("concentration", self.concentration),
            ("liquidity_score", self.liquidity_score),
            ("volatility", self.volatility),
            ("correlation_avg", self.correlation_avg),
            ("drawdown_observed", self.drawdown_observed),
        ):
            if not (Decimal(0) <= v <= Decimal(1)):
                raise ValueError(f"{name} hors [0,1]: {v}")


def score_risk(inp: RiskInputs, n_observations: int = 0) -> ScoreResult:
    """Risque composite (plus haut = plus risque)."""
    liquidity_risk = Decimal(1) - inp.liquidity_score
    total = (
        Decimal("0.25") * inp.concentration
        + Decimal("0.20") * liquidity_risk
        + Decimal("0.20") * inp.volatility
        + Decimal("0.15") * inp.correlation_avg
        + Decimal("0.20") * inp.drawdown_observed
    )
    status = ScoreStatus.OK if n_observations >= MIN_OBSERVATIONS else ScoreStatus.INSUFFICIENT_DATA
    return ScoreResult(
        name="risk",
        value=_clamp01(total),
        status=status,
        n_observations=n_observations,
        components={
            "concentration": inp.concentration,
            "liquidity_risk": liquidity_risk,
            "volatility": inp.volatility,
            "correlation_avg": inp.correlation_avg,
            "drawdown_observed": inp.drawdown_observed,
        },
        notes=("double comptage possible si signaux correles",),
    )