"""PHASE0-001 - Validation des fixtures synthetiques WL-001..WL-003."""
from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

from aladdino.ingestion.polymarket import normalize_market
from aladdino.ingestion.polygon import normalize_transfer
from aladdino.engines.portfolio import historical_var_cvar

REPO_ROOT = Path(__file__).resolve().parents[1]
FIXTURE = REPO_ROOT / "tests" / "fixtures_workloads.json"


def _load():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_wl001_fixture_parses():
    fx = _load()
    markets = fx["wl001_markets"]
    assert len(markets) == 10
    for m in markets:
        normalize_market(m)


def test_wl002_fixture_parses():
    fx = _load()
    transfers = fx["wl002_transfers"]
    assert len(transfers) == 10
    for t in transfers:
        normalize_transfer(t)


def test_wl003_returns_fixture_is_deterministic():
    fx = _load()
    spec = fx["wl003_returns_spec"]
    n = int(spec["n"])
    r1 = [Decimal(str(round(((i * 7) % 13 - 6) * 0.001, 4))) for i in range(n)]
    r2 = [Decimal(str(round(((i * 7) % 13 - 6) * 0.001, 4))) for i in range(n)]
    assert r1 == r2
    assert len(r1) == 252
    var = historical_var_cvar(r1)
    assert var.n_observations == 252