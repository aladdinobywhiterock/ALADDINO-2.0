"""Tests DEV-037 — recherche paginée et expurgation de la console d'audit."""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from aladdino.api.server import AladdinoControlApp, create_http_server
from aladdino.orchestration.audit_journal import AuditJournal


def _get(url: str):
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read())


def _server(tmp_path: Path):
    config = Path(__file__).resolve().parents[1] / "config" / "aladdino.example.json"
    app = AladdinoControlApp(tmp_path / "dev037.db", config_path=str(config))
    server = create_http_server(app, host="127.0.0.1", port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return app, server, f"http://127.0.0.1:{server.server_port}"


def test_audit_api_filters_paginates_and_redacts(tmp_path):
    app, server, base = _server(tmp_path)
    journal = AuditJournal(tmp_path / "audit.db")
    try:
        ids = [
            journal.record(
                operation_id="deploy_pilot", outcome="EXECUTED", role="ORCHESTRATOR",
                target="pilot-a",
                detail={"api_key": "must-not-leak", "note": "trace Bearer abc123", "nested": {
                    "authorization": "Bearer nested-secret", "safe": "visible",
                }},
            ),
            journal.record(
                operation_id="rollback_deploy", outcome="REJECTED", role="1M",
                target="pilot-b", detail={"reason": "policy"},
            ),
            journal.record(
                operation_id="deploy_pilot", outcome="EXECUTED", role="ORCHESTRATOR",
                target="pilot-c", detail={"ok": True},
            ),
        ]
        # Fixe les dates pour prouver un ordre stable, même en cas d'horodatages égaux.
        with sqlite3.connect(tmp_path / "audit.db") as connection:
            fixed_ids = ["evt-zzzzzzzzzzzz", ids[1], "evt-aaaaaaaaaaaa"]
            connection.executemany(
                "UPDATE audit_events SET ts = ?, event_id = ? WHERE event_id = ?",
                [("2026-12-18T10:00:00+00:00", fixed, old)
                 for fixed, old in zip(fixed_ids, ids)],
            )
            ids = fixed_ids
        query = urllib.parse.urlencode({
            "operation_id": "deploy_pilot", "outcome": "EXECUTED",
            "role": "ORCHESTRATOR", "limit": "1", "offset": "0",
        })
        status, first = _get(f"{base}/api/audit?{query}")
        assert status == 200
        assert first["total"] == 2
        assert len(first["items"]) == 1
        assert first["items"][0]["event_id"] == max(ids[0], ids[2])
        assert first["has_more"] is True
        serialized = json.dumps(first)
        assert "must-not-leak" not in serialized
        assert "abc123" not in serialized
        assert first["items"][0]["detail"]["api_key"] == "[REDACTED]"
        assert first["items"][0]["detail"]["nested"]["authorization"] == "[REDACTED]"
        assert first["items"][0]["detail"]["nested"]["safe"] == "visible"
        assert first["items"][0]["detail"]["note"] == "trace Bearer [REDACTED]"

        target_query = urllib.parse.urlencode({"target": "pilot-a"})
        target_status, target_result = _get(f"{base}/api/audit?{target_query}")
        assert target_status == 200
        assert target_result["total"] == 1
        assert target_result["items"][0]["target"] == "pilot-a"

        status, second = _get(f"{base}/api/audit?{query.replace('offset=0', 'offset=1')}")
        assert status == 200
        assert second["total"] == 2
        assert len(second["items"]) == 1
        assert second["items"][0]["event_id"] == min(ids[0], ids[2])
        assert second["has_more"] is False
    finally:
        journal.close()
        server.shutdown()
        server.server_close()
        app.close()


def test_audit_api_rejects_unbounded_or_invalid_filters(tmp_path):
    app, server, base = _server(tmp_path)
    try:
        for query in ("limit=101", "limit=0", "offset=10001",
                      "since=not-a-date", "since=2026-12-18T10%3A00%3A00"):
            status, body = _get(f"{base}/api/audit?{query}")
            assert status == 400
            assert "error" in body
    finally:
        server.shutdown()
        server.server_close()
        app.close()


def test_audit_api_handles_malformed_detail_json(tmp_path):
    app, server, base = _server(tmp_path)
    journal = AuditJournal(tmp_path / "audit.db")
    try:
        event_id = journal.record(
            operation_id="echo_analysis", outcome="EXECUTED", detail={"ok": True}
        )
        with sqlite3.connect(tmp_path / "audit.db") as connection:
            connection.execute(
                "UPDATE audit_events SET detail_json = ? WHERE event_id = ?",
                ("{malformed", event_id),
            )
        status, response = _get(f"{base}/api/audit")
        assert status == 200
        assert response["items"][0]["detail"] == {
            "_detail": "Détail indisponible (JSON invalide)"
        }
    finally:
        journal.close()
        server.shutdown()
        server.server_close()
        app.close()


def test_operations_and_audit_views_are_present_and_read_only():
    root = Path(__file__).resolve().parents[1] / "src" / "aladdino" / "ui" / "static"
    html = (root / "index.html").read_text(encoding="utf-8")
    script = (root / "app.js").read_text(encoding="utf-8")
    assert 'data-screen="operations"' in html
    assert 'data-screen="audit"' in html
    assert 'id="screen-operations"' in html
    assert 'id="screen-audit"' in html
    assert 'id="audit-filter-form"' in html
    assert 'id="audit-next"' in html
    assert "textContent" in script
    assert "/api/audit?" in script
    assert "innerHTML" not in script[script.index("/* --- DEV-037"):]


