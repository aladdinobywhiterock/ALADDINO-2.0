"""DEV-047 — Parsing JSON strict et refus des clés dupliquées (offline)."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request

import pytest

from aladdino.api.server import AladdinoControlApp, create_http_server
from aladdino.protocol.canonical import (
    DuplicateJsonKeyError,
    canonical_json,
    parse_strict_json,
    payload_hash,
)


def _post_raw(url: str, payload: bytes):
    request = urllib.request.Request(
        url, data=payload, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read())


def test_parse_strict_json_accepts_valid_object():
    assert parse_strict_json('{"a": 1, "b": [true, null]}') == {
        "a": 1,
        "b": [True, None],
    }


def test_parse_strict_json_rejects_duplicate_top_level_key():
    with pytest.raises(DuplicateJsonKeyError):
        parse_strict_json('{"a": 1, "a": 2}')


def test_parse_strict_json_rejects_duplicate_nested_key():
    with pytest.raises(DuplicateJsonKeyError):
        parse_strict_json('{"outer": {"k": 1, "k": 2}}')


def test_parse_strict_json_rejects_non_finite_constants():
    with pytest.raises(ValueError):
        parse_strict_json('{"x": NaN}')
    with pytest.raises(ValueError):
        parse_strict_json('{"x": Infinity}')


def test_parse_strict_json_rejects_invalid_json():
    with pytest.raises(ValueError):
        parse_strict_json('{"a": }')


def test_duplicate_key_cannot_smuggle_a_different_canonical_payload():
    original = '{"stance": "LONG", "stance": "SHORT"}'
    with pytest.raises(DuplicateJsonKeyError):
        parse_strict_json(original)
    # Une fois refusé, aucune valeur ambiguë ne peut être hashée silencieusement.
    assert payload_hash({"stance": "LONG"}) != payload_hash({"stance": "SHORT"})


def test_canonical_json_is_stable():
    assert canonical_json({"b": 1, "a": 2}) == b'{"a":2,"b":1}'
    assert canonical_json({"a": 2, "b": 1}) == canonical_json({"b": 1, "a": 2})


def test_api_rejects_duplicate_keys_with_400(tmp_path):
    config = (
        __import__("pathlib").Path(__file__).resolve().parents[1]
        / "config" / "aladdino.example.json"
    )
    app = AladdinoControlApp(tmp_path / "dev047.db", config_path=str(config))
    server = create_http_server(app, host="127.0.0.1", port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        payload = (
            b'{"deliberation_id": "del-1", "deliberation_id": "del-2"}'
        )
        status, body = _post_raw(f"{base}/api/deliberations/aggregate", payload)
        assert status == 400
        assert "dupliquee" in body["error"].lower() or "JSON" in body["error"]
    finally:
        server.shutdown()
        server.server_close()
