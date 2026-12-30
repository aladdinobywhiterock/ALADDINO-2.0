"""DEV-057 — contrat UI de sélection des délibérations du Board."""
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "aladdino" / "ui" / "static"


def test_board_exposes_refreshable_deliberation_picker():
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    script = (STATIC / "app.js").read_text(encoding="utf-8")
    assert 'id="board-deliberations-refresh"' in html
    assert 'id="board-deliberations-list"' in html
    assert 'id="board-deliberations-status"' in html
    assert 'fetch("/api/deliberations"' in script
    assert 'field.value = item.deliberation_id' in script


def test_picker_renders_server_values_as_text_not_html():
    script = (STATIC / "app.js").read_text(encoding="utf-8")
    assert 'heading.textContent = item.subject || item.deliberation_id' in script
    assert 'meta.textContent = item.deliberation_id' in script
    assert "list.appendChild(button)" in script
