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

import ast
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
_END: Final[str] = "<!-- END APOTHEM MANAGED BLOCK -->"
_HEADING: Final[str] = "# The user's standing instructions"
#: The version of a copy, and whether it follows another profile (``--profile``).
_MARKER: Final[re.Pattern[str]] = re.compile(
    r"^<!-- user-instructions: ([0-9a-f]{12})(, from another profile)? -->$",
    re.MULTILINE,
)
#: A quoted YAML string.
_QUOTED: Final[re.Pattern[str]] = re.compile(
    r"""(?:"(?:[^"\\]|\\.)*"|'(?:[^']|'')*')(?=[ \t]*(?:#|$))"""
)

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


def _block(text: str) -> str:
    """Return Apothem's block in *text*; the user's own text around it is not read."""
    return text.partition(_BEGIN)[2].partition(_END)[0]


def _named_file() -> str | None:
    """Return the file the profile names, or ``None`` when that is off or unclear.

    Only the ``file`` key is read, so the rest of the block may have any shape.
    """
    path = profile_path()
    if not path.is_file():
        return _DEFAULT_FILE
    if path.stat().st_size > _MAX_BYTES:
        return None
    text = path.read_text(encoding="utf-8-sig")
    lines = iter(text.splitlines())
    head = next((ln for ln in lines if re.match(rf"{_BLOCK}\s*:", ln)), None)
    if head is None:
        # A quoted key, or a profile on one line, is not read here.
        return None if re.search(rf"['\"{{,]\s*{_BLOCK}\b", text) else _DEFAULT_FILE
    named = (parse_block(head, _BLOCK) or {}).get("file", _DEFAULT_FILE)
    indent = ""
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = indent or line[: len(line) - len(line.lstrip())]
        if not indent or not line.startswith(indent):
            break
        if line.lstrip().startswith("{"):
            return None  # the block's value starts on its own line
        if key := re.match(rf"{indent}(['\"]?)file\1\s*:(.*)$", line):
            named = _string(key.group(2))
            break
    return named.strip() if isinstance(named, str) and named.strip() else None


def _string(value: str) -> str | None:
    """Return the YAML string *value* holds, or ``None`` for null or another shape."""
    value = value.strip()
    if value[:1] in {'"', "'"}:
        found = _QUOTED.match(value)
        if found is None:
            return None
        if value[0] == "'":
            return found.group()[1:-1].replace("''", "'")
        text = ast.literal_eval(found.group())
        return text if isinstance(text, str) else None
    bare = re.split(r"\s#", value, maxsplit=1)[0].rstrip()
    other = bare[:1] in {*"&*!|>{}[],%@`#"} or bare in {"null", "Null", "NULL", "~"}
    return None if other else bare


def _may_be_withheld() -> bool:
    """Say whether the profile limits a section of the text to some tools."""
    try:
        return "only_for" in profile_path().read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return False


def _project_tool_text(contract: str, hooks_dir: Path) -> str | None:
    """Return the text a tool that is installed per project loads.

    Its private copy; without one, an empty string when the project's file does
    not say where the user's file is, and ``None`` when it does or when the text
    may have nothing for this tool.
    """
    variable, folder, name, project_file = COPIES[contract]
    moved = os.environ.get(variable, "").strip() if variable else ""
    root = Path(moved).expanduser() if moved else Path.home() / folder
    text = _block(_read(root / name))
    if _MARKER.search(text):
        return text
    for parent in hooks_dir.parents:
        text = _block(_read(parent / project_file))
        if text:
            return None if _HEADING in text or _may_be_withheld() else ""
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
            text = _block(_read(folder / name))
            if text:
                return text
    return ""


def _tool_text(contract: str, hooks_dir: Path) -> str | None:
    """Return what the running tool loads, or ``None`` when that is unknown."""
    if contract in COPIES:
        return _project_tool_text(contract, hooks_dir)
    if os.environ.get("CLAUDE_PLUGIN_ROOT", "").strip():
        override = os.environ.get("CLAUDE_CONFIG_DIR", "").strip()
        root = Path(override).expanduser() if override else Path.home() / ".claude"
        text = _block(_read(root / "CLAUDE.md"))
    else:
        text = _anchor_text(hooks_dir)
        if not text:
            return None  # no install to compare with
    # A file in a project says only where the user's file is.
    return None if _HEADING in text and not _MARKER.search(text) else text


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
    except (OSError, ValueError, RuntimeError, SyntaxError):
        return ""
    text = _tool_text(contract, hooks_dir) if wanted else None
    if text is None:
        return ""
    held = _MARKER.search(text)
    if held and (held.group(1) == wanted or held.group(2)):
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
