"""PHASE-DEV-013 — non-pinned HTTP transport cooperative cancellation."""

from __future__ import annotations

import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from aladdino.adapters.base import AdapterCancelledError
from aladdino.adapters.http_transport import default_http_json_transport


class _Server(ThreadingHTTPServer):
    daemon_threads = True


def _make_handler(delay: float):
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            time.sleep(delay)
            body = b'{"ok": true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass
    return H


def _start_server(delay: float):
    srv = _Server(("127.0.0.1", 0), _make_handler(delay))
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port


def test_unpinned_transport_cancelled_mid_flight():
    srv, port = _start_server(10.0)
    try:
        ev = threading.Event()
        threading.Timer(0.5, ev.set).start()
        t0 = time.monotonic()
        with pytest.raises(AdapterCancelledError):
            default_http_json_transport(
                "POST",
                f"http://127.0.0.1:{port}/api/chat",
                {"x": 1},
                {},
                timeout_seconds=10,
                cancel_event=ev,
            )
        elapsed = time.monotonic() - t0
        assert elapsed < 3.0, f"not cancelled: elapsed={elapsed:.2f}s"
    finally:
        srv.shutdown()
        srv.server_close()


def test_unpinned_transport_pre_set_cancel():
    ev = threading.Event()
    ev.set()
    with pytest.raises(AdapterCancelledError):
        default_http_json_transport(
            "POST",
            "http://127.0.0.1:1/any",
            {"x": 1},
            {},
            timeout_seconds=5,
            cancel_event=ev,
        )


def test_unpinned_transport_nominal_with_cancel_event():
    srv, port = _start_server(0.0)
    try:
        ev = threading.Event()
        result = default_http_json_transport(
            "POST",
            f"http://127.0.0.1:{port}/api/chat",
            {"x": 1},
            {},
            timeout_seconds=5,
            cancel_event=ev,
        )
        assert result == {"ok": True}
    finally:
        srv.shutdown()
        srv.server_close()


def test_unpinned_transport_nominal_without_cancel_event():
    srv, port = _start_server(0.0)
    try:
        result = default_http_json_transport(
            "POST",
            f"http://127.0.0.1:{port}/api/chat",
            {"x": 1},
            {},
            timeout_seconds=5,
        )
        assert result == {"ok": True}
    finally:
        srv.shutdown()
        srv.server_close()
