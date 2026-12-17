"""Tests DEV-022 — ALADDINO LINK : enveloppe, canonical hash, idempotence, state machine."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from aladdino.protocol.canonical import canonical_json, payload_hash, sha256_prefixed
from aladdino.protocol.envelope import (
    EnvelopeError,
    Endpoint,
    MessageEnvelope,
    build_envelope,
)
from aladdino.protocol.idempotency import (
    IdempotencyConflict,
    IdempotencyStore,
)
from aladdino.protocol.message_types import (
    FORBIDDEN_MESSAGE_TYPES,
    KNOWN_ROLES,
    MessageType,
)
from aladdino.protocol.state_machine import (
    TERMINAL_STATES,
    TaskState,
    TransitionError,
    assert_transition,
    can_transition,
)


def _now_plus(hours: int) -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat()


def _make_envelope(
    message_id: str = "msg-1",
    key: str = "delib-1:OPINION:key-1",
    mtype: MessageType = MessageType.OPINION,
    payload: dict | None = None,
    **kwargs,
) -> MessageEnvelope:
    if payload is None:
        payload = {"opinion_id": "op-1", "stance": "LONG"}
    return build_envelope(
        message_id=message_id,
        idempotency_key=key,
        sender=Endpoint("node-a", "1M", "inst-1"),
        recipient=Endpoint("main-lead", "MAIN-LEAD"),
        message_type=mtype,
        created_at=_now_plus(0),
        expires_at=_now_plus(1),
        payload=payload,
        **kwargs,
    )


# --- canonical ---

def test_canonical_json_is_deterministic():
    a = {"b": 1, "a": {"y": 2, "x": 3}}
    b = {"a": {"x": 3, "y": 2}, "b": 1}
    assert canonical_json(a) == canonical_json(b)


def test_canonical_json_compact():
    assert canonical_json({"a": 1, "b": 2}) == b'{"a":1,"b":2}'


def test_payload_hash_prefix():
    h = payload_hash({"x": 1})
    assert h.startswith("sha256:")
    assert len(h) == 71


def test_sha256_prefixed_stable():
    assert sha256_prefixed(b"hello") == sha256_prefixed(b"hello")
    assert sha256_prefixed(b"hello") != sha256_prefixed(b"world")


# --- message types / roles ---

def test_forbidden_types_not_in_enum():
    for t in FORBIDDEN_MESSAGE_TYPES:
        with pytest.raises(ValueError):
            MessageType(t)


def test_known_roles_contains_key_actors():
    for r in ("HUMAIN", "MAIN-LEAD", "ORCHESTRATOR", "1M", "2M", "ANALYST"):
        assert r in KNOWN_ROLES


# --- endpoint ---

def test_endpoint_rejects_empty_node():
    with pytest.raises(EnvelopeError):
        Endpoint("", "MAIN-LEAD")


def test_endpoint_rejects_unknown_role():
    with pytest.raises(EnvelopeError):
        Endpoint("n1", "PIRATE")


def test_endpoint_instance_id_optional():
    e = Endpoint("n1", "1M")
    assert e.instance_id is None
    e2 = Endpoint("n1", "1M", "inst-1")
    assert e2.instance_id == "inst-1"


# --- envelope ---

def test_build_envelope_ok():
    env = _make_envelope()
    assert env.protocol == "ALADDINO-LINK"
    assert env.protocol_version == "1.0"
    assert env.message_type is MessageType.OPINION


def test_envelope_hash_matches_payload():
    payload = {"a": 1, "b": [1, 2, 3]}
    env = build_envelope(
        message_id="m", idempotency_key="s:o:k",
        sender=Endpoint("n", "1M"), recipient=Endpoint("r", "MAIN-LEAD"),
        message_type=MessageType.TASK,
        created_at=_now_plus(0), expires_at=_now_plus(1),
        payload=payload,
    )
    assert env.payload_sha256 == payload_hash(payload)
    assert env.payload_size_bytes == len(canonical_json(payload))


def test_envelope_rejects_bad_protocol():
    env = _make_envelope()
    with pytest.raises(EnvelopeError):
        MessageEnvelope(
            message_id=env.message_id,
            idempotency_key=env.idempotency_key,
            sender=env.sender, recipient=env.recipient,
            message_type=env.message_type,
            created_at=env.created_at, expires_at=env.expires_at,
            payload=env.payload,
            payload_sha256=env.payload_sha256,
            payload_size_bytes=env.payload_size_bytes,
            protocol="NOT-ALADDINO",
        )


def test_envelope_rejects_empty_message_id():
    with pytest.raises(EnvelopeError):
        _make_envelope(message_id="")


def test_envelope_rejects_bad_idempotency_key():
    with pytest.raises(EnvelopeError):
        _make_envelope(key="no-colons-here")


def test_envelope_rejects_expires_before_created():
    with pytest.raises(EnvelopeError):
        build_envelope(
            message_id="m", idempotency_key="s:o:k",
            sender=Endpoint("n", "1M"), recipient=Endpoint("r", "MAIN-LEAD"),
            message_type=MessageType.TASK,
            created_at=_now_plus(2), expires_at=_now_plus(1),
            payload={},
        )


def test_envelope_rejects_hash_mismatch():
    env = _make_envelope()
    with pytest.raises(EnvelopeError):
        MessageEnvelope(
            message_id=env.message_id,
            idempotency_key=env.idempotency_key,
            sender=env.sender, recipient=env.recipient,
            message_type=env.message_type,
            created_at=env.created_at, expires_at=env.expires_at,
            payload=env.payload,
            payload_sha256="sha256:" + "0" * 64,
            payload_size_bytes=env.payload_size_bytes,
        )


def test_envelope_is_expired():
    env = _make_envelope()
    future = datetime.now(timezone.utc) + timedelta(hours=2)
    assert env.is_expired(future) is True
    past = datetime.now(timezone.utc) - timedelta(hours=2)
    assert env.is_expired(past) is False


def test_envelope_canonical_hash_stable():
    env = _make_envelope()
    h1 = env.canonical_hash()
    h2 = env.canonical_hash()
    assert h1 == h2
    assert h1.startswith("sha256:")


def test_envelope_roundtrip_dict():
    env = _make_envelope()
    d = env.to_dict()
    assert d["message_type"] == "OPINION"
    assert d["protocol"] == "ALADDINO-LINK"
    assert d["sender"]["role"] == "1M"


# --- idempotency ---

def test_idempotency_first_accept_returns_created(tmp_path):
    store = IdempotencyStore(tmp_path / "idem.db")
    try:
        created, record = store.accept(
            key="k1", payload_sha256="sha256:" + "a" * 64, message_id="m1",
        )
        assert created is True
        assert record.key == "k1"
        assert record.ack_at is None
    finally:
        store.close()


def test_idempotency_replay_returns_existing(tmp_path):
    store = IdempotencyStore(tmp_path / "idem.db")
    try:
        store.accept(key="k1", payload_sha256="sha256:" + "a" * 64, message_id="m1")
        created, record = store.accept(
            key="k1", payload_sha256="sha256:" + "a" * 64, message_id="m1-dup",
        )
        assert created is False
        assert record.message_id == "m1"
    finally:
        store.close()


def test_idempotency_conflict_on_different_hash(tmp_path):
    store = IdempotencyStore(tmp_path / "idem.db")
    try:
        store.accept(key="k1", payload_sha256="sha256:" + "a" * 64, message_id="m1")
        with pytest.raises(IdempotencyConflict):
            store.accept(
                key="k1", payload_sha256="sha256:" + "b" * 64, message_id="m2",
            )
    finally:
        store.close()


def test_idempotency_record_ack_durable(tmp_path):
    db = tmp_path / "idem.db"
    store = IdempotencyStore(db)
    try:
        store.accept(key="k1", payload_sha256="sha256:" + "a" * 64, message_id="m1")
        assert store.record_ack("k1", result='{"ok": true}') is True
    finally:
        store.close()
    # reopen : ack doit etre present
    store2 = IdempotencyStore(db)
    try:
        rec = store2.get("k1")
        assert rec is not None
        assert rec.ack_at is not None
        assert rec.result_json == '{"ok": true}'
    finally:
        store2.close()


def test_idempotency_record_ack_unknown_key(tmp_path):
    store = IdempotencyStore(tmp_path / "idem.db")
    try:
        assert store.record_ack("nope") is False
    finally:
        store.close()


def test_idempotency_count(tmp_path):
    store = IdempotencyStore(tmp_path / "idem.db")
    try:
        assert store.count() == 0
        store.accept(key="k1", payload_sha256="sha256:" + "a" * 64, message_id="m1")
        store.accept(key="k2", payload_sha256="sha256:" + "b" * 64, message_id="m2")
        assert store.count() == 2
    finally:
        store.close()


# --- state machine ---

def test_transition_happy_path():
    seq = [
        TaskState.CREATED, TaskState.AUTHORIZED, TaskState.QUEUED,
        TaskState.DISPATCHED, TaskState.ACKNOWLEDGED, TaskState.RUNNING,
        TaskState.RESULT_READY, TaskState.VALIDATING, TaskState.VERIFIED,
        TaskState.CLOSED,
    ]
    for i in range(len(seq) - 1):
        assert can_transition(seq[i], seq[i + 1]) is True


def test_transition_error_to_verified_forbidden():
    assert can_transition(TaskState.ERROR, TaskState.VERIFIED) is False
    with pytest.raises(TransitionError):
        assert_transition(TaskState.ERROR, TaskState.VERIFIED)


def test_transition_cancelled_to_running_forbidden():
    assert can_transition(TaskState.CANCELLED, TaskState.RUNNING) is False


def test_terminal_states_block_all():
    for state in TERMINAL_STATES:
        for target in TaskState:
            if target is state:
                continue
            assert can_transition(state, target) is False


def test_created_to_running_forbidden():
    assert can_transition(TaskState.CREATED, TaskState.RUNNING) is False


def test_verified_to_closed_ok():
    assert can_transition(TaskState.VERIFIED, TaskState.CLOSED) is True


def test_assert_transition_raises_on_forbidden():
    with pytest.raises(TransitionError):
        assert_transition(TaskState.CLOSED, TaskState.CREATED)