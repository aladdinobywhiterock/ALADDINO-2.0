"""DEV-040 — authenticated API writes for formal Board reviews."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

from aladdino.api.server import AladdinoControlApp, create_http_server
from aladdino.domain.board import (
    Conviction, EvidenceStatus, Forecast, ForecastIssue, KeyClaim, Opinion, Stance,
)
from aladdino.governance.node_registry import NodeRegistryStore
from aladdino.storage.board_store import BoardStore


def _post(url: str, payload: dict, token: str | None = None):
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", **({"X-Node-Token": token} if token else {})},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


def _fixture(tmp_path):
    config = Path(__file__).resolve().parents[1] / "config" / "aladdino.example.json"
    app = AladdinoControlApp(tmp_path / "api.db", config_path=str(config))
    board = BoardStore(tmp_path / "board.db")
    board.add_opinion(Opinion(
        opinion_id="op-api", schema_version="1.0.0", deliberation_id="del-api",
        analyst_id="analyst", analyst_role="ANALYST", subject="API review",
        stance=Stance.LONG, conviction=Conviction.MEDIUM, thesis="test",
        forecast=Forecast(
            issues=(ForecastIssue("YES", 0.6), ForecastIssue("NO", 0.4)),
            horizon="7d", resolution_date="2027-01-01T00:00:00Z",
        ),
        key_claims=(KeyClaim("claim-api", "claim", "source://claim", EvidenceStatus.UNVERIFIED),),
    ))
    board.close()
    server = create_http_server(app, host="127.0.0.1", port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return app, server, f"http://127.0.0.1:{server.server_port}"


def test_fact_check_write_requires_fact_checker_role_and_audits(tmp_path):
    app, server, base = _fixture(tmp_path)
    registry = NodeRegistryStore(tmp_path / "nodes.db")
    try:
        _, wrong_role_token = registry.register(node_id="risk", roles=("RISK OFFICER",))
        _, checker_token = registry.register(node_id="checker", roles=("FACT-CHECKER",))
        payload = {
            "fact_check_id": "fc-api", "claim_id": "claim-api", "status": "VERIFIED",
            "primary_source": "official source", "accessed_at": "2026-12-18T10:00:00Z",
            "evidence_ref": "sha256:abc", "confidence": 0.95,
        }
        path = base + "/api/deliberations/del-api/fact-checks"
        assert _post(path, payload, wrong_role_token)[0] == 403
        assert _post(path, payload)[0] == 401
        status, result = _post(path, payload, checker_token)
        assert status == 201 and result["persisted"] is True
        board = BoardStore(tmp_path / "board.db")
        try:
            assert len(board.list_fact_checks("del-api")) == 1
        finally:
            board.close()
        events = app.store.list_audit_events(limit=20)
        assert any(e["event_type"] == "BOARD_FACT_CHECK_CREATED" for e in events)
    finally:
        registry.close()
        server.shutdown()
        server.server_close()
        app.close()


def test_risk_review_write_requires_risk_officer_and_validates_links(tmp_path):
    app, server, base = _fixture(tmp_path)
    registry = NodeRegistryStore(tmp_path / "nodes.db")
    try:
        _, checker_token = registry.register(node_id="checker", roles=("FACT-CHECKER",))
        _, officer_token = registry.register(node_id="officer", roles=("RISK OFFICER",))
        payload = {
            "risk_review_id": "rr-api", "opinion_id": "op-api", "severity": "HIGH",
            "rule": "RISK-1", "factors": [{
                "name": "liquidity", "severity": "HIGH", "description": "Thin market",
                "mitigation": "Cap exposure",
            }], "evidence": ["source://risk"], "proposed_action": "REVIEW",
        }
        path = base + "/api/deliberations/del-api/risk-reviews"
        assert _post(path, payload, checker_token)[0] == 403
        assert _post(path, payload, officer_token)[0] == 201
        payload["risk_review_id"] = "rr-invalid"
        payload["opinion_id"] = "missing-opinion"
        assert _post(path, payload, officer_token)[0] == 400
        board = BoardStore(tmp_path / "board.db")
        try:
            restored = board.list_risk_reviews("del-api")
            assert len(restored) == 1
            assert restored[0].factors[0].mitigation == "Cap exposure"
        finally:
            board.close()
        events = app.store.list_audit_events(limit=20)
        assert any(e["event_type"] == "BOARD_RISK_REVIEW_CREATED" for e in events)
    finally:
        registry.close()
        server.shutdown()
        server.server_close()
        app.close()
