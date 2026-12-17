"""DEV-021 — Normalisation Polygon PoS (offline) + reconciliation de reorgs."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any

POLYGON_CHAIN_ID = 137


class NormalizationError(ValueError):
    pass


def _dec(v: Any, field: str) -> Decimal:
    try:
        return Decimal(str(v))
    except (InvalidOperation, ValueError) as exc:
        raise NormalizationError(f"{field}: decimal invalide ({v!r})") from exc


@dataclass(frozen=True)
class NormalizedTransfer:
    chain_id: int
    block_number: int
    block_hash: str
    tx_hash: str
    log_index: int
    from_address: str
    to_address: str
    token_symbol: str
    token_address: str
    amount_raw: str
    decimals: int
    amount_normalized: Decimal
    block_timestamp: str
    is_native: bool

    def __post_init__(self) -> None:
        if self.chain_id <= 0:
            raise ValueError("chain_id doit etre > 0")
        if self.block_number < 0:
            raise ValueError("block_number doit etre >= 0")
        if not self.block_hash.startswith("0x") or len(self.block_hash) != 66:
            raise ValueError("block_hash doit etre 0x + 64 hex")
        if not self.tx_hash.startswith("0x") or len(self.tx_hash) != 66:
            raise ValueError("tx_hash doit etre 0x + 64 hex")

    def to_dict(self) -> dict[str, Any]:
        return {
            "chain_id": self.chain_id,
            "block_number": self.block_number,
            "block_hash": self.block_hash,
            "tx_hash": self.tx_hash,
            "log_index": self.log_index,
            "from_address": self.from_address,
            "to_address": self.to_address,
            "token_symbol": self.token_symbol,
            "token_address": self.token_address,
            "amount_raw": self.amount_raw,
            "decimals": self.decimals,
            "amount_normalized": str(self.amount_normalized),
            "block_timestamp": self.block_timestamp,
            "is_native": self.is_native,
        }


def normalize_transfer(raw: dict[str, Any], *, chain_id: int = POLYGON_CHAIN_ID) -> NormalizedTransfer:
    for key in ("blockNumber", "blockHash", "transactionHash", "logIndex",
                "from", "to", "tokenSymbol", "tokenAddress", "value",
                "decimals", "blockTimestamp"):
        if key not in raw:
            raise NormalizationError(f"champ requis manquant: {key}")
    try:
        raw_amount = int(str(raw["value"]), 10)
    except ValueError as exc:
        raise NormalizationError("value doit etre un entier en base 10") from exc
    decimals = int(raw["decimals"])
    if decimals < 0 or decimals > 36:
        raise NormalizationError("decimals hors [0,36]")
    amount_normalized = Decimal(raw_amount) / (Decimal(10) ** decimals)
    is_native = bool(raw.get("isNative", False))
    return NormalizedTransfer(
        chain_id=chain_id,
        block_number=int(raw["blockNumber"]),
        block_hash=str(raw["blockHash"]),
        tx_hash=str(raw["transactionHash"]),
        log_index=int(raw["logIndex"]),
        from_address=str(raw["from"]).lower(),
        to_address=str(raw["to"]).lower(),
        token_symbol=str(raw["tokenSymbol"]).upper(),
        token_address=str(raw["tokenAddress"]).lower(),
        amount_raw=str(raw_amount),
        decimals=decimals,
        amount_normalized=amount_normalized,
        block_timestamp=str(raw["blockTimestamp"]),
        is_native=is_native,
    )


@dataclass(frozen=True)
class ReorgResult:
    kept: tuple[NormalizedTransfer, ...]
    orphaned: tuple[NormalizedTransfer, ...]
    replaced: dict[int, str]


def reconcile_reorg(
    existing: list[NormalizedTransfer],
    observed_hashes: dict[int, str],
) -> ReorgResult:
    kept: list[NormalizedTransfer] = []
    orphaned: list[NormalizedTransfer] = []
    replaced: dict[int, str] = {}

    for t in existing:
        observed = observed_hashes.get(t.block_number)
        if observed is None or observed == t.block_hash:
            kept.append(t)
        else:
            orphaned.append(t)
            replaced[t.block_number] = observed

    return ReorgResult(kept=tuple(kept), orphaned=tuple(orphaned), replaced=replaced)