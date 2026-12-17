"""DEV-033 — Operations reelles (merge / deploy / rollback) dans le sandbox."""
from __future__ import annotations

import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from aladdino.orchestration.audit_journal import AuditJournal
from aladdino.orchestration.sandbox import Sandbox, SandboxError


@dataclass(frozen=True)
class OperationResult:
    ok: bool
    status: str
    detail: dict
    error: str | None = None


def _reject(error: str) -> OperationResult:
    return OperationResult(False, "REJECTED", {}, error)


def op_merge_staging_to_canonical(
    args: dict, sandbox: Sandbox, audit: AuditJournal,
    *, role: str | None = None, go_id: str | None = None,
) -> OperationResult:
    staging_rel = args.get("staging_path", "")
    canonical_branch = args.get("canonical_branch", "")
    if not canonical_branch:
        return _reject("canonical_branch requis")
    try:
        staging = sandbox.resolve_inside(staging_rel)
        target_dir = sandbox.resolve_inside(f"canonical/{canonical_branch}")
    except SandboxError as exc:
        return _reject(str(exc))
    if not staging.exists():
        return _reject(f"staging_path introuvable: {staging_rel}")
    target_dir.mkdir(parents=True, exist_ok=True)
    copied: list[str] = []
    if staging.is_dir():
        for src in staging.rglob("*"):
            if src.is_file():
                rel = src.relative_to(staging)
                dst = target_dir / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                copied.append(str(rel))
    elif staging.is_file():
        dst = target_dir / staging.name
        shutil.copy2(staging, dst)
        copied.append(staging.name)
    event_id = audit.record(
        operation_id="merge_staging_to_canonical", outcome="EXECUTED",
        role=role, go_id=go_id, target=str(target_dir),
        detail={"files_copied": len(copied)},
    )
    return OperationResult(True, "EXECUTED", {
        "files_copied": len(copied),
        "target": str(target_dir),
        "audit_id": event_id,
    })


def op_deploy_pilot(
    args: dict, sandbox: Sandbox, audit: AuditJournal,
    *, role: str | None = None, go_id: str | None = None,
) -> OperationResult:
    artifact_sha = args.get("artifact_sha256", "")
    target_name = args.get("target", "")
    if not target_name:
        return _reject("target requis")
    try:
        target = sandbox.resolve_inside(f"deploy/{target_name}")
    except SandboxError as exc:
        return _reject(str(exc))
    target.parent.mkdir(parents=True, exist_ok=True)
    # Cherche l'artefact dans canonical/
    canonical_root = sandbox.root / "canonical"
    candidates = list(canonical_root.rglob("*")) if canonical_root.exists() else []
    candidate_files = [c for c in candidates if c.is_file()]
    src: Path | None = None
    if artifact_sha:
        prefix = artifact_sha.split(":", 1)[-1][:16]
        for c in candidate_files:
            if prefix in c.name or prefix in c.stem:
                src = c
                break
    if src is None:
        for c in candidate_files:
            if c.name == target_name:
                src = c
                break
    if src is None:
        return _reject("artefact introuvable dans canonical/")
    backup_path: Path | None = None
    if target.exists():
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
        backup_rel = f"deploy_backup/{target_name}.{ts}"
        backup_path = sandbox.resolve_inside(backup_rel)
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, backup_path)
    shutil.copy2(src, target)
    event_id = audit.record(
        operation_id="deploy_pilot", outcome="EXECUTED",
        role=role, go_id=go_id, target=str(target),
        detail={
            "artifact": src.name,
            "backup": str(backup_path) if backup_path else None,
        },
    )
    return OperationResult(True, "EXECUTED", {
        "target": str(target),
        "artifact": src.name,
        "backup": str(backup_path) if backup_path else None,
        "audit_id": event_id,
    })


def op_rollback_deploy(
    args: dict, sandbox: Sandbox, audit: AuditJournal,
    *, role: str | None = None, go_id: str | None = None,
) -> OperationResult:
    target_name = args.get("target", "")
    to_version = args.get("to_version", "")
    if not target_name or not to_version:
        return _reject("target et to_version requis")
    try:
        target = sandbox.resolve_inside(f"deploy/{target_name}")
        backup = sandbox.resolve_inside(f"deploy_backup/{target_name}.{to_version}")
    except SandboxError as exc:
        return _reject(str(exc))
    if not backup.exists():
        return _reject(f"backup introuvable: {target_name} @ {to_version}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(backup, target)
    event_id = audit.record(
        operation_id="rollback_deploy", outcome="EXECUTED",
        role=role, go_id=go_id, target=str(target),
        detail={"to_version": to_version},
    )
    return OperationResult(True, "EXECUTED", {
        "target": str(target),
        "to_version": to_version,
        "audit_id": event_id,
    })