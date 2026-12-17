"""Tests DEV-034 — Phase 9 : tickets + dispatch MAIN-LEAD -> 1M/2M."""
from __future__ import annotations

import json
import threading
import time
import urllib.request
from pathlib import Path

import pytest

from aladdino.adapters.node_client import NodeClient, NodeClientError
from aladdino.adapters.ticket_dispatcher import (
    DispatchResult,
    TicketDispatcher,
)
from aladdino.adapters.tickets import Ticket, TicketError, TicketKind
from aladdino.api.server import AladdinoControlApp, create_http_server


# --- Ticket ---

def test_ticket_minimal_ok():
    t = Ticket(
        ticket_id="t-1",
        kind=TicketKind.CODE,
        objective="obj",
        scope="sc",
        input_hashes=("sha256:" + "a" * 64,),
        expected_outputs=("a.py",),
        acceptance_criteria=("pytest pass",),
        owner="1M",
    )
    assert t.ticket_id == "t-1"
    assert t.owner == "1M"


def test_ticket_rejects_empty_id():
    with pytest.raises(TicketError):
        Ticket(
            ticket_id="", kind=TicketKind.CODE, objective="o", scope="s",
            input_hashes=("sha256:" + "a" * 64,),
            expected_outputs=("a.py",), acceptance_criteria=("x",),
        )


def test_ticket_rejects_bad_owner():
    with pytest.raises(TicketError):
        Ticket(
            ticket_id="t", kind=TicketKind.CODE, objective="o", scope="s",
            input_hashes=("sha256:" + "a" * 64,),
            expected_outputs=("a.py",), acceptance_criteria=("x",),
            owner="ORCHESTRATOR",
        )


def test_ticket_diff_json_requires_pairs():
    with pytest.raises(TicketError):
        Ticket(
            ticket_id="t", kind=TicketKind.DIFF_JSON, objective="o", scope="s",
            input_hashes=("sha256:" + "a" * 64,), expected_outputs=("a.py",),
        )


def test_ticket_diff_json_pair_needs_find_replace():
    with pytest.raises(TicketError):
        Ticket(
            ticket_id="t", kind=TicketKind.DIFF_JSON, objective="o", scope="s",
            input_hashes=("sha256:" + "a" * 64,), expected_outputs=("a.py",),
            find_replace_pairs=({"find": "x"},),
        )


def test_ticket_diff_json_empty_find():
    with pytest.raises(TicketError):
        Ticket(
            ticket_id="t", kind=TicketKind.DIFF_JSON, objective="o", scope="s",
            input_hashes=("sha256:" + "a" * 64,), expected_outputs=("a.py",),
            find_replace_pairs=({"find": "", "replace": "y"},),
        )


def test_ticket_code_requires_acceptance_criteria():
    with pytest.raises(TicketError):
        Ticket(
            ticket_id="t", kind=TicketKind.CODE, objective="o", scope="s",
            input_hashes=("sha256:" + "a" * 64,), expected_outputs=("a.py",),
        )


def test_ticket_to_payload_roundtrip():
    t = Ticket(
        ticket_id="t", kind=TicketKind.CODE, objective="o", scope="s",
        input_hashes=("sha256:" + "a" * 64,), expected_outputs=("a.py",),
        acceptance_criteria=("pytest pass",), owner="2M",
    )
    payload = t.to_payload()
    assert payload["ticket_id"] == "t"
    assert payload["kind"] == "CODE"
    assert payload["owner"] == "2M"
    assert payload["acceptance_criteria"] == ["pytest pass"]


def test_ticket_diff_json_valid_pairs():
    t = Ticket(
        ticket_id="t", kind=TicketKind.DIFF_JSON, objective="o", scope="s",
        input_hashes=("sha256:" + "a" * 64,), expected_outputs=("a.py",),
        find_replace_pairs=({"find": "old", "replace": "new"},),
    )
    assert t.to_payload()["find_replace_pairs"] == [{"find": "old", "replace": "new"}]


# --- NodeClient ---

@pytest.fixture()
def server_url(tmp_path):
    cfg = Path(__file__).resolve().parents[1] / "config" / "aladdino.example.json"
    app = AladdinoControlApp(tmp_path / "ui_test.db", config_path=str(cfg))
    server = create_http_server(app, host="127.0.0.1", port=0)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    base = f"http://127.0.0.1:{server.server_port}"
    # Seed : cree les agents par defaut (sinon execute_task -> assign_task echoue)
    try:
        data = json.dumps({}).encode("utf-8")
        req = urllib.request.Request(
            f"{base}/api/demo/seed", data=data,
            headers={"Content-Type": "application/json"}, method="POST",
        )
        urllib.request.urlopen(req, timeout=5).read()
    except Exception:
        pass
    try:
        yield base
    finally:
        server.shutdown()
        server.server_close()


def test_node_client_create_task(server_url):
    c = NodeClient(server_url)
    resp = c.create_task({
        "operation_id": "echo_analysis",
        "payload": {"ticket": {"ticket_id": "t"}},
    })
    assert isinstance(resp, dict)


def test_node_client_get_task_unknown_raises(server_url):
    c = NodeClient(server_url)
    with pytest.raises(NodeClientError):
        c.get_task("nonexistent-id-xyz")


def test_node_client_list_tasks(server_url):
    c = NodeClient(server_url)
    c.create_task({"operation_id": "echo_analysis", "payload": {"k": 1}})
    tasks = c.list_tasks()
    assert isinstance(tasks, list)


# --- TicketDispatcher end-to-end ---

def _ticket(ticket_id="t-1", owner="1M"):
    return Ticket(
        ticket_id=ticket_id, kind=TicketKind.CODE, objective="o", scope="s",
        input_hashes=("sha256:" + "a" * 64,), expected_outputs=("a.py",),
        acceptance_criteria=("pytest pass",), owner=owner,
    )


def test_dispatch_creates_task(server_url):
    c = NodeClient(server_url)
    d = TicketDispatcher(c)
    result = d.dispatch(_ticket())
    assert isinstance(result, DispatchResult)
    assert result.task_id
    assert result.status == "CREATED"


def test_dispatch_poll_done(server_url):
    c = NodeClient(server_url)
    d = TicketDispatcher(c)
    dispatch_result = d.dispatch(_ticket())
    final = d.wait_for_result(dispatch_result.task_id, dispatch_result.ticket_id, timeout=5.0)
    assert final.status in ("DONE", "COMPLETED"), f"status recu: {final.status}"
    assert final.self_report is not None


def test_dispatch_verify_ok(server_url):
    c = NodeClient(server_url)
    d = TicketDispatcher(c)
    dispatch_result = d.dispatch(_ticket())
    final = d.wait_for_result(dispatch_result.task_id, dispatch_result.ticket_id, timeout=5.0)
    ver = d.verify(dispatch_result.task_id, dispatch_result.ticket_id)
    if final.status in ("DONE", "COMPLETED"):
        assert ver["verified"] is True
    else:
        # si le task n'a pas abouti, ver doit etre False
        assert ver["verified"] is False


def test_dispatch_result_carries_ticket(server_url):
    c = NodeClient(server_url)
    d = TicketDispatcher(c)
    dispatch_result = d.dispatch(_ticket(ticket_id="t-echo"))
    final = d.wait_for_result(dispatch_result.task_id, dispatch_result.ticket_id, timeout=5.0)
    if final.self_report is not None:
        # echo_analysis renvoie le payload
        blob = json.dumps(final.self_report)
        assert "t-echo" in blob