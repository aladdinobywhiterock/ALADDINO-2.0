"""DEV-PHASE0-006 — Contrats purs HELLO/CAPABILITIES (sans transport).

Ces contrats valident uniquement la structure et les bornes déclaratives.
Ils ne réalisent ni authentification, ni anti-rejeu persistant, ni ACL, ni I/O.
"""
from __future__ import annotations

import base64
import binascii
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Mapping

from aladdino.protocol.canonical import canonical_json
from aladdino.protocol.envelope import PROTOCOL, PROTOCOL_VERSION
from aladdino.protocol.message_types import MessageType

HELLO_MAX_BYTES = 8 * 1024
CAPABILITIES_MAX_BYTES = 16 * 1024
MAX_CONTRACT_TTL = timedelta(seconds=120)
CLOCK_SKEW = timedelta(seconds=30)
MAX_MESSAGE_TYPES = 64
MAX_FEATURES = 32

_NODE_ID_RE = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}\Z", re.ASCII)
_FEATURE_RE = re.compile(r"[a-z][a-z0-9._-]{0,63}\Z", re.ASCII)
_NONCE_RE = re.compile(r"[A-Za-z0-9_-]{43}\Z", re.ASCII)


class LinkHandshakeError(ValueError):
    """Contrat HELLO/CAPABILITIES invalide."""


def _validate_identifier(value: Any, field: str) -> str:
    if not isinstance(value, str) or not _NODE_ID_RE.fullmatch(value):
        raise LinkHandshakeError(f"{field} invalide")
    if value in {".", ".."}:
        raise LinkHandshakeError(f"{field} invalide")
    return value


