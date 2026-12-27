"""The distribution's license metadata covers every license it ships.

PEP 639's ``License-Expression`` describes the whole distribution. The wheel
and sdist declared ``MIT`` while shipping ``apothem/_vendor/typing_extensions.py``
under PSF-2.0, so license scanners under-reported the obligations. The
expression and ``license-files`` now follow the licenses REUSE.toml records
for the vendored tree. The npm package, the Claude Code plugin and the Gemini
CLI and Qwen Code extensions ship the same vendored tree, so their manifests
carry the same expression.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from pathlib import Path

import pytest

from apothem.lib import plugin_tree

_REPO_ROOT = Path(__file__).resolve().parents[2]


def _vendored_license_ids() -> set[str]:
    """Return the license ids that ``REUSE.toml`` gives the vendored packages."""
    tomllib = pytest.importorskip("tomllib")
    reuse = tomllib.loads((_REPO_ROOT / "REUSE.toml").read_text(encoding="utf-8"))
    ids: set[str] = set()
    for annotation in reuse["annotations"]:
        paths = annotation["path"]
        paths = [paths] if isinstance(paths, str) else paths
        if any(str(p).startswith("src/apothem/_vendor/") for p in paths):
            ids.add(annotation["SPDX-License-Identifier"])
    return ids


def _project() -> dict[str, object]:
    tomllib = pytest.importorskip("tomllib")
    data = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return dict(data["project"])


def test_license_expression_covers_every_vendored_license() -> None:
    expression = str(_project()["license"])
    declared = set(re.findall(r"[A-Za-z0-9.+-]+", expression)) - {"AND", "OR", "WITH"}
    missing = _vendored_license_ids() - declared
    assert not missing, f"License-Expression {expression!r} omits {sorted(missing)}"


def test_every_declared_license_text_ships() -> None:
    expression = str(_project()["license"])
    files = _project()["license-files"]
    assert isinstance(files, list)
    for license_id in set(re.findall(r"[A-Za-z0-9.+-]+", expression)) - {"AND", "OR"}:
        rel = f"LICENSES/{license_id}.txt"
        assert rel in files, f"license-files omits {rel}"
        assert (_REPO_ROOT / rel).is_file(), f"{rel} does not exist"


def _json(rel: str) -> dict[str, object]:
    data = json.loads((_REPO_ROOT / rel).read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _marketplace_entry_license() -> object:
    entries = _json(".claude-plugin/marketplace.json")["plugins"]
    assert isinstance(entries, list)
    (entry,) = [e for e in entries if e.get("name") == plugin_tree.PLUGIN_NAME]
    return entry["license"]


# The npm package, the Claude Code plugin and the Gemini CLI and Qwen Code
# extensions all ship the engine with its vendored tree (npm's ``files`` lists
# ``src/apothem/``; the plugin copies it to ``lib/apothem/``; both extensions
# install by cloning the whole repository), so each declares the same
# expression as the wheel.
@pytest.mark.parametrize(
    ("surface", "declared"),
    [
        ("package.json", lambda: _json("package.json")["license"]),
        ("plugin_tree.PLUGIN_LICENSE", lambda: plugin_tree.PLUGIN_LICENSE),
        (
            "plugins/claude-code/.claude-plugin/plugin.json",
            lambda: _json("plugins/claude-code/.claude-plugin/plugin.json")["license"],
        ),
        (".claude-plugin/marketplace.json", _marketplace_entry_license),
        ("gemini-extension.json", lambda: _json("gemini-extension.json")["license"]),
        ("qwen-extension.json", lambda: _json("qwen-extension.json")["license"]),
    ],
    ids=[
        "npm-package",
        "plugin-constant",
        "plugin-manifest",
        "marketplace-entry",
        "gemini-extension",
        "qwen-extension",
    ],
)
def test_engine_carrying_manifests_declare_the_wheel_expression(
    surface: str, declared: Callable[[], object]
) -> None:
    expected = str(_project()["license"])
    assert declared() == expected, f"{surface} license differs from {expected!r}"


def test_npm_package_ships_every_declared_license_text() -> None:
    files = _json("package.json")["files"]
    assert isinstance(files, list)
    assert "src/apothem/" in files
    assert "LICENSE" in files
    assert "LICENSES/" in files


# The Codex plugin bundle (a skill and its logo) and the VS Code extension
# (``extension.js`` and its icon) ship no engine and no vendored file, so their
# manifests declare MIT alone: adding PSF-2.0 there would claim a license for
# code they do not carry.
@pytest.mark.parametrize(
    ("surface", "root"),
    [
        ("plugins/apothem/plugin.json", "plugins/apothem"),
        ("plugins/apothem/.codex-plugin/plugin.json", "plugins/apothem"),
        ("vscode-extension/package.json", "vscode-extension"),
    ],
    ids=["codex-plugin", "codex-plugin-fallback", "vscode-extension"],
)
def test_engine_free_bundles_declare_mit_alone(surface: str, root: str) -> None:
    assert _json(surface)["license"] == "MIT", surface
    shipped = [p for p in (_REPO_ROOT / root).rglob("*") if p.is_file()]
    assert not [p for p in shipped if p.suffix == ".py"], f"{root} ships Python"
    assert not [p for p in shipped if "_vendor" in p.parts], (
        f"{root} ships vendored code"
    )
