"""DEV-033 — Sandbox fichiers pour les operations reelles."""
from __future__ import annotations

from pathlib import Path


class SandboxError(ValueError):
    pass


class Sandbox:
    def __init__(self, root: str | Path) -> None:
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        for sub in ("staging", "canonical", "deploy", "deploy_backup"):
            (self.root / sub).mkdir(exist_ok=True)

    def resolve_inside(self, rel: str) -> Path:
        if not rel or not str(rel).strip():
            raise SandboxError("chemin vide")
        p = (self.root / rel).resolve()
        try:
            p.relative_to(self.root)
        except ValueError:
            raise SandboxError(f"path hors sandbox: {rel}")
        return p