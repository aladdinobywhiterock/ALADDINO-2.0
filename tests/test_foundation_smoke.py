"""Smoke tests for PHASE-DEV-001 foundation structure and non-sensitive config."""

import importlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_package_layers_importable():
    for module_name in (
        "aladdino",
        "aladdino.domain",
        "aladdino.orchestration",
        "aladdino.adapters",
        "aladdino.storage",
        "aladdino.api",
        "aladdino.ui",
    ):
        mod = importlib.import_module(module_name)
        assert mod is not None


def test_example_config_is_valid_and_has_no_raw_secrets():
    cfg_path = ROOT / "config" / "aladdino.example.json"
    data = json.loads(cfg_path.read_text(encoding="utf-8"))
    assert data["api"]["host"] == "127.0.0.1"
    assert data["orchestration"]["allow_raw_shell_from_ai"] is False
    for model in data["models"]:
        assert "api_key" not in model
        assert "token" not in model
        if model.get("secret_env_var") is not None:
            assert isinstance(model["secret_env_var"], str)
            assert model["secret_env_var"].isupper()


def test_dev_documentation_files_exist():
    for rel in (
        "docs/DEV/ARCHITECTURE.md",
        "docs/DEV/IMPLEMENTATION_PLAN.md",
        "docs/DEV/COMPONENT_INVENTORY.md",
        "docs/DEV/DEVELOPMENT_SETUP.md",
    ):
        assert (ROOT / rel).is_file(), f"Missing {rel}"
