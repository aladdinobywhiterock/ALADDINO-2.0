"""DEV-018 — Calibration probabiliste (roadmap §4.7).

Exige une prevision probabiliste sur un espace d'issues mutuellement
exclusives et une issue resolue. Un `confidence` scalaire n'est jamais
utilise comme substitut.
"""
from __future__ import annotations

import math
from typing import Iterable, Mapping

from aladdino.domain.board import CalibrationRecord

_EPS = 1e-12


def brier_multiclass(probabilities: Mapping[str, float], resolved_issue: str) -> float:
    if resolved_issue not in probabilities:
        raise ValueError(f"resolved_issue {resolved_issue!r} absent from forecast")
    return sum(
        (p - (1.0 if label == resolved_issue else 0.0)) ** 2
        for label, p in probabilities.items()
    )


def log_loss_multiclass(probabilities: Mapping[str, float], resolved_issue: str) -> float:
    if resolved_issue not in probabilities:
        raise ValueError(f"resolved_issue {resolved_issue!r} absent from forecast")
    p = max(min(probabilities[resolved_issue], 1.0), _EPS)
    return -math.log(p)


def aggregate_calibration(records: Iterable[CalibrationRecord]) -> dict[str, float | int]:
    records = list(records)
    if not records:
        return {"n": 0, "brier_mean": 0.0, "log_loss_mean": 0.0, "accuracy": 0.0}
    briers: list[float] = []
    losses: list[float] = []
    correct = 0
    for r in records:
        dist = r.forecast.to_distribution()
        briers.append(brier_multiclass(dist, r.resolved_issue))
        losses.append(log_loss_multiclass(dist, r.resolved_issue))
        top = max(dist, key=dist.get)
        if top == r.resolved_issue:
            correct += 1
    n = len(records)
    return {
        "n": n,
        "brier_mean": sum(briers) / n,
        "log_loss_mean": sum(losses) / n,
        "accuracy": correct / n,
    }


def reliability_bins(
    records: Iterable[CalibrationRecord], bins: int = 10
) -> list[dict[str, float | int]]:
    if bins < 1:
        raise ValueError("bins must be >= 1")
    buckets: list[list[tuple[float, float]]] = [[] for _ in range(bins)]
    for r in records:
        dist = r.forecast.to_distribution()
        for label, p in dist.items():
            y = 1.0 if label == r.resolved_issue else 0.0
            idx = min(int(p * bins), bins - 1)
            buckets[idx].append((p, y))
    out: list[dict[str, float | int]] = []
    for i, bucket in enumerate(buckets):
        if not bucket:
            out.append(
                {"bin": i, "count": 0, "mean_predicted": 0.0, "mean_observed": 0.0}
            )
            continue
        mp = sum(p for p, _ in bucket) / len(bucket)
        mo = sum(y for _, y in bucket) / len(bucket)
        out.append(
            {"bin": i, "count": len(bucket), "mean_predicted": mp, "mean_observed": mo}
        )
    return out