"""DEV-046 — Négociation de capacités ALADDINO LINK (roadmap PHASE 8, offline).

Négociation pure, sans I/O, sans TLS et sans socket : sélectionne de manière
déterministe l'intersection sûre des capacités et types de messages déclarés
par deux pairs. Les versions majeures différentes sont refusées ; à majeure
égale, la mineure la plus basse désignée par les deux pairs est retenue et
signalée comme downgrade explicite. Les versions interdites sont refusées
avant toute sélection.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Iterable

from aladdino.protocol.handshake import CapabilitiesContract
from aladdino.protocol.message_types import FORBIDDEN_MESSAGE_TYPES, MessageType

_VERSION_RE = re.compile(r"([0-9]+)\.([0-9]+)\Z", re.ASCII)
_KNOWN_MESSAGE_TYPES = {item.value for item in MessageType}


class NegotiationError(ValueError):
    """Négociation refusée : protocole ou version incompatible."""


@dataclass(frozen=True)
class VersionChoice:
    """Version retenue et motif de la décision."""

    version: str
    downgrade: bool
    reason: str


@dataclass(frozen=True)
class PeerDeclaration:
    """Déclaration de capacités d'un pair, indépendante du numéro de version.

    Le contrat HELLO/CAPABILITIES courant n'accepte qu'une version exacte ;
    cette vue permet de tester la négociation entre versions mineures futures
    sans modifier le contrat de transport.
    """

    protocol: str
    protocol_version: str
    capabilities: tuple[str, ...] = ()
    supported_message_types: tuple[str, ...] = ()

    @classmethod
    def from_contract(cls, contract: CapabilitiesContract) -> "PeerDeclaration":
        return cls(
            protocol=contract.protocol,
            protocol_version=contract.protocol_version,
            capabilities=tuple(contract.capabilities),
            supported_message_types=tuple(contract.supported_message_types),
        )


@dataclass(frozen=True)
class NegotiationResult:
    """Résultat déterministe d'une négociation de capacités."""

    protocol: str
    protocol_version: str
    capabilities: tuple[str, ...]
    supported_message_types: tuple[str, ...]
    downgrade: bool
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "protocol": self.protocol,
            "protocol_version": self.protocol_version,
            "capabilities": list(self.capabilities),
            "supported_message_types": list(self.supported_message_types),
            "downgrade": self.downgrade,
            "reason": self.reason,
        }


def parse_version(version: str) -> tuple[int, int]:
    """Valide une version ``MAJEURE.MINEURE`` et retourne le tuple numérique."""
    match = _VERSION_RE.fullmatch(version or "")
    if not match:
        raise NegotiationError(f"version de protocole invalide: {version!r}")
    return int(match.group(1)), int(match.group(2))


def choose_version(
    local_version: str,
    remote_version: str,
    denied_versions: Iterable[str] = (),
) -> VersionChoice:
    """Sélectionne la version commune la plus sûre.

    - versions majeures différentes : refus ;
    - version interdite d'un côté ou de l'autre : refus ;
    - majeure commune : mineure la plus basse (downgrade explicite si différente).
    """
    denied = {item.strip() for item in denied_versions if item and item.strip()}
    if local_version in denied or remote_version in denied:
        raise NegotiationError("version de protocole interdite")
    local_major, local_minor = parse_version(local_version)
    remote_major, remote_minor = parse_version(remote_version)
    if local_major != remote_major:
        raise NegotiationError(
            "version majeure incompatible: "
            f"{local_version} vs {remote_version}"
        )
    minor = min(local_minor, remote_minor)
    chosen = f"{local_major}.{minor}"
    downgrade = minor != local_minor or minor != remote_minor
    reason = (
        f"intersection sure: version retenue {chosen} "
        f"(local {local_version}, distant {remote_version})"
    )
    return VersionChoice(version=chosen, downgrade=downgrade, reason=reason)


def _message_type_order() -> dict[str, int]:
    return {item.value: index for index, item in enumerate(MessageType)}


def _validate_declared_message_types(values: Iterable[str]) -> set[str]:
    result: set[str] = set()
    for value in values:
        if value in FORBIDDEN_MESSAGE_TYPES or value not in _KNOWN_MESSAGE_TYPES:
            raise NegotiationError(f"type de message refusé: {value!r}")
        result.add(value)
    return result


def _validate_declared_capabilities(values: Iterable[str]) -> set[str]:
    import re

    pattern = re.compile(r"[a-z][a-z0-9._-]{0,63}\Z", re.ASCII)
    result: set[str] = set()
    for value in values:
        if not isinstance(value, str) or not pattern.fullmatch(value):
            raise NegotiationError(f"capacite refusee: {value!r}")
        result.add(value)
    return result


def negotiate_capabilities(
    local: CapabilitiesContract | PeerDeclaration,
    remote: CapabilitiesContract | PeerDeclaration,
    *,
    denied_versions: Iterable[str] = (),
) -> NegotiationResult:
    """Intersection déterministe des capacités de deux déclarations."""
    if isinstance(local, CapabilitiesContract):
        local = PeerDeclaration.from_contract(local)
    if isinstance(remote, CapabilitiesContract):
        remote = PeerDeclaration.from_contract(remote)
    if local.protocol != remote.protocol:
        raise NegotiationError(
            f"protocole different: {local.protocol} vs {remote.protocol}"
        )
    choice = choose_version(
        local.protocol_version,
        remote.protocol_version,
        denied_versions,
    )
    common_types = tuple(sorted(
        _validate_declared_message_types(local.supported_message_types)
        & _validate_declared_message_types(remote.supported_message_types),
        key=_message_type_order().__getitem__,
    ))
    common_capabilities = tuple(sorted(
        _validate_declared_capabilities(local.capabilities)
        & _validate_declared_capabilities(remote.capabilities)
    ))
    return NegotiationResult(
        protocol=local.protocol,
        protocol_version=choice.version,
        capabilities=common_capabilities,
        supported_message_types=common_types,
        downgrade=choice.downgrade,
        reason=(
            f"{choice.reason}; {len(common_capabilities)} capacite(s) et "
            f"{len(common_types)} type(s) de message communs"
        ),
    )
