"""Every harness receives the skill user-invocability key it reads.

Claude Code and the other harnesses with such a key read ``user-invocable``
(``false`` hides a skill from the ``/`` menu; default ``true``) and ignore the
source corpus's camelCase ``userInvocable`` without a word, per
https://code.claude.com/docs/en/skills (retrieved 2026-10-02). Every install and
the plugin assembler translate the key name; Antigravity has a key of the
opposite sense.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import jsonschema
import pytest
import yaml

from apothem.harnesses._shared import install_driver
from apothem.lib.plugin_tree import assemble_plugin_tree

_PKG = Path(__file__).resolve().parents[2] / "src" / "apothem"
_SCHEMA = json.loads((_PKG / "schemas" / "skill.schema.json").read_text("utf-8"))
_NOT_USER_INVOCABLE = {"plan-suite", "research-suite"}
_CAMEL = re.compile(r"^userInvocable:", re.MULTILINE)


def _fm(path: Path) -> dict[str, object]:
    text = path.read_text(encoding="utf-8")
    loaded = yaml.safe_load(text[4 : text.index("\n---\n", 4)])
    assert isinstance(loaded, dict)
    return loaded


def _assert_translated(skills_dir: Path) -> None:
    """Check that each installed skill says ``user-invocable`` as its source does."""
    skill_files = sorted(skills_dir.glob("*/SKILL.md"))
    assert skill_files
    for skill in skill_files:
        text = skill.read_text(encoding="utf-8")
        assert not _CAMEL.search(text), skill
        fields = _fm(skill)
        if skill.parent.name in _NOT_USER_INVOCABLE:
            assert fields["user-invocable"] is False, skill
        source = _PKG / "skills" / skill.parent.name / "SKILL.md"
        from_command = (_PKG / "commands" / f"{skill.parent.name}.md").is_file()
        if source.is_file() and not from_command:
            assert fields["user-invocable"] is _fm(source)["userInvocable"], skill


def _claude_plugin_skills(tmp_path: Path) -> Path:
    """Write the plugin `apothem install` gives Claude Code; return its skills."""
    from apothem.harnesses.claude_code import plugin as claude_plugin

    marketplace = tmp_path / "marketplace"
    claude_plugin.stage(marketplace, grants=None, harness_root=tmp_path / ".claude")
    return marketplace / "apothem" / "skills"


def test_claude_code_install_translates_user_invocable(tmp_path: Path) -> None:
    skills = _claude_plugin_skills(tmp_path)
    _assert_translated(skills)
    for name in _NOT_USER_INVOCABLE:
        text = (skills / name / "SKILL.md").read_text("utf-8")
        assert re.search(r"^user-invocable: false$", text, re.MULTILINE)


def test_claude_code_reinstall_is_unchanged(tmp_path: Path) -> None:
    from apothem.harnesses.claude_code import plugin as claude_plugin

    marketplace = tmp_path / "marketplace"
    root = tmp_path / ".claude"
    claude_plugin.stage(marketplace, grants=None, harness_root=root)
    again = claude_plugin.stage(marketplace, grants=None, harness_root=root)
    assert again == ("unchanged", None)


def test_plugin_tree_translates_user_invocable(tmp_path: Path) -> None:
    plugin = assemble_plugin_tree(_PKG, tmp_path / "plugin")
    _assert_translated(plugin / "skills")
    # The verbatim engine copy keeps the source spelling.
    engine_copy = plugin / "lib" / "apothem" / "skills" / "plan-suite" / "SKILL.md"
    assert _CAMEL.search(engine_copy.read_text(encoding="utf-8"))


def test_an_install_of_another_harness_translates_user_invocable(
    tmp_path: Path,
) -> None:
    install_driver.run_install("opencode", harness_root=tmp_path)
    fields = _fm(tmp_path / "skills" / "plan-suite" / "SKILL.md")
    assert fields["user-invocable"] is False
    assert "userInvocable" not in fields


def test_antigravity_hides_a_reference_skill_with_its_own_key(tmp_path: Path) -> None:
    install_driver.run_install("antigravity", harness_root=tmp_path)
    skills = tmp_path / "config" / "plugins" / "apothem" / "skills"
    for skill in sorted(skills.glob("*/SKILL.md")):
        fields = _fm(skill)
        assert not {"userInvocable", "user-invocable"} & fields.keys(), skill
        hidden = skill.parent.name in _NOT_USER_INVOCABLE
        assert fields.get("disable-slash-command", False) is hidden, skill


@pytest.mark.parametrize("key", ["userInvocable", "user-invocable"])
def test_schema_accepts_either_spelling(key: str) -> None:
    fields = _fm(_PKG / "skills" / "plan-suite" / "SKILL.md")
    value = fields.pop("userInvocable")
    fields[key] = value
    jsonschema.validate(fields, _SCHEMA)


def test_schema_requires_exactly_one_spelling() -> None:
    fields = _fm(_PKG / "skills" / "plan-suite" / "SKILL.md")
    both = {**fields, "user-invocable": False}
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(both, _SCHEMA)
    neither = {k: v for k, v in fields.items() if k != "userInvocable"}
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(neither, _SCHEMA)
