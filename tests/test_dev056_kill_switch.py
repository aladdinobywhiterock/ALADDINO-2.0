"""DEV-056 — Kill switch local et STOP global (offline)."""
from __future__ import annotations

from datetime import datetime, timezone

import pytest

from aladdino.governance.kill_switch import (
    KillSwitch,
    KillSwitchError,
    StopScope,
    StopState,
)

NOW = datetime(2026, 12, 30, 19, 0, tzinfo=timezone.utc)


def _switch(tmp_path):
    return KillSwitch(tmp_path / "kill.db")


def test_default_state_is_not_engaged(tmp_path):
    switch = _switch(tmp_path)
    try:
        state = switch.state(StopScope.GLOBAL)
        assert state.engaged is False
        blocked, reason = switch.is_blocked(task_id="t-1", role="1M")
        assert blocked is False
        assert reason == ""
    finally:
        switch.close()


def test_global_engage_blocks_everything(tmp_path):
    switch = _switch(tmp_path)
    try:
        state = switch.engage(StopScope.GLOBAL, actor="HUMAIN", reason="incident", now=NOW)
        assert state.engaged is True
        assert state.updated_at == "2026-12-30T19:00:00Z"
        blocked, reason = switch.is_blocked(task_id="t-1", role="1M")
        assert blocked is True
        assert reason == "incident"
        assert switch.is_blocked(task_id="t-2", role="2M")[0] is True
        assert switch.is_blocked()[0] is True
    finally:
        switch.close()


def test_role_scope_blocks_only_that_role(tmp_path):
    switch = _switch(tmp_path)
    try:
        switch.engage(StopScope.ROLE, target="1M", actor="HUMAIN", reason="pause", now=NOW)
        assert switch.is_blocked(role="1M")[0] is True
        assert switch.is_blocked(role="2M")[0] is False
        assert switch.is_blocked(task_id="t-1", role="2M")[0] is False
    finally:
        switch.close()


def test_task_scope_blocks_only_that_task(tmp_path):
    switch = _switch(tmp_path)
    try:
        switch.engage(StopScope.TASK, target="t-42", actor="MAIN-LEAD", reason="fige", now=NOW)
        assert switch.is_blocked(task_id="t-42")[0] is True
        assert switch.is_blocked(task_id="t-43")[0] is False
        assert switch.is_blocked(role="1M")[0] is False
    finally:
        switch.close()


def test_release_clears_stop(tmp_path):
    switch = _switch(tmp_path)
    try:
        switch.engage(StopScope.GLOBAL, actor="HUMAIN", reason="incident", now=NOW)
        switch.release(StopScope.GLOBAL, actor="HUMAIN", reason="resolu", now=NOW)
        assert switch.is_blocked()[0] is False
        assert switch.state(StopScope.GLOBAL).engaged is False
    finally:
        switch.close()


def test_engage_requires_actor_and_reason(tmp_path):
    switch = _switch(tmp_path)
    try:
        with pytest.raises(KillSwitchError):
            switch.engage(StopScope.GLOBAL, actor="", reason="r")
        with pytest.raises(KillSwitchError):
            switch.engage(StopScope.GLOBAL, actor="HUMAIN", reason="  ")
    finally:
        switch.close()


def test_target_required_for_role_and_task_scopes(tmp_path):
    switch = _switch(tmp_path)
    try:
        with pytest.raises(KillSwitchError):
            switch.engage(StopScope.ROLE, actor="HUMAIN", reason="r", target=None)
        with pytest.raises(KillSwitchError):
            switch.engage(StopScope.TASK, actor="HUMAIN", reason="r", target=" ")
        with pytest.raises(KillSwitchError):
            switch.engage(StopScope.GLOBAL, actor="HUMAIN", reason="r", target="x")
    finally:
        switch.close()


def test_unknown_scope_is_rejected(tmp_path):
    switch = _switch(tmp_path)
    try:
        with pytest.raises(KillSwitchError):
            switch.engage("ALL", actor="HUMAIN", reason="r")  # type: ignore[arg-type]
        with pytest.raises(KillSwitchError):
            switch.state("ALL")  # type: ignore[arg-type]
    finally:
        switch.close()


def test_partial_scope_does_not_block_global_reader(tmp_path):
    # un blocage TASK ne doit pas masquer des taches non ciblees
    switch = _switch(tmp_path)
    try:
        switch.engage(StopScope.TASK, target="t-1", actor="MAIN-LEAD", reason="fige", now=NOW)
        blocked, _ = switch.is_blocked(task_id="t-2", role="ORCHESTRATOR")
        assert blocked is False
    finally:
        switch.close()


def test_global_engages_overrides_scoped_reader(tmp_path):
    switch = _switch(tmp_path)
    try:
        switch.engage(StopScope.ROLE, target="1M", actor="HUMAIN", reason="role", now=NOW)
        switch.engage(StopScope.GLOBAL, actor="HUMAIN", reason="global", now=NOW)
        assert switch.is_blocked(task_id="t-1", role="2M") == (True, "global")
    finally:
        switch.close()


def test_journal_records_transitions(tmp_path):
    switch = _switch(tmp_path)
    try:
        switch.engage(StopScope.GLOBAL, actor="HUMAIN", reason="incident", now=NOW)
        switch.release(StopScope.GLOBAL, actor="HUMAIN", reason="resolu", now=NOW)
        entries = switch.journal()
        assert [entry["action"] for entry in entries[:2]] == ["RELEASE", "ENGAGE"]
        assert entries[0]["actor"] == "HUMAIN"
        assert entries[0]["reason"] == "resolu"
    finally:
        switch.close()


def test_state_persists_across_reopen(tmp_path):
    db = tmp_path / "kill.db"
    first = KillSwitch(db)
    try:
        first.engage(StopScope.GLOBAL, actor="HUMAIN", reason="incident", now=NOW)
    finally:
        first.close()
    reopened = KillSwitch(db)
    try:
        assert reopened.is_blocked()[0] is True
    finally:
        reopened.close()


def test_active_stops_lists_only_engaged(tmp_path):
    switch = _switch(tmp_path)
    try:
        switch.engage(StopScope.ROLE, target="1M", actor="HUMAIN", reason="r", now=NOW)
        switch.engage(StopScope.TASK, target="t-1", actor="HUMAIN", reason="r", now=NOW)
        switch.release(StopScope.TASK, target="t-1", actor="HUMAIN", reason="ok", now=NOW)
        active = switch.active_stops()
        assert len(active) == 1
        assert active[0].scope is StopScope.ROLE
    finally:
        switch.close()


def test_state_serializes_without_secret(tmp_path):
    switch = _switch(tmp_path)
    try:
        data = switch.engage(
            StopScope.GLOBAL, actor="HUMAIN", reason="incident", now=NOW
        ).to_dict()
        assert set(data) == {
            "scope", "target", "engaged", "actor", "reason", "updated_at"
        }
    finally:
        switch.close()


def test_unreadable_store_fails_closed(tmp_path):
    switch = _switch(tmp_path)
    try:
        switch._conn.close()
        blocked, reason = switch.is_blocked(task_id="t-1", role="1M")
        assert blocked is True
        assert "arret par defaut" in reason
    finally:
        pass
