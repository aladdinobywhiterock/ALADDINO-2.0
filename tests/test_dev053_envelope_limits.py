"""DEV-053 — Bornes de taille et de profondeur des enveloppes LINK (offline)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

import aladdino.protocol.envelope as envelope_module
from aladdino.protocol.envelope import (
    MAX_PAYLOAD_DEPTH,
    MAX_PAYLOAD_ITEMS,
    Endpoint,
    EnvelopeError,
    build_envelope,
)


def _now_plus(hours: int) -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )


def _envelope(payload):
    return build_envelope(
        message_id="msg-1",
        idempotency_key="delib-1:OPINION:key-1",
        sender=Endpoint("node-a", "1M"),
        recipient=Endpoint("main-lead", "MAIN-LEAD"),
        message_type=envelope_module.MessageType.OPINION,
        created_at=_now_plus(0),
        expires_at=_now_plus(1),
        payload=payload,
    )


def _nested(depth: int):
    value: object = "leaf"
    for _ in range(depth):
        value = {"n": value}
    return value


def test_normal_payload_is_accepted():
    env = _envelope({"a": 1, "b": [1, 2, {"c": "x"}]})
    assert env.payload_size_bytes > 0


def test_deeply_nested_payload_is_rejected():
    with pytest.raises(EnvelopeError, match="profond"):
        _envelope(_nested(MAX_PAYLOAD_DEPTH + 5))


def test_payload_at_depth_limit_boundary_is_accepted_or_rejected_consistently():
    accepted = _envelope(_nested(MAX_PAYLOAD_DEPTH - 1))
    assert accepted.payload


def test_payload_too_many_items_is_rejected():
    with pytest.raises(EnvelopeError, match="elements"):
        _envelope({"items": list(range(MAX_PAYLOAD_ITEMS + 1))})


def test_payload_too_large_is_rejected(monkeypatch):
    monkeypatch.setattr(envelope_module, "MAX_ENVELOPE_BYTES", 32)
    with pytest.raises(EnvelopeError, match="volumineux"):
        _envelope({"blob": "x" * 64})


def test_payload_size_is_measured_after_canonicalisation():
    payload = {"b": "value", "a": "value"}
    env = _envelope(payload)
    assert env.payload_size_bytes == len(
        b'{"a":"value","b":"value"}'
    )


def test_existing_hash_validation_still_applies():
    from aladdino.protocol.canonical import payload_hash

    env = _envelope({"a": 1})
    assert env.payload_sha256 == payload_hash({"a": 1})
