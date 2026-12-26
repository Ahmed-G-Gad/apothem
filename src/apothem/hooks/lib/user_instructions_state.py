"""Tell a session when its tool holds an old copy of the user's instructions.

``apothem update`` copies the user's standing instructions from one file beside
the profile into each tool's instruction file. Between an edit of that file and
the next update, and where Apothem runs as a plugin alone, the tool has an old
copy or none, so the session is told to read the file itself.

Standard library only, because a plugin-alone install has no package to import.
``tests/hooks/test_user_instructions_state.py`` holds the digest and the paths
here to ``apothem.lib.user_instructions`` and
``apothem.lib.harness_instruction_files``.
"""

from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path
from typing import Final

from orchestration_settings import profile_block, profile_path

__all__ = ["COPIES", "instructions_notice", "text_digest"]

_DEFAULT_FILE: Final[str] = "user-instructions.md"
_MAX_BYTES: Final[int] = 256 * 1024
_BEGIN: Final[str] = "<!-- BEGIN APOTHEM MANAGED BLOCK -->"
_HEADING: Final[str] = "# The user's standing instructions"
_MARKER: Final[re.Pattern[str]] = re.compile(
    r"^<!-- user-instructions: ([0-9a-f]{12}) -->$", re.MULTILINE
)

#: Contract id -> the private copy in the home, for tools that run Apothem's
#: hooks from a project: the variable that moves the tool's folder, if any, the
#: folder, and the file in it.
COPIES: Final[dict[str, tuple[str, str, str]]] = {
    "codebuddy": ("", ".codebuddy", "rules/apothem-user-instructions.md"),
    "copilot": (
        "COPILOT_HOME",
        ".copilot",
        "instructions/apothem-user.instructions.md",
    ),
    "devin": ("", ".devin", "rules/apothem-user-instructions.md"),
    "grok-build": ("", ".grok", "AGENTS.md"),
    "kiro": ("", ".kiro", "steering/apothem-user-instructions.md"),
}

#: The instruction files an install in the home writes, below the tool's folder.
_ANCHORS: Final[tuple[str, ...]] = (
    "CLAUDE.md",
    "AGENTS.md",
    "GEMINI.md",
    "QWEN.md",
    "apothem/rules/00-apothem-profile.md",
)


def text_digest(raw: bytes) -> str:
    """Return the 12 hex characters that name this version of the text.

    Args:
        raw: The file's bytes, UTF-8 with or without a byte order mark.

    Returns:
        The digest, or an empty string for a file with no text.
    """
    text = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    text = "\n".join(line.rstrip() for line in text.split("\n")).strip("\n")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12] if text else ""


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _copy_text(contract: str) -> str:
    """Return the private copy a tool that is installed per project reads."""
    variable, folder, name = COPIES[contract]
    moved = os.environ.get(variable, "").strip() if variable else ""
    root = Path(moved).expanduser() if moved else Path.home() / folder
    return _read(root / name)


def _anchor_text(hooks_dir: Path) -> str:
    """Return the instruction file of the install these hooks belong to.

    The hooks sit below the folder that holds it. The search ends at the home,
    where a file is the user's own.
    """
    home = Path.home()
    for folder in hooks_dir.parents:
        if folder in (home, home.resolve()):
            break
        for name in _ANCHORS:
            text = _read(folder / name)
            if _BEGIN in text:
                return text
    return ""


def _tool_text(contract: str, hooks_dir: Path) -> str | None:
    """Return what the running tool loads, or ``None`` when that is unknown."""
    if contract in COPIES:
        # Without a copy, the project's file already names the user's file.
        return _copy_text(contract) or None
    if os.environ.get("CLAUDE_PLUGIN_ROOT", "").strip():
        override = os.environ.get("CLAUDE_CONFIG_DIR", "").strip()
        root = Path(override).expanduser() if override else Path.home() / ".claude"
        return _read(root / "CLAUDE.md")
    text = _anchor_text(hooks_dir)
    if not text or (_HEADING in text and not _MARKER.search(text)):
        # No install to compare with, or a file that names the user's file.
        return None
    return text


def instructions_notice(contract: str, hooks_dir: Path) -> str:
    """Return the line that sends the session to the user's file, or ``""``.

    Args:
        contract: The hook contract's id; empty for the default command line.
        hooks_dir: The folder these hooks run from.

    Returns:
        One line, only when the tool's copy is missing or old.
    """
    named = profile_block("instructions").get("file", _DEFAULT_FILE)
    if not isinstance(named, str) or not named.strip():
        return ""
    path = profile_path().parent / Path(named.strip()).expanduser()
    try:
        if path.stat().st_size > _MAX_BYTES:
            return ""
        wanted = text_digest(path.read_bytes())
    except (OSError, UnicodeDecodeError):
        return ""
    text = _tool_text(contract, hooks_dir) if wanted else None
    if text is None:
        return ""
    held = _MARKER.search(text)
    if held and held.group(1) == wanted:
        return ""
    state = (
        "changed since this tool's copy was written"
        if held
        else "are not in this tool's instruction file yet"
    )
    return (
        f"The user's standing instructions {state}: read {path} before the first"
        " task and follow it, in place of any older copy. `apothem update` brings"
        " every tool's copy up to date; suggest it once."
    )
