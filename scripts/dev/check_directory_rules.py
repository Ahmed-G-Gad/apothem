"""Check a plugin folder against the rules of Claude's plugin directory.

``claude plugin validate`` checks that a plugin loads. It does not run the
directory's own validation, which works only on its website, on pushed commits and
with an account. This script applies the rules that validation has for a verified
organization to a folder on disk, so a change that would break the listing fails
here first: the number, kind, name and size of the files, what a hook may run, and
text that reads as a dangerous command.

It also holds :data:`ACCEPTED_TOOLS`, the tools the skills may use without asking.
The directory lets a verified organization grant any tool. The list keeps a new
grant from landing unseen, because the README tells people what is granted.

The rules come from https://claude.com/docs/plugins/pre-submission-checklist,
https://code.claude.com/docs/en/plugins/publish and the findings the directory's
validation prints, as read on 2026-12-28. The website stays the authority: it can
hold a rule this script does not know.

Usage::

    python scripts/dev/check_directory_rules.py plugins/claude-directory

Exit codes: ``0`` no finding, ``1`` findings, ``2`` not a plugin folder.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Final

#: One file that is not an image.
MAX_TEXT_FILE_BYTES: Final[int] = 256 * 1024
MAX_FILES: Final[int] = 512
MIN_README_WORDS: Final[int] = 40

#: The kinds of file this check lets through. The directory takes a few more
#: (plain text, SVG, other images); add one here when the plugin needs it.
TEXT_SUFFIXES: Final[frozenset[str]] = frozenset(
    {".md", ".json", ".yaml", ".sh", ".py"}
)
#: Programs, checked as the hook that starts them.
PROGRAM_SUFFIXES: Final[frozenset[str]] = frozenset({".sh", ".py"})
IMAGE_SUFFIXES: Final[frozenset[str]] = frozenset({".png"})
_PNG_MAGIC: Final[bytes] = b"\x89PNG\r\n\x1a\n"

#: Names an agent or a package manager gives a meaning to.
REFUSED_NAMES: Final[frozenset[str]] = frozenset(
    {
        "agents.md",
        "claude.md",
        "claude.local.md",
        "monitors.json",
        "package.json",
        "package-lock.json",
        "settings.json",
    }
)
REFUSED_FOLDERS: Final[frozenset[str]] = frozenset(
    {".claude", "egress", "node_modules", "requirements"}
)

ACCEPTED_TOOLS: Final[frozenset[str]] = frozenset(
    {
        "Agent",
        "Bash(git diff *)",
        "Bash(git log *)",
        "Bash(git show *)",
        "Bash(git status *)",
        "Glob",
        "Grep",
        "Read",
        "TaskCreate",
        "TaskGet",
        "TaskList",
        "TaskUpdate",
        "TodoWrite",
        "WebSearch",
    }
)

MANIFEST_KEYS: Final[frozenset[str]] = frozenset(
    {
        "name",
        "displayName",
        "version",
        "description",
        "author",
        "homepage",
        "repository",
        "license",
        "keywords",
        "icon",
        "documentationUrl",
        "supportUrl",
        "privacyPolicyUrl",
        "termsOfServiceUrl",
        "skills",
        "agents",
        "commands",
    }
)
SKILL_KEYS: Final[frozenset[str]] = frozenset(
    {
        "name",
        "description",
        "when_to_use",
        "argument-hint",
        "allowed-tools",
        "disable-model-invocation",
        "user-invocable",
        "model",
        "effort",
        "context",
        "agent",
        "license",
    }
)
AGENT_KEYS: Final[frozenset[str]] = frozenset(
    {
        "name",
        "description",
        "tools",
        "disallowedTools",
        "maxTurns",
        "model",
        "effort",
        "color",
    }
)

_KEY_LINE = re.compile(r"^([A-Za-z_-]+): (\S.*)$")
_FENCE = re.compile(r"^(`{3,}|~{3,}).*?^\1\s*$", re.MULTILINE | re.DOTALL)
_KEBAB = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?")

#: The word before a code mark or a quoted variable. The directory reads it as the
#: shell command and counts that as running a download, also in a sentence.
_EVAL_COMMAND = re.compile(r"\beval\s*(?:`|\"?\$)|[`(/;|&]\s*eval\s*[\":(]")

#: Text the directory reads as a program, a grant or a leaked key, wherever it
#: stands. PowerShell's ``Invoke-Expression`` counts as running a download, also in
#: a sentence about it. ``npm`` right before a code span counts as npm with a
#: computed command, which could read a stored credential.
_REFUSED_TEXT: Final[tuple[tuple[str, re.Pattern[str]], ...]] = (
    ("a shell line Claude Code runs on load", re.compile(r"!`")),
    ("an attached hidden file", re.compile(r"(?<![\w`])@\.\w")),
    (
        "a download piped to an interpreter",
        re.compile(r"\b(?:curl|wget|iwr|irm)\b[^\n]*\|\s*(?:ba|z)?(?:sh|iex|python)"),
    ),
    ("`eval` as a command", _EVAL_COMMAND),
    (
        "PowerShell's `Invoke-Expression`",
        re.compile(r"\b(?:Invoke-Expression|iex)\b", re.IGNORECASE),
    ),
    ("npm with a computed command", re.compile(r"(?<![\w`/@.-])npm (?:`|\$\()")),
    (
        "a package runner without an exact version",
        re.compile(r"\b(?:npx|bunx|uvx|pipx run|uv run|pnpm dlx|yarn dlx)\s"),
    ),
    (
        "a change of package source",
        re.compile(r"\b(?:npm|pip|yarn|pnpm) config set\b|--(?:registry|index-url)\b"),
    ),
    (
        "a credential from the environment",
        re.compile(r"\$\{?[A-Z][A-Z0-9_]*(?:TOKEN|SECRET|API_KEY|PASSWORD)\b"),
    ),
)
#: Refused only in a file that also holds a web address, which could receive the
#: credential: a key read from the environment, or "pass" with a plus sign after it.
_REFUSED_BESIDE_ADDRESS: Final[tuple[tuple[str, re.Pattern[str]], ...]] = (
    (
        "a credential for a web address in this file",
        re.compile(r"environ\[\"[A-Z_]*(?:KEY|TOKEN|SECRET|PASSWORD)\"\]|\bpass \+ "),
    ),
)


#: A hook's command: one script of this plugin, named in full.
_HOOK_COMMAND = re.compile(r'bash "\$\{CLAUDE_PLUGIN_ROOT\}/(hooks/[a-z-]+\.sh)"')

#: What the directory cannot follow in a hook's shell script, or refuses there.
_REFUSED_IN_SCRIPT: Final[tuple[tuple[str, re.Pattern[str]], ...]] = (
    (
        "a variable other than CLAUDE_PLUGIN_ROOT",
        re.compile(r"\$(?!\{CLAUDE_PLUGIN_ROOT\})"),
    ),
    ("a command substitution", re.compile(r"`")),
    ("a here-document", re.compile(r"<<")),
    ("a wildcard, a brace pattern or a home path", re.compile(r"[*?\[{~](?!CLAUDE_)")),
    (
        "a package manager or runner",
        re.compile(r"\b(?:npx|npm|bunx?|uvx?|pipx?|pnpm|yarn|brew|apt|curl|wget)\b"),
    ),
)

#: What the directory refuses in a hook's program. It takes a variable whose name
#: is not written out for a credential. It refuses a file that holds a call that
#: decodes data and one that runs text, and it does not say what it counts as either,
#: so a program here holds no decoding call at all.
_REFUSED_IN_PROGRAM: Final[tuple[tuple[str, re.Pattern[str]], ...]] = (
    ("a hook that grants a permission", re.compile(r"""["'](?:allow|approve)["']""")),
    ("`eval` as a command", _EVAL_COMMAND),
    (
        "an environment variable named at run time",
        re.compile(r"""(?:environ(?:\.get\(|\[)|getenv\()(?!\s*["'])"""),
    ),
    (
        "a call that decodes data",
        re.compile(
            r"(?:decode|fromhex|unhexlify|decompress|translate|maketrans|unquote)\("
        ),
    ),
)


