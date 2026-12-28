"""The skill keys GitHub Copilot, Windsurf and Grok Build read natively reach them.

GitHub Copilot and Devin (Windsurf) read a skill's ``allowed-tools`` as tools
that run without a permission prompt while the skill runs, and Copilot CLI and
Grok Build read ``disable-model-invocation: true`` as "only when invoked by
``/name``", the meanings Claude Code gives both keys (Copilot's CLI command
reference, read 2026-12-22; Devin's creating-skills page and Grok Build's skills
page, read 2026-11-29). The three
adapters write skills to the shared ``~/.agents/skills/`` folder with the shared
emission, so these tests render a command the way each install does and check
that the key is written top-level with the source value, and that each
``capabilities.yml`` declares the native mapping.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from apothem.harnesses._shared import install_driver_skill_emission as emission
from apothem.harnesses._shared.install_driver_shared import emission_name
from apothem.lib.harness_registry import get_harness_entry
from apothem.lib.propagation import SHARED_EMISSION, load_manifest

_REPO = Path(__file__).resolve().parents[2]
_COMMAND = _REPO / "src" / "apothem" / "commands" / "elevate.md"

#: Harness package key, public id, and the source keys it reads natively.
_NATIVE = [
    (
        "github_copilot",
        "github-copilot",
        ("allowed-tools", "argument-hint", "disable-model-invocation"),
    ),
    ("windsurf", "windsurf", ("allowed-tools", "argument-hint")),
    ("grok_build", "grok-build", ("disable-model-invocation",)),
]


def _frontmatter(text: str) -> dict[str, object]:
    assert text.startswith("---\n")
    loaded = yaml.safe_load(text[4 : text.index("\n---\n", 4)])
    assert isinstance(loaded, dict)
    return loaded


def _rendered(package_key: str) -> dict[str, object]:
    """Return the frontmatter of the sample command as a skill for *package_key*."""
    entry = next(
        e for e in load_manifest()[package_key].install if e.mode == "command_skills"
    )
    name = emission_name(entry, package_key)
    assert name == SHARED_EMISSION
    files = emission._command_skill_files(
        _COMMAND, harness_name=name, install_root=Path("/root")
    )
    return _frontmatter(files["SKILL.md"].decode("utf-8"))


@pytest.mark.parametrize(("package_key", "public_id", "keys"), _NATIVE)
def test_the_keys_the_tool_reads_are_written_top_level_unchanged(
    package_key: str, public_id: str, keys: tuple[str, ...]
) -> None:
    source = _frontmatter(_COMMAND.read_text(encoding="utf-8"))
    rendered = _rendered(package_key)
    for key in keys:
        assert key in source, key
        assert rendered[key] == source[key], (public_id, key)


@pytest.mark.parametrize(("package_key", "public_id", "keys"), _NATIVE)
def test_capabilities_declare_the_native_mapping(
    package_key: str, public_id: str, keys: tuple[str, ...]
) -> None:
    entry = get_harness_entry(public_id)
    caps = yaml.safe_load((_REPO / entry.capabilities_path).read_text("utf-8"))
    losses = caps["conversion_losses"]["commands"]
    for key in keys:
        assert losses[key] == f"native:{key}", (public_id, key)


def test_the_test_command_sets_both_keys() -> None:
    source = _frontmatter(_COMMAND.read_text(encoding="utf-8"))
    assert source["disable-model-invocation"] is True
    assert source["allowed-tools"] == "Read, Glob, Grep"
