"""DEV-048 — Retry borné et DLQ locale LINK (offline, sans socket)."""
from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

import pytest

from aladdino.protocol.dlq import (
    BACKOFF_CAP_SECONDS,
    BACKOFF_INITIAL_SECONDS,
    DEFAULT_MAX_ATTEMPTS,
    DLQ_RETENTION_DAYS,
    DeadLetterQueue,
    DeadLetterQueueError,
    LinkErrorCode,
    RetryContext,
    compute_backoff_seconds,
    decide_retry,
    is_retryable,
    normalize_error_code,
)

NOW = datetime(2026, 12, 30, 12, 0, tzinfo=timezone.utc)
HASH = "sha256:" + "a" * 64


def _context(**changes):
    values = dict(
        attempts=1,
        first_attempt_at="2026-12-30T11:00:00Z",
        expires_at="2026-12-30T13:00:00Z",
    )
    values.update(changes)
    return RetryContext(**values)


def test_error_code_normalization_is_closed():
    assert normalize_error_code("timeout") is LinkErrorCode.TIMEOUT
    assert normalize_error_code("something-unknown") is LinkErrorCode.INTERNAL_REDACTED
    assert normalize_error_code(None) is LinkErrorCode.INTERNAL_REDACTED


def test_retryable_is_limited_to_transient_codes():
    assert is_retryable("TIMEOUT")
    assert is_retryable("STORAGE_BUSY")
    assert is_retryable("TEMPORARY_UNAVAILABLE")
    assert not is_retryable("ACL_DENIED")
    assert not is_retryable("SCHEMA_INVALID")
    assert not is_retryable("IDEMPOTENCY_CONFLICT")


def test_backoff_grows_and_is_capped():
    delays = [
        compute_backoff_seconds(n, jitter_fraction=0.0)
        for n in (1, 2, 3, 4, 5, 6)
    ]
    assert delays[0] == BACKOFF_INITIAL_SECONDS
    assert delays[1] == 2
    assert delays[4] == 16
    assert delays[5] == BACKOFF_CAP_SECONDS


def test_backoff_rejects_invalid_parameters():
    with pytest.raises(ValueError):
        compute_backoff_seconds(0)
    with pytest.raises(ValueError):
        compute_backoff_seconds(1, base_delay_seconds=10, max_delay_seconds=5)
    with pytest.raises(ValueError):
        compute_backoff_seconds(1, jitter_fraction=1.5)


def test_jitter_stays_within_declared_bounds():
    rng = random.Random(42)
    for _ in range(50):
        delay = compute_backoff_seconds(1, jitter_fraction=0.25, rng=rng)
        assert BACKOFF_INITIAL_SECONDS <= delay <= BACKOFF_INITIAL_SECONDS * 1.25


def test_decide_retry_refuses_terminal_errors():
    decision = decide_retry(_context(), "ACL_DENIED", now=NOW)
    assert decision.retry is False
    assert decision.next_attempt_at is None
    assert decision.error_code is LinkErrorCode.ACL_DENIED


def test_decide_retry_refuses_when_attempts_exhausted():
    decision = decide_retry(_context(attempts=DEFAULT_MAX_ATTEMPTS), "TIMEOUT", now=NOW)
    assert decision.retry is False
    assert "epuisees" in decision.reason


def test_decide_retry_schedules_next_attempt_before_expiry():
    decision = decide_retry(_context(), "TIMEOUT", now=NOW, rng=random.Random(1))
    assert decision.retry is True
    assert decision.next_attempt_at is not None
    assert decision.next_attempt_at > "2026-12-30T12:00:00Z"


def test_decide_retry_refuses_expired_message():
    decision = decide_retry(
        _context(expires_at="2026-12-30T11:59:00Z"), "TIMEOUT", now=NOW
    )
    assert decision.retry is False
    assert "expire" in decision.reason


def test_decide_retry_refuses_when_next_attempt_after_expiry():
    decision = decide_retry(
        _context(
            expires_at="2026-12-30T12:00:02Z",
            base_delay_seconds=5,
            jitter_fraction=0.0,
        ),
        "TIMEOUT",
        now=NOW,
        rng=random.Random(1),
    )
    assert decision.retry is False
    assert "expiration" in decision.reason


def test_decide_retry_requires_timezone():
    with pytest.raises(ValueError):
        decide_retry(_context(), "TIMEOUT", now=datetime(2026, 12, 30, 12, 0))


