"""Tests DEV-024 — GO humain (binding + nonce atomique) + allowlist ORCHESTRATOR."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from aladdino.governance.allowlist import (
    ALLOWLIST,
    FORBIDDEN_OPERATION_IDS,
    AllowlistError,
    OperationId,
    get_spec,
    is_allowed,
    validate_args,
)
from aladdino.governance.go_approval import (
    GoApproval,
    GoError,
    GoStore,
    ManifestCheck,
)


def _now_plus(hours: int) -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat()


def _manifest() -> ManifestCheck:
    return ManifestCheck(
        manifest_hash="sha256:" + "a" * 64,
        repo="github.com/aladdinobywhiterock/ALADDINO-2.0",
        branch="main",
        parent_commit="62baf4d",
        files=("TASKS.md", "src/foo.py"),
        action="merge",
        scope="canonical",
    )


def _approval(go_id="go-1", nonce="n-1", expires_in=1) -> GoApproval:
    return GoApproval(
        go_id=go_id,
        manifest_hash="sha256:" + "a" * 64,
        repo="github.com/aladdinobywhiterock/ALADDINO-2.0",
        branch="main",
        parent_commit="62baf4d",
        files=("TASKS.md", "src/foo.py"),
        action="merge",
        scope="canonical",
        approver="HUMAIN",
        created_at=_now_plus(0),
        expires_at=_now_plus(expires_in),
        nonce=nonce,
        justification="PR #12 validee",
    )


# --- GoApproval validation ---

def test_go_validation_ok():
    a = _approval()
    assert a.go_id == "go-1"
    assert a.consumed_at is None


def test_go_rejects_bad_manifest_hash():
    with pytest.raises(GoError):
        GoApproval(
            go_id="g", manifest_hash="bad", repo="r", branch="b",
            parent_commit="c", files=("f",), action="merge", scope="canonical",
            approver="H", created_at=_now_plus(0), expires_at=_now_plus(1),
            nonce="n", justification="j",
        )


def test_go_rejects_empty_files():
    with pytest.raises(GoError):
        GoApproval(
            go_id="g", manifest_hash="sha256:" + "a" * 64, repo="r", branch="b",
            parent_commit="c", files=(), action="merge", scope="canonical",
            approver="H", created_at=_now_plus(0), expires_at=_now_plus(1),
            nonce="n", justification="j",
        )


def test_go_rejects_expires_before_created():
    with pytest.raises(GoError):
        GoApproval(
            go_id="g", manifest_hash="sha256:" + "a" * 64, repo="r", branch="b",
            parent_commit="c", files=("f",), action="merge", scope="canonical",
            approver="H", created_at=_now_plus(2), expires_at=_now_plus(1),
            nonce="n", justification="j",
        )


def test_go_rejects_empty_approver():
    with pytest.raises(GoError):
        GoApproval(
            go_id="g", manifest_hash="sha256:" + "a" * 64, repo="r", branch="b",
            parent_commit="c", files=("f",), action="merge", scope="canonical",
            approver="  ", created_at=_now_plus(0), expires_at=_now_plus(1),
            nonce="n", justification="j",
        )


def test_go_is_expired():
    a = _approval(expires_in=1)
    assert a.is_expired() is False
    future = datetime.now(timezone.utc) + timedelta(hours=2)
    assert a.is_expired(future) is True


def test_go_matches_exact_manifest():
    a = _approval()
    m = _manifest()
    assert a.matches(m) is True


def test_go_manifest_mismatch_files():
    a = _approval()
    m = ManifestCheck(
        manifest_hash="sha256:" + "a" * 64, repo="r", branch="main",
        parent_commit="62baf4d", files=("OTHER.md",), action="merge",
        scope="canonical",
    )
    assert a.matches(m) is False


def test_go_manifest_mismatch_action():
    a = _approval()
    m = ManifestCheck(
        manifest_hash="sha256:" + "a" * 64, repo=a.repo, branch=a.branch,
        parent_commit=a.parent_commit, files=a.files,
        action="deploy", scope=a.scope,
    )
    assert a.matches(m) is False


# --- GoStore ---

def test_store_create_and_get(tmp_path):
    store = GoStore(tmp_path / "go.db")
    try:
        a = _approval()
        store.create(a)
        got = store.get("go-1")
        assert got is not None
        assert got.nonce == "n-1"
        assert got.consumed_at is None
    finally:
        store.close()


def test_store_rejects_duplicate_go_id(tmp_path):
    store = GoStore(tmp_path / "go.db")
    try:
        store.create(_approval())
        with pytest.raises(GoError):
            store.create(_approval(go_id="go-1", nonce="n-2"))
    finally:
        store.close()


def test_store_rejects_duplicate_nonce(tmp_path):
    store = GoStore(tmp_path / "go.db")
    try:
        store.create(_approval())
        with pytest.raises(GoError):
            store.create(_approval(go_id="go-2", nonce="n-1"))
    finally:
        store.close()


def test_consume_succeeds_once(tmp_path):
    store = GoStore(tmp_path / "go.db")
    try:
        store.create(_approval())
        ok, reason = store.consume("n-1", _manifest())
        assert ok is True and reason == "OK"
        got = store.get_by_nonce("n-1")
        assert got.consumed_at is not None
    finally:
        store.close()


def test_consume_replay_refused(tmp_path):
    store = GoStore(tmp_path / "go.db")
    try:
        store.create(_approval())
        ok1, _ = store.consume("n-1", _manifest())
        ok2, reason = store.consume("n-1", _manifest())
        assert ok1 is True
        assert ok2 is False
        assert reason == "ALREADY_CONSUMED"
    finally:
        store.close()


def test_consume_unknown_nonce(tmp_path):
    store = GoStore(tmp_path / "go.db")
    try:
        ok, reason = store.consume("nope", _manifest())
        assert ok is False
        assert reason == "NOT_FOUND"
    finally:
        store.close()


def test_consume_expired_refused(tmp_path):
    store = GoStore(tmp_path / "go.db")
    try:
        store.create(_approval(expires_in=1))
        future = datetime.now(timezone.utc) + timedelta(hours=2)
        ok, reason = store.consume("n-1", _manifest(), now=future)
        assert ok is False
        assert reason == "EXPIRED"
    finally:
        store.close()


def test_consume_manifest_mismatch_refused(tmp_path):
    store = GoStore(tmp_path / "go.db")
    try:
        store.create(_approval())
        wrong = ManifestCheck(
            manifest_hash="sha256:" + "b" * 64, repo="r", branch="main",
            parent_commit="62baf4d", files=("TASKS.md", "src/foo.py"),
            action="merge", scope="canonical",
        )
        ok, reason = store.consume("n-1", wrong)
        assert ok is False
        assert reason == "MANIFEST_MISMATCH"
        # nonce doit rester non consomme
        got = store.get_by_nonce("n-1")
        assert got.consumed_at is None
    finally:
        store.close()


def test_consume_after_mismatch_can_still_succeed(tmp_path):
    store = GoStore(tmp_path / "go.db")
    try:
        store.create(_approval())
        wrong = ManifestCheck(
            manifest_hash="sha256:" + "b" * 64, repo="r", branch="main",
            parent_commit="62baf4d", files=("TASKS.md",),
            action="merge", scope="canonical",
        )
        ok1, _ = store.consume("n-1", wrong)
        ok2, _ = store.consume("n-1", _manifest())
        assert ok1 is False
        assert ok2 is True
    finally:
        store.close()


def test_store_count(tmp_path):
    store = GoStore(tmp_path / "go.db")
    try:
        assert store.count() == 0
        store.create(_approval(go_id="g1", nonce="n1"))
        store.create(_approval(go_id="g2", nonce="n2"))
        assert store.count() == 2
    finally:
        store.close()


# --- allowlist ---

def test_allowlist_known_ops():
    assert is_allowed(OperationId.ECHO_ANALYSIS.value) is True
    assert is_allowed(OperationId.MERGE_STAGING_TO_CANONICAL.value) is True


def test_allowlist_unknown_refused():
    assert is_allowed("arbitrary_op") is False


def test_allowlist_forbidden_types_refused():
    for op in FORBIDDEN_OPERATION_IDS:
        assert is_allowed(op) is False


def test_get_spec_unknown_raises():
    with pytest.raises(AllowlistError):
        get_spec("unknown_op")


def test_get_spec_forbidden_raises():
    with pytest.raises(AllowlistError):
        get_spec("RUN_SHELL")


def test_validate_args_ok():
    ok, reason = validate_args("echo_analysis", {"payload": {"k": 1}})
    assert ok is True and reason == "OK"


def test_validate_args_missing_required():
    ok, reason = validate_args("echo_analysis", {})
    assert ok is False
    assert "requis" in reason


def test_validate_args_extra_arg_refused():
    ok, reason = validate_args(
        "echo_analysis", {"payload": {}, "extra": "x"},
    )
    assert ok is False
    assert "inconnu" in reason


def test_validate_args_wrong_type():
    ok, reason = validate_args("echo_analysis", {"payload": "not-a-dict"})
    assert ok is False
    assert "type" in reason.lower()


def test_validate_args_optional_arg():
    ok, _ = validate_args(
        "model_invoke", {"model_id": "m", "prompt": "hi"},
    )
    assert ok is True


def test_validate_args_int_rejects_bool():
    # bool est sous-classe de int en Python : on doit le refuser
    ok, _ = validate_args(
        "model_invoke", {"model_id": "m", "prompt": "hi", "max_tokens": True},
    )
    assert ok is False


def test_validate_args_unknown_op():
    ok, reason = validate_args("unknown", {})
    assert ok is False


def test_validate_args_forbidden_op():
    ok, reason = validate_args("RUN_SHELL", {"cmd": "ls"})
    assert ok is False


def test_all_allowlist_specs_have_operation_id():
    for key, spec in ALLOWLIST.items():
        assert spec.operation_id == key
        assert spec.description