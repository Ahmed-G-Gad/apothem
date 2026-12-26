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

from orchestration_settings import parse_block, profile_path

__all__ = ["COPIES", "instructions_notice", "text_digest"]

_DEFAULT_FILE: Final[str] = "user-instructions.md"
_MAX_BYTES: Final[int] = 256 * 1024
_BLOCK: Final[str] = "instructions"
_BEGIN: Final[str] = "<!-- BEGIN APOTHEM MANAGED BLOCK -->"
_HEADING: Final[str] = "# The user's standing instructions"
_MARKER: Final[re.Pattern[str]] = re.compile(
    r"^<!-- user-instructions: ([0-9a-f]{12}) -->$", re.MULTILINE
)
#: The file a written copy says it came from, below the home.
_SOURCE: Final[re.Pattern[str]] = re.compile(r"offer to add it to `~/([^`\n]+)`")

#: Contract id -> where a tool that runs Apothem's hooks from a project has the
#: text: the variable that moves the tool's folder in the home, if any, that
#: folder, the private copy in it, and the project's own instruction file.
COPIES: Final[dict[str, tuple[str, str, str, str]]] = {
    "codebuddy": (
        "",
        ".codebuddy",
        "rules/apothem-user-instructions.md",
        ".codebuddy/rules/apothem-rules.md",
    ),
    "copilot": (
        "COPILOT_HOME",
        ".copilot",
        "copilot-instructions.md",
        ".github/copilot-instructions.md",
    ),
    "devin": (
        "",
        ".devin",
        "rules/apothem-user-instructions.md",
        ".devin/rules/apothem-rules.md",
    ),
    "grok-build": ("", ".grok", "AGENTS.md", ".cursor/rules/apothem-rules.mdc"),
    "kiro": (
        "",
        ".kiro",
        "steering/apothem-user-instructions.md",
        ".kiro/steering/apothem-rules.md",
    ),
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
    lines = (line if line.strip() else "" for line in text.split("\n"))
    text = "\n".join(lines).strip("\n")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12] if text else ""


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _named_file() -> str | None:
    """Return the file the profile names, or ``None`` when that is off or unclear.

    Only the ``file`` key is read, so the rest of the block may have any shape.
    """
    path = profile_path()
    if not path.is_file():
        return _DEFAULT_FILE
    if path.stat().st_size > _MAX_BYTES:
        return None
    lines = iter(path.read_text(encoding="utf-8-sig").splitlines())
    head = next((ln for ln in lines if re.match(rf"{_BLOCK}\s*:", ln)), None)
    if head is None:
        return _DEFAULT_FILE
    values = parse_block(head, _BLOCK) or {}
    indent = ""
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = indent or line[: len(line) - len(line.lstrip())]
        if not indent or not line.startswith(indent):
            break
        if key := re.match(rf"{indent}(['\"]?)file\1\s*:(.*)$", line):
            values = parse_block(f"{_BLOCK}:\n  file:{key.group(2)}", _BLOCK) or {}
            break
    named = values.get("file", _DEFAULT_FILE)
    return named.strip() if isinstance(named, str) and named.strip() else None


def _project_tool_text(contract: str, hooks_dir: Path) -> str | None:
    """Return the text a tool that is installed per project loads.

    Its private copy; without one, an empty string when the project's file does
    not say where the user's file is, and ``None`` when it does.
    """
    variable, folder, name, project_file = COPIES[contract]
    moved = os.environ.get(variable, "").strip() if variable else ""
    root = Path(moved).expanduser() if moved else Path.home() / folder
    text = _read(root / name)
    if _MARKER.search(text):
        return text
    for parent in hooks_dir.parents:
        text = _read(parent / project_file)
        if text:
            return None if _HEADING in text else ""
    return None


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
        return _project_tool_text(contract, hooks_dir)
    if os.environ.get("CLAUDE_PLUGIN_ROOT", "").strip():
        override = os.environ.get("CLAUDE_CONFIG_DIR", "").strip()
        root = Path(override).expanduser() if override else Path.home() / ".claude"
        return _read(root / "CLAUDE.md")
    text = _anchor_text(hooks_dir)
    if not text or (_HEADING in text and not _MARKER.search(text)):
        # No install to compare with, or a file that names the user's file.
        return None
    return text


def _from_another_file(text: str, path: Path) -> bool:
    """Return True when *text* was copied from a file that is not *path*.

    So it is after an install with another profile (``--profile``): its copy
    follows that profile's file, not this one. A file that is gone was moved.
    """
    home = Path.home()
    named = _SOURCE.search(text)
    if named is None:
        return path.is_relative_to(home)
    other = home / named.group(1)
    return other.is_file() and not other.samefile(path)


def instructions_notice(contract: str, hooks_dir: Path) -> str:
    """Return the line that sends the session to the user's file, or ``""``.

    Args:
        contract: The hook contract's id; empty for the default command line.
        hooks_dir: The folder these hooks run from.

    Returns:
        One line, only when the tool's copy is missing or old.
    """
    try:
        named = _named_file()
        if named is None:
            return ""
        path = profile_path().parent / Path(named).expanduser()
        if not path.is_file() or path.stat().st_size > _MAX_BYTES:
            return ""
        wanted = text_digest(path.read_bytes())
    except (OSError, ValueError, RuntimeError):
        return ""
    text = _tool_text(contract, hooks_dir) if wanted else None
    if text is None:
        return ""
    held = _MARKER.search(text)
    if held and (held.group(1) == wanted or _from_another_file(text, path)):
        return ""
    state = (
        "changed since this tool's copy was written"
        if held
        else "are not in this tool's instruction file yet"
    )
    return (
        f"The user's standing instructions {state}: read {path} before the first"
        " task and follow it, in place of any older copy. `apothem profile"
        " instructions` names the command that updates each tool; suggest it once."
    )
