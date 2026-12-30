"""DEV-022 — Enveloppe de message ALADDINO LINK (roadmap §7.1)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from aladdino.protocol.canonical import canonical_json, payload_hash, sha256_prefixed
from aladdino.protocol.message_types import (
    FORBIDDEN_MESSAGE_TYPES,
    KNOWN_ROLES,
    MessageType,
)

PROTOCOL = "ALADDINO-LINK"
PROTOCOL_VERSION = "1.0"
MAX_ENVELOPE_BYTES = 1 * 1024 * 1024
MAX_PAYLOAD_DEPTH = 32
MAX_PAYLOAD_ITEMS = 50_000


class EnvelopeError(ValueError):
    pass


@dataclass(frozen=True)
class Endpoint:
    node_id: str
    role: str
    instance_id: str | None = None

    def __post_init__(self) -> None:
        if not self.node_id:
            raise EnvelopeError("node_id non vide requis")
        if self.role not in KNOWN_ROLES:
            raise EnvelopeError(f"role inconnu: {self.role!r}")
        if self.instance_id is not None and not self.instance_id:
            raise EnvelopeError("instance_id vide interdit")

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"node_id": self.node_id, "role": self.role}
        if self.instance_id is not None:
            d["instance_id"] = self.instance_id
        return d


def _parse_iso(ts: str) -> datetime:
    if not isinstance(ts, str) or not ts:
        raise EnvelopeError("timestamp vide")
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError as exc:
        raise EnvelopeError(f"timestamp invalide: {ts!r}") from exc


def _measure_structure(value: Any, depth: int = 0) -> tuple[int, int]:
    """Retourne (profondeur maximale, nombre total d'elements) du payload."""
    if isinstance(value, dict):
        child_depths = []
        items = len(value)
        for item in value.values():
            child_depth, child_items = _measure_structure(item, depth + 1)
            child_depths.append(child_depth)
            items += child_items
        return (max(child_depths, default=depth), items)
    if isinstance(value, (list, tuple)):
        child_depths = []
        items = len(value)
        for item in value:
            child_depth, child_items = _measure_structure(item, depth + 1)
            child_depths.append(child_depth)
            items += child_items
        return (max(child_depths, default=depth), items)
    return depth, 0


@dataclass(frozen=True)
class MessageEnvelope:
    message_id: str
    idempotency_key: str
    sender: Endpoint
    recipient: Endpoint
    message_type: MessageType
    created_at: str
    expires_at: str
    payload: dict[str, Any]
    payload_sha256: str
    payload_size_bytes: int
    conversation_id: str | None = None
    task_id: str | None = None
    deliberation_id: str | None = None
    correlation_id: str | None = None
    trace_id: str | None = None
    content_type: str = "application/json"
    payload_encoding: str = "utf-8"
    schema_version: str = "1.0.0"
    protocol: str = PROTOCOL
    protocol_version: str = PROTOCOL_VERSION

    def __post_init__(self) -> None:
        if self.protocol != PROTOCOL:
            raise EnvelopeError(f"protocol invalide: {self.protocol!r}")
        if self.protocol_version != PROTOCOL_VERSION:
            raise EnvelopeError(
                f"protocol_version invalide: {self.protocol_version!r}"
            )
        if not self.message_id:
            raise EnvelopeError("message_id vide")
        if not self.idempotency_key or ":" not in self.idempotency_key:
            raise EnvelopeError("idempotency_key doit contenir des ':'")
        if self.message_type.value in FORBIDDEN_MESSAGE_TYPES:
            raise EnvelopeError(
                f"message_type interdit: {self.message_type.value}"
            )
        created = _parse_iso(self.created_at)
        expires = _parse_iso(self.expires_at)
        if expires <= created:
            raise EnvelopeError("expires_at doit etre > created_at")
        if (
            not self.payload_sha256.startswith("sha256:")
            or len(self.payload_sha256) != 71
        ):
            raise EnvelopeError("payload_sha256 invalide")
        try:
            int(self.payload_sha256.split(":", 1)[1], 16)
        except ValueError as exc:
            raise EnvelopeError("payload_sha256 doit etre hex") from exc
        expected_hash = payload_hash(self.payload)
        if expected_hash != self.payload_sha256:
            raise EnvelopeError(
                f"payload_sha256 mismatch: attendu {expected_hash}, recu {self.payload_sha256}"
            )
        expected_size = len(canonical_json(self.payload))
        if expected_size != self.payload_size_bytes:
            raise EnvelopeError(
                f"payload_size_bytes mismatch: attendu {expected_size}, recu {self.payload_size_bytes}"
            )
        if expected_size > MAX_ENVELOPE_BYTES:
            raise EnvelopeError(
                f"payload trop volumineux: {expected_size} > {MAX_ENVELOPE_BYTES}"
            )
        depth, items = _measure_structure(self.payload)
        if depth > MAX_PAYLOAD_DEPTH:
            raise EnvelopeError(
                f"payload trop profond: {depth} > {MAX_PAYLOAD_DEPTH}"
            )
        if items > MAX_PAYLOAD_ITEMS:
            raise EnvelopeError(
                f"payload trop d'elements: {items} > {MAX_PAYLOAD_ITEMS}"
            )

    def is_expired(self, now: datetime | None = None) -> bool:
        now = now or datetime.now(timezone.utc)
        expires = _parse_iso(self.expires_at)
        return now >= expires

    def canonical_hash(self) -> str:
        return payload_hash(self.to_dict())

    def to_dict(self) -> dict[str, Any]:
        return {
            "protocol": self.protocol,
            "protocol_version": self.protocol_version,
            "schema_version": self.schema_version,
            "message_id": self.message_id,
            "idempotency_key": self.idempotency_key,
            "conversation_id": self.conversation_id,
            "task_id": self.task_id,
            "deliberation_id": self.deliberation_id,
            "correlation_id": self.correlation_id,
            "trace_id": self.trace_id,
            "sender": self.sender.to_dict(),
            "recipient": self.recipient.to_dict(),
            "message_type": self.message_type.value,
            "created_at": self.created_at,
            "expires_at": self.expires_at,
            "content_type": self.content_type,
            "payload_encoding": self.payload_encoding,
            "payload_sha256": self.payload_sha256,
            "payload_size_bytes": self.payload_size_bytes,
            "payload": self.payload,
        }


def build_envelope(
    *,
    message_id: str,
    idempotency_key: str,
    sender: Endpoint,
    recipient: Endpoint,
    message_type: MessageType,
    created_at: str,
    expires_at: str,
    payload: dict[str, Any],
    **kwargs: Any,
) -> MessageEnvelope:
    data = canonical_json(payload)
    return MessageEnvelope(
        message_id=message_id,
        idempotency_key=idempotency_key,
        sender=sender,
        recipient=recipient,
        message_type=message_type,
        created_at=created_at,
        expires_at=expires_at,
        payload=payload,
        payload_sha256=sha256_prefixed(data),
        payload_size_bytes=len(data),
        **kwargs,
    )