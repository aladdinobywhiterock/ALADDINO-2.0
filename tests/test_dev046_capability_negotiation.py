"""DEV-046 — Tests de négociation de capacités PHASE 8 (offline, sans socket)."""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone

import pytest

from aladdino.protocol.handshake import CapabilitiesContract
from aladdino.protocol.message_types import MessageType
from aladdino.protocol.negotiation import (
    NegotiationError,
    PeerDeclaration,
    choose_version,
    negotiate_capabilities,
    parse_version,
)

NOW = datetime(2026, 12, 30, 12, 0, tzinfo=timezone.utc)
ISSUED = NOW.strftime("%Y-%m-%dT%H:%M:%SZ")
EXPIRES = (NOW + timedelta(seconds=90)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _caps(**changes):
    data = {
        "protocol": "ALADDINO-LINK",
        "protocol_version": "1.0",
        "node_id": "node-a",
        "instance_id": "instance-a",
        "capabilities": ["cancel", "artifact.transfer", "json"],
        "supported_message_types": ["TASK", "ACK", "RESULT"],
        "issued_at": ISSUED,
        "expires_at": EXPIRES,
    }
    data.update(changes)
    return CapabilitiesContract.from_dict(data, now=NOW)


def _peer(**changes) -> PeerDeclaration:
    values = {
        "protocol": "ALADDINO-LINK",
        "protocol_version": "1.0",
        "capabilities": ("cancel", "artifact.transfer", "json"),
        "supported_message_types": ("TASK", "ACK", "RESULT"),
    }
    values.update(changes)
    return PeerDeclaration(**values)


def test_parse_version_rejects_invalid_values():
    assert parse_version("1.0") == (1, 0)
    assert parse_version("2.13") == (2, 13)
    with pytest.raises(NegotiationError):
        parse_version("1")
    with pytest.raises(NegotiationError):
        parse_version("1.x")
    with pytest.raises(NegotiationError):
        parse_version("1.0.1")


def test_choose_version_same_major_keeps_lowest_minor():
    choice = choose_version("1.4", "1.2")
    assert choice.version == "1.2"
    assert choice.downgrade is True
    assert "intersection" in choice.reason


def test_choose_version_identical_is_not_downgrade():
    choice = choose_version("1.2", "1.2")
    assert choice.version == "1.2"
    assert choice.downgrade is False


def test_choose_version_rejects_major_mismatch():
    with pytest.raises(NegotiationError, match="majeure"):
        choose_version("1.0", "2.0")


def test_choose_version_rejects_denied_versions():
    with pytest.raises(NegotiationError, match="interdite"):
        choose_version("1.0", "1.4", denied_versions={"1.4"})
    with pytest.raises(NegotiationError, match="interdite"):
        choose_version("1.0", "1.4", denied_versions={"1.0"})


def test_negotiate_selects_deterministic_intersection():
    local = _caps()
    remote = _caps(
        capabilities=["cancel", "json", "cbor"],
        supported_message_types=["RESULT", "TASK", "CANCEL"],
    )
    result = negotiate_capabilities(local, remote)
    assert result.protocol == "ALADDINO-LINK"
    assert result.protocol_version == "1.0"
    assert result.capabilities == ("cancel", "json")
    assert result.supported_message_types == ("TASK", "RESULT")
    assert result.downgrade is False
    assert result.reason.startswith("intersection sure")


def test_negotiation_is_order_independent():
    local = _caps(supported_message_types=["TASK", "ACK"])
    remote = _caps(supported_message_types=["ACK", "TASK"])
    first = negotiate_capabilities(local, remote)
    second = negotiate_capabilities(remote, local)
    assert first.supported_message_types == second.supported_message_types
    assert first.capabilities == second.capabilities


def test_negotiation_rejects_forbidden_or_unknown_message_type():
    with pytest.raises(NegotiationError, match="refus"):
        negotiate_capabilities(_peer(supported_message_types=("RUN_SHELL",)), _peer())
    with pytest.raises(NegotiationError, match="refus"):
        negotiate_capabilities(_peer(supported_message_types=("NOT_A_TYPE",)), _peer())


def test_negotiation_rejects_invalid_capability_name():
    with pytest.raises(NegotiationError, match="capacite"):
        negotiate_capabilities(_peer(capabilities=("../shell",)), _peer())


def test_negotiation_rejects_protocol_mismatch():
    with pytest.raises(NegotiationError, match="protocole"):
        negotiate_capabilities(_peer(protocol="OTHER"), _peer())


def test_negotiation_denied_version_refused():
    with pytest.raises(NegotiationError, match="interdite"):
        negotiate_capabilities(_caps(), _caps(), denied_versions={"1.0"})


def test_negotiation_result_serializes_cleanly():
    result = negotiate_capabilities(_caps(), _caps())
    data = result.to_dict()
    assert data["protocol"] == "ALADDINO-LINK"
    assert data["capabilities"] == ["artifact.transfer", "cancel", "json"]
    assert data["supported_message_types"] == ["TASK", "ACK", "RESULT"]
    assert all(
        item in {t.value for t in MessageType}
        for item in data["supported_message_types"]
    )


def test_negotiation_minor_versions_mark_explicit_downgrade():
    local = _peer(protocol_version="1.3")
    remote = _peer(protocol_version="1.1")
    result = negotiate_capabilities(local, remote)
    assert result.protocol_version == "1.1"
    assert result.downgrade is True


def test_negotiation_rejects_major_version_mismatch():
    with pytest.raises(NegotiationError, match="majeure"):
        negotiate_capabilities(_peer(protocol_version="1.0"), _peer(protocol_version="2.0"))


def test_peer_declaration_from_contract_matches():
    candidate = _caps()
    assert PeerDeclaration.from_contract(candidate).protocol_version == "1.0"
