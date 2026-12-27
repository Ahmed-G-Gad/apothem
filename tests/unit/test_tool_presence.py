"""The tool-presence probe: order, env-relocated homes, platforms, misses.

Every test passes its own home, environment, platform and ``which``, so no
real tool on the developer's machine can change an outcome.
"""

from __future__ import annotations

import itertools
import ntpath
import posixpath
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from apothem.lib import tool_presence
from apothem.lib.hermes_home import hermes_home
from apothem.lib.tool_presence import (
    DEFAULT_INCLUDE_ABSENT,
    INCLUDE_ABSENT_ENV,
    env_include_absent,
    expand_path,
    is_truthy,
    normalize_platform,
    presence_table,
    probe,
)


def _which(*names: str) -> Callable[[str], str | None]:
    """Return a ``which`` that finds exactly *names*."""
    return lambda name: f"/fake/bin/{name}" if name in names else None


def _probe(
    harness_id: str,
    home: Path,
    *,
    env: dict[str, str] | None = None,
    platform: str = "linux",
    which: Callable[[str], str | None] | None = None,
) -> tool_presence.ToolPresence:
    """Look for the tool in *home*, by default on Linux and with nothing on ``PATH``."""
    return probe(
        harness_id,
        home=home,
        env=env or {},
        platform=platform,
        which=which or _which(),
    )


def test_executable_wins_over_config_home(tmp_path: Path) -> None:
    (tmp_path / ".kiro").mkdir()
    found = _probe("kiro", tmp_path, which=_which("kiro-cli"))
    assert found.present
    assert found.signal == "executable"
    assert found.looked_for == ("kiro-cli on PATH",)
    assert not found.fallback_only


def test_config_home_found_when_no_executable(tmp_path: Path) -> None:
    (tmp_path / ".qwen").mkdir()
    found = _probe("qwen-code", tmp_path)
    assert found.present
    assert found.signal == "config-home"
    assert found.looked_for == ("qwen on PATH", "~/.qwen")
    # Qwen Code's pin names an executable, so the config folder is no fallback.
    assert not found.fallback_only


def test_clarify_harness_found_by_config_home_is_fallback_only(tmp_path: Path) -> None:
    (tmp_path / ".trae").mkdir()
    found = _probe("trae", tmp_path)
    assert found.present
    assert found.signal == "config-home"
    assert found.fallback_only
    assert found.detail == "~/.trae config folder"


def test_newly_pinned_executables_are_probed_first(tmp_path: Path) -> None:
    """Kimi Code, CodeBuddy, Copilot and Zed name their commands in their pins."""
    for harness_id, name in (
        ("kimi-code", "kimi"),
        ("codebuddy", "cbc"),
        ("github-copilot", "copilot"),
        ("zed", "zeditor"),
    ):
        found = _probe(harness_id, tmp_path, which=_which(name))
        assert found.present, harness_id
        assert found.signal == "executable", harness_id
        assert not found.fallback_only, harness_id


def test_absent_lists_every_probe(tmp_path: Path) -> None:
    found = _probe("grok-build", tmp_path)
    assert not found.present
    assert found.signal is None
    assert found.looked_for == ("grok on PATH", "~/.grok", "~/.cursor")
    assert found.looked_for_text() == "grok on PATH; ~/.grok; ~/.cursor"


def test_not_applicable_is_always_present(tmp_path: Path) -> None:
    found = _probe("glm", tmp_path)
    assert found.present
    assert found.signal == "not-applicable"


def test_file_kind_needs_a_file(tmp_path: Path) -> None:
    (tmp_path / ".gemini" / "settings.json").mkdir(parents=True)
    assert not _probe("gemini-cli", tmp_path).present
    (tmp_path / ".gemini" / "settings.json").rmdir()
    (tmp_path / ".gemini" / "settings.json").write_text("{}", encoding="utf-8")
    assert _probe("gemini-cli", tmp_path).signal == "config-home"


def test_bare_gemini_folder_is_not_a_signal(tmp_path: Path) -> None:
    (tmp_path / ".gemini").mkdir()
    assert not _probe("gemini-cli", tmp_path).present
    assert not _probe("antigravity", tmp_path).present


