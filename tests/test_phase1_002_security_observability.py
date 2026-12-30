"""PHASE1-002 — structured secret redaction and audit safety."""

import json

from aladdino.adapters.security_guard import redact_secrets, redact_sensitive_data
from aladdino.orchestration.audit_journal import AuditJournal


def test_redacts_common_provider_token_formats():
    samples = (
        "Bearer abc.def-ghi_123",
        "sk-proj-abcdefghijklmnop",
        "sk-ant-api03-abcdefghijklmnop",
        "ghp_abcdefghijklmnop",
        "github_pat_abcdefghijklmnop",
        "AKIA1234567890ABCDEF",
        "AIza1234567890abcdefghijklmnopqrstuvwxyz",
    )
    for sample in samples:
        assert sample not in redact_secrets(f"provider error: {sample}")


def test_redacts_explicit_secrets_and_nested_structured_fields():
    secret = "local-secret-value"
    payload = {
        "provider": "remote_api",
        "authorization": f"Bearer {secret}",
        "nested": [
            {"api_key": secret, "message": f"failed with {secret}"},
            {"attempt": 2, "password": "dont-store-this"},
        ],
    }

    cleaned = redact_sensitive_data(payload, extra_secrets=(secret,))

    assert cleaned["provider"] == "remote_api"
    assert cleaned["authorization"] == "[REDACTED]"
    assert cleaned["nested"][0]["api_key"] == "[REDACTED]"
    assert secret not in cleaned["nested"][0]["message"]
    assert cleaned["nested"][1]["attempt"] == 2
    assert cleaned["nested"][1]["password"] == "[REDACTED]"
    assert payload["nested"][0]["api_key"] == secret


def test_audit_journal_persists_redacted_details(tmp_path):
    journal = AuditJournal(tmp_path / "audit.db")
    secret = "audit-secret-value"
    journal.record(
        operation_id="model.sk-proj-abcdefghijklmnop",
        outcome="FAILED",
        detail={
            "api_key": secret,
            "message": f"provider rejected credential {secret}",
            "attempt": 1,
        },
    )

    events = journal.list()
    serialized = json.dumps(events, ensure_ascii=False)
    assert secret not in serialized
    assert "[REDACTED]" in serialized
    assert events[0]["detail"].find("[REDACTED]") >= 0
    journal.close()
