"""DEV-022 — Canonicalisation JSON et SHA-256 (profil RFC 8785-like)."""
from __future__ import annotations

import hashlib
import json
from typing import Any


class DuplicateJsonKeyError(ValueError):
    """Objet JSON contenant une clé dupliquée (ambiguïté de parsing)."""


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJsonKeyError(f"cle JSON dupliquee: {key!r}")
        result[key] = value
    return result


def parse_strict_json(raw: str | bytes) -> Any:
    """Parse un JSON en refusant les clés dupliquées et les NaN/Infinity.

    Python ``json.loads`` conserve silencieusement la dernière valeur en cas de
    clé dupliquée, ce qui permet d'ambiguïser un payload entre deux parseurs.
    Ce parseur lève ``DuplicateJsonKeyError`` (sous-classe de ``ValueError``).
    """
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8")
    return json.loads(
        raw,
        object_pairs_hook=_reject_duplicate_keys,
        parse_constant=_reject_non_finite,
    )


def _reject_non_finite(value: str) -> Any:
    raise ValueError(f"constante JSON non finie refusee: {value}")


def canonical_json(obj: Any) -> bytes:
    return json.dumps(
        obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_prefixed(data: bytes) -> str:
    return "sha256:" + sha256_hex(data)


def payload_hash(payload: Any) -> str:
    return sha256_prefixed(canonical_json(payload))