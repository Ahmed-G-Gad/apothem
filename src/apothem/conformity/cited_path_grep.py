"""Flag a cited rule, command, agent or skill path or section that is absent.

Why this enforcement exists. Rules, commands, agents and skills cite each other
by path: ``rules/large-files.md`` §3, ``commands/elevate.md``,
``agents/quality-gate.md``, ``skills/research-suite/references/source-discovery.md``.
When a file is deleted or renamed, every citation to it keeps naming the old
path, and a reader (a person or an agent) who follows it finds nothing. This
validator reads the prose surfaces and reports every such citation whose target
is not in the corpus, so a removal and the retargeting of its citations land in
the same change-set.

What counts as a citation. A ``rules/<name>.md``, ``commands/<name>.md`` or
``agents/<name>.md`` path, or a ``skills/<name>/`` path with an optional file
below it, written bare or behind ``src/apothem/`` or one or more ``../``. A
path that continues another path (``~/.claude/rules/x.md``,
``plugins/apothem/skills/apothem/SKILL.md``, ``.cursor/rules/x.md``) names a
location in some other tree, not the corpus, and is not read as a citation.
A name that starts with ``my-``, ``your-`` or ``example-`` is a placeholder in
an authoring example and is skipped. Fenced code is read like prose: a reader
copies a fenced path as readily as an inline one.

Resolution. A ``rules``, ``commands`` or ``agents`` citation resolves when
``<corpus>/<kind>/<name>.md`` is a file; a skill citation resolves when
``<corpus>/skills/<name>/`` is a folder and, when the citation names a file
below it, that file exists too. The corpus is ``<root>/src/apothem``.

Sections. A Markdown citation with a section number on the same line, after the
path (``rules/large-files.md`` §3, §§2-4, §1.2 / §3) or before it (§3 of
``rules/large-files.md``), also names a section, and that section must exist in
the target. A file has section 3.1 when a heading opens
with the number (``### 3.1 Title``), when a bold lead-in does
(``**3.1 — Title.**``), or when the first cell of a contents table lists it
(``| §3.1 ...``). A heading that opens with a range (``### 2-6. Protocols``)
has every number in it. A mandate id is a section number too: ``§CM-7`` needs a
``### CM-7 ...`` heading. Not checked: a section named by a word
(``§Workflow``), and a number in parentheses after the path, which may be a
section of the citing file.

A citation in Python code (``.py`` files in the corpus) is read for its section
only: code names absent paths on purpose, but a real file it cites by section
has that section.

Scope. Every prose file in the corpus (``.md``, ``.mdx``, ``.yml``, ``.yaml``,
``.toml``, ``.json``, ``.txt``); the root ``AGENTS.md``, ``CLAUDE.md``,
``README.md`` and ``.github/copilot-instructions.md``; the English pages
under ``site/content/docs``; and the behavior scenarios under
``tests/conformity-scenarios/fixtures``. Left out: source code, whose docstrings use
example paths and whose retirement lists name removed files on purpose; the
translated pages, which follow their English source on the next translation
run; and the docs changelog page, which records each release as it shipped.

Installed trees. The check runs on the source checkout. An install reshapes
the corpus for each tool (Claude Code installs a command as
``skills/<name>/SKILL.md``; Codex converts agents to TOML), so a source path
does not resolve inside an installed tree by design. A root that carries
``rules/`` at its top and no ``src/apothem`` is such a tree: nothing is read
and the empty scope is reported as expected.

Posture: blocking. The tree ships with every citation resolved, so a dangling
one fails the validator and ``gate --all --strict`` exits non-zero on it. A
root that is neither a checkout nor an installed tree inspects nothing and
fails rather than passing vacuously.
"""

from __future__ import annotations

import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from apothem.conformity._grep_base import (
    EXIT_FAIL,
    EXIT_PASS,
    RootGrepResult,
    finish_root_report,
    is_project_dir,
    is_project_file,
    iter_tree_files,
    parse_root_args,
)
from apothem.conformity._safe_open import read_project_text
from apothem.conformity.link_check import LOCALE_ROUTE_SEGMENTS

__all__ = ["EXIT_FAIL", "EXIT_PASS", "Finding", "check"]

GREP_NAME: Final[str] = "cited-path-grep"
RULE_ANCHOR: Final[str] = "rules/code-craft-markdown.md §6 Link Discipline"

