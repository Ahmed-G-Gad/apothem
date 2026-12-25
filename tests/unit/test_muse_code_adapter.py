"""Unit tests for the muse_code harness adapter.

Muse Code reads, in each folder, the first file that exists of ``AGENTS.md``,
``CLAUDE.md``, ``.agents/AGENTS.md`` and ``.claude/CLAUDE.md``
(https://dev.meta.ai/docs/muse-code/configuration, read 2026-12-21). The
adapter writes its block into ``.agents/AGENTS.md`` and the skills into the
shared ``~/.agents/skills/``; these tests pin that, the warnings for a file that
hides the block or that the block hides, and what the adapter leaves alone.
The user home is isolated per test (``tests/conftest.py``).
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

import apothem.harnesses.muse_code as muse_pkg
from apothem.harnesses import HarnessAdapter
from apothem.harnesses.muse_code import MuseCodeAdapter
from apothem.harnesses.muse_code.install import INSTRUCTION_FILE_ORDER
from apothem.lib.harness_builtin_names import builtin_names
from apothem.lib.harness_materializer import APOTHEM_BLOCK_BEGIN, APOTHEM_BLOCK_END
from apothem.lib.harness_registry import get_harness_entry
from apothem.lib.install_advisories import shared_root_advisories
from apothem.lib.propagation import load_manifest, user_home

_ADAPTER_DIR = Path(muse_pkg.__file__).resolve().parent
_ANCHOR = Path(".agents") / "AGENTS.md"
_BLOCK_ONLY = f"{APOTHEM_BLOCK_BEGIN}\nApothem text\n{APOTHEM_BLOCK_END}\n"


def _capabilities() -> dict[str, object]:
    return yaml.safe_load(
        (_ADAPTER_DIR / "capabilities.yml").read_text(encoding="utf-8")
    )


def _shadowing(run: object) -> list[object]:
    warnings = getattr(run, "warnings", [])
    return [w for w in warnings if w.operation == "instruction_shadowing"]


@pytest.fixture
def adapter() -> MuseCodeAdapter:
    return MuseCodeAdapter()


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    return root


def test_protocol_conformance(adapter: MuseCodeAdapter) -> None:
    assert isinstance(adapter, HarnessAdapter)


def test_name_and_project_scope(adapter: MuseCodeAdapter) -> None:
    assert adapter.name == "muse-code"
    assert adapter.requires_project is True


def test_output_path_is_the_agents_folder_instruction_file(
    adapter: MuseCodeAdapter, project: Path
) -> None:
    assert adapter.resolve_output_path(project) == project / _ANCHOR


def test_the_documented_file_order_puts_the_target_third() -> None:
    assert INSTRUCTION_FILE_ORDER == (
        "AGENTS.md",
        "CLAUDE.md",
        ".agents/AGENTS.md",
        ".claude/CLAUDE.md",
    )


def test_install_creates_expected_files(
    adapter: MuseCodeAdapter, project: Path
) -> None:
    adapter.install({}, project=project)

    anchor = (project / _ANCHOR).read_text(encoding="utf-8")
    assert APOTHEM_BLOCK_BEGIN in anchor
    assert APOTHEM_BLOCK_END in anchor
    assert "apothem uninstall --harness muse-code" in anchor
    skills = user_home() / ".agents" / "skills"
    assert (skills / "plan-suite" / "SKILL.md").is_file()
    # Commands are wrapped as skills in the same folder.
    assert (skills / "plan-execute" / "SKILL.md").is_file()
    assert (user_home() / ".config" / "apothem" / "rules").is_dir()
    assert (user_home() / ".config" / "apothem" / "templates").is_dir()


def test_install_writes_no_skill_under_a_muse_code_builtin_name(
    adapter: MuseCodeAdapter, project: Path
) -> None:
    # /plan is a built-in Muse Code skill and /goal a built-in command
    # (https://dev.meta.ai/docs/muse-code/interactive), so neither name is
    # written; every other Apothem command still installs.
    adapter.install({}, project=project)
    skills = user_home() / ".agents" / "skills"
    written = {path.name for path in skills.iterdir()}
    assert {"plan", "goal"} <= builtin_names("muse_code")
    assert not written & builtin_names("muse_code")
    assert "plan-spec" in written


def test_install_writes_no_agents_hooks_or_settings(
    adapter: MuseCodeAdapter, project: Path
) -> None:
    adapter.install({}, project=project)
    assert not (project / ".agents" / "agents").exists()
    assert not (project / ".muse").exists()
    assert not (user_home() / ".config" / "muse").exists()
    assert not (project / "AGENTS.md").exists()


def test_verify_passes_after_install(adapter: MuseCodeAdapter, project: Path) -> None:
    assert adapter.verify(project=project) is False
    adapter.install({}, project=project)
    assert adapter.verify(project=project) is True
    assert adapter.is_installed(project=project) is True


def test_uninstall_removes_files(adapter: MuseCodeAdapter, project: Path) -> None:
    adapter.install({}, project=project)
    adapter.uninstall(project=project)
    assert not (project / _ANCHOR).exists()
    assert not (user_home() / ".agents" / "skills" / "plan-suite").exists()


def test_uninstall_strips_block_and_keeps_operator_prose(
    adapter: MuseCodeAdapter, project: Path
) -> None:
    target = project / _ANCHOR
    target.parent.mkdir()
    target.write_text("# Team notes\n\nKeep my own guidance.\n", encoding="utf-8")

    adapter.install({}, project=project)
    assert APOTHEM_BLOCK_BEGIN in target.read_text(encoding="utf-8")
    adapter.uninstall(project=project)

    remainder = target.read_text(encoding="utf-8")
    assert "Keep my own guidance." in remainder
    assert APOTHEM_BLOCK_BEGIN not in remainder


def test_uninstall_noop_when_not_installed(
    adapter: MuseCodeAdapter, project: Path
) -> None:
    adapter.uninstall(project=project)  # must not raise


@pytest.mark.parametrize("hiding", ["AGENTS.md", "CLAUDE.md"])
def test_install_warns_when_a_root_file_hides_the_block(
    adapter: MuseCodeAdapter, project: Path, hiding: str
) -> None:
    (project / hiding).write_text("# Team instructions\n", encoding="utf-8")

    [warning] = _shadowing(adapter.install({}, project=project))

    message = str(warning.message)
    assert f"in this project it reads {hiding} and the Apothem block" in message
    assert f"move the text of {hiding} into .agents/AGENTS.md" in message
    # The operator's file is never touched.
    assert (project / hiding).read_text(encoding="utf-8") == "# Team instructions\n"


def test_an_empty_agents_md_still_hides_the_block(
    adapter: MuseCodeAdapter, project: Path
) -> None:
    # Muse Code takes the first file that exists, empty or not.
    (project / "AGENTS.md").write_text("", encoding="utf-8")
    [warning] = _shadowing(adapter.install({}, project=project))
    assert "it reads AGENTS.md" in str(warning.message)


def test_the_warning_names_agents_md_ahead_of_claude_md(
    adapter: MuseCodeAdapter, project: Path
) -> None:
    for name in ("AGENTS.md", "CLAUDE.md"):
        (project / name).write_text("# Team instructions\n", encoding="utf-8")
    [warning] = _shadowing(adapter.install({}, project=project))
    assert "it reads AGENTS.md" in str(warning.message)


def test_a_root_file_with_another_install_block_is_named_as_such(
    adapter: MuseCodeAdapter, project: Path
) -> None:
    # The Kimi Code install writes its block into the project AGENTS.md; Muse
    # Code reads that block in place of this install's.
    (project / "AGENTS.md").write_text(_BLOCK_ONLY, encoding="utf-8")
    [warning] = _shadowing(adapter.install({}, project=project))
    message = str(warning.message)
    assert "holds an Apothem block another install wrote" in message
    assert "delete AGENTS.md" not in message


def test_install_warns_when_the_new_file_hides_claude_folder_text(
    adapter: MuseCodeAdapter, project: Path
) -> None:
    hidden = project / ".claude" / "CLAUDE.md"
    hidden.parent.mkdir()
    hidden.write_text("# Team instructions\n", encoding="utf-8")

    [warning] = _shadowing(adapter.install({}, project=project))

    assert str(warning.message).endswith(
        "so it now reads the Apothem .agents/AGENTS.md instead of "
        ".claude/CLAUDE.md. To have Muse Code read the instructions in "
        ".claude/CLAUDE.md, copy them into .agents/AGENTS.md outside the Apothem "
        "managed block."
    )
    # Every update repeats it while the file holds only the Apothem block.
    assert len(_shadowing(adapter.update({}, project=project))) == 1


def test_install_is_silent_without_another_instruction_file(
    adapter: MuseCodeAdapter, project: Path
) -> None:
    assert _shadowing(adapter.install({}, project=project)) == []


def test_install_is_silent_when_the_claude_folder_file_is_apothem_only(
    adapter: MuseCodeAdapter, project: Path
) -> None:
    hidden = project / ".claude" / "CLAUDE.md"
    hidden.parent.mkdir()
    hidden.write_text(_BLOCK_ONLY, encoding="utf-8")
    assert _shadowing(adapter.install({}, project=project)) == []


def test_install_is_silent_when_the_target_already_carries_operator_text(
    adapter: MuseCodeAdapter, project: Path
) -> None:
    # An operator .agents/AGENTS.md already outranked .claude/CLAUDE.md.
    target = project / _ANCHOR
    target.parent.mkdir()
    target.write_text("# Operator notes\n", encoding="utf-8")
    hidden = project / ".claude" / "CLAUDE.md"
    hidden.parent.mkdir()
    hidden.write_text("# Team instructions\n", encoding="utf-8")
    assert _shadowing(adapter.install({}, project=project)) == []


def test_dry_run_previews_the_warning_and_writes_nothing(project: Path) -> None:
    from apothem.harnesses.muse_code.install import install

    (project / "AGENTS.md").write_text("# Team instructions\n", encoding="utf-8")
    run = install(project / _ANCHOR, {}, project=project, dry_run=True)
    assert len(_shadowing(run)) == 1
    assert not (project / _ANCHOR).exists()


def test_install_requires_a_project(adapter: MuseCodeAdapter) -> None:
    from apothem.harnesses.muse_code.install import install

    with pytest.raises(ValueError, match="--project"):
        install(Path("unused"), {})


def test_manifest_writes_the_shared_folders_before_the_project_file() -> None:
    install = load_manifest()["muse_code"].install
    assert [(e.source, e.target) for e in install] == [
        ("rules/", "${USER_HOME}/.config/apothem/rules/"),
        ("skills/", "${USER_HOME}/.agents/skills/"),
        ("commands/", "${USER_HOME}/.agents/skills/"),
        ("templates/", "${USER_HOME}/.config/apothem/templates/"),
        (
            "harnesses/muse_code/templates/AGENTS.md",
            "${PROJECT_ROOT}/.agents/AGENTS.md",
        ),
    ]
    assert install[-1].mode == "sentinel_merge"
    assert install[-1].ownership_class == "operator-owned"


def test_registry_cells_match_what_the_adapter_writes() -> None:
    entry = get_harness_entry("muse-code")
    status = entry.capability_status
    assert status["agents"] == "unsupported"
    assert status["hooks"] == "unsupported"
    assert status["mcp_servers"] == "discovery-pending"
    for cell in ("agents", "hooks", "mcp_servers"):
        assert entry.unsupported_rationale[cell].strip()
    assert "<project>/.agents/AGENTS.md" in entry.target_paths


def test_the_install_notes_that_antigravity_loads_the_file_too(project: Path) -> None:
    # Antigravity loads .agents/AGENTS.md at each workspace level
    # (https://antigravity.google/docs/rules, read 2026-12-21).
    [note] = [
        advisory
        for advisory in shared_root_advisories(
            "muse-code", home=user_home(), project=project
        )
        if advisory["role"] == "owner"
    ]
    assert note["message"] == (
        "<project>/.agents/AGENTS.md is shared: Antigravity also loads it. "
        "Installing or uninstalling Muse Code changes what that tool loads."
    )


def test_capabilities_template_path_resolves_to_existing_file() -> None:
    template_rel = _capabilities()["system_prompt_template_path"]
    assert isinstance(template_rel, str)
    assert (_ADAPTER_DIR / template_rel).is_file()


def test_capabilities_name_the_operator_owned_mcp_block() -> None:
    capabilities = _capabilities()
    assert capabilities["mcp_servers_authored"] is False
    mcp = capabilities["mcp_servers"]
    assert isinstance(mcp, list)
    assert any("mcp_servers" in str(e) for e in mcp)
