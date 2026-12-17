"""Tests DEV-029 — registre noeuds, matrice d'acces, verification d'identite."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from aladdino.governance.access_matrix import (
    Action,
    INCOMPATIBLE_PAIRS,
    Zone,
    check_access,
    check_role_incompatibility,
)
from aladdino.governance.identity import IdentityDecision, verify_request
from aladdino.governance.node_registry import (
    NodeRecord,
    NodeRegistryError,
    NodeRegistryStore,
    NodeRole,
    verify_token,
)


def _now_plus(hours: int) -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat()


def _store(tmp_path) -> NodeRegistryStore:
    return NodeRegistryStore(tmp_path / "nodes.db")


# --- registry ---

def test_register_returns_secret_once(tmp_path):
    store = _store(tmp_path)
    try:
        rec, secret = store.register(node_id="n1", roles=("MAIN-LEAD",))
        assert rec.node_id == "n1"
        assert rec.roles == ("MAIN-LEAD",)
        assert isinstance(secret, str) and len(secret) > 10
        assert rec.token_hash != secret
    finally:
        store.close()


def test_register_duplicate_node_id(tmp_path):
    store = _store(tmp_path)
    try:
        store.register(node_id="n1", roles=("MAIN-LEAD",))
        with pytest.raises(NodeRegistryError):
            store.register(node_id="n1", roles=("MAIN-LEAD",))
    finally:
        store.close()


def test_register_unknown_role(tmp_path):
    store = _store(tmp_path)
    try:
        with pytest.raises(NodeRegistryError):
            store.register(node_id="n1", roles=("PIRATE",))
    finally:
        store.close()


def test_register_empty_roles(tmp_path):
    store = _store(tmp_path)
    try:
        with pytest.raises(NodeRegistryError):
            store.register(node_id="n1", roles=())
    finally:
        store.close()


def test_register_expiry_in_past(tmp_path):
    store = _store(tmp_path)
    try:
        past = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
        with pytest.raises(NodeRegistryError):
            store.register(node_id="n1", roles=("1M",), expires_at=past)
    finally:
        store.close()


def test_get_by_id(tmp_path):
    store = _store(tmp_path)
    try:
        store.register(node_id="n1", roles=("MAIN-LEAD",), instance_id="i1")
        rec = store.get("n1")
        assert rec is not None
        assert rec.instance_id == "i1"
    finally:
        store.close()


def test_get_unknown(tmp_path):
    store = _store(tmp_path)
    try:
        assert store.get("nope") is None
    finally:
        store.close()


def test_list_nodes(tmp_path):
    store = _store(tmp_path)
    try:
        store.register(node_id="n1", roles=("1M",))
        store.register(node_id="n2", roles=("2M",))
        assert store.count() == 2
        assert {r.node_id for r in store.list_nodes()} == {"n1", "n2"}
    finally:
        store.close()


# --- verify_token ---

def test_verify_ok(tmp_path):
    store = _store(tmp_path)
    try:
        _, secret = store.register(node_id="n1", roles=("MAIN-LEAD",))
        ok, reason, rec = verify_token(store, secret)
        assert ok is True and reason == "OK"
        assert rec is not None and rec.node_id == "n1"
    finally:
        store.close()


def test_verify_missing(tmp_path):
    store = _store(tmp_path)
    try:
        ok, reason, _ = verify_token(store, "")
        assert ok is False and reason == "MISSING"
    finally:
        store.close()


def test_verify_unknown(tmp_path):
    store = _store(tmp_path)
    try:
        ok, reason, _ = verify_token(store, "not-a-valid-token")
        assert ok is False and reason == "UNKNOWN"
    finally:
        store.close()


def test_verify_role_forbidden(tmp_path):
    store = _store(tmp_path)
    try:
        _, secret = store.register(node_id="n1", roles=("ANALYST",))
        ok, reason, _ = verify_token(store, secret, required_role="CHAIR")
        assert ok is False and reason == "ROLE_FORBIDDEN"
    finally:
        store.close()


def test_verify_revoked(tmp_path):
    store = _store(tmp_path)
    try:
        _, secret = store.register(node_id="n1", roles=("ANALYST",))
        assert store.revoke("n1", "compromised") is True
        ok, reason, rec = verify_token(store, secret)
        assert ok is False and reason == "REVOKED"
        assert rec is not None and rec.revoked_reason == "compromised"
    finally:
        store.close()


def test_verify_expired(tmp_path):
    store = _store(tmp_path)
    try:
        _, secret = store.register(
            node_id="n1", roles=("ANALYST",), expires_at=_now_plus(1),
        )
        future = datetime.now(timezone.utc) + timedelta(hours=2)
        ok, reason, _ = verify_token(store, secret, now=future)
        assert ok is False and reason == "EXPIRED"
    finally:
        store.close()


def test_revoke_unknown_returns_false(tmp_path):
    store = _store(tmp_path)
    try:
        assert store.revoke("nope", "r") is False
    finally:
        store.close()


def test_revoke_twice_second_false(tmp_path):
    store = _store(tmp_path)
    try:
        store.register(node_id="n1", roles=("ANALYST",))
        assert store.revoke("n1", "r1") is True
        assert store.revoke("n1", "r2") is False
    finally:
        store.close()


def test_revoke_empty_reason_refused(tmp_path):
    store = _store(tmp_path)
    try:
        store.register(node_id="n1", roles=("ANALYST",))
        with pytest.raises(NodeRegistryError):
            store.revoke("n1", "   ")
    finally:
        store.close()


# --- access matrix ---

def test_humain_all_access():
    for action in Action:
        for zone in Zone:
            ok, _ = check_access("HUMAIN", action, zone)
            assert ok is True


def test_analyst_can_write_opinion_in_staging_board():
    ok, _ = check_access("ANALYST", Action.WRITE_OPINION, Zone.STAGING_BOARD)
    assert ok is True


def test_analyst_cannot_write_canonical():
    ok, _ = check_access("ANALYST", Action.WRITE_CANONICAL, Zone.CANONICAL)
    assert ok is False


def test_analyst_cannot_read_all_opinions():
    ok, _ = check_access("ANALYST", Action.READ_OPINIONS, Zone.ANALYTIC)
    assert ok is False


def test_orchestrator_cannot_read_opinions():
    ok, _ = check_access("ORCHESTRATOR", Action.READ_OPINIONS, Zone.ANALYTIC)
    assert ok is False


def test_1m_cannot_write_staging_2m():
    ok, _ = check_access("1M", Action.WRITE_SNAPSHOT, Zone.STAGING_2M)
    assert ok is False


def test_1m_can_write_staging_1m():
    ok, _ = check_access("1M", Action.WRITE_SNAPSHOT, Zone.STAGING_1M)
    assert ok is True


def test_2m_cannot_write_staging_1m():
    ok, _ = check_access("2M", Action.WRITE_SNAPSHOT, Zone.STAGING_1M)
    assert ok is False


def test_main_lead_can_create_go():
    ok, _ = check_access("MAIN-LEAD", Action.CREATE_GO, Zone.CANONICAL)
    assert ok is True


def test_unknown_role_refused():
    ok, reason = check_access("PIRATE", Action.READ_AUDIT, Zone.AUDIT_LOG)
    assert ok is False
    assert "inconnu" in reason


def test_red_team_can_write_challenge():
    ok, _ = check_access("RED TEAM", Action.WRITE_CHALLENGE, Zone.ANALYTIC)
    assert ok is True


def test_red_team_cannot_write_opinion():
    ok, _ = check_access("RED TEAM", Action.WRITE_OPINION, Zone.STAGING_BOARD)
    assert ok is False


# --- role incompatibility ---

def test_analyst_chair_incompatible():
    ok, reason = check_role_incompatibility({"ANALYST", "CHAIR"})
    assert ok is False
    assert "incompatibles" in reason


def test_1m_2m_incompatible():
    ok, _ = check_role_incompatibility({"1M", "2M"})
    assert ok is False


def test_main_lead_analyst_incompatible():
    ok, _ = check_role_incompatibility({"MAIN-LEAD", "ANALYST"})
    assert ok is False


def test_single_role_compatible():
    ok, _ = check_role_incompatibility({"ANALYST"})
    assert ok is True


def test_analyst_and_audit_compatible():
    ok, _ = check_role_incompatibility({"ANALYST", "MAIN-AUDIT"})
    assert ok is True


def test_incompatible_pairs_nonempty():
    assert len(INCOMPATIBLE_PAIRS) >= 5


# --- verify_request (combine) ---

def test_verify_request_ok(tmp_path):
    store = _store(tmp_path)
    try:
        _, secret = store.register(node_id="n1", roles=("ANALYST",))
        d = verify_request(
            store, secret,
            action=Action.WRITE_OPINION, zone=Zone.STAGING_BOARD,
        )
        assert d.ok is True
        assert d.role == "ANALYST"
        assert d.record is not None and d.record.node_id == "n1"
    finally:
        store.close()


def test_verify_request_missing_token(tmp_path):
    store = _store(tmp_path)
    try:
        d = verify_request(
            store, "",
            action=Action.READ_AUDIT, zone=Zone.AUDIT_LOG,
        )
        assert d.ok is False
        assert d.reason == "MISSING"
    finally:
        store.close()


def test_verify_request_unknown_token(tmp_path):
    store = _store(tmp_path)
    try:
        d = verify_request(
            store, "garbage",
            action=Action.READ_AUDIT, zone=Zone.AUDIT_LOG,
        )
        assert d.ok is False
        assert d.reason == "UNKNOWN"
    finally:
        store.close()


def test_verify_request_access_denied(tmp_path):
    store = _store(tmp_path)
    try:
        _, secret = store.register(node_id="n1", roles=("ANALYST",))
        d = verify_request(
            store, secret,
            action=Action.WRITE_CANONICAL, zone=Zone.CANONICAL,
        )
        assert d.ok is False
        assert d.reason == "ACCESS_DENIED"
    finally:
        store.close()


def test_verify_request_revoked(tmp_path):
    store = _store(tmp_path)
    try:
        _, secret = store.register(node_id="n1", roles=("ANALYST",))
        store.revoke("n1", "lost")
        d = verify_request(
            store, secret,
            action=Action.WRITE_OPINION, zone=Zone.STAGING_BOARD,
        )
        assert d.ok is False
        assert d.reason == "REVOKED"
    finally:
        store.close()


def test_verify_request_expired(tmp_path):
    store = _store(tmp_path)
    try:
        _, secret = store.register(
            node_id="n1", roles=("ANALYST",), expires_at=_now_plus(1),
        )
        future = datetime.now(timezone.utc) + timedelta(hours=2)
        d = verify_request(
            store, secret,
            action=Action.WRITE_OPINION, zone=Zone.STAGING_BOARD,
            now=future,
        )
        assert d.ok is False
        assert d.reason == "EXPIRED"
    finally:
        store.close()


def test_verify_request_required_role(tmp_path):
    store = _store(tmp_path)
    try:
        _, secret = store.register(node_id="n1", roles=("1M",))
        d = verify_request(
            store, secret,
            action=Action.WRITE_SNAPSHOT, zone=Zone.STAGING_1M,
            required_role="2M",
        )
        assert d.ok is False
        assert d.reason == "ROLE_FORBIDDEN"
    finally:
        store.close()