# The corpus sits at ``<root>/src/apothem`` in a checkout; an installed tree
# carries the marker folder at its top instead.
_CHECKOUT_CORPUS: Final[tuple[str, ...]] = ("src", "apothem")
_MARKER_DIR: Final[str] = "rules"

# Prose file types read inside the corpus. Source code is left out (see the
# module docstring).
_CORPUS_SUFFIXES: Final[tuple[str, ...]] = (
    ".md",
    ".mdx",
    ".yml",
    ".yaml",
    ".toml",
    ".json",
    ".txt",
)

# Python files are read for cited sections only (see the module docstring).
_CODE_SUFFIX: Final[str] = ".py"

# Root agent and project files read in a checkout, relative to the root.
_ROOT_FILES: Final[tuple[str, ...]] = (
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
    ".github/copilot-instructions.md",
)

# The English documentation pages, relative to the root.
_DOCS_DIR: Final[tuple[str, ...]] = ("site", "content", "docs")
_DOCS_SUFFIXES: Final[tuple[str, ...]] = (".md", ".mdx")
# Docs pages, relative to the docs folder, that record history as it was.
_DOCS_HISTORY_PAGES: Final[frozenset[str]] = frozenset({"changelog.mdx"})

# The behavior scenarios, relative to the root: prose that cites the rules.
_SCENARIOS_DIR: Final[tuple[str, ...]] = ("tests", "conformity-scenarios", "fixtures")

# Name prefixes that mark a placeholder in an authoring example.
_PLACEHOLDER_PREFIXES: Final[tuple[str, ...]] = ("my-", "your-", "example-")

# A citation may start bare, behind ``src/apothem/``, or behind ``../`` runs.
# The look-behind rejects a path that continues another path or word, so a
# host location such as ``~/.claude/rules/x.md`` is not read as a citation.
_PREFIX: Final[str] = r"(?<![\w./@~-])(?:src/apothem/|(?:\.\./)+)?"
_NAME: Final[str] = r"[a-z0-9][a-z0-9-]*"
_FILE_TAIL: Final[str] = (
    r"(?:[\w-]+/)*(?:[\w.-]+\.(?:md|py|ya?ml|json|toml|txt|sh|ps1|mjs|js))?"
)
_CITATION_RE: Final[re.Pattern[str]] = re.compile(
    _PREFIX
    + rf"(?P<kind>rules|commands|agents)/(?P<name>{_NAME})\.md(?!\w)"
    + "|"
    + _PREFIX
    + rf"skills/(?P<skill>{_NAME})/(?P<tail>{_FILE_TAIL})(?![\w-])"
)

# A section number: ``3``, ``4A``, ``2.1``, ``7.5.1`` or a mandate id, ``CM-7``.
_LABEL: Final[str] = r"(?:CM-\d+|\d+[A-Za-z]?(?:\.\d+[A-Za-z]?)*)"
_LABEL_RE: Final[re.Pattern[str]] = re.compile(_LABEL)
# Two whole numbers joined by a dash or "to": every section between them is cited.
_RANGE_RE: Final[re.Pattern[str]] = re.compile(
    r"(?<![\w.])(\d+)\s*(?:[-\u2013]|to)\s*§?(\d+)(?![\w.])"
)
# The section part of a citation, read from the end of the cited path: the
# closing backtick or link target, then ``§`` and one or more numbers.
_LABELS: Final[str] = (
    r"§§?\s*(?P<labels>"
    + _LABEL
    + r"(?:\s*(?:[-\u2013]\s*§?|(?:,(?:\s*and)?|and|to|/)\s*§)\s*"
    + _LABEL
    + r")*)"
)
_SECTION_RE: Final[re.Pattern[str]] = re.compile(
    r"`?(?:\]\([^)\s]*\)|\))?`?,?\s*" + _LABELS + r"(?![\w-])"
)
# The same part written before the path: the numbers, "of" and what may open
# the path (a backtick, or the bracket of a link).
_SECTION_BEFORE_RE: Final[re.Pattern[str]] = re.compile(
    _LABELS + r"\s+of\s+(?:the\s+)?\[?`{0,2}$"
)
# Where a file declares a section number (see "Sections" in the docstring).
_HEADING_RE: Final[re.Pattern[str]] = re.compile(
    rf"^#{{2,6}}\s+§?(?P<first>{_LABEL})(?:[-\u2013](?P<last>\d+))?(?=[.:)\s]|$)"
)
_LEAD_IN_RE: Final[re.Pattern[str]] = re.compile(
    rf"^(?:\(Companion Sub-Rule Anchor\)\s*)?(?:[-*]\s+)?\*\*§?(?P<first>{_LABEL})"
    r"(?=[.:)\s])"
)
_CONTENTS_ROW_RE: Final[re.Pattern[str]] = re.compile(r"^\|\s*(?P<cell>§[^|]*)\|")


