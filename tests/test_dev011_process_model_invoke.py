"""PHASE-DEV-011 — model_invoke in process isolation."""

from __future__ import annotations

import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from aladdino.domain.models import AgentRole, AgentStatus, TaskStatus
from aladdino.orchestration.builtin_handlers import model_invoke_handler
from aladdino.orchestration.coordinator import MainLeadCoordinator
from aladdino.orchestration.executor import OrchestratorEngine
from aladdino.orchestration.message_bus import MessageBus
from aladdino.storage.sqlite_store import SqliteStore


class _Server(ThreadingHTTPServer):
    daemon_threads = True


def _make_handler(mode: str, delay: float = 0.0):
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            if length:
                self.rfile.read(length)
            if delay:
                time.sleep(delay)
            if mode == "ok":
                body = json.dumps(
                    {"message": {"content": "hello"}, "prompt_eval_count": 3, "eval_count": 4}
                ).encode("utf-8")
                self.send_response(200)
            elif mode == "error":
                body = b"internal error"
                self.send_response(500)
            else:
                body = b""
                self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    return H


def _start_server(mode: str, delay: float = 0.0):
    srv = _Server(("127.0.0.1", 0), _make_handler(mode, delay))
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port


def _make_engine(tmp_path, isolation="process"):
    store = SqliteStore(tmp_path / "p.db")
    bus = MessageBus(store)
    coord = MainLeadCoordinator(store, bus=bus)
    engine = OrchestratorEngine(store, coordinator=coord, bus=bus, isolation=isolation)
    return store, coord, engine


def _register_agent(coord):
    coord.register_agent(
        agent_id="a1",
        name="A1",
        role=AgentRole.HAND_1M,
        responsibilities="r",
        capabilities=("w",),
    )


def _model_payload(port: int, debug_pid: bool = False) -> dict:
    return {
        "model_id": "m-ollama",
        "prompt": "ping",
        "model_configs": [
            {
                "id": "m-ollama",
                "provider": "ollama",
                "model_name": "test-model",
                "endpoint": f"http://127.0.0.1:{port}",
                "enabled": True,
            }
        ],
        "_debug_pid": debug_pid,
    }


def test_model_invoke_runs_in_distinct_process(tmp_path):
    srv, port = _start_server("ok")
    try:
        store, coord, engine = _make_engine(tmp_path)
        _register_agent(coord)
        engine.register_operation("model_invoke", model_invoke_handler)
        t = coord.create_task(
            title="Model",
            description="d",
            operation_id="model_invoke",
            required_capabilities=("w",),
            timeout_seconds=15,
            payload=_model_payload(port, debug_pid=True),
        )
        res = engine.execute_task(t.task_id)
        assert res.status == TaskStatus.DONE, res.last_error
        assert res.result["text"] == "hello"
        assert res.result["pid"] != os.getpid(), "must run in distinct process"
        store.close()
    finally:
        srv.shutdown()
        srv.server_close()


def test_model_invoke_process_terminates_on_timeout(tmp_path):
    srv, port = _start_server("ok", delay=30.0)
    try:
        store, coord, engine = _make_engine(tmp_path)
        _register_agent(coord)
        engine.register_operation("model_invoke", model_invoke_handler)
        t = coord.create_task(
            title="Slow",
            description="d",
            operation_id="model_invoke",
            required_capabilities=("w",),
            timeout_seconds=0.5,
            max_retries=0,
            payload=_model_payload(port),
        )
        t0 = time.monotonic()
        res = engine.execute_task(t.task_id)
        elapsed = time.monotonic() - t0
        assert res.status == TaskStatus.BLOCKED
        assert elapsed < 5.0, f"not terminated: elapsed={elapsed:.2f}s"
        # DEV-006: timeout quarantines the agent (ERROR, not AVAILABLE).
        assert store.get_agent("a1").status == AgentStatus.ERROR
        assert store.get_task(t.task_id).status == TaskStatus.BLOCKED
        store.close()
    finally:
        srv.shutdown()
        srv.server_close()


def test_model_invoke_process_error_returns_agent_available(tmp_path):
    srv, port = _start_server("error")
    try:
        store, coord, engine = _make_engine(tmp_path)
        _register_agent(coord)
        engine.register_operation("model_invoke", model_invoke_handler)
        t = coord.create_task(
            title="Error",
            description="d",
            operation_id="model_invoke",
            required_capabilities=("w",),
            timeout_seconds=10,
            max_retries=0,
            payload=_model_payload(port),
        )
        res = engine.execute_task(t.task_id)
        assert res.status == TaskStatus.BLOCKED
        assert store.get_agent("a1").status == AgentStatus.AVAILABLE
        store.close()
    finally:
        srv.shutdown()
        srv.server_close()


def test_model_invoke_handler_still_works_in_thread_mode(tmp_path):
    srv, port = _start_server("ok")
    try:
        store, coord, engine = _make_engine(tmp_path, isolation="thread")
        _register_agent(coord)
        engine.register_operation("model_invoke", model_invoke_handler)
        t = coord.create_task(
            title="Thread",
            description="d",
            operation_id="model_invoke",
            required_capabilities=("w",),
            timeout_seconds=10,
            payload=_model_payload(port),
        )
        res = engine.execute_task(t.task_id)
        assert res.status == TaskStatus.DONE, res.last_error
        assert res.result["text"] == "hello"
        store.close()
    finally:
        srv.shutdown()
        srv.server_close()


def test_model_invoke_process_requires_configs(tmp_path):
    store, coord, engine = _make_engine(tmp_path)
    _register_agent(coord)
    engine.register_operation("model_invoke", model_invoke_handler)
    t = coord.create_task(
        title="NoConfig",
        description="d",
        operation_id="model_invoke",
        required_capabilities=("w",),
        timeout_seconds=5,
        max_retries=0,
        payload={"model_id": "m-ollama", "prompt": "ping"},
    )
    res = engine.execute_task(t.task_id)
    assert res.status == TaskStatus.BLOCKED
    err = (res.last_error or "").lower()
    assert "model_configs" in err, res.last_error
    store.close()
