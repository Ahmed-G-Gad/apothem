"""Install, update and uninstall leave a user's files next to Apothem's alone.

A user can have files in folders whose names are close to those an install
writes, such as ``~/.claude/commands`` or ``~/.codex/rules``. Each test puts a
file at such paths, runs the adapter's install, update and uninstall, and checks
that every file is still there, byte for byte.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from apothem.lib.harness_registry import get_harness_entry, load_adapter_class

#: By public id, the install root and, relative to it, paths that no install
#: writes but whose names are close to one that does.
_NEAR_PATHS: dict[str, tuple[str, tuple[str, ...]]] = {
    "claude-code": (
        "~/.claude",
        (
            "src",
            "conformity",
            "schemas",
            "hooks",
            "config",
            "scripts",
            "tools",
            "lib",
            "templates",
            "docs",
            "tests",
            "packaging",
            "mcp",
            "examples",
            "assets",
            "site",
            "public",
            "commands",
            "statuslines/__init__.py",
            "rules/AGENTS.md",
            "skills/AGENTS.md",
            "agents/AGENTS.md",
            "statuslines/AGENTS.md",
            "output-styles/AGENTS.md",
        ),
    ),
    "codex": (
        "~/.codex",
        (
            "../.config/apothem/hooks",
            "../.agents/skills/AGENTS.md",
            "rules",
            "commands",
        ),
    ),
    "gemini-cli": (
        "project",
        (
            "skills/AGENTS.md",
            ".gemini/apothem/templates",
            ".gemini/apothem/hooks",
            ".gemini/apothem/rules",
        ),
    ),
    "opencode": ("~/.config/opencode", ("apothem/templates", "apothem/hooks")),
    "qwen-code": (
        "~/.qwen",
        ("skills/AGENTS.md", "apothem/templates", "apothem/hooks"),
    ),
    "hermes": (
        "~/.hermes",
        (
            "cli-config.yaml",
            "profile.yaml",
            "apothem/templates",
            "apothem/hooks",
            "apothem/skills",
            "apothem/agents",
        ),
    ),
    "open-claw": (
        "~/.openclaw",
        (
            "../.open-claw/config.yaml",
            "apothem/templates",
            "apothem/hooks",
            "apothem/skills",
            "apothem/agents",
        ),
    ),
    "antigravity": ("~/.gemini", ("antigravity",)),
    "kimi-code": (
        "project",
        (
            ".kimi-code/apothem/skills/AGENTS.md",
            ".kimi-code/apothem/templates",
            ".kimi-code/apothem/hooks",
            ".kimi-code/apothem/rules",
            ".kimi-code/apothem/skills",
            ".kimi-code/apothem/agents",
        ),
    ),
}

_FILE_SUFFIXES = (".py", ".md", ".yaml")


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return an empty home, with each tool's own folder variable unset or in it."""
    folder = tmp_path / "home"
    folder.mkdir()
    monkeypatch.setenv("HOME", str(folder))
    monkeypatch.setenv("USERPROFILE", str(folder))
    for name in ("CODEX_HOME", "XDG_CONFIG_HOME", "OPENCODE_CONFIG_DIR"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("HERMES_HOME", str(folder / ".hermes"))
    return folder


def _plant(root: Path, entries: tuple[str, ...]) -> dict[Path, bytes]:
    """Put a user's file at or inside each of those entries; return what was written."""
    planted: dict[Path, bytes] = {}
    for entry in entries:
        target = root / entry
        if not target.name.endswith(_FILE_SUFFIXES):
            target = target / "mine.txt"
        target.parent.mkdir(parents=True, exist_ok=True)
        body = f"a user's own file at {entry}\n".encode()
        target.write_bytes(body)
        planted[target] = body
    return planted


@pytest.mark.parametrize("public_id", sorted(_NEAR_PATHS))
def test_a_users_files_survive_every_action(
    public_id: str, home: Path, tmp_path: Path
) -> None:
    project = tmp_path / "project"
    project.mkdir()
    base, entries = _NEAR_PATHS[public_id]
    scoped = base == "project"
    root = project if scoped else home / base.removeprefix("~/")
    planted = _plant(root, entries)
    adapter = load_adapter_class(get_harness_entry(public_id))()
    where = {"project": project} if scoped else {}

    for action in ("install", "update", "uninstall"):
        settings = () if action == "uninstall" else ({},)
        getattr(adapter, action)(*settings, **where)
        for path, body in planted.items():
            assert path.read_bytes() == body, f"{action} changed {path}"
