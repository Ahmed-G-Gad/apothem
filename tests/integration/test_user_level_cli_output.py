"""What the CLI says about the shared user-home folders.

The rules-file project-scope adapters write skills, and the rules and
templates they cite, to folders in the user home that Codex and other installs
write too. The CLI
tells the operator three things, and these tests pin each over the real
install, uninstall and verify paths with the home isolated per test:

* an install, update or dry run names the folders it writes outside ``--project``;
* an uninstall says which folders it kept because another install still uses
  them, and which it removed;
* a failed verify says which user-home folder is missing or is not Apothem's.

The fake corpus and rules come from ``test_user_level_folders.py``.
"""

from __future__ import annotations

import dataclasses
import json
import shutil
from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_skillguard import unproven_advice
from apothem.lib import install_ledger
from apothem.lib.install_ledger import LedgerRecord
from apothem.lib.next_command import inline_command
from apothem.lib.propagation import user_home
from apothem.lib.shell_quote import shell_quoted
from tests.integration.test_user_level_folders import world  # noqa: F401  # fixture

# The fake corpus and the rules that give four harnesses user-level entries.
pytestmark = pytest.mark.usefixtures("world")

_PROFILE = "identity:\n  name: Test User\nseriousness: PERSONAL_USE\n"
_FOLDERS = {"alpha", "beta", "cmd-one"}


@pytest.fixture
def profile(tmp_path: Path) -> Path:
    path = tmp_path / "profile.yaml"
    path.write_text(_PROFILE, encoding="utf-8")
    return path


def _project(tmp_path: Path, name: str) -> Path:
    project = tmp_path / name
    project.mkdir()
    return project


def _command(action: str, project: Path, profile: Path | None = None) -> str:
    """Return the whole Grok Build command a message prints."""
    return inline_command(
        action, harness="grok-build", project=project, profile=profile
    )


def _skills() -> Path:
    return user_home() / ".agents" / "skills"


def _invoke(*args: str):  # the Click result type is not exported
    return CliRunner().invoke(main, [*args, "--no-color"])


def _json(*args: str) -> tuple[int, dict[str, object]]:
    result = CliRunner().invoke(main, [*args, "--format", "json"])
    return result.exit_code, json.loads(result.output)


def _install(profile: Path, harness: str, project: Path | None = None) -> None:
    args = ["install", "--harness", harness, "--profile", str(profile)]
    if project is not None:
        args += ["--project", str(project)]
    result = _invoke(*args)
    assert result.exit_code == 0, result.output


def _advisories(
    payload: dict[str, object], operation: str, **match: object
) -> list[dict[str, object]]:
    warnings = payload["warnings"]
    assert isinstance(warnings, list)
    return [
        w
        for w in warnings
        if w.get("operation") == operation
        and all(w.get(key) == value for key, value in match.items())
    ]


def _uninstall(harness: str, project: Path | None = None) -> dict[str, object]:
    args = ["uninstall", "--harness", harness, "--yes"]
    if project is not None:
        args += ["--project", str(project)]
    code, payload = _json(*args)
    assert code == 0, payload
    return payload


# --- install, update and dry run ---------------------------------------------


def test_an_install_names_the_folders_it_writes_outside_the_project(
    profile: Path, tmp_path: Path
) -> None:
    project = _project(tmp_path, "a")
    code, payload = _json(
        "install", "--harness", "grok-build", "--profile", str(profile),
        "--project", str(project),
    )  # fmt: skip
    assert code == 0, payload
    [note] = _advisories(payload, "user_level_write", harness="grok-build")
    home = user_home()
    assert set(note["paths"]) == {  # type: ignore[arg-type]
        str(home / ".agents" / "skills"),
        str(home / ".config" / "apothem" / "rules"),
        str(home / ".config" / "apothem" / "templates"),
    }
    message = str(note["message"])
    assert message.startswith("Grok Build also writes outside --project: ~/")
    assert "~/.agents/skills/" in message
    assert "other tools that load them" in message
    assert str(home) not in message  # a copied report holds no username
    assert note["outcome"] == "advisory"