def test_env_override_replaces_the_default(tmp_path: Path) -> None:
    moved = tmp_path / "elsewhere"
    moved.mkdir()
    (tmp_path / ".cline").mkdir()
    found = _probe("cline", tmp_path, env={"CLINE_DIR": str(moved)})
    assert found.present
    assert found.looked_for[-1] == f"$CLINE_DIR ({moved})"
    # The default folder no longer counts once the variable moves the home.
    gone = _probe("cline", tmp_path, env={"CLINE_DIR": str(tmp_path / "missing")})
    assert not gone.present


def test_blank_env_override_counts_as_unset(tmp_path: Path) -> None:
    (tmp_path / ".dsh").mkdir()
    assert _probe("deepseek-harness", tmp_path, env={"DSH_HOME": "  "}).present


@pytest.mark.parametrize(
    ("platform", "value"),
    [
        ("linux", "$BASE/team"),
        ("darwin", " ${BASE}/team "),
        ("win32", "$BASE/team"),
        ("win32", "%BASE%/team"),
        ("win32", "${base}/team"),
    ],
)
def test_the_hermes_home_expands_variables_as_the_install_does(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, platform: str, value: str
) -> None:
    (tmp_path / "team").mkdir()
    env = {"BASE": str(tmp_path), "HERMES_HOME": value}
    found = _probe("hermes", tmp_path / "home", env=env, platform=platform)
    assert found.present
    assert found.looked_for[-1] == f"$HERMES_HOME ({value})"
    # The install reads the process environment, on the platform it runs on.
    if platform == normalize_platform(sys.platform):
        for name, text in env.items():
            monkeypatch.setenv(name, text)
        assert hermes_home(tmp_path / "home") == tmp_path / "team"


def _posix_expandvars(text: str) -> str:
    """Return what Python's POSIX ``expandvars`` makes of *text*.

    An unclosed ``${`` keeps the rest of the text as written. Python's older
    patch releases go on expanding after it, so that rest is not handed to them.
    """
    cut = text.find("${", text.rfind("}") + 1)
    if cut < 0:
        return posixpath.expandvars(text)
    return posixpath.expandvars(text[:cut]) + text[cut:]


@pytest.mark.parametrize("platform", ["linux", "win32"])
def test_variables_expand_as_python_expands_them(
    monkeypatch: pytest.MonkeyPatch, platform: str
) -> None:
    env = {"TEAM": "found"}
    monkeypatch.setenv("TEAM", "found")
    monkeypatch.delenv("NONE", raising=False)
    python = ntpath.expandvars if platform == "win32" else _posix_expandvars
    pieces = ["$TEAM", "${TEAM}", "%TEAM%", "$NONE", "'", "%", "$", "${", "}", "/a"]
    differ = {
        text: (expanded, python(text))
        for length in range(1, 5)
        for text in map("".join, itertools.product(pieces, repeat=length))
        if (expanded := tool_presence._expand_vars(text, env=env, platform=platform))
        != python(text)
    }
    assert not differ, dict(itertools.islice(differ.items(), 5))


def test_an_unknown_variable_stays_as_written(tmp_path: Path) -> None:
    env = {"HERMES_HOME": "$NO_SUCH_NAME/team"}
    assert not _probe("hermes", tmp_path, env=env).present


def test_other_tools_keep_variables_as_written(tmp_path: Path) -> None:
    (tmp_path / "team").mkdir()
    env = {"BASE": str(tmp_path), "CLINE_DIR": "$BASE/team"}
    assert not _probe("cline", tmp_path, env=env).present


def test_env_override_expands_tilde(tmp_path: Path) -> None:
    (tmp_path / "kimi").mkdir()
    found = _probe("kimi-code", tmp_path, env={"KIMI_CODE_HOME": "~/kimi"})
    assert found.present