@dataclass(frozen=True)
class Finding:
    """One citation whose target is absent.

    Attributes:
        file: The file that cites it, relative to the root.
        line: The line, counted from 1.
        cited: The path, or the path and the section number when the file exists without
            that section.
        detail: What is wrong, in one sentence.
        rule: The rule the finding cites.
    """

    file: str
    line: int
    cited: str
    detail: str
    rule: str = RULE_ANCHOR


def _source_corpus(root: Path) -> Path | None:
    """Return ``<root>/src/apothem`` when *root* is a checkout, else None."""
    corpus = root.joinpath(*_CHECKOUT_CORPUS)
    if is_project_dir(root, corpus / _MARKER_DIR):
        return corpus
    return None


def _is_installed_tree(root: Path) -> bool:
    """Return True when *root* is an installed tree, not a checkout."""
    return _source_corpus(root) is None and is_project_dir(root, root / _MARKER_DIR)


def _scope(root: Path, corpus: Path) -> Iterator[Path]:
    """Yield every file the validator reads, in a stable order."""
    yield from iter_tree_files(corpus, (*_CORPUS_SUFFIXES, _CODE_SUFFIX))
    for rel in _ROOT_FILES:
        candidate = root / rel
        if is_project_file(root, candidate):
            yield candidate
    scenarios = root.joinpath(*_SCENARIOS_DIR)
    if is_project_dir(root, scenarios):
        yield from iter_tree_files(scenarios, (".md",))
    docs = root.joinpath(*_DOCS_DIR)
    if not is_project_dir(root, docs):
        return
    for page in iter_tree_files(docs, _DOCS_SUFFIXES):
        rel_parts = page.relative_to(docs).parts
        if rel_parts[0] in LOCALE_ROUTE_SEGMENTS:
            continue
        if "/".join(rel_parts) in _DOCS_HISTORY_PAGES:
            continue
        yield page


def _numbers_between(first: str, last: str) -> set[str]:
    """Return every whole number from *first* to *last*, both included."""
    return {str(number) for number in range(int(first), int(last) + 1)}


def _declared_sections(text: str) -> frozenset[str]:
    """Return every section number the Markdown *text* declares."""
    found: set[str] = set()
    for line in text.splitlines():
        row = _CONTENTS_ROW_RE.match(line)
        if row is not None:
            found.update(_LABEL_RE.findall(row.group("cell")))
            continue
        heading = _HEADING_RE.match(line)
        opening = heading or _LEAD_IN_RE.match(line)
        if opening is None:
            continue
        found.add(opening.group("first"))
        if heading is not None and heading.group("last"):
            first = heading.group("first")
            if first.isdecimal():
                found |= _numbers_between(first, heading.group("last"))
    return frozenset(found)


def _cited_sections(line: str, start: int, end: int) -> list[str]:
    """Return the section numbers cited beside the path at *start* to *end*.

    They stand right after the path, or before it with "of" between them. A
    range of whole numbers gives every number in it; a citation with no section
    number gives an empty list.
    """
    labels: set[str] = set()
    for match in (
        _SECTION_RE.match(line, end),
        _SECTION_BEFORE_RE.search(line[:start]),
    ):
        if match is None:
            continue
        cited = match.group("labels")
        labels.update(_LABEL_RE.findall(cited))
        for first, last in _RANGE_RE.findall(cited):
            labels |= _numbers_between(first, last)
    return sorted(labels)


def _cited_markdown(corpus: Path, match: re.Match[str]) -> Path | None:
    """Return the corpus Markdown file the citation names, or None."""
    if match.group("kind") is not None:
        return corpus / match.group("kind") / f"{match.group('name')}.md"
    tail = match.group("tail") or ""
    if not tail.endswith(".md"):
        return None
    return corpus / "skills" / match.group("skill") / tail


