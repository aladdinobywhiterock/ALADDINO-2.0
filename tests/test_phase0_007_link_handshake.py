"""Tests des contrats purs HELLO/CAPABILITIES — sans socket ni TLS."""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone

import pytest

from aladdino.protocol.handshake import (
    CAPABILITIES_MAX_BYTES,
    HELLO_MAX_BYTES,
    CapabilitiesContract,
    HelloContract,
    LinkHandshakeError,
)


NOW = datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc)
ISSUED = NOW.strftime("%Y-%m-%dT%H:%M:%SZ")
EXPIRES = (NOW + timedelta(seconds=90)).strftime("%Y-%m-%dT%H:%M:%SZ")
NONCE = base64.urlsafe_b64encode(bytes(range(32))).decode("ascii").rstrip("=")


def _hello(**changes):
    data = {
        "protocol": "ALADDINO-LINK",
        "protocol_version": "1.0",
        "node_id": "node-a",
        "instance_id": "instance-a",
        "nonce": NONCE,
        "role": "1M",
        "capabilities": ["cancel", "artifact.transfer"],
        "supported_message_types": ["TASK", "ACK"],
        "issued_at": ISSUED,
        "expires_at": EXPIRES,
    }
    data.update(changes)
    return data


def _capabilities(**changes):
    data = {
        "protocol": "ALADDINO-LINK",
        "protocol_version": "1.0",
        "node_id": "node-a",
        "instance_id": "instance-a",
        "capabilities": ["cancel", "artifact.transfer"],
        "supported_message_types": ["TASK", "ACK", "RESULT"],
        "issued_at": ISSUED,
        "expires_at": EXPIRES,
    }
    data.update(changes)
    return data


def test_hello_round_trip():
    contract = HelloContract.from_dict(_hello(), now=NOW)
    assert HelloContract.from_dict(contract.to_dict(), now=NOW) == contract


@pytest.mark.parametrize("field,value", [
    ("node_id", "Node-A"),
    ("node_id", "../node"),
    ("node_id", "a" * 65),
    ("instance_id", ""),
    ("role", "UNKNOWN"),
    ("nonce", "short"),
    ("nonce", "!" * 43),
    ("protocol", "OTHER"),
    ("protocol_version", "2.0"),
])
def test_hello_rejects_invalid_identity_or_protocol(field, value):
    with pytest.raises(LinkHandshakeError):
        HelloContract.from_dict(_hello(**{field: value}), now=NOW)


def test_hello_rejects_unknown_supported_message_type():
    with pytest.raises(LinkHandshakeError):
        HelloContract.from_dict(
            _hello(supported_message_types=["TASK", "RUN_SHELL"]), now=NOW
        )


def test_hello_rejects_invalid_capability_identifier():
    with pytest.raises(LinkHandshakeError):
        HelloContract.from_dict(
            _hello(capabilities=["../shell"]), now=NOW
        )


def test_hello_rejects_unknown_fields():
    with pytest.raises(LinkHandshakeError):
        HelloContract.from_dict(_hello(extra="no"), now=NOW)


def test_hello_rejects_missing_fields():
    data = _hello()
    del data["instance_id"]
    with pytest.raises(LinkHandshakeError):
        HelloContract.from_dict(data, now=NOW)


def test_hello_rejects_expired_or_excessive_lifetime():
    with pytest.raises(LinkHandshakeError):
        HelloContract.from_dict(
            _hello(expires_at=(NOW - timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%M:%SZ")), now=NOW
        )
    with pytest.raises(LinkHandshakeError):
        HelloContract.from_dict(
            _hello(expires_at=(NOW + timedelta(seconds=121)).strftime("%Y-%m-%dT%H:%M:%SZ")), now=NOW
        )


def test_hello_requires_timezone_aware_timestamps():
    with pytest.raises(LinkHandshakeError):
        HelloContract.from_dict(
            _hello(issued_at="2026-12-18T12:00:00"), now=NOW
        )


@pytest.mark.parametrize("timestamp", [
    "2026-12-18T12:00:00+00:00",
    "2026-12-18T13:00:00+01:00",
    "2026-12-18 12:00:00Z",
    "2026-12-18T12:00:00.000Z",
    "2026-12-18T12:00:00",
    "2026-12-18T12:00:00z",
])
def test_hello_rejects_noncanonical_timestamp_formats(timestamp):
    with pytest.raises(LinkHandshakeError):
        HelloContract.from_dict(_hello(issued_at=timestamp), now=NOW)


def test_capabilities_rejects_noncanonical_timestamp_format():
    with pytest.raises(LinkHandshakeError):
        CapabilitiesContract.from_dict(
            _capabilities(expires_at="2026-12-18T13:30:00+01:00"), now=NOW
        )


def test_hello_enforces_maximum_size():
    oversized = _hello(issued_at="x" * HELLO_MAX_BYTES)
    with pytest.raises(LinkHandshakeError):
        HelloContract.from_dict(oversized, now=NOW)


def test_capabilities_round_trip():
    contract = CapabilitiesContract.from_dict(_capabilities(), now=NOW)
    assert CapabilitiesContract.from_dict(contract.to_dict(), now=NOW) == contract


def test_capabilities_rejects_unknown_message_type():
    with pytest.raises(LinkHandshakeError):
        CapabilitiesContract.from_dict(
            _capabilities(supported_message_types=["TASK", "RUN_SHELL"]), now=NOW
        )


def test_capabilities_rejects_duplicate_values():
    with pytest.raises(LinkHandshakeError):
        CapabilitiesContract.from_dict(
            _capabilities(supported_message_types=["TASK", "TASK"]), now=NOW
        )
    with pytest.raises(LinkHandshakeError):
        CapabilitiesContract.from_dict(
            _capabilities(capabilities=["cancel", "cancel"]), now=NOW
        )


def test_capabilities_rejects_invalid_capability_names():
    with pytest.raises(LinkHandshakeError):
        CapabilitiesContract.from_dict(
            _capabilities(capabilities=["Cancel", "../shell"]), now=NOW
        )


def test_capabilities_rejects_wrong_collection_types():
    with pytest.raises(LinkHandshakeError):
        CapabilitiesContract.from_dict(
            _capabilities(supported_message_types="TASK"), now=NOW
        )
    with pytest.raises(LinkHandshakeError):
        CapabilitiesContract.from_dict(
            _capabilities(capabilities=None), now=NOW
        )


def test_capabilities_rejects_unknown_fields():
    with pytest.raises(LinkHandshakeError):
        CapabilitiesContract.from_dict(_capabilities(extra=True), now=NOW)


def test_capabilities_enforces_maximum_size():
    oversized = _capabilities(issued_at="x" * CAPABILITIES_MAX_BYTES)
    with pytest.raises(LinkHandshakeError):
        CapabilitiesContract.from_dict(oversized, now=NOW)
