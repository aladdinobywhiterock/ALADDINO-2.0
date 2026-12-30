"""DEV-050 — Stockage d'artefacts adressé par contenu (offline, PHASE 4)."""
from __future__ import annotations

import hashlib

import pytest

from aladdino.storage.artifact_store import (
    ArtifactError,
    ArtifactPathError,
    ArtifactStore,
    artifact_uri,
    parse_artifact_uri,
    sha256_bytes,
    validate_logical_name,
)


def test_sha256_matches_hashlib():
    data = b"preuve-1"
    assert sha256_bytes(data) == hashlib.sha256(data).hexdigest()


def test_put_get_roundtrip(tmp_path):
    store = ArtifactStore(tmp_path / "artifacts")
    data = b"contenu verifie"
    metadata = store.put(data, logical_name="preuve.txt")
    assert metadata.sha256 == hashlib.sha256(data).hexdigest()
    assert metadata.uri.startswith("artifact://sha256/")
    assert store.get(metadata.sha256) == data
    assert parse_artifact_uri(metadata.uri) == metadata.sha256


def test_put_is_idempotent_by_content(tmp_path):
    store = ArtifactStore(tmp_path / "artifacts")
    first = store.put(b"same", logical_name="a.bin")
    second = store.put(b"same", logical_name="b.bin")
    assert first.sha256 == second.sha256
    assert store.count() == 1


def test_invalid_logical_names_are_rejected(tmp_path):
    store = ArtifactStore(tmp_path / "artifacts")
    for name in ("../escape", "a/b", "a\\b", ".hidden", "", "..", "a b"):
        with pytest.raises(ArtifactPathError):
            store.put(b"data", logical_name=name)


def test_invalid_artifact_uri_is_rejected():
    with pytest.raises(ArtifactError):
        parse_artifact_uri("artifact://sha256/not-a-hash")
    with pytest.raises(ArtifactError):
        artifact_uri("XYZ")


def test_missing_artifact_raises(tmp_path):
    store = ArtifactStore(tmp_path / "artifacts")
    with pytest.raises(ArtifactError):
        store.get("a" * 64)


def test_corrupted_cache_is_detected_on_read(tmp_path):
    store = ArtifactStore(tmp_path / "artifacts")
    metadata = store.put(b"original", logical_name="proof.bin")
    path = store.open_path(metadata.sha256)
    path.write_bytes(b"tampered")
    with pytest.raises(ArtifactError, match="hash"):
        store.get(metadata.sha256)
    assert store.contains(metadata.sha256) is False


def test_symlink_in_cache_is_refused(tmp_path):
    store = ArtifactStore(tmp_path / "artifacts")
    metadata = store.put(b"original", logical_name="proof.bin")
    target = store.open_path(metadata.sha256)
    target.unlink()
    try:
        target.symlink_to(tmp_path)  # type: ignore[attr-defined]
    except (OSError, NotImplementedError):
        pytest.skip("symlink non supporté sur cette plateforme")
    with pytest.raises(ArtifactPathError):
        store.get(metadata.sha256)


def test_oversized_artifact_is_rejected(tmp_path, monkeypatch):
    import aladdino.storage.artifact_store as module

    monkeypatch.setattr(module, "MAX_ARTIFACT_BYTES", 4)
    store = ArtifactStore(tmp_path / "artifacts")
    with pytest.raises(ArtifactError, match="volumineux"):
        store.put(b"12345", logical_name="big.bin")


def test_unknown_or_malformed_hash_never_resolves(tmp_path):
    store = ArtifactStore(tmp_path / "artifacts")
    for bad in ("../secret", "a" * 63, "A" * 64, ""):
        with pytest.raises(ArtifactError):
            store.open_path(bad)
        assert store.contains(bad) is False


def test_logical_name_validation_accepts_plain_names():
    for name in ("preuve.txt", "a-1.bin", "x_y", "A0"):
        assert validate_logical_name(name) == name
