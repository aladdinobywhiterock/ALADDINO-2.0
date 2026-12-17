"""Tests DEV-021 — snapshot canonicalise, normalisation Polymarket/Polygon, quality, reorg."""
from __future__ import annotations

from decimal import Decimal

import pytest

from aladdino.ingestion.polygon import (
    NormalizationError as PolyErr,
    POLYGON_CHAIN_ID,
    normalize_transfer,
    reconcile_reorg,
)
from aladdino.ingestion.polymarket import (
    NormalizationError as PmErr,
    dedupe_trades,
    normalize_market,
    normalize_trade,
)
from aladdino.ingestion.quality import (
    QualityStatus,
    assess_completeness,
)
from aladdino.ingestion.snapshot import (
    SourceRun,
    build_manifest,
    canonical_json,
    sha256_hex,
    verify_records,
)


# --- snapshot ---

def test_canonical_json_deterministic():
    a = {"b": 1, "a": [2, 3]}
    b = {"a": [2, 3], "b": 1}
    assert canonical_json(a) == canonical_json(b)
    assert canonical_json(a) == b'{"a":[2,3],"b":1}'


def test_build_manifest_hash_matches_records():
    records = [{"id": "1", "v": 1}, {"id": "2", "v": 2}]
    runs = (SourceRun(source="pm", endpoint="/gamma/markets", params_hash="sha256:" + "a"*64, fetched_at="2026-12-17T00:00:00Z", http_status=200, duration_ms=120),)
    m = build_manifest("snap-1", "1.0.0", "2026-12-17T00:00:00Z", records, runs)
    assert m.record_count == 2
    assert m.data_sha256.startswith("sha256:")
    assert verify_records(records, m) is True


def test_build_manifest_detects_tamper():
    records = [{"id": "1"}]
    runs = (SourceRun("pm", "/x", "sha256:" + "a"*64, "2026-12-17T00:00:00Z"),)
    m = build_manifest("snap-2", "1.0.0", "2026-12-17T00:00:00Z", records, runs)
    tampered = [{"id": "1-changed"}]
    assert verify_records(tampered, m) is False


def test_manifest_sha256_is_stable():
    records = [{"x": 1}]
    runs = (SourceRun("pm", "/x", "sha256:" + "a"*64, "2026-12-17T00:00:00Z"),)
    m1 = build_manifest("s", "1.0.0", "2026-12-17T00:00:00Z", records, runs)
    m2 = build_manifest("s", "1.0.0", "2026-12-17T00:00:00Z", records, runs)
    assert m1.manifest_sha256() == m2.manifest_sha256()


def test_manifest_rejects_bad_sha():
    with pytest.raises(ValueError):
        from aladdino.ingestion.snapshot import SnapshotManifest
        SnapshotManifest("s", "1.0.0", "t", (), 0, "bad")


# --- polymarket ---

def _raw_market():
    return {
        "id": "m1",
        "conditionId": "0xcond",
        "eventId": "ev1",
        "slug": "slug-1",
        "question": "Q?",
        "outcomes": '["YES","NO"]',
        "resolutionSource": "official",
        "active": True,
    }


def test_market_normalization():
    m = normalize_market(_raw_market())
    assert m.market_id == "m1"
    assert m.outcomes == ("YES", "NO")
    assert m.active is True


def test_market_missing_field():
    raw = _raw_market()
    del raw["question"]
    with pytest.raises(PmErr):
        normalize_market(raw)


def test_trade_normalization():
    raw = {
        "id": "t1",
        "market": "0xcond",
        "proxyWallet": "0xabc",
        "side": "buy",
        "outcome": "YES",
        "price": "0.42",
        "size": "100",
        "timestamp": "2026-12-17T00:00:00Z",
        "transactionHash": "0xtx",
    }
    t = normalize_trade(raw)
    assert t.side == "BUY"
    assert t.price == Decimal("0.42")
    assert t.notional == Decimal("42.00000000")