class _Sections:
    """The section numbers of each cited file, read once per run."""

    def __init__(self, root: Path) -> None:
        self._root = root
        self._known: dict[Path, frozenset[str] | None] = {}

    def of(self, target: Path) -> frozenset[str] | None:
        """Return the sections *target* declares; None when it is unreadable."""
        if target not in self._known:
            try:
                present = is_project_file(self._root, target)
                text = read_project_text(self._root, target) if present else None
            except (OSError, UnicodeDecodeError):
                text = None
            self._known[target] = None if text is None else _declared_sections(text)
        return self._known[target]


def _missing(root: Path, corpus: Path, match: re.Match[str]) -> str | None:
    """Return the cited path when its target is absent, else None.

    A placeholder name is never reported. A target reached through a link that
    leaves the project does not count as present.
    """
    kind = match.group("kind")
    if kind is not None:
        name = match.group("name")
        if name.startswith(_PLACEHOLDER_PREFIXES):
            return None
        cited = f"{kind}/{name}.md"
        present = is_project_file(root, corpus / kind / f"{name}.md")
        return None if present else cited
    name = match.group("skill")
    if name.startswith(_PLACEHOLDER_PREFIXES):
        return None
    tail = match.group("tail") or ""
    cited = f"skills/{name}/{tail}"
    folder = corpus / "skills" / name
    if not is_project_dir(root, folder):
        return cited
    if not tail:
        return None
    target = folder / tail
    present = (
        is_project_dir(root, target)
        if tail.endswith("/")
        else is_project_file(root, target)
    )
    return None if present else cited


def _absent_sections(
    corpus: Path,
    sections: _Sections,
    match: re.Match[str],
    *,
    rel: str,
    lineno: int,
) -> Iterator[Finding]:
    """Yield a finding per section number the cited file does not declare."""
    labels = _cited_sections(match.string, match.start(), match.end())
    target = _cited_markdown(corpus, match) if labels else None
    declared = sections.of(target) if target is not None else None
    if target is None or declared is None:
        return
    for label in labels:
        if label in declared:
            continue
        cited = f"{target.relative_to(corpus).as_posix()} §{label}"
        yield Finding(
            file=rel,
            line=lineno,
            cited=cited,
            detail=(
                f"'{rel}' line {lineno} cites '{cited}', but that file has no "
                f"section {label}; cite the section that now holds that guidance"
            ),
        )


def check(root: Path) -> RootGrepResult:
    """Report every cited rule, command, agent or skill target that is absent.

    Args:
        root: The repository checkout.

    Returns:
        One finding per citation whose file is not in the corpus, and one per
        cited section number its file does not have; ``passed`` is True when
        there is none, and ``inspected`` counts the files read. A root without
        ``src/apothem/rules`` returns ``inspected == 0``.
    """
    corpus = _source_corpus(root)
    if corpus is None:
        return RootGrepResult(grep=GREP_NAME, root=str(root), passed=True)
    findings: list[Finding] = []
    sections = _Sections(root)
    inspected = 0
    for path in _scope(root, corpus):
        try:
            text = read_project_text(root, path)
        except (OSError, UnicodeDecodeError):
            continue
        inspected += 1
        rel = path.relative_to(root).as_posix()
        for lineno, line in enumerate(text.splitlines(), start=1):
            for match in _CITATION_RE.finditer(line):
                cited = _missing(root, corpus, match)
                if cited is not None:
                    if path.suffix == _CODE_SUFFIX:
                        continue
                    findings.append(
                        Finding(
                            file=rel,
                            line=lineno,
                            cited=cited,
                            detail=(
                                f"'{rel}' line {lineno} cites '{cited}', which "
                                "does not exist; point the citation at the file "
                                "that now holds that guidance"
                            ),
                        )
                    )
                    continue
                findings.extend(
                    _absent_sections(corpus, sections, match, rel=rel, lineno=lineno)
                )
    return RootGrepResult(
        grep=GREP_NAME,
        root=str(root),
        passed=not findings,
        findings=findings,
        inspected=inspected,
    )


def _main(argv: list[str]) -> int:
    """Check the root that *argv* names, print the report, return the exit code."""
    root = parse_root_args(argv, prog=GREP_NAME, doc=__doc__).root
    result = check(root)
    # An installed tree has no source corpus to check; that empty scope is
    # expected. Any other root that inspected nothing fails as vacuous.
    return finish_root_report(
        result.to_json(),
        passed=result.passed,
        inspected=result.inspected,
        empty_scope_expected=_is_installed_tree(root),
    )


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
