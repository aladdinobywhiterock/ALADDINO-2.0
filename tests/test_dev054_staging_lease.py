"""DEV-054 — Baux de staging, fencing et quotas (offline, PHASE 9)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from aladdino.storage.staging_lease import (
    StagingLeaseError,
    StagingLeaseStore,
    StagingQuota,
)

NOW = datetime(2026, 12, 30, 18, 0, tzinfo=timezone.utc)


def _store(tmp_path, **quota_kwargs):
    return StagingLeaseStore(tmp_path / "staging.db", quota=StagingQuota(**quota_kwargs))


def _acquire(store, holder="1M", **changes):
    values = dict(
        deliverable="src/module.py",
        scope="chantier-1",
        task_id="task-1",
        role="1M",
        holder=holder,
        now=NOW,
    )
    values.update(changes)
    return store.acquire(**values)


def test_acquire_returns_lease_with_monotonic_token(tmp_path):
    store = _store(tmp_path)
    try:
        lease = _acquire(store)
        assert lease.deliverable == "src/module.py"
        assert lease.fencing_token == 1
        assert lease.expires_at > lease.acquired_at
    finally:
        store.close()


def test_second_holder_is_refused_while_lease_active(tmp_path):
    store = _store(tmp_path)
    try:
        _acquire(store, holder="1M")
        with pytest.raises(StagingLeaseError, match="deja reserve"):
            _acquire(store, holder="2M", now=NOW + timedelta(seconds=30))
    finally:
        store.close()


def test_same_holder_renewal_is_idempotent_and_bumps_token(tmp_path):
    store = _store(tmp_path)
    try:
        first = _acquire(store)
        second = _acquire(store, now=NOW + timedelta(seconds=60))
        assert second.fencing_token == first.fencing_token + 1
        assert second.expires_at > first.expires_at
    finally:
        store.close()


def test_stale_fencing_token_cannot_write(tmp_path):
    store = _store(tmp_path)
    try:
        first = _acquire(store)
        _acquire(store, now=NOW + timedelta(seconds=10))
        with pytest.raises(StagingLeaseError, match="fencing"):
            store.validate_write(
                deliverable="src/module.py",
                holder="1M",
                fencing_token=first.fencing_token,
                now=NOW + timedelta(seconds=20),
            )
    finally:
        store.close()


def test_expired_lease_is_taken_over_with_higher_token(tmp_path):
    store = _store(tmp_path)
    try:
        first = _acquire(store, holder="1M", ttl_seconds=60)
        later = NOW + timedelta(seconds=120)
        second = _acquire(store, holder="2M", now=later)
        assert second.holder == "2M"
        assert second.fencing_token == first.fencing_token + 1
        with pytest.raises(StagingLeaseError, match="fencing"):
            store.validate_write(
                deliverable="src/module.py",
                holder="1M",
                fencing_token=first.fencing_token,
                now=later,
            )
        store.validate_write(
            deliverable="src/module.py",
            holder="2M",
            fencing_token=second.fencing_token,
            now=later,
        )
    finally:
        store.close()


def test_validate_write_refuses_expired_lease(tmp_path):
    store = _store(tmp_path)
    try:
        lease = _acquire(store, ttl_seconds=10)
        with pytest.raises(StagingLeaseError, match="expire"):
            store.validate_write(
                deliverable=lease.deliverable,
                holder="1M",
                fencing_token=lease.fencing_token,
                now=NOW + timedelta(seconds=60),
            )
    finally:
        store.close()


def test_release_requires_matching_token(tmp_path):
    store = _store(tmp_path)
    try:
        lease = _acquire(store)
        with pytest.raises(StagingLeaseError, match="fencing"):
            store.release(
                deliverable=lease.deliverable,
                holder="1M",
                fencing_token=lease.fencing_token + 1,
            )
        store.release(
            deliverable=lease.deliverable,
            holder="1M",
            fencing_token=lease.fencing_token,
        )
        assert store.get(lease.deliverable) is None
    finally:
        store.close()


def test_purge_expired_leases(tmp_path):
    store = _store(tmp_path)
    try:
        _acquire(store, ttl_seconds=30)
        assert store.purge_expired(now=NOW + timedelta(seconds=120)) == 1
        assert store.get("src/module.py") is None
    finally:
        store.close()


def test_deliverables_isolated_by_chantier_and_task(tmp_path):
    store = _store(tmp_path)
    try:
        _acquire(store, deliverable="a/b.py", scope="chantier-1", task_id="task-1")
        _acquire(store, deliverable="c/d.py", scope="chantier-2", task_id="task-2")
        assert store.get("a/b.py").scope == "chantier-1"
        assert store.get("c/d.py").scope == "chantier-2"
    finally:
        store.close()


def test_deliverable_traversal_is_rejected(tmp_path):
    store = _store(tmp_path)
    try:
        for bad in ("../secret", "/etc/passwd", "a/../../b", ""):
            with pytest.raises(StagingLeaseError):
                _acquire(store, deliverable=bad)
    finally:
        store.close()


def test_missing_scope_or_holder_is_rejected(tmp_path):
    store = _store(tmp_path)
    try:
        with pytest.raises(StagingLeaseError):
            _acquire(store, scope="")
        with pytest.raises(StagingLeaseError):
            _acquire(store, holder="")
        with pytest.raises(StagingLeaseError):
            _acquire(store, task_id="")
    finally:
        store.close()


def test_quota_accepts_valid_file_set(tmp_path):
    store = _store(tmp_path, max_bytes=100, max_files=3, max_depth=2)
    try:
        store.check_quota([("a.py", 10), ("b.py", 20), ("dir/c.py", 30)])
    finally:
        store.close()


def test_quota_rejects_oversized_set(tmp_path):
    store = _store(tmp_path, max_bytes=50, max_files=5, max_depth=2)
    try:
        with pytest.raises(StagingLeaseError, match="octets"):
            store.check_quota([("a.py", 40), ("b.py", 20)])
    finally:
        store.close()


def test_quota_rejects_too_many_files(tmp_path):
    store = _store(tmp_path, max_bytes=1000, max_files=2, max_depth=2)
    try:
        with pytest.raises(StagingLeaseError, match="fichiers"):
            store.check_quota([("a.py", 1), ("b.py", 1), ("c.py", 1)])
    finally:
        store.close()


def test_quota_rejects_deep_path(tmp_path):
    store = _store(tmp_path, max_bytes=1000, max_files=10, max_depth=2)
    try:
        with pytest.raises(StagingLeaseError, match="profondeur"):
            store.check_quota([("a/b/c/d.py", 1)])
        with pytest.raises(StagingLeaseError):
            store.check_quota([("a/../b.py", 1)])
    finally:
        store.close()


def test_quota_rejects_invalid_parameters():
    with pytest.raises(StagingLeaseError):
        StagingQuota(max_bytes=0)
    with pytest.raises(StagingLeaseError):
        StagingQuota(max_files=-1)
    with pytest.raises(StagingLeaseError):
        StagingQuota(lease_ttl_seconds=True)  # type: ignore[arg-type]


def test_lease_serializes_without_secret(tmp_path):
    store = _store(tmp_path)
    try:
        data = _acquire(store).to_dict()
        assert data["holder"] == "1M"
        assert set(data) == {
            "deliverable", "scope", "task_id", "role", "holder",
            "fencing_token", "acquired_at", "expires_at",
        }
    finally:
        store.close()