def _frontmatter(text: str) -> tuple[dict[str, str] | None, str]:
    """Return the plain ``key: value`` lines at the top of *text*, and the rest.

    The first item is ``None`` when the block is missing or holds anything but
    such lines.
    """
    lines = text.split("\n")
    if lines[0] != "---" or "---" not in lines[1:]:
        return None, text
    end = lines.index("---", 1)
    fields: dict[str, str] = {}
    for line in lines[1:end]:
        match = _KEY_LINE.match(line)
        if match is None or match.group(1) in fields:
            return None, "\n".join(lines[end + 1 :])
        fields[match.group(1)] = match.group(2)
    return fields, "\n".join(lines[end + 1 :])


def _check_component(rel: str, text: str) -> Iterator[str]:
    """Check the frontmatter of one skill or agent."""
    skill = rel.endswith("/SKILL.md")
    fields, _ = _frontmatter(text)
    if fields is None:
        yield f"{rel}: the frontmatter is not plain `key: value` lines"
        return
    for key in sorted(set(fields) - (SKILL_KEYS if skill else AGENT_KEYS)):
        yield f"{rel}: the directory does not take the frontmatter key {key!r}"
    if "description" not in fields:
        yield f"{rel}: no description"
    values = "".join(fields.values())
    if values.count("[") + values.count("{") > 32:
        yield f"{rel}: more than 32 brackets in the frontmatter"
    granted = fields.get("allowed-tools", "").strip("\"'")
    extra = {tool.strip() for tool in granted.split(",")} - ACCEPTED_TOOLS - {""}
    if extra:
        yield f"{rel}: allowed-tools pre-approves {', '.join(sorted(extra))}"


