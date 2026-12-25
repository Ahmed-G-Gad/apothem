"""The tool-presence gate on install, quickstart and update.

Each test requests ``presence_gate``, which takes the suite-wide
``APOTHEM_INCLUDE_ABSENT=1`` out and starts with no tool present; a test adds
stand-in tools through it. Nothing here needs a real harness tool.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner, Result

import apothem.cli as cli
from apothem.cli import main
from apothem.cli._presence_gate import resolve_policy
from apothem.lib import tool_presence
from apothem.lib.harness_registry import SUPPORTED_HARNESS_IDS
from tests.conftest import PresenceGate

_REPO = Path(__file__).resolve().parents[2]

_PROFILE = (
    "identity:\n  name: Ada Lovelace\n  email: ada@analytical.engine\n"
    "  github: adalovelace\nseriousness: PERSONAL_USE\n"
)


def _write_profile(tmp_path: Path, extra: str = "") -> Path:
    path = tmp_path / "profile.yaml"
    path.write_text(_PROFILE + extra, encoding="utf-8")
    return path


def _json(result: Result) -> dict[str, object]:
    data = json.loads(result.output)
    assert isinstance(data, dict)
    return data


def _invoke(runner: CliRunner, *args: str) -> Result:
    return runner.invoke(main, list(args), catch_exceptions=False)


def _error_code(result: Result) -> str:
    data = _json(result)
    error = data["error"]
    assert isinstance(error, dict)
    return str(error["code"])


# --- install, named harness ------------------------------------------------


def test_named_absent_refuses_and_writes_nothing(
    presence_gate: PresenceGate, runner: CliRunner
) -> None:
    home = presence_gate.home
    before = sorted(p.relative_to(home) for p in home.rglob("*"))
    result = _invoke(runner, "install", "--harness", "qwen-code", "--json")
    assert result.exit_code == 1, result.output
    assert _error_code(result) == "harness.tool_absent"
    error = _json(result)["error"]
    assert isinstance(error, dict)
    assert "--include-absent" in str(error["fix"])
    assert "APOTHEM_INCLUDE_ABSENT=1" in str(error["fix"])
    assert "qwen on PATH" in str(error["reason"])
    # No starter profile, no harness folder: nothing was written.
    assert sorted(p.relative_to(home) for p in home.rglob("*")) == before


def test_named_absent_plain_output_names_the_fix(
    presence_gate: PresenceGate, runner: CliRunner
) -> None:
    result = _invoke(runner, "install", "--harness", "hermes", "--no-color")
    assert result.exit_code == 1
    assert "Apothem did not find Hermes" in result.output
    assert "--include-absent" in result.output


def test_dry_run_refuses_the_same_way(
    presence_gate: PresenceGate, runner: CliRunner
) -> None:
    result = _invoke(runner, "install", "--harness", "qwen-code", "--dry-run", "--json")
    assert result.exit_code == 1
    assert _error_code(result) == "harness.tool_absent"


def test_earlier_name_resolves_before_the_gate(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    """A name an earlier release used is gated as the harness it names."""
    from apothem.lib.harness_registry import earlier_harness_ids

    earlier = earlier_harness_ids()
    if not earlier:
        pytest.skip("no earlier harness names are recorded")
    old_name, current = next(iter(earlier.items()))
    args = ["install", "--harness", old_name, "--dry-run", "--json"]
    args += ["--project", str(tmp_path)]
    result = _invoke(runner, *args)
    if current == "glm":
        assert result.exit_code == 0, result.output
    else:
        assert _error_code(result) == "harness.tool_absent"


def test_named_present_executable_proceeds(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    presence_gate.add_executable("qwen")
    profile = _write_profile(tmp_path)
    result = _invoke(
        runner, "install", "--harness", "qwen-code", "--profile", str(profile),
        "--dry-run", "--json",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    warnings = _json(result)["warnings"]
    assert isinstance(warnings, list)
    assert not [w for w in warnings if str(w.get("operation", "")).startswith("tool_")]


def test_named_present_by_fallback_only_gets_a_note(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    presence_gate.add_config_home(".trae")
    profile = _write_profile(tmp_path)
    result = _invoke(
        runner, "install", "--harness", "trae", "--profile", str(profile),
        "--project", str(tmp_path), "--dry-run", "--json",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    warnings = _json(result)["warnings"]
    assert isinstance(warnings, list)
    notes = [w for w in warnings if w.get("operation") == "tool_presence"]
    assert notes
    assert "detected by ~/.trae config folder only" in str(notes[0]["message"])


# --- install --harness all -------------------------------------------------


def test_batch_skips_absent_and_reports_plain(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    presence_gate.add_executable("qwen")
    profile = _write_profile(tmp_path)
    result = _invoke(
        runner, "install", "--harness", "all", "--profile", str(profile),
        "--project", str(tmp_path), "--dry-run", "--yes", "--no-color",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    out = result.output
    assert (
        "- Would skip codex: Codex not found (looked for codex on PATH; ~/.codex)"
        in out
    )
    assert "DRY RUN would install qwen-code" in out
    assert "DRY RUN would install glm" not in out
    assert "DRY RUN would install codex" not in out
    assert (
        "- Would skip glm: no tool to detect; name it with --harness to install" in out
    )
    skipped = len(SUPPORTED_HARNESS_IDS) - 2
    assert "Would install 1 harness (0 files written)" in out
    assert "Installed 1 harness" not in out
    assert f"would skip {skipped} whose tool was not found" in out
    assert "pass --include-absent to install them" in out
    assert (
        "would skip glm (no tool to detect; name it with --harness to install)" in out
    )


def test_batch_skips_absent_and_reports_json(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    presence_gate.add_executable("qwen")
    profile = _write_profile(tmp_path)
    result = _invoke(
        runner, "install", "--harness", "all", "--profile", str(profile),
        "--project", str(tmp_path), "--dry-run", "--json",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    results = _json(result)["results"]
    assert isinstance(results, list)
    rows = [r for r in results if r.get("operation") == "tool_presence"]
    assert {r["harness"] for r in rows} == set(SUPPORTED_HARNESS_IDS) - {"qwen-code"}
    assert all(r["outcome"] == "skipped" and r["path"] is None for r in rows)
    (glm,) = [r for r in rows if r["harness"] == "glm"]
    assert glm["message"] == (
        "would skip: no tool to detect; name it with --harness to install"
    )


def test_batch_real_run_writes_only_present_harnesses(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    presence_gate.add_executable("qwen")
    profile = _write_profile(tmp_path, "exclude_harnesses:\n  - glm\n")
    result = _invoke(
        runner, "install", "--harness", "all", "--profile", str(profile),
        "--yes", "--no-color",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    home = presence_gate.home
    assert (home / ".qwen").is_dir()
    assert not (home / ".codex").exists()
    assert not (home / ".hermes").exists()
    assert not (home / "AppData" / "Local" / "hermes").exists()
    assert "Installed 1 harness" in result.output
    assert "skipped" in result.output


#: What detection looks for to find Kiro here; Windows adds the desktop app.
_KIRO_SIGNALS = "; ".join(
    [
        "kiro-cli on PATH",
        *([r"%LOCALAPPDATA%\Programs\Kiro"] if sys.platform == "win32" else []),
        "~/.kiro",
    ]
)


def test_batch_with_nothing_present_fails(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    profile = _write_profile(tmp_path, "exclude_harnesses:\n  - glm\n")
    result = _invoke(
        runner, "install", "--harness", "all", "--profile", str(profile), "--json",
    )  # fmt: skip
    assert result.exit_code == 1, result.output
    assert _error_code(result) == "harness.none_present"
    error = _json(result)["error"]
    assert isinstance(error, dict)
    assert f"kiro ({_KIRO_SIGNALS})" in str(error["reason"])


def test_batch_on_a_bare_machine_finds_nothing_although_glm_is_selected(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    """GLM has no tool to detect, so it does not keep a bare batch running."""
    profile = _write_profile(tmp_path)
    for extra in ([], ["--project", str(tmp_path)]):
        result = _invoke(
            runner, "install", "--harness", "all", "--profile", str(profile),
            "--dry-run", "--json", *extra,
        )  # fmt: skip
        assert result.exit_code == 1, result.output
        assert _error_code(result) == "harness.none_present"
        error = _json(result)["error"]
        assert isinstance(error, dict)
        assert "glm (no tool to detect)" in str(error["reason"])
    assert not (tmp_path / ".apothem").exists()


def test_named_glm_installs_without_a_tool(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    profile = _write_profile(tmp_path)
    result = _invoke(
        runner, "install", "--harness", "glm", "--profile", str(profile),
        "--project", str(tmp_path), "--dry-run", "--json",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    warnings = _json(result)["warnings"]
    assert isinstance(warnings, list)
    assert not [w for w in warnings if str(w.get("operation", "")).startswith("tool_")]


def test_batch_override_keeps_glm(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    presence_gate.add_executable("qwen")
    profile = _write_profile(tmp_path)
    result = _invoke(
        runner, "install", "--harness", "all", "--profile", str(profile),
        "--project", str(tmp_path), "--include-absent", "--dry-run", "--json",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    results = _json(result)["results"]
    assert isinstance(results, list)
    assert not [r for r in results if r.get("operation") == "tool_presence"]
    assert any(r.get("harness") == "glm" for r in results)


def test_batch_without_project_runs_when_present_tools_are_user_scope(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    """GLM, a project-scope harness, is skipped before the --project check."""
    presence_gate.add_executable("qwen")
    profile = _write_profile(tmp_path)
    result = _invoke(
        runner, "install", "--harness", "all", "--profile", str(profile),
        "--dry-run", "--json",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    results = _json(result)["results"]
    assert isinstance(results, list)
    skipped = {r["harness"] for r in results if r.get("operation") == "tool_presence"}
    assert "glm" in skipped


def test_batch_asks_for_project_only_for_a_present_project_scope_harness(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    presence_gate.add_executable("qwen")
    presence_gate.add_config_home(".codebuddy")
    profile = _write_profile(tmp_path)
    result = _invoke(
        runner, "install", "--harness", "all", "--profile", str(profile),
        "--dry-run", "--json",
    )  # fmt: skip
    assert result.exit_code == 1, result.output
    assert _error_code(result) == "project.required"
    error = _json(result)["error"]
    assert isinstance(error, dict)
    assert "codebuddy" in str(error["reason"])
    assert "glm" not in str(error["reason"])
    assert "kiro" not in str(error["reason"])


def test_batch_without_project_needs_project_only_for_present_harnesses(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    """A skipped project-scope harness no longer asks for --project."""
    presence_gate.add_executable("qwen")
    profile = _write_profile(tmp_path, "exclude_harnesses:\n  - glm\n")
    result = _invoke(
        runner, "install", "--harness", "all", "--profile", str(profile),
        "--dry-run", "--json",
    )  # fmt: skip
    assert result.exit_code == 0, result.output


def test_clean_removes_nothing_on_refusal(
    presence_gate: PresenceGate, runner: CliRunner
) -> None:
    keep = presence_gate.home / ".codex" / "keep.txt"
    keep.parent.mkdir(parents=True)
    keep.write_text("mine\n", encoding="utf-8")
    result = _invoke(
        runner, "install", "--harness", "qwen-code", "--clean", "--yes", "--json"
    )
    assert result.exit_code == 1, result.output
    assert _error_code(result) == "harness.tool_absent"
    assert keep.read_text(encoding="utf-8") == "mine\n"


# --- overrides -------------------------------------------------------------


def _override_warnings(result: Result) -> list[dict[str, object]]:
    warnings = _json(result)["warnings"]
    assert isinstance(warnings, list)
    return [w for w in warnings if w.get("operation") == "tool_presence_override"]


def test_flag_overrides_and_warns(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    profile = _write_profile(tmp_path)
    result = _invoke(
        runner, "install", "--harness", "hermes", "--profile", str(profile),
        "--include-absent", "--dry-run", "--json",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    (warning,) = _override_warnings(result)
    assert warning["harnesses"] == ["hermes"]
    assert "--include-absent" in str(warning["message"])


def test_env_overrides_silently(
    presence_gate: PresenceGate,
    runner: CliRunner,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(tool_presence.INCLUDE_ABSENT_ENV, "yes")
    profile = _write_profile(tmp_path)
    result = _invoke(
        runner, "install", "--harness", "hermes", "--profile", str(profile),
        "--dry-run", "--json",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    assert _override_warnings(result) == []


def test_falsy_env_keeps_the_gate(
    presence_gate: PresenceGate,
    runner: CliRunner,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(tool_presence.INCLUDE_ABSENT_ENV, "0")
    result = _invoke(runner, "install", "--harness", "hermes", "--json")
    assert _error_code(result) == "harness.tool_absent"


def test_profile_include_absent_overrides_and_warns(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    profile = _write_profile(tmp_path, "install:\n  include_absent: true\n")
    result = _invoke(
        runner, "install", "--harness", "hermes", "--profile", str(profile),
        "--dry-run", "--json",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    (warning,) = _override_warnings(result)
    assert "install.include_absent" in str(warning["message"])


def test_profile_assume_present_counts_as_found(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    profile = _write_profile(tmp_path, "install:\n  assume_present:\n    - hermes\n")
    result = _invoke(
        runner, "install", "--harness", "hermes", "--profile", str(profile),
        "--dry-run", "--json",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    assert _override_warnings(result) == []


def test_policy_precedence() -> None:
    profile = {"install": {"include_absent": True, "assume_present": ["zed"]}}
    on = {tool_presence.INCLUDE_ABSENT_ENV: "1"}
    assert resolve_policy(True, profile, on).source == "flag"
    assert resolve_policy(False, profile, on).source == "env"
    assert resolve_policy(False, profile, {}).source == "profile"
    gated = resolve_policy(False, {}, {})
    assert not gated.include_absent
    assert gated.source is None
    assert resolve_policy(False, profile, {}).assume_present == frozenset({"zed"})


# --- update ----------------------------------------------------------------


def test_update_named_not_installed_absent_is_refused(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    profile = _write_profile(tmp_path)
    result = _invoke(
        runner, "update", "--harness", "hermes", "--profile", str(profile), "--json"
    )
    assert result.exit_code == 1, result.output
    assert _error_code(result) == "harness.tool_absent"


def test_update_installed_absent_refreshes_with_advisory(
    presence_gate: PresenceGate,
    runner: CliRunner,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    profile = _write_profile(tmp_path)
    installed = _invoke(
        runner, "install", "--harness", "hermes", "--profile", str(profile),
        "--include-absent", "--json",
    )  # fmt: skip
    assert installed.exit_code == 0, installed.output
    # The install created ~/.hermes, which the probe would count; the tool
    # itself is gone, so the probe is made to report it absent.
    absent = tool_presence.ToolPresence(
        "hermes", False, None, "not found", ("hermes on PATH",), False
    )
    monkeypatch.setattr(cli, "_probe_harness", lambda harness_id: absent)
    result = _invoke(
        runner, "update", "--harness", "hermes", "--profile", str(profile), "--json"
    )
    assert result.exit_code == 0, result.output
    warnings = _json(result)["warnings"]
    assert isinstance(warnings, list)
    notes = [w for w in warnings if w.get("operation") == "tool_presence"]
    assert notes
    assert "apothem uninstall --harness hermes" in str(notes[0]["message"])


def test_update_all_refreshes_installed_and_reports_new_and_skipped(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    profile = _write_profile(tmp_path, "exclude_harnesses:\n  - glm\n")
    installed = _invoke(
        runner, "install", "--harness", "hermes", "--profile", str(profile),
        "--include-absent", "--json",
    )  # fmt: skip
    assert installed.exit_code == 0, installed.output
    presence_gate.add_executable("qwen")
    result = _invoke(
        runner, "update", "--harness", "all", "--profile", str(profile),
        "--dry-run", "--json",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    payload = _json(result)
    results = payload["results"]
    warnings = payload["warnings"]
    assert isinstance(results, list)
    assert isinstance(warnings, list)
    skipped = {r["harness"] for r in results if r.get("operation") == "tool_presence"}
    assert "hermes" not in skipped
    assert "qwen-code" not in skipped
    assert "codex" in skipped
    messages = " ".join(str(w.get("message")) for w in warnings)
    assert "Qwen Code newly detected" in messages


# --- quickstart --------------------------------------------------------------


def test_quickstart_named_absent_is_refused(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    profile = _write_profile(tmp_path)
    result = _invoke(
        runner, "quickstart", "--harness", "hermes", "--profile", str(profile),
        "--yes", "--json",
    )  # fmt: skip
    assert result.exit_code == 1, result.output
    assert _error_code(result) == "harness.tool_absent"


def test_quickstart_all_skips_absent(
    presence_gate: PresenceGate, runner: CliRunner, tmp_path: Path
) -> None:
    presence_gate.add_executable("qwen")
    profile = _write_profile(tmp_path, "exclude_harnesses:\n  - glm\n")
    result = _invoke(
        runner, "quickstart", "--harness", "all", "--profile", str(profile),
        "--yes", "--no-color",
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    assert "- Skipped hermes: Hermes not found" in result.output
    assert (presence_gate.home / ".qwen").is_dir()


def test_quickstart_prompt_lists_detected_first(
    presence_gate: PresenceGate,
    runner: CliRunner,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    presence_gate.add_executable("qwen")
    monkeypatch.setattr(cli, "_stdin_is_interactive", lambda: True)
    profile = _write_profile(tmp_path)
    result = runner.invoke(
        main,
        ["quickstart", "--profile", str(profile), "--no-color"],
        input="qwen-code\n",
    )
    assert result.exit_code == 0, result.output
    assert "Found on this machine: qwen-code\n" in result.output
    prompt = result.output[result.output.index("Which harness") :]
    assert prompt.index("qwen-code") < prompt.index("antigravity")


# --- the shipped default -----------------------------------------------------


def test_shipped_default_is_gated_in_a_scrubbed_environment(tmp_path: Path) -> None:
    """With no override and no tool, a fresh process refuses a named harness."""
    home = tmp_path / "home"
    home.mkdir()
    env = {
        "PATH": str(Path(sys.executable).parent),
        "HOME": str(home),
        "USERPROFILE": str(home),
        "APPDATA": str(home / "AppData" / "Roaming"),
        "LOCALAPPDATA": str(home / "AppData" / "Local"),
        "PYTHONPATH": str(_REPO / "src"),
        "PYTHONIOENCODING": "utf-8",
        "APOTHEM_CLAUDE_CLI": "none",
    }
    for name in ("SYSTEMROOT", "SystemRoot", "TEMP", "TMP", "PATHEXT", "COMSPEC"):
        if name in os.environ:
            env[name] = os.environ[name]
    completed = subprocess.run(
        [sys.executable, "-m", "apothem", "install", "--harness", "hermes", "--json"],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=300,
        check=False,
    )
    assert completed.returncode == 1, completed.stdout + completed.stderr
    payload = json.loads(completed.stdout)
    assert payload["error"]["code"] == "harness.tool_absent"
    assert not (home / ".hermes").exists()
    assert not (home / "AppData" / "Local" / "hermes").exists()


def test_suite_override_is_set_only_by_conftest() -> None:
    """The suite runs with the override on, and the engine never sets it."""
    assert os.environ.get(tool_presence.INCLUDE_ABSENT_ENV) == "1"
    assert tool_presence.DEFAULT_INCLUDE_ABSENT is False
    source = _REPO / "src" / "apothem"
    for path in source.rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for needle in ("environ[INCLUDE_ABSENT_ENV]", "setdefault(INCLUDE_ABSENT_ENV"):
            assert needle not in text, path
        assert 'environ["APOTHEM_INCLUDE_ABSENT"]' not in text, path


# --- harnesses detect / list -------------------------------------------------


def test_detect_named_absent_exits_one(
    presence_gate: PresenceGate, runner: CliRunner
) -> None:
    result = _invoke(runner, "harnesses", "detect", "--harness", "kiro", "--no-color")
    assert result.exit_code == 1
    assert f"Kiro not found (looked for {_KIRO_SIGNALS})" in result.output


def test_detect_named_present_exits_zero_with_json(
    presence_gate: PresenceGate, runner: CliRunner
) -> None:
    presence_gate.add_executable("kiro-cli")
    result = _invoke(runner, "harnesses", "detect", "--harness", "kiro", "--json")
    assert result.exit_code == 0, result.output
    (entry,) = json.loads(result.output)
    assert entry["name"] == "kiro"
    assert entry["present"] is True
    assert entry["signal"] == "executable"


def test_detect_all_exits_zero_when_any_is_found(
    presence_gate: PresenceGate, runner: CliRunner
) -> None:
    presence_gate.add_executable("qwen")
    result = _invoke(runner, "harnesses", "detect", "--harness", "all", "--json")
    assert result.exit_code == 0, result.output
    assert len(json.loads(result.output)) == len(SUPPORTED_HARNESS_IDS)


def test_detect_all_does_not_count_glm(
    presence_gate: PresenceGate, runner: CliRunner
) -> None:
    """GLM has nothing to detect, so on a bare machine ``all`` finds nothing."""
    result = _invoke(runner, "harnesses", "detect", "--harness", "all", "--json")
    assert result.exit_code == 1, result.output
    named = _invoke(runner, "harnesses", "detect", "--harness", "glm", "--json")
    assert named.exit_code == 0, named.output


def test_detect_exits_zero_under_the_env_override(
    presence_gate: PresenceGate, runner: CliRunner, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(tool_presence.INCLUDE_ABSENT_ENV, "1")
    result = _invoke(runner, "harnesses", "detect", "--harness", "kiro", "--no-color")
    assert result.exit_code == 0
    assert "Kiro not found" in result.output


@pytest.mark.parametrize("name", ["nope", "claude"])
def test_detect_unknown_harness_is_a_usage_error(
    presence_gate: PresenceGate, runner: CliRunner, name: str
) -> None:
    """A name that is not registered exits 64, so a script can tell it from
    a tool that is not found (1)."""
    result = _invoke(runner, "harnesses", "detect", "--harness", name, "--json")
    assert result.exit_code == 64
    assert _error_code(result) == "harness.unknown"
    plain = _invoke(runner, "harnesses", "detect", "--harness", name, "--no-color")
    assert plain.exit_code == 64
    assert "Error:" in plain.output


def test_list_reports_the_tool(presence_gate: PresenceGate, runner: CliRunner) -> None:
    presence_gate.add_config_home(".qwen")
    result = _invoke(runner, "harnesses", "list", "--json")
    assert result.exit_code == 0, result.output
    rows = {row["name"]: row for row in json.loads(result.output)}
    assert rows["qwen-code"]["tool_present"] is True
    assert rows["qwen-code"]["tool_signal"] == "config-home"
    assert rows["codex"]["tool_present"] is False
    assert rows["codex"]["tool_signal"] is None
    plain = _invoke(runner, "harnesses", "list", "--no-color")
    assert "Tool" in plain.output
