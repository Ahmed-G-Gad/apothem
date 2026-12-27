"""Report writing, style and format bans that state no default and no reason.

Why this validator exists. Apothem's rules, commands, skills and output styles
serve any project in any field, and fields differ on punctuation, voice,
capitals, citation style, naming case and indentation. An instruction that
fixes one of these for everyone is wrong for some of its readers. It should
follow the project's own convention first and name its own choice as a default,
with the reason. This validator points out a new instruction that does not.

What it reads. The Markdown files under ``rules/``, ``commands/``, ``skills/``
and ``output-styles/`` of ``src/apothem/``. Code fences, inline code and quoted
text are left out, because they show a form rather than ask for it.

What it reports. A sentence that bans or fixes one of a short closed list of
topics (:data:`_TOPICS`): "no em dashes", "never use the passive voice",
"always use APA style", "semicolons are forbidden". The ban word has to sit
right before or right after the topic, so a sentence that only mentions one
stays quiet. A list item or paragraph is not reported when it, or the heading
above it, says "default", gives a reason ("because", "so that"), names an
exception ("unless", "except", "when the user asks") or refers to the
convention that decides ("the project's", "the venue", "house style").

Limits. The word lists are English and short on purpose: a missed instruction
costs a reviewer one look, while a false report teaches people to skip the
list. A ban on security, honesty or a destructive act is never a topic here.

Posture. Advisory: findings are reported and never fail ``gate --all``.

Exit semantics. Exits 0 (advisory); a root without these folders is a
legitimate empty scope.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from apothem.conformity._grep_base import (
    RootGrepResult,
    finish_root_report,
    is_project_dir,
    iter_tree_files,
    parse_root_args,
)
from apothem.conformity._safe_open import read_project_text

GREP_NAME: Final[str] = "field-convention-grep"
RULE_ANCHOR: Final[str] = "rules/host-discovery.md (the project's convention first)"

SCOPE_ROOT: Final[tuple[str, ...]] = ("src", "apothem")
SCOPE_DIRS: Final[tuple[str, ...]] = ("commands", "output-styles", "rules", "skills")

# Matters of style on which fields, venues, languages or projects differ.
_TOPICS: Final[str] = (
    r"(?:em|en)[- ]dash(?:es)?|semicolons?|exclamation (?:marks?|points?)"
    r"|(?:Oxford|serial) commas?|(?:the )?(?:passive|active) voice"
    r"|(?:the )?first person|first-person (?:voice|pronouns?|prose|writing)"
    r"|contractions|emojis?(?! as\b)"
    r"|(?:title|sentence) case|(?:British|American) (?:English|spelling)"
    r"|(?:APA|MLA|IEEE|Chicago|Vancouver|Harvard|AMA) (?:style|format|citations?)"
    r"|IMRaD|(?:snake|kebab) case|snake_case|camelCase|PascalCase"
    r"|(?:tabs?|spaces) for indentation|(?:two|four|2|4)[- ]space indent(?:ation|s)?"
    r"|(?:Google|NumPy|Sphinx)[- ]style docstrings?"
)
_BEFORE: Final[str] = (
    r"(?:no|never|(?:do|must|may|shall) not|don't|always|must|ban|forbid)"
    r"(?: (?:use|uses|write|contain|include|follow|be written in|be in|add|be))?"
    r"(?: (?:any|a|an|the|in))?"
)
_AFTER: Final[str] = (
    r"(?:is|are|must be) (?:always |strictly )?"
    r"(?:banned|forbidden|prohibited|mandatory|required|not allowed|never used)"
)
_FIXED_RE: Final[re.Pattern[str]] = re.compile(
    rf"(?<![\w-])(?:{_BEFORE} (?:{_TOPICS})|(?:{_TOPICS}) {_AFTER})(?![\w-])",
    re.IGNORECASE,
)
_GROUNDED_RE: Final[re.Pattern[str]] = re.compile(
    r"\b(?:by default|defaults?|because|so that|since|unless|except|convention"
    r"|conventions|house style|the project's|the venue|the journal|the field"
    r"|when the (?:user|operator|project|venue)|if the (?:user|operator|project|venue))\b",
    re.IGNORECASE,
)
_FENCE_RE: Final[re.Pattern[str]] = re.compile(r"^\s*(?:```|~~~)")
_QUOTED_RE: Final[re.Pattern[str]] = re.compile(r"`[^`]*`|\"[^\"]*\"|“[^”]*”")
_BLOCK_START_RE: Final[re.Pattern[str]] = re.compile(r"^\s*(?:[-*+]|\d+[.)]|\|)\s?")
_HEADING_RE: Final[re.Pattern[str]] = re.compile(r"^#{1,6}\s")


@dataclass(frozen=True)
class Finding:
    """One instruction that fixes a style without a default or a reason.

    Attributes:
        path: The file, relative to the root.
        line: The line, counted from 1.
        match: The text that matched.
        rule: The rule the finding cites.
    """

    path: str
    line: int
    match: str
    rule: str = RULE_ANCHOR


def _blocks(text: str) -> list[tuple[int, str, str]]:
    """Split *text* into ``(first line, nearest heading, body)`` blocks.

    A block is one list item, table row or paragraph, with the lines that
    continue it. Fenced code and frontmatter fences end a block.
    """
    blocks: list[tuple[int, str, str]] = []
    heading = ""
    start = 0
    body: list[str] = []

    def close() -> None:
        if body:
            blocks.append((start, heading, "\n".join(body)))
            body.clear()

    fenced = False
    for number, line in enumerate(text.splitlines(), start=1):
        if _FENCE_RE.match(line):
            close()
            fenced = not fenced
        elif fenced:
            continue
        elif not line.strip():
            close()
        elif _HEADING_RE.match(line):
            close()
            heading = line
        else:
            if _BLOCK_START_RE.match(line):
                close()
            if not body:
                start = number
            body.append(line)
    close()
    return blocks


def check_text(text: str, rel: str) -> list[Finding]:
    """Return the findings of one Markdown text.

    Args:
        text: The file's content.
        rel: The path shown in findings.

    Returns:
        One finding per instruction, in line order.

    Example:
        >>> [f.match for f in check_text("- No em dashes.\\n", "a.md")]
        ['No em dashes']
        >>> check_text("- By default no em dashes.\\n", "a.md")
        []
    """
    findings: list[Finding] = []
    for start, heading, body in _blocks(text):
        if _GROUNDED_RE.search(body) or _GROUNDED_RE.search(heading):
            continue
        shown = _QUOTED_RE.sub(lambda m: "`" * len(m.group()), body)
        for match in _FIXED_RE.finditer(shown):
            line = start + shown.count("\n", 0, match.start())
            findings.append(Finding(rel, line, match.group()))
    return findings


def check(root: Path) -> RootGrepResult:
    """Sweep the instruction files below ``src/apothem/`` of *root*.

    Args:
        root: The repository root, or another folder to inspect.

    Returns:
        The report; ``inspected`` counts the files read.
    """
    findings: list[Finding] = []
    inspected = 0
    for name in SCOPE_DIRS:
        folder = root.joinpath(*SCOPE_ROOT, name)
        if not is_project_dir(root, folder):
            continue
        for path in iter_tree_files(folder, (".md",)):
            try:
                text = read_project_text(root, path)
            except (OSError, UnicodeDecodeError):
                continue
            inspected += 1
            findings.extend(check_text(text, path.relative_to(root).as_posix()))
    return RootGrepResult(
        grep=GREP_NAME,
        root=str(root),
        passed=not findings,
        advisory=True,
        findings=findings,
        inspected=inspected,
    )


def _main(argv: list[str]) -> int:
    """Check the root that *argv* names, print the report, return the exit code."""
    root = parse_root_args(argv, prog=GREP_NAME, doc=__doc__).root
    result = check(root)
    return finish_root_report(
        result.to_json(),
        passed=result.passed,
        inspected=result.inspected,
        empty_scope_expected=True,
        advisory=True,
    )


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
