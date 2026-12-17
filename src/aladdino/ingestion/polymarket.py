"""DEV-021 — Normalisation Polymarket (offline, sans appel reseau)."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any


class NormalizationError(ValueError):
    pass


def _dec(value: Any, field_name: str) -> Decimal:
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise NormalizationError(f"{field_name}: decimal invalide ({value!r})") from exc


@dataclass(frozen=True)
class NormalizedMarket:
    market_id: str
    condition_id: str
    event_id: str | None
    slug: str
    question: str
    outcomes: tuple[str, ...]
    resolution_source: str | None
    active: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "market_id": self.market_id,
            "condition_id": self.condition_id,
            "event_id": self.event_id,
            "slug": self.slug,
            "question": self.question,
            "outcomes": list(self.outcomes),
            "resolution_source": self.resolution_source,
            "active": self.active,
        }


def normalize_market(raw: dict[str, Any]) -> NormalizedMarket:
    for key in ("id", "conditionId", "slug", "question", "outcomes"):
        if key not in raw:
            raise NormalizationError(f"champ requis manquant: {key}")
    outcomes = raw["outcomes"]
    if isinstance(outcomes, str):
        import json as _json
        try:
            outcomes = _json.loads(outcomes)
        except Exception as exc:
            raise NormalizationError("outcomes non parsable") from exc
    if not isinstance(outcomes, (list, tuple)):
        raise NormalizationError("outcomes doit etre une liste")
    return NormalizedMarket(
        market_id=str(raw["id"]),
        condition_id=str(raw["conditionId"]),
        event_id=str(raw["eventId"]) if raw.get("eventId") is not None else None,
        slug=str(raw["slug"]),
        question=str(raw["question"]),
        outcomes=tuple(str(o) for o in outcomes),
        resolution_source=str(raw.get("resolutionSource")) if raw.get("resolutionSource") else None,
        active=bool(raw.get("active", True)),
    )


@dataclass(frozen=True)
class NormalizedTrade:
    trade_id: str
    market_id: str
    wallet: str | None
    side: str
    outcome: str
    price: Decimal
    size: Decimal
    notional: Decimal
    timestamp: str
    tx_hash: str | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "trade_id": self.trade_id,
            "market_id": self.market_id,
            "wallet": self.wallet,
            "side": self.side,
            "outcome": self.outcome,
            "price": str(self.price),
            "size": str(self.size),
            "notional": str(self.notional),
            "timestamp": self.timestamp,
            "tx_hash": self.tx_hash,
        }


def normalize_trade(raw: dict[str, Any]) -> NormalizedTrade:
    for key in ("id", "market", "side", "outcome", "price", "size", "timestamp"):
        if key not in raw:
            raise NormalizationError(f"champ requis manquant: {key}")
    price = _dec(raw["price"], "price")
    size = _dec(raw["size"], "size")
    if price < 0 or price > 1:
        raise NormalizationError(f"price hors [0,1]: {price}")
    if size < 0:
        raise NormalizationError(f"size negatif: {size}")
    side = str(raw["side"]).upper()
    if side not in ("BUY", "SELL"):
        raise NormalizationError(f"side invalide: {side!r}")
    return NormalizedTrade(
        trade_id=str(raw["id"]),
        market_id=str(raw["market"]),
        wallet=str(raw["proxyWallet"]) if raw.get("proxyWallet") else None,
        side=side,
        outcome=str(raw["outcome"]),
        price=price,
        size=size,
        notional=(price * size).quantize(Decimal("0.00000001")),
        timestamp=str(raw["timestamp"]),
        tx_hash=str(raw["transactionHash"]) if raw.get("transactionHash") else None,
    )


def dedupe_trades(trades: list[NormalizedTrade]) -> list[NormalizedTrade]:
    seen: set[str] = set()
    out: list[NormalizedTrade] = []
    for t in trades:
        if t.trade_id in seen:
            continue
        seen.add(t.trade_id)
        out.append(t)
    return out