def test_trade_invalid_price():
    raw = {
        "id": "t1", "market": "m", "side": "BUY", "outcome": "YES",
        "price": "1.5", "size": "10", "timestamp": "t",
    }
    with pytest.raises(PmErr):
        normalize_trade(raw)


def test_trade_invalid_side():
    raw = {
        "id": "t1", "market": "m", "side": "HOLD", "outcome": "YES",
        "price": "0.5", "size": "10", "timestamp": "t",
    }
    with pytest.raises(PmErr):
        normalize_trade(raw)


def test_dedupe_trades():
    raw = {
        "id": "t1", "market": "m", "side": "BUY", "outcome": "YES",
        "price": "0.5", "size": "10", "timestamp": "t",
    }
    t = normalize_trade(raw)
    dup = normalize_trade(dict(raw))
    out = dedupe_trades([t, dup])
    assert len(out) == 1


# --- polygon ---

def _raw_transfer():
    return {
        "blockNumber": 100,
        "blockHash": "0x" + "a" * 64,
        "transactionHash": "0x" + "b" * 64,
        "logIndex": 0,
        "from": "0xFROM",
        "to": "0xTO",
        "tokenSymbol": "usdc",
        "tokenAddress": "0xUSDC",
        "value": "1000000",
        "decimals": 6,
        "blockTimestamp": "2026-12-17T00:00:00Z",
        "isNative": False,
    }


def test_transfer_normalization_usdc():
    t = normalize_transfer(_raw_transfer())
    assert t.chain_id == POLYGON_CHAIN_ID
    assert t.amount_normalized == Decimal("1")
    assert t.from_address == "0xfrom"
    assert t.token_symbol == "USDC"


def test_transfer_native_pol():
    raw = _raw_transfer()
    raw["tokenSymbol"] = "POL"
    raw["decimals"] = 18
    raw["value"] = str(10 ** 18)
    raw["isNative"] = True
    t = normalize_transfer(raw)
    assert t.is_native is True
    assert t.amount_normalized == Decimal("1")


def test_transfer_bad_block_hash():
    raw = _raw_transfer()
    raw["blockHash"] = "0xshort"
    with pytest.raises(ValueError):
        normalize_transfer(raw)


def test_transfer_bad_value():
    raw = _raw_transfer()
    raw["value"] = "not-an-int"
    with pytest.raises(PolyErr):
        normalize_transfer(raw)


def test_reorg_keeps_stable_blocks():
    t1 = normalize_transfer(_raw_transfer())
    raw2 = _raw_transfer()
    raw2["blockNumber"] = 101
    raw2["blockHash"] = "0x" + "c" * 64
    raw2["transactionHash"] = "0x" + "d" * 64
    t2 = normalize_transfer(raw2)
    observed = {100: t1.block_hash, 101: t2.block_hash}
    r = reconcile_reorg([t1, t2], observed)
    assert len(r.kept) == 2
    assert len(r.orphaned) == 0
    assert r.replaced == {}


def test_reorg_orphans_mismatched_block():
    t1 = normalize_transfer(_raw_transfer())
    observed = {100: "0x" + "f" * 64}
    r = reconcile_reorg([t1], observed)
    assert len(r.kept) == 0
    assert len(r.orphaned) == 1
    assert r.replaced == {100: "0x" + "f" * 64}


# --- quality ---

def test_quality_complete():
    r = assess_completeness("pm", 100, 100)
    assert r.status is QualityStatus.COMPLETE
    assert r.is_usable()


def test_quality_partial():
    r = assess_completeness("pm", 80, 100)
    assert r.status is QualityStatus.PARTIAL
    assert not r.is_usable()


def test_quality_unavailable():
    r = assess_completeness("pm", 0, 100)
    assert r.status is QualityStatus.UNAVAILABLE


def test_quality_invalid_when_errors():
    r = assess_completeness("pm", 5, 5, errors=("boom",))
    assert r.status is QualityStatus.INVALID


def test_quality_complete_without_expected():
    r = assess_completeness("pm", 5, None)
    assert r.status is QualityStatus.COMPLETE
    assert any("expected_count" in n for n in r.notes)