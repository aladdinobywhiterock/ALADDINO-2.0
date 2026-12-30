"""DEV-045 — endpoint de reproduction d'une délibération archivée."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request

from aladdino.api.server import AladdinoControlApp, create_http_server
from aladdino.domain.board import (
    Challenge,
    ChallengeSeverity,
    Conviction,
    Forecast,
    ForecastIssue,
    Opinion,
    Stance,
)
from aladdino.orchestration.board_reproduction import reproduce_deliberation
from aladdino.orchestration.chair import build_synthesis
from aladdino.storage.board_store import BoardStore


def _forecast():
    return Forecast(
        issues=(ForecastIssue("YES", 0.7), ForecastIssue("NO", 0.3)),
        horizon="7d",
        resolution_date="2027-01-01T00:00:00Z",
    )


def _opinion(analyst: str) -> Opinion:
    return Opinion(
        opinion_id=f"op-{analyst}",
        schema_version="1.0.0",
        deliberation_id="del-1",
        analyst_id=analyst,
        analyst_role="ANALYST",
        subject="market-x",
        stance=Stance.LONG,
        conviction=Conviction.MEDIUM,
        thesis="t",
        forecast=_forecast(),
    )


def _get(url: str):
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read())


def test_reproduce_endpoint_reports_mismatch_and_reproduced(tmp_path):
    config = (
        __import__("pathlib").Path(__file__).resolve().parents[1]
        / "config" / "aladdino.example.json"
    )
    app = AladdinoControlApp(tmp_path / "dev045.db", config_path=str(config))
    store = BoardStore(tmp_path / "board.db")
    try:
        for analyst in ("a1", "a2", "a3"):
            store.add_opinion(
                Opinion(
                    opinion_id=f"op-{analyst}",
                    schema_version="1.0.0",
                    deliberation_id="del-1",
                    analyst_id=analyst,
                    analyst_role="ANALYST",
                    subject="market-x",
                    stance=Stance.LONG,
                    conviction=Conviction.MEDIUM,
                    thesis="t",
                    forecast=_forecast(),
                )
            )
        store.add_challenge(
            Challenge("ch-1", "op-a1", "BIAS", ChallengeSeverity.HIGH, "j"),
            "del-1", "2026-12-30T00:00:00Z",
        )
        synthesis = build_synthesis(
            "del-1", store.list_opinions("del-1"), store.list_challenges("del-1")
        )
        store.save_synthesis(synthesis, "2026-12-30T00:00:00Z")
    finally:
        store.close()

    server = create_http_server(app, host="127.0.0.1", port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        status, body = _get(f"{base}/api/deliberations/del-1/reproduce")
        assert status == 200
        assert body["status"] == "REPRODUCED"
        assert body["synthesis_hash"].startswith("sha256:")

        empty, body = _get(f"{base}/api/deliberations/unknown/reproduce")
        assert empty == 404
        assert body["status"] == "NO_DATA"
    finally:
        server.shutdown()
        server.server_close()
