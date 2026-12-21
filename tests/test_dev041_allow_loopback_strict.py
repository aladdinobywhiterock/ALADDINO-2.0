"""DEV-041: allow_loopback must be a strict boolean opt-in (``is True``).

Regression guard: ``bool("false")`` is True, so a string value must never
enable loopback access in ``RemoteApiAdapter``.
"""

import pytest

from aladdino.adapters.base import AdapterUnavailableError, ModelRequest
from aladdino.adapters.providers import RemoteApiAdapter

LOOPBACK_ENDPOINT = "http://127.0.0.1:18899/v1/chat/completions"


def _config(**overrides):
    cfg = {
        "id": "local-dsh-openai",
        "provider": "remote_api",
        "model_name": "deepseek-v4.1-flash-free",
        "endpoint": LOOPBACK_ENDPOINT,
        "secret_env_var": "TEST_DEV041_DSH_TOKEN",
        "capabilities": ["review", "analysis", "synthesis"],
    }
    cfg.update(overrides)
    return cfg


@pytest.fixture
def env_token(monkeypatch):
    monkeypatch.setenv("TEST_DEV041_DSH_TOKEN", "test-token-value")


def _transport_calls():
    calls = []

    def transport(method, url, body, headers, timeout):
        calls.append(url)
        return {
            "choices": [{"message": {"content": "ok"}}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1},
        }

    return calls, transport


def test_probe_loopback_enabled_only_when_literal_true(env_token):
    adapter = RemoteApiAdapter(transport=_transport_calls()[1])

    cap = adapter.probe_capabilities(_config(allow_loopback=True))
    assert cap.available is True
    assert cap.detail == "configured"


@pytest.mark.parametrize(
    "overrides",
    [
        {"allow_loopback": False},
        {"allow_loopback": "false"},
        {"allow_loopback": "true"},
        {"allow_loopback": 1},
        {},
    ],
)
def test_probe_loopback_refused_for_non_true_values(env_token, overrides):
    adapter = RemoteApiAdapter(transport=_transport_calls()[1])

    cap = adapter.probe_capabilities(_config(**overrides))
    assert cap.available is False
    assert "loopback_not_allowed" in cap.detail


def test_invoke_loopback_enabled_only_when_literal_true(env_token):
    calls, transport = _transport_calls()
    adapter = RemoteApiAdapter(transport=transport)

    resp = adapter.invoke(
        ModelRequest(model_id="local-dsh-openai", prompt="ping"),
        _config(allow_loopback=True),
    )
    assert resp.text == "ok"
    assert calls == [LOOPBACK_ENDPOINT]


@pytest.mark.parametrize(
    "overrides",
    [
        {"allow_loopback": False},
        {"allow_loopback": "false"},
        {"allow_loopback": "true"},
        {"allow_loopback": 1},
        {},
    ],
)
def test_invoke_loopback_refused_for_non_true_values(env_token, overrides):
    calls, transport = _transport_calls()
    adapter = RemoteApiAdapter(transport=transport)

    with pytest.raises(AdapterUnavailableError, match="loopback_not_allowed"):
        adapter.invoke(
            ModelRequest(model_id="local-dsh-openai", prompt="ping"),
            _config(**overrides),
        )
    assert calls == []
