"""DEV-061 — présence et garde-fous de la console du kill switch."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "src" / "aladdino" / "ui" / "static"

def test_kill_switch_console_is_reachable_and_exposes_state_and_transitions():
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    script = (STATIC / "app.js").read_text(encoding="utf-8")
    assert 'data-screen="kill-switch"' in html
    assert 'id="screen-kill-switch"' in html
    assert 'id="kill-switch-active"' in html
    assert 'id="kill-switch-journal"' in html
    assert 'id="kill-switch-confirm"' in html
    assert 'id="kill-switch-reason"' in html
    assert 'request("/api/kill-switch")' in script
    assert '/api/kill-switch/" + action' in script
    assert 'confirm: true' in script
    assert 'actor: "HUMAIN"' in script
    assert 'window.confirm(description)' in script
    assert 'X-Node-Token' in script

def test_kill_switch_console_renders_server_values_as_text():
    script = (STATIC / "app.js").read_text(encoding="utf-8")
    dev061 = script[script.index("/* DEV-061"): ]
    assert "td.textContent = textCell(value)" in dev061
    assert "container.replaceChildren()" in dev061
    assert "innerHTML" not in dev061

def test_kill_switch_console_requires_scope_target_and_bounded_reason():
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    script = (STATIC / "app.js").read_text(encoding="utf-8")
    assert '<option value="GLOBAL">' in html
    assert '<option value="ROLE">' in html
    assert '<option value="TASK">' in html
    assert 'maxlength="500"' in html
    assert 'scope !== "GLOBAL" && !target' in script
    assert 'reason.length > 500' in script