def _check_file(root: Path, path: Path) -> Iterator[str]:
    """Check one file's kind, name, size and text."""
    rel = path.relative_to(root).as_posix()
    if path.is_symlink():
        yield f"{rel}: a symbolic link"
        return
    if path.name.lower() in REFUSED_NAMES:
        yield f"{rel}: the directory refuses a file of this name"
    folders = set(path.relative_to(root).parts[:-1])
    for folder in sorted(folders & REFUSED_FOLDERS):
        yield f"{rel}: the directory refuses a file in a {folder}/ folder"
    data = path.read_bytes()
    if path.suffix in IMAGE_SUFFIXES:
        if not data.startswith(_PNG_MAGIC):
            yield f"{rel}: not a PNG image"
        return
    if path.suffix not in TEXT_SUFFIXES:
        yield f"{rel}: not a kind of file this plugin holds"
        return
    if len(data) >= MAX_TEXT_FILE_BYTES:
        yield f"{rel}: {len(data)} bytes; the limit is {MAX_TEXT_FILE_BYTES}"
    if data.startswith(b"#!") and path.suffix not in PROGRAM_SUFFIXES:
        yield f"{rel}: starts with #!"
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        yield f"{rel}: not UTF-8 text"
        return
    if "\0" in text:
        yield f"{rel}: holds a NUL byte"
    if path.suffix in PROGRAM_SUFFIXES:
        yield from _check_program(rel, text)
        return
    yield from _check_text(rel, text, _REFUSED_TEXT)
    if "https://" in text:
        yield from _check_text(rel, text, _REFUSED_BESIDE_ADDRESS)
    if path.name == "SKILL.md" or rel.startswith("agents/"):
        yield from _check_component(rel, text)


def _check_text(
    rel: str, text: str, refused: tuple[tuple[str, re.Pattern[str]], ...]
) -> Iterator[str]:
    """Name the first line of *text* that each pattern of *refused* matches."""
    for what, pattern in refused:
        match = pattern.search(text)
        if match is not None:
            line = text.count("\n", 0, match.start()) + 1
            yield f"{rel}:{line}: reads as {what}"