def _parse_timestamp(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise LinkHandshakeError(f"{field} invalide")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise LinkHandshakeError(f"{field} invalide") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise LinkHandshakeError(f"{field} doit inclure un fuseau horaire")
    return parsed.astimezone(timezone.utc)


def _validate_lifetime(
    issued_at: str,
    expires_at: str,
    *,
    now: datetime | None,
) -> None:
    issued = _parse_timestamp(issued_at, "issued_at")
    expires = _parse_timestamp(expires_at, "expires_at")
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        raise LinkHandshakeError("now doit inclure un fuseau horaire")
    current = current.astimezone(timezone.utc)
    if expires <= issued:
        raise LinkHandshakeError("expires_at doit être postérieur à issued_at")
    if expires - issued > MAX_CONTRACT_TTL:
        raise LinkHandshakeError("durée du contrat supérieure à 120 secondes")
    if issued > current + CLOCK_SKEW:
        raise LinkHandshakeError("issued_at trop éloigné dans le futur")
    if expires < current - CLOCK_SKEW:
        raise LinkHandshakeError("contrat expiré")


def _validate_nonce(value: Any) -> str:
    if not isinstance(value, str) or not _NONCE_RE.fullmatch(value):
        raise LinkHandshakeError("nonce doit être un base64url canonique de 256 bits")
    try:
        decoded = base64.urlsafe_b64decode(value + "=")
    except (ValueError, binascii.Error) as exc:
        raise LinkHandshakeError("nonce base64url invalide") from exc
    if len(decoded) != 32 or base64.urlsafe_b64encode(decoded).decode("ascii").rstrip("=") != value:
        raise LinkHandshakeError("nonce doit encoder exactement 256 bits")
    return value


def _validate_mapping(
    data: Any,
    *,
    required: frozenset[str],
    optional: frozenset[str] = frozenset(),
    max_bytes: int,
) -> Mapping[str, Any]:
    if not isinstance(data, Mapping):
        raise LinkHandshakeError("le contrat doit être un objet")
    keys = set(data)
    if not required.issubset(keys) or keys - required - optional:
        raise LinkHandshakeError("champs requis absents ou champs inconnus")
    try:
        encoded = canonical_json(dict(data))
    except (TypeError, ValueError) as exc:
        raise LinkHandshakeError("contrat non sérialisable en JSON canonique") from exc
    if len(encoded) > max_bytes:
        raise LinkHandshakeError("contrat surdimensionné")
    return data


def _validate_protocol(data: Mapping[str, Any]) -> None:
    if data["protocol"] != PROTOCOL:
        raise LinkHandshakeError("protocol incompatible")
    if data["protocol_version"] != PROTOCOL_VERSION:
        raise LinkHandshakeError("protocol_version incompatible")


@dataclass(frozen=True)
class HelloContract:
    node_id: str
    instance_id: str
    nonce: str
    issued_at: str
    expires_at: str
    protocol: str = PROTOCOL
    protocol_version: str = PROTOCOL_VERSION

    def __post_init__(self) -> None:
        _validate_identifier(self.node_id, "node_id")
        _validate_identifier(self.instance_id, "instance_id")
        _validate_nonce(self.nonce)
        _validate_lifetime(
            self.issued_at, self.expires_at, now=_parse_timestamp(self.issued_at, "issued_at")
        )
        if self.protocol != PROTOCOL or self.protocol_version != PROTOCOL_VERSION:
            raise LinkHandshakeError("version de protocole incompatible")

    def to_dict(self) -> dict[str, str]:
        return {
            "protocol": self.protocol,
            "protocol_version": self.protocol_version,
            "node_id": self.node_id,
            "instance_id": self.instance_id,
            "nonce": self.nonce,
            "issued_at": self.issued_at,
            "expires_at": self.expires_at,
        }

    @classmethod
    def from_dict(
        cls, data: Mapping[str, Any], *, now: datetime | None = None
    ) -> "HelloContract":
        fields = frozenset({
            "protocol", "protocol_version", "node_id", "instance_id",
            "nonce", "issued_at", "expires_at",
        })
        value = _validate_mapping(data, required=fields, max_bytes=HELLO_MAX_BYTES)
        _validate_protocol(value)
        _validate_lifetime(value["issued_at"], value["expires_at"], now=now)
        return cls(
            node_id=value["node_id"],
            instance_id=value["instance_id"],
            nonce=value["nonce"],
            issued_at=value["issued_at"],
            expires_at=value["expires_at"],
            protocol=value["protocol"],
            protocol_version=value["protocol_version"],
        )


@dataclass(frozen=True)
class CapabilitiesContract:
    node_id: str
    instance_id: str
    message_types: tuple[str, ...]
    features: tuple[str, ...]
    issued_at: str
    expires_at: str
    protocol: str = PROTOCOL
    protocol_version: str = PROTOCOL_VERSION

    def __post_init__(self) -> None:
        _validate_identifier(self.node_id, "node_id")
        _validate_identifier(self.instance_id, "instance_id")
        _validate_lifetime(
            self.issued_at, self.expires_at, now=_parse_timestamp(self.issued_at, "issued_at")
        )
        if self.protocol != PROTOCOL or self.protocol_version != PROTOCOL_VERSION:
            raise LinkHandshakeError("version de protocole incompatible")
        if not isinstance(self.message_types, tuple) or len(self.message_types) > MAX_MESSAGE_TYPES:
            raise LinkHandshakeError("message_types invalide")
        if any(not isinstance(item, str) for item in self.message_types):
            raise LinkHandshakeError("message_type invalide")
        if len(set(self.message_types)) != len(self.message_types):
            raise LinkHandshakeError("message_types contient des doublons")
        known = {item.value for item in MessageType}
        if any(item not in known for item in self.message_types):
            raise LinkHandshakeError("message_type inconnu")
        if not isinstance(self.features, tuple) or len(self.features) > MAX_FEATURES:
            raise LinkHandshakeError("features invalide")
        if any(not isinstance(item, str) for item in self.features):
            raise LinkHandshakeError("feature invalide")
        if len(set(self.features)) != len(self.features):
            raise LinkHandshakeError("features contient des doublons")
        if any(not _FEATURE_RE.fullmatch(item) for item in self.features):
            raise LinkHandshakeError("feature invalide")

    def to_dict(self) -> dict[str, Any]:
        return {
            "protocol": self.protocol,
            "protocol_version": self.protocol_version,
            "node_id": self.node_id,
            "instance_id": self.instance_id,
            "message_types": list(self.message_types),
            "features": list(self.features),
            "issued_at": self.issued_at,
            "expires_at": self.expires_at,
        }

    @classmethod
    def from_dict(
        cls, data: Mapping[str, Any], *, now: datetime | None = None
    ) -> "CapabilitiesContract":
        fields = frozenset({
            "protocol", "protocol_version", "node_id", "instance_id",
            "message_types", "features", "issued_at", "expires_at",
        })
        value = _validate_mapping(
            data, required=fields, max_bytes=CAPABILITIES_MAX_BYTES
        )
        _validate_protocol(value)
        _validate_lifetime(value["issued_at"], value["expires_at"], now=now)
        if not isinstance(value["message_types"], list):
            raise LinkHandshakeError("message_types doit être une liste")
        if not isinstance(value["features"], list):
            raise LinkHandshakeError("features doit être une liste")
        return cls(
            node_id=value["node_id"],
            instance_id=value["instance_id"],
            message_types=tuple(value["message_types"]),
            features=tuple(value["features"]),
            issued_at=value["issued_at"],
            expires_at=value["expires_at"],
            protocol=value["protocol"],
            protocol_version=value["protocol_version"],
        )
