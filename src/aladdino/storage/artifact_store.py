"""DEV-050 — Stockage d'artefacts adressé par contenu (roadmap PHASE 4, offline).

Stockage local uniquement : aucune I/O réseau, aucun socket. Les artefacts sont
identifiés par leur SHA-256 calculé sur les octets exacts ; l'URI stable est
``artifact://sha256/<hex>``. Les chemins bruts, traversées ``..``, chemins
absolus et symlinks sortant de la racine sont refusés ; l'écriture est atomique
(fichier temporaire puis ``os.replace``) après vérification du hash.
"""
from __future__ import annotations

import hashlib
import os
import re
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ARTIFACT_URI_PREFIX = "artifact://sha256/"
MAX_ARTIFACT_BYTES = 64 * 1024 * 1024
_SHA256_HEX_RE = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)
_LOGICAL_NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}\Z", re.ASCII)


class ArtifactError(ValueError):
    """Artefact refusé : nom invalide, hash incohérent ou taille hors bornes."""


class ArtifactPathError(ArtifactError):
    """Chemin refusé : traversée, chemin absolu ou symlink hors racine."""


@dataclass(frozen=True)
class ArtifactMetadata:
    """Métadonnées minimales d'un artefact stocké."""

    sha256: str
    size_bytes: int
    logical_name: str
    media_type: str = "application/octet-stream"

    @property
    def uri(self) -> str:
        return f"{ARTIFACT_URI_PREFIX}{self.sha256}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "uri": self.uri,
            "sha256": self.sha256,
            "size_bytes": self.size_bytes,
            "logical_name": self.logical_name,
            "media_type": self.media_type,
        }


def validate_logical_name(name: str) -> str:
    """Valide un nom logique simple ; refuse tout séparateur ou traversée."""
    if not isinstance(name, str) or not name.strip():
        raise ArtifactPathError("nom logique requis")
    if "/" in name or "\\" in name or ".." in name or name.startswith("."):
        raise ArtifactPathError(f"nom logique interdit: {name!r}")
    if not _LOGICAL_NAME_RE.fullmatch(name):
        raise ArtifactPathError(f"nom logique invalide: {name!r}")
    return name


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def artifact_uri(digest: str) -> str:
    if not isinstance(digest, str) or not _SHA256_HEX_RE.fullmatch(digest):
        raise ArtifactError(f"hash sha256 invalide: {digest!r}")
    return f"{ARTIFACT_URI_PREFIX}{digest}"


def parse_artifact_uri(uri: str) -> str:
    if not isinstance(uri, str) or not uri.startswith(ARTIFACT_URI_PREFIX):
        raise ArtifactError("URI artifact invalide")
    digest = uri[len(ARTIFACT_URI_PREFIX):]
    if not _SHA256_HEX_RE.fullmatch(digest):
        raise ArtifactError("URI artifact invalide")
    return digest


class ArtifactStore:
    """Cache local adressé par contenu, avec vérification au hit."""

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _path_for(self, digest: str) -> Path:
        if not _SHA256_HEX_RE.fullmatch(digest):
            raise ArtifactError("hash sha256 invalide")
        path = (self.root / digest[:2] / digest).resolve()
        try:
            path.relative_to(self.root)
        except ValueError as exc:
            raise ArtifactPathError("chemin hors racine") from exc
        return path

    def put(
        self,
        data: bytes,
        *,
        logical_name: str,
        media_type: str = "application/octet-stream",
    ) -> ArtifactMetadata:
        if not isinstance(data, (bytes, bytearray)):
            raise ArtifactError("contenu bytes requis")
        if len(data) > MAX_ARTIFACT_BYTES:
            raise ArtifactError("artefact trop volumineux")
        name = validate_logical_name(logical_name)
        payload = bytes(data)
        digest = sha256_bytes(payload)
        target = self._path_for(digest)
        if target.exists():
            existing = target.read_bytes()
            if sha256_bytes(existing) != digest:
                raise ArtifactError("collision ou corruption du cache")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.parent / f".tmp-{uuid.uuid4().hex}"
            temporary.write_bytes(payload)
            try:
                if sha256_bytes(temporary.read_bytes()) != digest:
                    raise ArtifactError("verification du hash temporaire echouee")
                os.replace(temporary, target)
            finally:
                if temporary.exists():
                    temporary.unlink()
        return ArtifactMetadata(
            sha256=digest,
            size_bytes=len(payload),
            logical_name=name,
            media_type=media_type,
        )

    def get(self, digest: str) -> bytes:
        path = self._path_for(digest)
        if not path.is_file():
            raise ArtifactError(f"artefact introuvable: {digest}")
        if path.is_symlink():
            raise ArtifactPathError("symlink refuse dans le cache")
        data = path.read_bytes()
        if sha256_bytes(data) != digest:
            raise ArtifactError("hash incohérent à la lecture")
        return data

    def open_path(self, digest: str) -> Path:
        """Retourne un chemin vérifié, sans traversée ni symlink hors racine."""
        path = self._path_for(digest)
        if path.is_symlink():
            raise ArtifactPathError("symlink refuse dans le cache")
        if not path.is_file():
            raise ArtifactError(f"artefact introuvable: {digest}")
        return path

    def contains(self, digest: str) -> bool:
        try:
            path = self._path_for(digest)
        except ArtifactError:
            return False
        if path.is_symlink() or not path.is_file():
            return False
        return sha256_bytes(path.read_bytes()) == digest

    def count(self) -> int:
        if not self.root.exists():
            return 0
        return sum(
            1 for item in self.root.rglob("*")
            if item.is_file() and not item.is_symlink()
            and _SHA256_HEX_RE.fullmatch(item.name)
        )