def _check_program(rel: str, text: str) -> Iterator[str]:
    """Check one hook program. Comments in a shell script are not read."""
    if not rel.startswith("hooks/"):
        yield f"{rel}: only the hooks/ folder holds programs"
    yield from _check_text(rel, text, _REFUSED_IN_PROGRAM)
    if not rel.endswith(".sh"):
        return
    for number, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("#"):
            continue
        for what, pattern in _REFUSED_IN_SCRIPT:
            if pattern.search(line):
                yield f"{rel}:{number}: {what}"


def _check_hooks(root: Path) -> Iterator[str]:
    """Check that each hook runs one script of this plugin, and that it is there."""
    config = root / "hooks" / "hooks.json"
    if not config.is_file():
        return
    events = json.loads(config.read_text(encoding="utf-8"))["hooks"]
    named = set()
    for event, groups in events.items():
        for hook in (hook for group in groups for hook in group["hooks"]):
            match = _HOOK_COMMAND.fullmatch(str(hook.get("command", "")))
            if hook.get("type") != "command" or match is None:
                yield f"hooks.json: {event} runs more than one script of this plugin"
                continue
            named.add(match.group(1))
            if not (root / match.group(1)).is_file():
                yield f"hooks.json: {event} runs {match.group(1)}, which is missing"
    for script in sorted((root / "hooks").glob("*.sh")):
        if f"hooks/{script.name}" not in named:
            yield f"hooks/{script.name}: no hook runs it"


def _check_manifest(root: Path) -> Iterator[str]:
    """Check ``plugin.json``, the icon it names, the license and the README."""
    manifest = json.loads(
        (root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    for key in sorted(set(manifest) - MANIFEST_KEYS):
        yield f"plugin.json: the directory does not take the key {key!r}"
    for key in ("name", "version", "description", "author", "license"):
        if not manifest.get(key):
            yield f"plugin.json: no {key}"
    if not _KEBAB.fullmatch(str(manifest.get("name", ""))):
        yield "plugin.json: name must be kebab-case, 64 characters at most"
    icon = manifest.get("icon")
    if icon != "./.claude-plugin/icon.png":
        yield "plugin.json: icon must be ./.claude-plugin/icon.png"
    elif not (root / icon).is_file():
        yield "plugin.json: the icon file is missing"
    readme = root / "README.md"
    prose = (
        _FENCE.sub("", readme.read_text(encoding="utf-8")) if readme.is_file() else ""
    )
    if len(prose.split()) < MIN_README_WORDS:
        yield f"README.md: under {MIN_README_WORDS} words outside code blocks"


def check(root: Path) -> list[str]:
    """Return one line per rule *root* breaks.

    Args:
        root: The folder that holds ``.claude-plugin/plugin.json``.

    Returns:
        The findings, sorted by file; empty when the folder passes.
    """
    files = sorted(path for path in root.rglob("*") if not path.is_dir())
    findings = [finding for path in files for finding in _check_file(root, path)]
    findings += _check_hooks(root)
    findings += _check_manifest(root)
    if len(files) > MAX_FILES:
        findings.append(f"{len(files)} files; the limit is {MAX_FILES}")
    return findings


def main(argv: list[str] | None = None) -> int:
    """Check the folder named on the command line and print the findings.

    Args:
        argv: Argument vector, or ``None`` to read ``sys.argv``.

    Returns:
        The exit code the module docstring lists.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plugin", type=Path, help="the plugin's folder")
    root = parser.parse_args(argv).plugin
    if not (root / ".claude-plugin" / "plugin.json").is_file():
        print(f"error: {root} holds no .claude-plugin/plugin.json", file=sys.stderr)
        return 2
    findings = check(root)
    for finding in findings:
        print(finding)
    if findings:
        return 1
    count = sum(1 for path in root.rglob("*") if path.is_file())
    print(f"{root.as_posix()}: no finding; {count} of {MAX_FILES} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