def test_the_plain_install_prints_the_note(profile: Path, tmp_path: Path) -> None:
    project = _project(tmp_path, "a")
    result = _invoke(
        "install", "--harness", "grok-build", "--profile", str(profile),
        "--project", str(project),
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    flat = " ".join(result.output.split())
    assert "Note: grok-build - Grok Build also writes outside --project: ~/" in flat
    assert "A write failure there stops this install before the project changes" in flat


def test_a_dry_run_and_an_update_say_it_too(profile: Path, tmp_path: Path) -> None:
    project = _project(tmp_path, "a")
    args = [
        "--harness",
        "grok-build",
        "--profile",
        str(profile),
        "--project",
        str(project),
    ]
    code, dry = _json("install", *args, "--dry-run")
    assert code == 0, dry
    assert _advisories(dry, "user_level_write", harness="grok-build")
    assert not _skills().exists()  # a dry run writes nothing

    _install(profile, "grok-build", project)
    code, updated = _json("update", *args)
    assert code == 0, updated
    assert _advisories(updated, "user_level_write", harness="grok-build")


def test_a_harness_with_its_own_folder_says_it_is_shared_by_projects_only(
    profile: Path, tmp_path: Path
) -> None:
    from apothem.cli._user_level_report import user_level_write_advisory

    note = user_level_write_advisory("trae")
    assert note is not None
    assert "~/.trae/skills/" in str(note["message"])
    assert "shared by every project that installs it" in str(note["message"])
    assert "other tools" not in str(note["message"])
    assert user_level_write_advisory("claude-code") is None


def test_kiros_skill_folder_note_names_the_other_tools_that_load_it() -> None:
    # Windsurf imports ~/.kiro/skills/ by default, so the folder is shared
    # beyond Kiro's own projects.
    from apothem.cli._user_level_report import user_level_write_advisory

    note = user_level_write_advisory("kiro")
    assert note is not None
    assert "~/.kiro/skills/" in str(note["message"])
    assert "other tools that load them" in str(note["message"])


def test_a_user_scope_install_has_no_outside_project_note(profile: Path) -> None:
    code, payload = _json("install", "--harness", "codex", "--profile", str(profile))
    assert code == 0, payload
    assert _advisories(payload, "user_level_write") == []


def test_the_holder_note_names_the_installs_using_the_folder_and_the_owner_of_record(
    profile: Path, tmp_path: Path
) -> None:
    _install(profile, "codex")
    project = _project(tmp_path, "a")
    code, payload = _json(
        "install", "--harness", "grok-build", "--profile", str(profile),
        "--project", str(project),
    )  # fmt: skip
    assert code == 0, payload
    [holder] = _advisories(payload, "shared_root", role="holder", harness="grok-build")
    assert holder["holders"] == ["codex", "grok-build"]
    assert holder["owner_of_record"] == "codex"
    assert str(holder["message"]).endswith("Installs using it now: Codex, Grok Build.")


def test_a_foreign_skill_folder_is_reported_as_a_warning(
    profile: Path, tmp_path: Path
) -> None:
    foreign = _skills() / "beta"
    foreign.mkdir(parents=True)
    (foreign / "SKILL.md").write_text("mine\n", encoding="utf-8")
    project = _project(tmp_path, "a")
    code, payload = _json(
        "install", "--harness", "grok-build", "--profile", str(profile),
        "--project", str(project),
    )  # fmt: skip
    assert code == 0, payload
    [conflict] = _advisories(payload, "skill_conflict", outcome="warning")
    assert conflict["harness"] == "grok-build"
    assert conflict["path"] == str(foreign)
    update = _command("update", project, profile)
    assert str(conflict["message"]).endswith(f"rename or move it, then run {update}")
    assert (foreign / "SKILL.md").read_text(encoding="utf-8") == "mine\n"

    plain = _invoke(
        "install", "--harness", "grok-build", "--profile", str(profile),
        "--project", str(project),
    )  # fmt: skip
    assert "Warning: grok-build - skipped" in " ".join(plain.output.split())


# --- uninstall ---------------------------------------------------------------


def test_uninstalling_the_registered_owner_says_what_another_install_keeps(
    profile: Path, tmp_path: Path
) -> None:
    project = _project(tmp_path, "a")
    _install(profile, "codex")
    _install(profile, "grok-build", project)
    payload = _uninstall("codex")
    retained = _advisories(payload, "shared_root", role="retained")
    assert {a["path"] for a in retained} == {
        str(_skills()),
        str(user_home() / ".config" / "apothem" / "rules"),
        str(user_home() / ".config" / "apothem" / "templates"),
    }
    for advisory in retained:
        assert advisory["outcome"] == "advisory"
        assert advisory["harness"] == "codex"
        assert advisory["kept"] == advisory["total"]
        assert advisory["holders"] == [f"grok-build ({project})"]
        assert "was kept: still used by grok-build" in str(advisory["message"])
    assert {p.name for p in _skills().iterdir()} == _FOLDERS  # nothing moved

    last = _uninstall("grok-build", project)
    released = _advisories(last, "shared_root", role="released")
    assert len(released) == 3
    assert all(
        "no other Apothem install uses it" in str(a["message"]) for a in released
    )
    assert not _skills().exists()


def test_uninstall_prints_the_notes_in_plain_mode(
    profile: Path, tmp_path: Path
) -> None:
    project = _project(tmp_path, "a")
    _install(profile, "codex")
    _install(profile, "grok-build", project)
    result = _invoke("uninstall", "--harness", "codex", "--yes")
    assert result.exit_code == 0, result.output
    flat = " ".join(result.output.split())
    assert "Uninstalled codex" in flat
    assert (
        "Note: codex - ~/.agents/skills/ was kept: still used by grok-build (" in flat
    )
    last = " ".join(
        _invoke("uninstall", "--harness", "grok-build", "--project", str(project), "--yes")
        .output.split()
    )  # fmt: skip
    assert "Note: grok-build - ~/.agents/skills/ was removed: no other Apothem" in last


def test_two_projects_of_one_harness_release_only_at_the_last_uninstall(
    profile: Path, tmp_path: Path
) -> None:
    a, b = _project(tmp_path, "a"), _project(tmp_path, "b")
    _install(profile, "grok-build", a)
    _install(profile, "grok-build", b)
    first = _uninstall("grok-build", a)
    [skills] = [
        n for n in _advisories(first, "shared_root", role="retained")
        if n["path"] == str(_skills())
    ]  # fmt: skip
    assert skills["holders"] == [f"grok-build ({b})"]
    assert {p.name for p in _skills().iterdir()} == _FOLDERS
    second = _uninstall("grok-build", b)
    assert {n["role"] for n in _advisories(second, "shared_root")} == {"released"}
    assert not _skills().exists()


def test_an_install_in_a_deleted_project_is_ignored_and_named(
    profile: Path, tmp_path: Path
) -> None:
    a, b = _project(tmp_path, "a"), _project(tmp_path, "b")
    _install(profile, "grok-build", a)
    _install(profile, "grok-build", b)
    shutil.rmtree(b)
    payload = _uninstall("grok-build", a)
    [skills] = [
        n for n in _advisories(payload, "shared_root", role="released")
        if n["path"] == str(_skills())
    ]  # fmt: skip
    assert skills["stale"] == [f"grok-build ({b})"]
    assert "no longer exists" in str(skills["message"])
    assert not _skills().exists()


def test_an_unreadable_ledger_keeps_the_folders_and_says_so(
    profile: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from apothem.cli import _user_level_report as report

    project = _project(tmp_path, "a")
    _install(profile, "grok-build", project)
    monkeypatch.setattr(report.LedgerView, "load", classmethod(lambda cls: None))
    preview = report.preview_uninstall("grok-build", project)
    advisories = report.uninstall_advisories("grok-build", preview)
    assert {a["role"] for a in advisories} == {"retained"}
    assert all("ledger could not be read" in str(a["message"]) for a in advisories)


def test_an_uninstall_without_an_install_record_says_nothing(
    profile: Path, tmp_path: Path
) -> None:
    from apothem.cli import _user_level_report as report

    project = _project(tmp_path, "a")
    assert report.preview_uninstall("grok-build", project) is None
    assert report.uninstall_advisories("grok-build", None) == []
    assert report.preview_uninstall("claude-code", project) is None


# --- verify ------------------------------------------------------------------


def test_verify_names_a_missing_skill_folder(profile: Path, tmp_path: Path) -> None:
    project = _project(tmp_path, "a")
    _install(profile, "grok-build", project)
    args = ["verify", "--harness", "grok-build", "--project", str(project)]
    assert _json(*args)[0] == 0

    shutil.rmtree(_skills() / "beta")
    code, payload = _json(*args)
    assert code != 0
    [row] = payload["results"]  # type: ignore[misc]
    assert row["verified"] is False
    assert row["user_level"]["missing"] == [str(_skills() / "beta")]
    assert row["user_level"]["unlisted"] == []
    assert f"run {_command('install', project)} to restore them" in row["message"]

    plain = _invoke(*args)
    assert plain.exit_code != 0
    assert "Note: 1 expected folder(s) are missing under ~/.agents/skills/" in " ".join(
        plain.output.split()
    )
    # install restores it, and verify passes again
    _install(profile, "grok-build", project)
    assert _json(*args)[0] == 0


def test_verify_names_a_folder_no_apothem_install_lists(
    profile: Path, tmp_path: Path
) -> None:
    foreign = _skills() / "beta"
    foreign.mkdir(parents=True)
    (foreign / "SKILL.md").write_text("mine\n", encoding="utf-8")
    project = _project(tmp_path, "a")
    _install(profile, "grok-build", project)
    code, payload = _json(
        "verify", "--harness", "grok-build", "--project", str(project)
    )
    assert code != 0
    [row] = payload["results"]  # type: ignore[misc]
    assert row["user_level"]["unlisted"] == [str(foreign)]
    assert "not listed by any Apothem install" in row["user_level"]["message"]
    update = _command("update", project)
    assert f"rename or move them, then run {update}" in row["message"]


def test_verify_names_a_folder_only_a_gone_install_lists(
    profile: Path, tmp_path: Path
) -> None:
    """The failed row names the folder, the cause and the fix, plain and JSON."""
    gone = _project(tmp_path, "gone")
    _install(profile, "grok-build", gone)
    shutil.rmtree(gone)
    edited = _skills() / "alpha" / "SKILL.md"
    edited.write_text(edited.read_text("utf-8") + "My note.\n", encoding="utf-8")
    project = _project(tmp_path, "b")
    _install(profile, "grok-build", project)  # skips alpha with a warning
    args = ["verify", "--harness", "grok-build", "--project", str(project)]
    code, payload = _json(*args)
    assert code != 0
    [row] = payload["results"]  # type: ignore[misc]
    hint = row["user_level"]
    assert hint["unproven"] == [str(edited.parent)]
    assert hint["unlisted"] == []
    message = " ".join(str(hint["message"]).split())
    assert (
        "cannot prove it wrote 1 skill folder(s) under ~/.agents/skills/ (alpha)"
        in (message)
    )
    assert "folders that are gone, hold no Apothem files or cannot be read" in message
    assert "move it out of ~/.agents/skills/" in message
    assert "apothem update --harness grok-build --project" in message
    assert str(project) in message

    plain = _invoke(*args)
    assert plain.exit_code != 0
    flat = " ".join(plain.output.split())
    assert "Note: Apothem cannot prove it wrote 1 skill folder(s)" in flat
    assert "(alpha)" in flat

    # Moving the folder aside and updating is the way out.
    shutil.move(str(edited.parent), str(tmp_path / "alpha-aside"))
    update = _invoke("update", *args[1:], "--profile", str(profile))
    assert update.exit_code == 0, update.output
    assert _json(*args)[0] == 0


def test_verify_names_every_folder_only_a_gone_install_lists(
    profile: Path, tmp_path: Path
) -> None:
    """The plain note names each folder it asks the operator to move."""
    for name in ("gamma", "delta"):
        skill = install_driver.APOTHEM_SRC / "skills" / name / "SKILL.md"
        skill.parent.mkdir()
        skill.write_text(f"---\nname: {name}\ndescription: D.\n---\n\nB.\n", "utf-8")
    gone = _project(tmp_path, "gone")
    _install(profile, "grok-build", gone)
    shutil.rmtree(gone)
    names = sorted(p.name for p in _skills().iterdir())
    assert len(names) == 5
    for name in names:
        with (_skills() / name / "SKILL.md").open("a", encoding="utf-8") as handle:
            handle.write("My note.\n")
    project = _project(tmp_path, "b")
    _install(profile, "grok-build", project)  # skips every folder with a warning
    plain = _invoke("verify", "--harness", "grok-build", "--project", str(project))
    assert plain.exit_code != 0
    flat = " ".join(plain.output.split())
    assert "cannot prove it wrote 5 skill folder(s)" in flat
    for name in names:
        assert name in flat
    assert "more" not in flat


def test_verify_never_names_a_folder_that_holds_what_this_release_writes(
    profile: Path, tmp_path: Path
) -> None:
    """A gone install without digests lists them, yet install would keep them."""
    seed = _project(tmp_path, "seed")
    _install(profile, "grok-build", seed)
    record = install_ledger.current_install_record("grok_build", root=seed)
    assert record is not None
    install_ledger.append_record(
        LedgerRecord.create(
            harness="grok_build",
            root=seed,
            kind="install",
            targets=tuple(
                dataclasses.replace(t, digest=None, files=None) for t in record.targets
            ),
        )
    )
    shutil.rmtree(seed)
    project = _project(tmp_path, "b")  # not installed: verify fails for that
    code, payload = _json(
        "verify", "--harness", "grok-build", "--project", str(project)
    )
    assert code != 0
    [row] = payload["results"]  # type: ignore[misc]
    assert "user_level" not in row
    dry = _json(
        "install", "--harness", "grok-build", "--project", str(project), "--dry-run"
    )
    assert not _advisories(dry[1], "skill_conflict")


def _gone_then_edited(profile: Path, tmp_path: Path) -> tuple[Path, Path]:
    """Install grok-build in a project, delete it, edit alpha; return (alpha, project b)."""
    gone = _project(tmp_path, "gone")
    _install(profile, "grok-build", gone)
    shutil.rmtree(gone)
    edited = _skills() / "alpha" / "SKILL.md"
    edited.write_text(edited.read_text("utf-8") + "My note.\n", encoding="utf-8")
    return edited.parent, _project(tmp_path, "b")


def test_verify_names_both_causes_of_an_unproven_folder(
    profile: Path, tmp_path: Path
) -> None:
    """The operator's own skill is one cause, an earlier release the other."""
    alpha, project = _gone_then_edited(profile, tmp_path)
    _install(profile, "grok-build", project)
    code, payload = _json(
        "verify", "--harness", "grok-build", "--project", str(project)
    )
    assert code != 0
    [row] = payload["results"]  # type: ignore[misc]
    message = " ".join(str(row["user_level"]["message"]).split())
    assert "Either you made or edited it (your own skill)" in message
    assert "or an earlier release wrote it without recording its files" in message
    assert "To keep it, leave it where it is" in message
    assert "the harness stays not verified" in message
    assert alpha.is_dir()


def test_the_install_warning_and_verify_give_the_same_cause_and_fix(
    profile: Path, tmp_path: Path
) -> None:
    """All say: move it out of the skills folder, then update the named harness.

    The dry run's warning is the install's.
    """
    alpha, project = _gone_then_edited(profile, tmp_path)
    command = _command("update", project, profile)
    expected = f"skipped {alpha}, which Apothem cannot prove it wrote: " + (
        unproven_advice("~/.agents/skills/", command)
    )
    for dry in (["--dry-run"], []):
        code, payload = _json(
            "install", "--harness", "grok-build", "--profile", str(profile),
            "--project", str(project), *dry,
        )  # fmt: skip
        assert code == 0, payload
        [conflict] = _advisories(payload, "skill_conflict", outcome="warning")
        assert str(conflict["message"]) == expected, dry
        assert "rename" not in str(conflict["message"])
    code, payload = _json(
        "verify", "--harness", "grok-build", "--project", str(project)
    )
    assert code != 0
    [row] = payload["results"]  # type: ignore[misc]
    command = _command("update", project)
    assert str(row["user_level"]["message"]).endswith(
        "(alpha). For each one, " + unproven_advice("~/.agents/skills/", command)
    )


def test_a_user_scope_install_warning_names_the_harness_alone(
    profile: Path, tmp_path: Path
) -> None:
    """A Codex install has no --project, so its update names none."""
    alpha, _ = _gone_then_edited(profile, tmp_path)
    code, payload = _json("install", "--harness", "codex", "--profile", str(profile))
    assert code == 0, payload
    [conflict] = _advisories(payload, "skill_conflict", outcome="warning")
    assert str(conflict["path"]) == str(alpha)
    assert str(conflict["message"]).endswith(
        "move it out of ~/.agents/skills/, then run "
        + inline_command("update", harness="codex", profile=profile)
    )


def test_verify_all_names_unproven_folders_only_under_installed_harnesses(
    profile: Path, tmp_path: Path
) -> None:
    """A harness that is not installed gets no unproven note and no update."""
    alpha, project = _gone_then_edited(profile, tmp_path)
    _install(profile, "grok-build", project)
    args = ["verify", "--harness", "all", "--project", str(project)]
    code, payload = _json(*args)
    assert code != 0
    rows = {str(row["harness"]): row for row in payload["results"]}  # type: ignore[union-attr]
    assert rows["grok-build"]["user_level"]["unproven"] == [str(alpha)]
    for harness, row in rows.items():
        if harness == "grok-build":
            continue
        assert not (row.get("user_level") or {}).get("unproven"), harness
        assert f"--harness {harness}" not in str(row["message"]), harness
    flat = " ".join(_invoke(*args).output.split())
    assert flat.count("cannot prove it wrote") == 1
    assert "apothem update --harness grok-build --project" in flat
    for harness in ("codex", "github-copilot", "zed"):
        assert f"apothem update --harness {harness}" not in flat
    for harness in ("codebuddy", "kiro", "trae"):  # not installed: main's note stays
        hint = rows[harness]["user_level"]
        assert hint["missing"], harness
        assert "expected folder(s) are missing" in str(hint["message"]), harness


def test_an_install_again_in_the_same_emptied_project_keeps_the_fix(
    profile: Path, tmp_path: Path
) -> None:
    """Install and update in that folder again; verify still says unproven."""
    project = _project(tmp_path, "p1")
    _install(profile, "grok-build", project)
    for child in project.iterdir():
        shutil.rmtree(child)
    edited = _skills() / "alpha" / "SKILL.md"
    edited.write_text(edited.read_text("utf-8") + "My note.\n", encoding="utf-8")
    _install(profile, "grok-build", project)  # skips alpha with a warning
    update = _invoke(
        "update", "--harness", "grok-build", "--project", str(project),
        "--profile", str(profile),
    )  # fmt: skip
    flat = " ".join(update.output.split())
    assert "which Apothem cannot prove it wrote" in flat
    assert _command("update", project, profile) in flat
    code, payload = _json(
        "verify", "--harness", "grok-build", "--project", str(project)
    )
    assert code != 0
    [row] = payload["results"]  # type: ignore[misc]
    hint = row["user_level"]
    assert hint["unproven"] == [str(edited.parent)]
    assert hint["unlisted"] == []
    message = " ".join(str(hint["message"]).split())
    assert "move it out of ~/.agents/skills/" in message
    assert _command("update", project) in message


@pytest.mark.parametrize(
    ("windows", "name", "words"),
    [(True, "a $site", True), (True, "plain", False), (False, "it's", True)],
)
def test_verify_names_a_project_the_quotes_cannot_carry_in_words(
    windows: bool,
    name: str,
    words: bool,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The unproven note quotes the project as doctor does, or names it in words."""
    from functools import partial

    from apothem.cli import _user_level_report
    from apothem.lib import next_command

    monkeypatch.setattr(
        next_command, "shell_quoted", partial(shell_quoted, windows=windows)
    )
    project = tmp_path / name
    folder = user_home() / ".agents" / "skills" / "alpha"
    message = _user_level_report._unproven_message(
        [folder], _command("update", project)
    )
    quoted = shell_quoted(str(project), windows=windows)
    if words:
        assert quoted is None
        command = "apothem update --harness grok-build with --project set to "
        command += str(project)
    else:
        command = f"apothem update --harness grok-build --project {quoted}"
    assert message.endswith(unproven_advice("~/.agents/skills/", command))


def test_a_failed_verify_without_a_user_home_cause_adds_nothing(
    profile: Path, tmp_path: Path
) -> None:
    project = _project(tmp_path, "a")
    _install(profile, "grok-build", project)
    (project / ".cursor" / "rules" / "apothem-rules.mdc").unlink()
    code, payload = _json(
        "verify", "--harness", "grok-build", "--project", str(project)
    )
    assert code != 0
    [row] = payload["results"]  # type: ignore[misc]
    assert "user_level" not in row
    assert row["message"] == "managed targets missing or invalid"
