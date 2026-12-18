"""PHASE0-001 - Mesure locale WL-001..WL-003 (hors reseau, hors production).

Usage:
    python scripts/measure_workloads.py             # dry-run: print CSV rows to stdout
    python scripts/measure_workloads.py --append    # append rows to METRICS_BASELINE.csv

Note: WL-004 et WL-005 ne sont pas mesures ici (necessitent un endpoint modele,
interdit par WORKLOADS_PROTOCOL.md §2). Voir WORKLOADS_FIXTURES.md.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import time
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from aladdino.ingestion.polymarket import normalize_market
from aladdino.ingestion.polygon import normalize_transfer
from aladdino.ingestion.quality import assess_completeness
from aladdino.engines.portfolio import historical_var_cvar, max_drawdown
from aladdino.engines.backtest import walk_forward, BacktestConfig

FIELDS = ["metric", "value", "unit", "method", "date"]


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _load_fixture() -> dict:
    p = REPO_ROOT / "tests" / "fixtures_workloads.json"
    return json.loads(p.read_text(encoding="utf-8"))


def _wl003_returns(n: int) -> list[Decimal]:
    return [Decimal(str(round(((i * 7) % 13 - 6) * 0.001, 4))) for i in range(n)]


def measure_wl001(fx: dict) -> dict:
    markets = fx["wl001_markets"]
    payload = json.dumps(markets, sort_keys=True).encode("utf-8")
    h = _sha256(payload)
    missing = sum(1 for m in markets for k in ("eventId", "resolutionSource") if k not in m)
    t0 = time.perf_counter()
    for m in markets:
        normalize_market(m)
    ms = int((time.perf_counter() - t0) * 1000)
    return {
        "metric": "wl001_latency_ms",
        "value": str(ms),
        "unit": "ms",
        "method": (
            f"WL-001 run_id={uuid4().hex[:12]} input_hash={h} "
            f"payload_bytes={len(payload)} missing_fields={missing} "
            f"source_freshness=NOT_MEASURABLE"
        ),
        "date": _now_iso(),
    }


def measure_wl002(fx: dict) -> dict:
    transfers = fx["wl002_transfers"]
    payload = json.dumps(transfers, sort_keys=True).encode("utf-8")
    h = _sha256(payload)
    t0 = time.perf_counter()
    for t in transfers:
        normalize_transfer(t)
    ms = int((time.perf_counter() - t0) * 1000)
    report = assess_completeness("polygon", len(transfers), len(transfers))
    return {
        "metric": "wl002_latency_ms",
        "value": str(ms),
        "unit": "ms",
        "method": (
            f"WL-002 run_id={uuid4().hex[:12]} input_hash={h} "
            f"payload_bytes={len(payload)} completeness={report.status.value} "
            f"source_freshness=NOT_MEASURABLE"
        ),
        "date": _now_iso(),
    }


def measure_wl003(fx: dict) -> list[dict]:
    spec = fx["wl003_returns_spec"]
    n = int(spec["n"])
    returns = _wl003_returns(n)
    h = _sha256(json.dumps(spec, sort_keys=True).encode("utf-8"))

    equity = [Decimal("1.00")]
    for r in returns:
        equity.append((equity[-1] * (Decimal(1) + r)).quantize(Decimal("0.000001")))

    t0 = time.perf_counter()
    v1 = historical_var_cvar(returns)
    v2 = historical_var_cvar(returns)
    md1 = max_drawdown(equity)
    md2 = max_drawdown(equity)
    calc_ms = int((time.perf_counter() - t0) * 1000)
    reproducible = (v1.to_dict() == v2.to_dict() and md1 == md2)

    def signal(window):
        return Decimal("1") if sum(window[-5:]) > 0 else Decimal("-1")

    t1 = time.perf_counter()
    result = walk_forward(returns, signal, BacktestConfig())
    bt_ms = int((time.perf_counter() - t1) * 1000)

    now = _now_iso()
    run = uuid4().hex[:12]
    return [
        {
            "metric": "wl003_calculation_ms",
            "value": str(calc_ms),
            "unit": "ms",
            "method": (
                f"WL-003 run_id={run} input_hash={h} n={n} "
                f"reproducibility={reproducible} var={v1.var} cvar={v1.cvar} max_dd={md1}"
            ),
            "date": now,
        },
        {
            "metric": "wl003_backtest_ms",
            "value": str(bt_ms),
            "unit": "ms",
            "method": (
                f"WL-003 run_id={run} total_return={result.total_return} "
                f"sharpe={result.sharpe} n_trades={result.n_trades}"
            ),
            "date": now,
        },
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="PHASE0-001 workload measurement (offline).")
    parser.add_argument("--append", action="store_true", help="Append rows to METRICS_BASELINE.csv.")
    args = parser.parse_args()

    fx = _load_fixture()
    rows = [measure_wl001(fx), measure_wl002(fx)] + measure_wl003(fx)

    if args.append:
        csv_path = REPO_ROOT / "docs" / "00_BASELINE" / "METRICS_BASELINE.csv"
        with csv_path.open("a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            for row in rows:
                w.writerow(row)
        print(f"Appended {len(rows)} rows to {csv_path}")
    else:
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=FIELDS)
        w.writeheader()
        for row in rows:
            w.writerow(row)
        print(buf.getvalue())


if __name__ == "__main__":
    main()