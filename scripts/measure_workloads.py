"""PHASE0-001: offline measurement of synthetic workloads WL-001..WL-003."""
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aladdino.engines.backtest import BacktestConfig, walk_forward
from aladdino.engines.portfolio import (
    historical_var_cvar,
    max_drawdown,
    monte_carlo_var_cvar,
    parametric_var_cvar,
    stress_test,
)
from aladdino.ingestion.polymarket import normalize_market
from aladdino.ingestion.polygon import normalize_transfer
from aladdino.ingestion.quality import assess_completeness

FIELDS = ["metric", "value", "unit", "method", "date"]


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def canonical_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def load_fixtures():
    data = json.loads((ROOT / "tests" / "fixtures_workloads.json").read_text(encoding="utf-8"))
    if data.get("status") != "FROZEN_SYNTHETIC":
        raise ValueError("Fixtures must be marked FROZEN_SYNTHETIC")
    return data


def returns_from_spec(spec):
    if spec.get("formula") != "round(((i*7)%13-6)*0.001, 4)":
        raise ValueError("Unknown WL-003 formula")
    n = int(spec["n"])
    if n < 2 or n > 10000:
        raise ValueError("WL-003 size must be in [2, 10000]")
    return [Decimal(str(round(((i * 7) % 13 - 6) * 0.001, 4))) for i in range(n)]


def make_row(workload_id, started, start_ns, payload, metrics):
    finished = utc_now()
    duration_ms = (time.perf_counter_ns() - start_ns) / 1_000_000
    value = {
        "workload_id": workload_id,
        "run_id": uuid4().hex,
        "started_at_utc": started,
        "finished_at_utc": finished,
        "duration_ms": round(duration_ms, 3),
        "input_hash_sha256": hashlib.sha256(payload).hexdigest(),
        "payload_size_bytes": len(payload),
        "tokens_in": None,
        "tokens_out": None,
        "latency_ms": round(duration_ms, 3),
        "error_count": 0,
        "error_kind": None,
        "peak_ram_mb": None,
        "peak_vram_mb": None,
        "metrics": metrics,
        "notes": "synthetic_fixture; offline; source_freshness=NOT_MEASURABLE",
    }
    return {
        "metric": workload_id,
        "value": json.dumps(value, sort_keys=True, separators=(",", ":")),
        "unit": "execution",
        "method": "PHASE0-001 / DEC-0018 / offline synthetic fixture",
        "date": finished,
    }


def measure_wl001(fx):
    records = fx["wl001_markets"]
    payload = canonical_bytes(records)
    started, tick = utc_now(), time.perf_counter_ns()
    normalized = [normalize_market(item) for item in records]
    quality = assess_completeness("wl001_synthetic", len(normalized), len(records))
    missing = sum(
        1
        for item in records
        for key in ("eventId", "resolutionSource")
        if key not in item or item[key] in (None, "")
    )
    return make_row(
        "WL-001",
        started,
        tick,
        payload,
        {
            "records": len(normalized),
            "completeness": quality.status.value,
            "missing_fields": missing,
            "source_freshness": "NOT_MEASURABLE",
        },
    )


def measure_wl002(fx):
    records = fx["wl002_transfers"]
    payload = canonical_bytes(records)
    started, tick = utc_now(), time.perf_counter_ns()
    normalized = [normalize_transfer(item) for item in records]
    quality = assess_completeness("wl002_synthetic", len(normalized), len(records))
    total = sum((item.amount_normalized for item in normalized), Decimal(0))
    return make_row(
        "WL-002",
        started,
        tick,
        payload,
        {
            "records": len(normalized),
            "completeness": quality.status.value,
            "normalized_amount_total": str(total),
            "source_freshness": "NOT_MEASURABLE",
        },
    )


def measure_wl003(fx):
    spec = fx["wl003_returns_spec"]
    returns = returns_from_spec(spec)
    payload = canonical_bytes({"spec": spec, "returns": [str(item) for item in returns]})
    started, tick = utc_now(), time.perf_counter_ns()

    historical = historical_var_cvar(returns)
    parametric = parametric_var_cvar(returns)
    monte_carlo = monte_carlo_var_cvar(returns, simulations=5000, seed=42)
    monte_carlo_repeat = monte_carlo_var_cvar(returns, simulations=5000, seed=42)
    stressed = stress_test(
        returns,
        {"market_down_5pct": Decimal("-0.05"), "market_up_5pct": Decimal("0.05")},
    )

    equity = [Decimal("1")]
    for item in returns:
        equity.append(equity[-1] * (Decimal(1) + item))
    drawdown = max_drawdown(equity)

    def signal(window):
        return Decimal("1") if sum(window[-5:]) > 0 else Decimal("-1")

    backtest = walk_forward(returns, signal, BacktestConfig())
    return make_row(
        "WL-003",
        started,
        tick,
        payload,
        {
            "observations": len(returns),
            "historical_var": str(historical.var),
            "historical_cvar": str(historical.cvar),
            "parametric_var": str(parametric.var),
            "parametric_cvar": str(parametric.cvar),
            "monte_carlo_var": str(monte_carlo.var),
            "monte_carlo_cvar": str(monte_carlo.cvar),
            "monte_carlo_simulations": 5000,
            "monte_carlo_seed": 42,
            "monte_carlo_reproducible": monte_carlo.to_dict() == monte_carlo_repeat.to_dict(),
            "stress_tests": {name: result.to_dict() for name, result in stressed.items()},
            "max_drawdown": str(drawdown),
            "backtest_trades": backtest.n_trades,
            "backtest_total_return": str(backtest.total_return),
        },
    )


def build_rows(fx):
    return [measure_wl001(fx), measure_wl002(fx), measure_wl003(fx)]


def render_csv(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def append_rows(rows):
    path = ROOT / "docs" / "00_BASELINE" / "METRICS_BASELINE.csv"
    if not path.exists():
        raise FileNotFoundError(path)
    with path.open("r", encoding="utf-8", newline="") as stream:
        header = next(csv.reader(stream), None)
    if header != FIELDS:
        raise ValueError(f"Unexpected CSV header: {header!r}")
    with path.open("a", encoding="utf-8", newline="") as stream:
        csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\\n").writerows(rows)
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline PHASE0-001 synthetic workload runner")
    parser.add_argument("--append", action="store_true", help="append rows to METRICS_BASELINE.csv")
    args = parser.parse_args(argv)
    try:
        rows = build_rows(load_fixtures())
        if args.append:
            print(f"{len(rows)} workload executions appended to {append_rows(rows)}")
        else:
            print(render_csv(rows), end="")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Measurement error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
