"""PR-004 post-CI — DNS rebinding, private network policy, bounded MessageBus."""

from __future__ import annotations

import socket
import threading
import time

import pytest

from aladdino.adapters.endpoint_validator import (
    validate_endpoint,
    validate_endpoint_and_resolve,
)
from aladdino.adapters.http_transport import _do_pinned_request
from aladdino.domain.models import MessageStatus
from aladdino.orchestration.message_bus import MessageBus
from aladdino.storage.sqlite_store import SqliteStore


@pytest.mark.parametrize("url,reason_fragment", [
    ("http://10.0.0.1/", "private_network"),
    ("http://192.168.1.1/", "private_network"),
    ("http://172.16.0.1/", "private_network"),
    ("http://169.254.169.254/", "cloud_metadata"),
    ("http://169.254.1.1/", "link_local"),
    ("http://224.0.0.1/", "multicast"),
    ("http://240.0.0.1/", "reserved"),
])
def test_private_and_dangerous_ranges_always_rejected(url, reason_fragment):
    ok, reason = validate_endpoint(url, allow_loopback=True)
    assert not ok, f"{url} should be rejected even with allow_loopback=True"
    assert reason_fragment in reason, f"expected {reason_fragment!r}, got {reason!r}"


def test_loopback_only_when_flag_set():
    ok_loop, _ = validate_endpoint("http://127.0.0.1:11434", allow_loopback=True)
    assert ok_loop
    ok_noloop, reason = validate_endpoint("http://127.0.0.1:11434", allow_loopback=False)
    assert not ok_noloop
    assert "loopback" in reason


def test_validate_returns_resolved_ips(monkeypatch):
    def fake_gai(host, port, *a, **kw):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", port))]
    monkeypatch.setattr("socket.getaddrinfo", fake_gai)
    ok, reason, ips = validate_endpoint_and_resolve(
        "https://api.example.invalid/x", allow_loopback=False, resolve_dns=True
    )
    assert ok, reason
    assert ips == ("93.184.216.34",)


def test_dns_failure_is_rejected(monkeypatch):
    def fake_gai(host, port, *a, **kw):
        raise socket.gaierror(-2, "Name or service not known")
    monkeypatch.setattr("socket.getaddrinfo", fake_gai)
    ok, reason, _ = validate_endpoint_and_resolve(
        "https://nonexistent.invalid/", allow_loopback=False, resolve_dns=True
    )
    assert not ok
    assert "dns_error" in reason


def test_pinned_request_uses_resolved_ip_not_hostname(monkeypatch):
    import aladdino.adapters.http_transport as ht

    captured = {}
    class FakeHTTPSConnection:
        def __init__(self, host, port=None, *, context=None, timeout=None):
            captured["conn_host"] = host
            captured["conn_port"] = port
        def connect(self): pass
        def request(self, method, path, body=None, headers=None):
            captured["req_method"] = method
            captured["req_path"] = path
            captured["req_host_header"] = (headers or {}).get("Host", "")
        def getresponse(self):
            class R:
                status = 200
                def read(self): return b'{"ok": true}'
            return R()
        def close(self): pass

    monkeypatch.setattr(ht, "_PinnedHTTPSConnection", FakeHTTPSConnection)
    result = _do_pinned_request(
        "GET", "https://api.example.invalid/v1/chat", None,
        {"Accept": "application/json"}, 5, (), ("93.184.216.34",),
    )
    assert result == {"ok": True}
    assert captured["conn_host"] == "93.184.216.34"
    assert captured["req_host_header"] == "api.example.invalid"
    assert captured["req_path"] == "/v1/chat"


def test_dns_change_after_validation_uses_pinned_ip(monkeypatch):
    import aladdino.adapters.http_transport as ht

    dns_calls = []
    def fake_gai(host, port, *a, **kw):
        dns_calls.append((host, port))
        if len(dns_calls) == 1:
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", port))]
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("1.2.3.4", port))]
    monkeypatch.setattr("socket.getaddrinfo", fake_gai)

    ok, reason, ips = validate_endpoint_and_resolve(
        "https://api.example.invalid/x", allow_loopback=False, resolve_dns=True
    )
    assert ok and ips == ("93.184.216.34",)
    assert len(dns_calls) == 1

    captured = {}
    class FakeHTTPSConnection:
        def __init__(self, host, port=None, *, context=None, timeout=None):
            captured["conn_host"] = host
        def connect(self): pass
        def request(self, method, path, body=None, headers=None): pass
        def getresponse(self):
            class R:
                status = 200
                def read(self): return b'{}'
            return R()
        def close(self): pass

    monkeypatch.setattr(ht, "_PinnedHTTPSConnection", FakeHTTPSConnection)
    _do_pinned_request(
        "GET", "https://api.example.invalid/x", None,
        {"Accept": "application/json"}, 5, (), ips,
    )
    assert captured["conn_host"] == "93.184.216.34"
    assert len(dns_calls) == 1


def test_message_bus_bounds_blocked_handlers(tmp_path):
    store = SqliteStore(tmp_path / "mb_bound.db")
    bus = MessageBus(store, max_handler_concurrency=3)
    releases = []

    def blocker(msg):
        ev = threading.Event()
        releases.append(ev)
        ev.wait(timeout=10.0)

    bus.register_handler("slow", blocker)

    statuses = []
    for _ in range(3):
        m = bus.send(
            sender_id="s", recipient_id="slow",
            message_type="PING", payload={}, timeout_seconds=1,
        )
        statuses.append(m.status)
    assert all(s == MessageStatus.TIMED_OUT for s in statuses), statuses

    m4 = bus.send(
        sender_id="s", recipient_id="slow",
        message_type="PING", payload={}, timeout_seconds=1,
    )
    assert m4.status == MessageStatus.FAILED
    assert "bloqu" in (m4.error_detail or "").lower()

    for ev in releases:
        ev.set()
    time.sleep(0.3)

    m5 = bus.send(
        sender_id="s", recipient_id="slow",
        message_type="PING", payload={}, timeout_seconds=1,
    )
    assert m5.status == MessageStatus.TIMED_OUT

    store.close()


def test_message_bus_default_max_concurrency_is_8(tmp_path):
    store = SqliteStore(tmp_path / "mb_default.db")
    bus = MessageBus(store)
    assert bus._max_handler_concurrency == 8
    store.close()

def test_ipv6_loopback_allowed_when_flag_set():
    """Regression: ::1 must be allowed with allow_loopback=True (was reserved)."""
    ok, reason = validate_endpoint("http://[::1]:11434/", allow_loopback=True)
    assert ok, f"expected ok, got reason={reason}"
    ok2, reason2 = validate_endpoint("http://[::1]:11434/", allow_loopback=False)
    assert not ok2
    assert "loopback" in reason2, reason2


def test_ipv6_link_local_still_blocked():
    """fe80::/10 must remain rejected regardless of allow_loopback."""
    ok, reason = validate_endpoint("http://[fe80::1]/", allow_loopback=True)
    assert not ok
    assert "link_local" in reason or "reserved" in reason, reason


def test_ipv6_mapped_ipv4_metadata_still_blocked():
    """::ffff:169.254.169.254 (IPv4-mapped) must still be caught."""
    ok, reason = validate_endpoint("http://[::ffff:169.254.169.254]/", allow_loopback=True)
    assert not ok
    assert "cloud_metadata" in reason or "link_local" in reason, reason