def _enqueue(queue: DeadLetterQueue, **overrides):
    values = dict(
        message_id="msg-1",
        idempotency_key="key-1",
        canonical_hash=HASH,
        node_id="node-a",
        message_type="TASK",
        attempt_count=5,
        last_error_code="TIMEOUT",
        created_at="2026-12-30T11:00:00Z",
    )
    values.update(overrides)
    return queue.enqueue(**values)


def test_dlq_enqueue_persists_only_metadata(tmp_path):
    queue = DeadLetterQueue(tmp_path / "dlq.db")
    try:
        entry = _enqueue(queue)
        assert entry["status"] == "PENDING"
        assert entry["message_type"] == "TASK"
        assert "payload" not in entry
        assert "secret" not in entry
        assert entry["last_error_code"] == "TIMEOUT"
    finally:
        queue.close()


def test_dlq_rejects_duplicate_message(tmp_path):
    queue = DeadLetterQueue(tmp_path / "dlq.db")
    try:
        _enqueue(queue)
        with pytest.raises(DeadLetterQueueError):
            _enqueue(queue)
    finally:
        queue.close()


def test_dlq_enforces_capacity(tmp_path):
    queue = DeadLetterQueue(tmp_path / "dlq.db", max_entries=1)
    try:
        _enqueue(queue, message_id="msg-1")
        with pytest.raises(DeadLetterQueueError):
            _enqueue(queue, message_id="msg-2")
    finally:
        queue.close()


def test_dlq_rejects_invalid_metadata(tmp_path):
    queue = DeadLetterQueue(tmp_path / "dlq.db")
    try:
        with pytest.raises(DeadLetterQueueError):
            _enqueue(queue, canonical_hash="not-a-hash")
        with pytest.raises(DeadLetterQueueError):
            _enqueue(queue, attempt_count=0)
        with pytest.raises(DeadLetterQueueError):
            _enqueue(queue, message_id="")
    finally:
        queue.close()


def test_dlq_unknown_error_code_is_redacted(tmp_path):
    queue = DeadLetterQueue(tmp_path / "dlq.db")
    try:
        entry = _enqueue(queue, last_error_code="Traceback: secret=abc")
        assert entry["last_error_code"] == "INTERNAL_REDACTED"
    finally:
        queue.close()


def test_dlq_replay_requires_explicit_authorization(tmp_path):
    queue = DeadLetterQueue(tmp_path / "dlq.db")
    try:
        entry = _enqueue(queue)
        with pytest.raises(DeadLetterQueueError, match="REPLAY_DLQ_ENTRY"):
            queue.replay(entry["entry_id"], authorized=False)
        assert queue.get(entry["entry_id"])["status"] == "PENDING"
        replayed = queue.replay(entry["entry_id"], authorized=True)
        assert replayed["status"] == "REPLAYED"
        with pytest.raises(DeadLetterQueueError):
            queue.replay(entry["entry_id"], authorized=True)
    finally:
        queue.close()


def test_dlq_replay_emits_audit_trace_without_payload(tmp_path):
    queue = DeadLetterQueue(tmp_path / "dlq.db")
    events = []
    try:
        entry = _enqueue(queue)
        queue.replay(entry["entry_id"], authorized=True, on_audit=events.append)
        assert events and events[0]["event"] == "REPLAY_DLQ_ENTRY"
        assert "payload" not in events[0]
    finally:
        queue.close()


def test_dlq_purges_expired_entries(tmp_path):
    queue = DeadLetterQueue(tmp_path / "dlq.db")
    try:
        _enqueue(queue, created_at="2026-01-01T00:00:00Z")
        _enqueue(queue, message_id="msg-2", created_at="2026-12-30T11:00:00Z")
        expired = queue.purge_expired(now=NOW)
        assert expired == 1
        assert queue.count(status="PENDING") == 1
        assert queue.count(status="EXPIRED") == 1
    finally:
        queue.close()


def test_dlq_list_is_bounded_and_ordered(tmp_path):
    queue = DeadLetterQueue(tmp_path / "dlq.db")
    try:
        _enqueue(queue, message_id="msg-b", created_at="2026-12-30T10:00:00Z")
        _enqueue(queue, message_id="msg-a", created_at="2026-12-30T09:00:00Z")
        items = queue.list(limit=10)
        assert [item["message_id"] for item in items] == ["msg-a", "msg-b"]
        with pytest.raises(DeadLetterQueueError):
            queue.list(limit=0)
    finally:
        queue.close()
