"""Tests DEV-017 — assets statiques (png, ico, woff2, txt) servis correctement."""
from __future__ import annotations

import threading
import urllib.request
from pathlib import Path

import pytest

from aladdino.api.server import AladdinoControlApp, create_http_server


@pytest.fixture()
def server_url(tmp_path):
    cfg = Path(__file__).resolve().parents[1] / "config" / "aladdino.example.json"
    app = AladdinoControlApp(tmp_path / "ui_test.db", config_path=str(cfg))
    server = create_http_server(app, host="127.0.0.1", port=0)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()


def _get(url):
    with urllib.request.urlopen(url, timeout=5) as r:
        return r.status, r.headers.get("Content-Type"), r.read()


def test_logo_png_served(server_url):
    status, ctype, body = _get(f"{server_url}/logo.png")
    assert status == 200
    assert ctype == "image/png"
    assert body[:8] == b"\x89PNG\r\n\x1a\n"


def test_favicon_png_served(server_url):
    status, ctype, _ = _get(f"{server_url}/favicon.png")
    assert status == 200
    assert ctype == "image/png"


def test_font_woff2_served(server_url):
    status, ctype, body = _get(f"{server_url}/fonts/inter-latin-400-normal.woff2")
    assert status == 200
    assert ctype == "font/woff2"
    assert body[:4] == b"wOF2"


def test_css_js_still_served(server_url):
    s1, c1, _ = _get(f"{server_url}/styles.css")
    s2, c2, _ = _get(f"{server_url}/app.js")
    assert (s1, c1) == (200, "text/css; charset=utf-8")
    assert (s2, c2) == (200, "text/javascript; charset=utf-8")