def test_codex_home_keeps_a_literal_tilde(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``CODEX_HOME=~/x`` names a folder called ``~`` under the current folder."""
    (tmp_path / "codex-home").mkdir()
    monkeypatch.chdir(tmp_path)
    assert not _probe("codex", tmp_path, env={"CODEX_HOME": "~/codex-home"}).present
    (tmp_path / "~" / "codex-home").mkdir(parents=True)
    assert _probe("codex", tmp_path, env={"CODEX_HOME": "~/codex-home"}).present


def test_xdg_config_home_moves_opencode_and_muse(tmp_path: Path) -> None:
    xdg = tmp_path / "xdg"
    (xdg / "opencode").mkdir(parents=True)
    (xdg / "muse").mkdir(parents=True)
    env = {"XDG_CONFIG_HOME": str(xdg)}
    assert _probe("opencode", tmp_path, env=env).present
    assert _probe("muse-code", tmp_path, env=env).present
    assert not _probe("opencode", tmp_path).present


def test_relative_xdg_config_home_falls_back_to_dot_config(tmp_path: Path) -> None:
    (tmp_path / ".config" / "opencode").mkdir(parents=True)
    found = _probe("opencode", tmp_path, env={"XDG_CONFIG_HOME": "relative/dir"})
    assert found.present


def test_opencode_config_dir_wins_over_xdg(tmp_path: Path) -> None:
    custom = tmp_path / "oc"
    custom.mkdir()
    assert _probe(
        "opencode", tmp_path, env={"OPENCODE_CONFIG_DIR": str(custom)}
    ).present


@pytest.mark.parametrize(
    ("platform", "relative"),
    [
        ("linux", ".config/zed"),
        ("darwin", ".config/zed"),
        ("win32", "AppData/Roaming/Zed"),
    ],
)
def test_per_platform_config_homes(
    tmp_path: Path, platform: str, relative: str
) -> None:
    tmp_path.joinpath(*relative.split("/")).mkdir(parents=True)
    assert _probe("zed", tmp_path, platform=platform).present


def test_windows_path_ignored_on_linux(tmp_path: Path) -> None:
    (tmp_path / "AppData" / "Roaming" / "devin").mkdir(parents=True)
    assert not _probe("windsurf", tmp_path, platform="linux").present
    assert _probe("windsurf", tmp_path, platform="win32").present


def test_appdata_env_value_is_used(tmp_path: Path) -> None:
    roaming = tmp_path / "roam"
    (roaming / "Zed").mkdir(parents=True)
    env = {"APPDATA": str(roaming)}
    assert _probe("zed", tmp_path, env=env, platform="win32").present


def test_os_error_is_a_miss(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / ".hermes").mkdir()

    def _boom(self: Path) -> bool:
        raise PermissionError("denied")

    monkeypatch.setattr(Path, "is_dir", _boom)

    def _which_raises(name: str) -> str | None:
        raise OSError("bad PATH entry")

    found = _probe("hermes", tmp_path, which=_which_raises)
    assert not found.present


def test_default_which_searches_the_given_path(tmp_path: Path) -> None:
    """Without *which*, the probe searches only the ``PATH`` in *env*."""
    found = probe(
        "hermes", home=tmp_path, env={"PATH": str(tmp_path)}, platform="linux"
    )
    assert not found.present


@pytest.mark.parametrize("value", ["1", "true", "TRUE", "yes", "On", " on "])
def test_truthy_values(value: str) -> None:
    assert is_truthy(value)
    assert env_include_absent({INCLUDE_ABSENT_ENV: value})


@pytest.mark.parametrize("value", ["", "0", "false", "no", "off", "2", "enabled"])
def test_falsy_values(value: str) -> None:
    assert not is_truthy(value)
    assert not env_include_absent({INCLUDE_ABSENT_ENV: value})


def test_unset_env_is_gated() -> None:
    assert not env_include_absent({})
    assert DEFAULT_INCLUDE_ABSENT is False


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        ("win32", "win32"),
        ("darwin", "darwin"),
        ("linux", "linux"),
        ("freebsd14", "linux"),
    ],
)
def test_normalize_platform(given: str, expected: str) -> None:
    assert normalize_platform(given) == expected


def test_expand_path_tokens(tmp_path: Path) -> None:
    assert expand_path("~/.kiro", home=tmp_path, env={}) == tmp_path / ".kiro"
    assert (
        expand_path("%LOCALAPPDATA%\\X", home=tmp_path, env={})
        == tmp_path / "AppData" / "Local" / "X"
    )
    with pytest.raises(ValueError, match="known token"):
        expand_path("/etc/x", home=tmp_path, env={})


def test_presence_table_refuses_a_bad_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bad = tmp_path / "harness-presence.yaml"
    bad.write_text("schema_version: 1\nharnesses:\n  zed: {}\n", encoding="utf-8")
    monkeypatch.setattr(tool_presence, "presence_path", lambda: bad)
    presence_table.cache_clear()
    try:
        with pytest.raises(ValueError, match="differ from the registry"):
            presence_table()
    finally:
        presence_table.cache_clear()
