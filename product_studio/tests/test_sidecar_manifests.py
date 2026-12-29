"""Validate every sidecar.json, plugin.json, and run_sidecar.py in 3d-design-p1s."""
from __future__ import annotations

import json
import py_compile
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
ALLOWED_RESTART_POLICIES = {"always", "on-failure", "never"}
SKIP_PARTS = {".git", "node_modules", "__pycache__", ".venv"}


def _discover(filename: str) -> list[Path]:
    return sorted(
        p
        for p in REPO_ROOT.rglob(filename)
        if not any(part in SKIP_PARTS for part in p.parts)
    )


SIDECAR_MANIFESTS = _discover("sidecar.json")
PLUGIN_MANIFESTS = _discover("plugin.json")
RUN_SIDECAR_SCRIPTS = _discover("run_sidecar.py")


def test_manifests_exist() -> None:
    assert SIDECAR_MANIFESTS, f"No sidecar.json found under {REPO_ROOT}"
    assert PLUGIN_MANIFESTS, f"No plugin.json found under {REPO_ROOT}"
    assert RUN_SIDECAR_SCRIPTS, f"No run_sidecar.py found under {REPO_ROOT}"


@pytest.mark.parametrize(
    "manifest_path",
    SIDECAR_MANIFESTS,
    ids=[str(p.relative_to(REPO_ROOT)) for p in SIDECAR_MANIFESTS],
)
def test_sidecar_manifest_valid(manifest_path: Path) -> None:
    raw = manifest_path.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert isinstance(data, dict), f"{manifest_path}: root must be a JSON object"

    # Zero non-standard "cwd" key
    assert "cwd" not in data, f"{manifest_path}: non-standard 'cwd' key is not allowed"

    # Zero hardcoded /Users/ paths anywhere in manifest text
    assert "/Users/" not in raw, f"{manifest_path}: contains hardcoded '/Users/' path"

    # command or builtin must be present (mutually exclusive)
    has_command = bool(data.get("command"))
    has_builtin = bool(data.get("builtin"))
    assert has_command ^ has_builtin, (
        f"{manifest_path}: exactly one of 'command' or 'builtin' must be set"
    )

    # restart_policy validation (optional, defaults to "always" per docs)
    if "restart_policy" in data:
        assert data["restart_policy"] in ALLOWED_RESTART_POLICIES, (
            f"{manifest_path}: invalid restart_policy {data['restart_policy']!r}; "
            f"expected one of {sorted(ALLOWED_RESTART_POLICIES)}"
        )


@pytest.mark.parametrize(
    "manifest_path",
    PLUGIN_MANIFESTS,
    ids=[str(p.relative_to(REPO_ROOT)) for p in PLUGIN_MANIFESTS],
)
def test_plugin_manifest_valid(manifest_path: Path) -> None:
    raw = manifest_path.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert isinstance(data, dict), f"{manifest_path}: root must be a JSON object"
    assert "/Users/" not in raw, f"{manifest_path}: contains hardcoded '/Users/' path"
    assert "cwd" not in data, f"{manifest_path}: non-standard 'cwd' key is not allowed"
    assert isinstance(data.get("name"), str) and data["name"].strip(), (
        f"{manifest_path}: 'name' must be a non-empty string"
    )


@pytest.mark.parametrize(
    "script_path",
    RUN_SIDECAR_SCRIPTS,
    ids=[str(p.relative_to(REPO_ROOT)) for p in RUN_SIDECAR_SCRIPTS],
)
def test_run_sidecar_syntax_valid(script_path: Path) -> None:
    py_compile.compile(str(script_path), doraise=True)
