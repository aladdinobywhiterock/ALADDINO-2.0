"""P2 — MessageBus enforces timeout_seconds on blocking handlers."""

from __future__ import annotations

import threading
import time

from aladdino.domain.models import MessageStatus
from aladdino.orchestration.message_bus import MessageBus
from aladdino.storage.sqlite_store import SqliteStore


def test_blocking_handler_times_out_within_budget(tmp_path):
    store = SqliteStore(tmp_path / "mb.db")
    bus = MessageBus(store)
    release = threading.Event()
    entered = threading.Event()

    def blocker(msg):
        entered.set()
        release.wait(timeout=10.0)

    bus.register_handler("slow-recipient", blocker)
    t0 = time.monotonic()
    msg = bus.send(
        sender_id="s",
        recipient_id="slow-recipient",
        message_type="PING",
        payload={"x": 1},
        timeout_seconds=1,
    )
    elapsed = time.monotonic() - t0
    assert entered.wait(2.0), "handler never started"
    assert elapsed < 3.0, f"send() blocked too long: {elapsed:.2f}s"
    assert msg.status == MessageStatus.TIMED_OUT

    # Late completion must not overwrite TIMED_OUT
    release.set()
    time.sleep(0.3)
    stored = store.list_messages(correlation_id=msg.correlation_id)
    assert any(m.status == MessageStatus.TIMED_OUT for m in stored)
    assert not any(m.status == MessageStatus.DELIVERED for m in stored)
    store.close()


def test_quick_handler_still_delivers(tmp_path):
    store = SqliteStore(tmp_path / "mb2.db")
    bus = MessageBus(store)

    def quick(msg):
        return None

    bus.register_handler("fast", quick)
    msg = bus.send(
        sender_id="s",
        recipient_id="fast",
        message_type="PING",
        payload={},
        timeout_seconds=5,
    )
    assert msg.status == MessageStatus.DELIVERED
    store.close()