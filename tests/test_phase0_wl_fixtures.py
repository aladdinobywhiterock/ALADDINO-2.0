"""Tests for the PHASE0-001 synthetic workload fixtures and runner."""
import csv, json
from pathlib import Path
from scripts.measure_workloads import FIELDS, build_rows, load_fixtures, render_csv, returns_from_spec
from aladdino.ingestion.polymarket import normalize_market
from aladdino.ingestion.polygon import normalize_transfer

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures_workloads.json"

def test_wl001_fixtures_are_synthetic_and_parseable():
    fx = json.loads(FIXTURE.read_text(encoding="utf-8"))
    assert len(fx["wl001_markets"]) == 10
    assert all(x["slug"].startswith("synthetic-") for x in fx["wl001_markets"])
    assert all(normalize_market(x).market_id for x in fx["wl001_markets"])

def test_wl002_fixtures_are_parseable_polygon_transfers():
    fx = json.loads(FIXTURE.read_text(encoding="utf-8"))
    assert len(fx["wl002_transfers"]) == 10
    assert all(normalize_transfer(x).chain_id == 137 for x in fx["wl002_transfers"])

def test_wl003_fixture_is_deterministic():
    spec = json.loads(FIXTURE.read_text(encoding="utf-8"))["wl003_returns_spec"]
    assert returns_from_spec(spec) == returns_from_spec(spec)
    assert len(returns_from_spec(spec)) == 252

def test_runner_emits_one_hashed_csv_row_per_measurable_workload():
    rows = build_rows(load_fixtures())
    assert [row["metric"] for row in rows] == ["WL-001", "WL-002", "WL-003"]
    assert all(set(row) == set(FIELDS) for row in rows)
    parsed = list(csv.DictReader(render_csv(rows).splitlines()))
    assert len(parsed) == 3
    for row in parsed:
        payload = json.loads(row["value"])
        assert len(payload["input_hash_sha256"]) == 64
        assert payload["error_count"] == 0
        assert payload["notes"].startswith("synthetic_fixture; offline;")

def test_runner_records_wl003_reproducibility_and_observation_count():
    result = json.loads(build_rows(load_fixtures())[2]["value"])
    assert result["metrics"]["observations"] == 252
    assert result["metrics"]["reproducible"] is True
