"""The Claude Code install emits commands as split skills; others are untouched."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared import install_driver_skill_emission as emission
from apothem.harnesses.claude_code import plugin as claude_plugin
from apothem.lib import claude_skill_split as split_mod
from apothem.lib.claude_skill_split import (
    NATIVE_SKILL_CEILINGS,
    SKILL_MD_CAP_BYTES,
    SplitSkill,
)
from apothem.lib.frontmatter import split_frontmatter
from apothem.lib.propagation import user_home

_PKG = Path(__file__).resolve().parents[2] / "src" / "apothem"
_COMMANDS = sorted(p for p in (_PKG / "commands").glob("*.md") if p.name != "README.md")
_NATIVE = {p.parent.name for p in (_PKG / "skills").glob("*/SKILL.md")}
_EMITTED = [p for p in _COMMANDS if p.stem not in _NATIVE]
_LONG_ROOT_LIMIT = 140


def _whole_command_skill_files(
    source_path: Path, *, harness_name: str, install_root: Path
) -> dict[str, bytes]:
    """Return the files of a command written as one ``SKILL.md``, not split."""
    note = emission._installed_reference_note(harness_name, install_root)
    source = source_path.read_text(encoding="utf-8")
    text, sidecars = emission._native_skill_emission(
        harness_name, source.rstrip() + "\n" + note
    )
    files = {name: body.encode("utf-8") for name, body in sidecars.items()}
    files["SKILL.md"] = text.encode("utf-8")
    return files


def _note(root: Path) -> str:
    return emission._installed_reference_note("claude_code", root)


def _skills(root: Path) -> Path:
    """Return the skills folder of the plugin the install writes for *root*."""
    return claude_plugin.plugin_root(root / ".apothem") / "skills"


def _stage(root: Path) -> tuple[str, Path | None]:
    """Write the plugin `apothem install` gives the Claude Code at *root*."""
    marketplace = claude_plugin.marketplace_root(root / ".apothem")
    return claude_plugin.stage(marketplace, grants=None, harness_root=root)


@pytest.fixture(scope="module")
def claude_root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    # Claude Code gets its skills in the Apothem plugin the install writes.
    root = tmp_path_factory.mktemp("home") / ".claude"
    _stage(root)
    return root


def test_the_corpus_has_42_emitted_command_skills() -> None:
    assert len(_COMMANDS) == 42
    # No command shares its name with a skill (ADR 0007), so every one emits.
    assert not {p.stem for p in _COMMANDS} & _NATIVE
    assert len(_EMITTED) == 42


# The pure emission


@pytest.mark.parametrize("path", _EMITTED[::6], ids=lambda p: p.stem)
def test_engine_variant_is_the_plugin_variant_plus_the_note(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    note = _note(Path("/home/user/.claude"))
    plugin = emission.claude_code_command_skill_files(source)
    engine = emission.claude_code_command_skill_files(source, note=note)
    assert engine.pop("SKILL.md") == plugin["SKILL.md"] + note
    assert engine == {k: v for k, v in plugin.items() if k != "SKILL.md"}
    assert plugin["SKILL.md"].endswith("\n")
    assert "Installed Reference Paths" not in plugin["SKILL.md"]


def test_the_skill_dir_variable_survives_emission() -> None:
    source = (_PKG / "commands" / "plan-execute.md").read_text(encoding="utf-8")
    skill = emission.claude_code_command_skill_files(source)["SKILL.md"]
    assert "`${CLAUDE_SKILL_DIR}/references/`" in skill


def test_a_minimal_command_is_one_file(
    tmp_path: Path,
) -> None:
    source = tmp_path / "sample.md"
    source.write_text(
        '---\nname: "sample"\nversion: "1"\ndescription: "d"\n---\n\nBody.',
        encoding="utf-8",
    )
    root = Path("/home/user/.claude")
    new = emission._command_skill_files(
        source, harness_name="claude_code", install_root=root
    )
    assert new == _whole_command_skill_files(
        source, harness_name="claude_code", install_root=root
    )
    assert set(new) == {"SKILL.md"}
    assert b"version" not in new["SKILL.md"]


@pytest.mark.parametrize("harness", ["codex", "hermes", "kimi_code", "open_claw"])
@pytest.mark.parametrize("name", ["plan-execute", "a11y-audit", "elevate"])
def test_a_harness_without_a_size_limit_gets_the_whole_command(
    harness: str, name: str
) -> None:
    path = _PKG / "commands" / f"{name}.md"
    root = Path("/home/user/.config")
    new = emission._command_skill_files(path, harness_name=harness, install_root=root)
    assert new == _whole_command_skill_files(
        path, harness_name=harness, install_root=root
    )
    assert "SKILL.md" in new
    assert b"## Bindings" in new["SKILL.md"]
    assert not any(name.startswith("references/") for name in new)
    # Codex reads a manual skill's policy from a sidecar; a model-invocable
    # one has none.
    if harness == "codex":
        manual = name in {"plan-execute", "elevate"}
        assert ("agents/openai.yaml" in new) is manual


def test_antigravity_gets_every_command_within_its_size_limit() -> None:
    """Antigravity cuts a longer ``SKILL.md`` off, so the rest is in references/."""
    root = Path("/" + "r" * 139)
    split = 0
    for path in _EMITTED:
        files = emission._command_skill_files(
            path, harness_name="antigravity", install_root=root
        )
        skill = files["SKILL.md"]
        assert len(skill) <= emission.ANTIGRAVITY_SKILL_BYTES, path.stem
        # Claude Code's variable for the skill folder means nothing here.
        assert b"CLAUDE_SKILL_DIR" not in skill, path.stem
        for name in files.keys() - {"SKILL.md"}:
            assert f"`{name}`".encode() in skill, (path.stem, name)
            split += 1
    assert split


def test_the_cap_holds_for_every_command_with_a_120_character_note() -> None:
    root = Path("/" + "r" * 119)
    note = _note(root)
    assert len(str(root)) == 120
    for path in _EMITTED:
        skill = emission.claude_code_command_skill_files(
            path.read_text(encoding="utf-8"), note=note
        )["SKILL.md"]
        assert len(skill.encode("utf-8")) <= SKILL_MD_CAP_BYTES, path.stem


def test_the_note_reserve_covers_a_140_character_root() -> None:
    note = _note(Path("/" + "r" * 139))
    assert len(note.encode("utf-8")) <= split_mod.NOTE_RESERVE_BYTES


# A real install


def test_plan_execute_is_a_slim_skill_with_step_files(claude_root: Path) -> None:
    skill_dir = _skills(claude_root) / "plan-execute"
    assert (skill_dir / "references" / "step-01-load-context.md").is_file()
    assert (skill_dir / "references" / "foundational-stanzas.md").is_file()
    skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    assert "## Bindings" not in skill
    assert skill.endswith(_note(claude_root))
    for reference in (skill_dir / "references").iterdir():
        assert reference.read_text(encoding="utf-8").endswith("\n")


def test_every_installed_skill_md_is_at_or_under_the_cap(claude_root: Path) -> None:
    if len(str(claude_root)) > _LONG_ROOT_LIMIT:
        pytest.skip("temp root is longer than the note reserve assumes")
    # The plugin carries every name: Claude Code shows each under its prefix.
    for path in _EMITTED:
        skill = _skills(claude_root) / path.stem / "SKILL.md"
        assert skill.stat().st_size <= SKILL_MD_CAP_BYTES, path.stem
    for name in sorted(_NATIVE):
        size = (_skills(claude_root) / name / "SKILL.md").stat().st_size
        ceiling = NATIVE_SKILL_CEILINGS.get(name)
        if ceiling is None:
            assert size <= SKILL_MD_CAP_BYTES, name
        else:
            assert SKILL_MD_CAP_BYTES < size <= ceiling, name


def test_native_skills_carry_no_apothem_keys(claude_root: Path) -> None:
    text = (_skills(claude_root) / "plan-suite" / "SKILL.md").read_text("utf-8")
    parts = split_frontmatter(text)
    assert parts is not None
    fields = yaml.safe_load(parts[0][4 : parts[0].rindex("---")])
    assert "archetype" not in fields
    assert "metadata" not in fields


def test_reinstall_is_unchanged(tmp_path: Path) -> None:
    root = tmp_path / ".claude"
    assert _stage(root) == ("created", None)
    assert _stage(root) == ("unchanged", None)
    marketplace = claude_plugin.marketplace_root(root / ".apothem")
    preview = claude_plugin.stage(
        marketplace, grants=None, harness_root=root, dry_run=True
    )
    assert preview == ("unchanged", None)


def test_a_smaller_budget_adds_references_and_reinstall_removes_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / ".claude"
    references = _skills(root) / "plan-execute" / "references"
    _stage(root)
    default_files = {p.name for p in references.iterdir()}

    original = emission.split_command_skill

    def tight(text: str) -> SplitSkill:
        return original(text, budget=0)

    monkeypatch.setattr(emission, "split_command_skill", tight)
    _stage(root)
    tight_files = {p.name for p in references.iterdir()}
    assert default_files < tight_files

    monkeypatch.setattr(emission, "split_command_skill", original)
    outcome, _ = _stage(root)
    assert {p.name for p in references.iterdir()} == default_files
    assert outcome == "updated"


def test_uninstall_removes_the_skill_directories(tmp_path: Path) -> None:
    root = tmp_path / ".claude"
    _stage(root)
    assert (_skills(root) / "plan-execute" / "references").is_dir()
    claude_plugin.uninstall(root, claude_plugin.marketplace_root(root / ".apothem"))
    assert not claude_plugin.plugin_root(root / ".apothem").exists()


def test_other_harness_installs_write_no_references(tmp_path: Path) -> None:
    root = tmp_path / ".codex"
    install_driver.run_install("codex", harness_root=root)
    skills = user_home() / ".agents" / "skills"
    assert (skills / "plan-execute" / "SKILL.md").is_file()
    assert not list(skills.glob("*/references/step-*.md"))
