"""DEV-049 — Anti-rejeu HELLO persistant (offline, sans socket)."""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone

import pytest

from aladdino.protocol.hello_nonce import (
    NONCE_TTL_SECONDS,
    HelloNonceStore,
    HelloReplayError,
    nonce_hash,
)

NOW = datetime(2026, 12, 30, 12, 0, tzinfo=timezone.utc)
ISSUED = "2026-12-30T11:59:30Z"


def _nonce(seed: int = 0) -> str:
    return base64.urlsafe_b64encode(bytes([seed] * 32)).decode("ascii").rstrip("=")


def test_nonce_hash_requires_canonical_256bit_base64url():
    digest = nonce_hash(_nonce(1))
    assert len(digest) == 64
    with pytest.raises(HelloReplayError):
        nonce_hash("short")
    with pytest.raises(HelloReplayError):
        nonce_hash("!" * 43)


def test_nonce_hash_is_stable_and_distinct():
    assert nonce_hash(_nonce(1)) == nonce_hash(_nonce(1))
    assert nonce_hash(_nonce(1)) != nonce_hash(_nonce(2))


def test_register_accepts_fresh_nonce(tmp_path):
    store = HelloNonceStore(tmp_path / "hello.db")
    try:
        record = store.register(
            nonce=_nonce(1),
            node_id="node-a",
            instance_id="instance-a",
            issued_at=ISSUED,
            now=NOW,
        )
        assert record.node_id == "node-a"
        assert store.is_seen(_nonce(1)) is True
        assert store.count() == 1
    finally:
        store.close()


def test_register_rejects_replay_even_after_restart(tmp_path):
    db = tmp_path / "hello.db"
    store = HelloNonceStore(db)
    try:
        store.register(
            nonce=_nonce(3),
            node_id="node-a",
            instance_id="instance-a",
            issued_at=ISSUED,
            now=NOW,
        )
    finally:
        store.close()
    reopened = HelloNonceStore(db)
    try:
        with pytest.raises(HelloReplayError, match="rejou"):
            reopened.register(
                nonce=_nonce(3),
                node_id="node-a",
                instance_id="instance-a",
                issued_at=ISSUED,
                now=NOW,
            )
        assert reopened.count() == 1
    finally:
        reopened.close()


def test_register_rejects_replay_across_different_pair(tmp_path):
    store = HelloNonceStore(tmp_path / "hello.db")
    try:
        store.register(
            nonce=_nonce(4),
            node_id="node-a",
            instance_id="instance-a",
            issued_at=ISSUED,
            now=NOW,
        )
        with pytest.raises(HelloReplayError):
            store.register(
                nonce=_nonce(4),
                node_id="node-b",
                instance_id="instance-b",
                issued_at=ISSUED,
                now=NOW,
            )
    finally:
        store.close()


def test_register_rejects_expired_nonce(tmp_path):
    store = HelloNonceStore(tmp_path / "hello.db")
    try:
        old = (NOW - timedelta(seconds=NONCE_TTL_SECONDS + 30)).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
        with pytest.raises(HelloReplayError, match="expir"):
            store.register(
                nonce=_nonce(5),
                node_id="node-a",
                instance_id="instance-a",
                issued_at=old,
                now=NOW,
            )
    finally:
        store.close()


def test_register_rejects_future_issued_at_beyond_skew(tmp_path):
    store = HelloNonceStore(tmp_path / "hello.db")
    try:
        future = (NOW + timedelta(seconds=120)).strftime("%Y-%m-%dT%H:%M:%SZ")
        with pytest.raises(HelloReplayError, match="futur"):
            store.register(
                nonce=_nonce(6),
                node_id="node-a",
                instance_id="instance-a",
                issued_at=future,
                now=NOW,
            )
    finally:
        store.close()


def test_purge_expired_frees_nonce_after_ttl(tmp_path):
    store = HelloNonceStore(tmp_path / "hello.db")
    try:
        store.register(
            nonce=_nonce(7),
            node_id="node-a",
            instance_id="instance-a",
            issued_at=ISSUED,
            now=NOW,
        )
        later = NOW + timedelta(seconds=NONCE_TTL_SECONDS + 5)
        assert store.purge_expired(now=later) == 1
        assert store.count() == 0
        store.register(
            nonce=_nonce(7),
            node_id="node-a",
            instance_id="instance-a",
            issued_at=(later - timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            now=later,
        )
    finally:
        store.close()


def test_record_serializes_and_never_exposes_nonce(tmp_path):
    store = HelloNonceStore(tmp_path / "hello.db")
    try:
        record = store.register(
            nonce=_nonce(8),
            node_id="node-a",
            instance_id="instance-a",
            issued_at=ISSUED,
            now=NOW,
        )
        data = record.to_dict()
        assert "nonce" not in data
        assert len(data["nonce_hash"]) == 64
        assert _nonce(8) not in str(data)
    finally:
        store.close()


def test_register_requires_node_id(tmp_path):
    store = HelloNonceStore(tmp_path / "hello.db")
    try:
        with pytest.raises(HelloReplayError):
            store.register(
                nonce=_nonce(9),
                node_id="",
                instance_id="instance-a",
                issued_at=ISSUED,
                now=NOW,
            )
    finally:
        store.close()
