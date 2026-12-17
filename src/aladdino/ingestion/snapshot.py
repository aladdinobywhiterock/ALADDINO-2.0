"""DEV-021 — Snapshot immutable, manifeste canonique et SHA-256."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any


def canonical_json(obj: Any) -> bytes:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class SourceRun:
    source: str
    endpoint: str
    params_hash: str
    fetched_at: str
    http_status: int | None = None
    duration_ms: int | None = None


@dataclass(frozen=True)
class SnapshotManifest:
    snapshot_id: str
    schema_version: str
    as_of: str
    source_runs: tuple[SourceRun, ...]
    record_count: int
    data_sha256: str
    supersedes_snapshot_id: str | None = None
    notes: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.snapshot_id:
            raise ValueError("snapshot_id non vide requis")
        if not self.data_sha256.startswith("sha256:") or len(self.data_sha256) != 71:
            raise ValueError("data_sha256 doit etre 'sha256:<64 hex>'")
        try:
            int(self.data_sha256.split(":", 1)[1], 16)
        except ValueError as exc:
            raise ValueError("data_sha256 doit etre hex") from exc

    def to_dict(self) -> dict[str, Any]:
        return {
            "snapshot_id": self.snapshot_id,
            "schema_version": self.schema_version,
            "as_of": self.as_of,
            "record_count": self.record_count,
            "data_sha256": self.data_sha256,
            "supersedes_snapshot_id": self.supersedes_snapshot_id,
            "source_runs": [
                {
                    "source": s.source,
                    "endpoint": s.endpoint,
                    "params_hash": s.params_hash,
                    "fetched_at": s.fetched_at,
                    "http_status": s.http_status,
                    "duration_ms": s.duration_ms,
                }
                for s in self.source_runs
            ],
            "notes": list(self.notes),
        }

    def manifest_sha256(self) -> str:
        return "sha256:" + sha256_hex(canonical_json(self.to_dict()))


def build_manifest(
    snapshot_id: str,
    schema_version: str,
    as_of: str,
    records: list[dict[str, Any]],
    source_runs: tuple[SourceRun, ...],
    supersedes_snapshot_id: str | None = None,
    notes: tuple[str, ...] = (),
) -> SnapshotManifest:
    data_bytes = canonical_json(records)
    data_hash = "sha256:" + sha256_hex(data_bytes)
    return SnapshotManifest(
        snapshot_id=snapshot_id,
        schema_version=schema_version,
        as_of=as_of,
        source_runs=source_runs,
        record_count=len(records),
        data_sha256=data_hash,
        supersedes_snapshot_id=supersedes_snapshot_id,
        notes=notes,
    )


def verify_records(records: list[dict[str, Any]], manifest: SnapshotManifest) -> bool:
    data_bytes = canonical_json(records)
    return ("sha256:" + sha256_hex(data_bytes)) == manifest.data_sha256