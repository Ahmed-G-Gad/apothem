"""Verify the repo-root ``.gitattributes`` carries the canonical contract.

Why this validator exists. The supply-chain release contract requires
the repository to ship a ``.gitattributes`` file at its root that pins
line-ending normalization (``* text=auto eol=lf``), declares binary
asset classes (``*.png binary``, ``*.jpg`` or ``*.jpeg`` ``binary``),
and preserves SVG as text for diffability (``*.svg text``). The file MUST
NOT set ``export-ignore``, ``export-subst``, ``filter``, ``ident`` or
``working-tree-encoding``: Claude's plugin directory cannot validate a
repository that leaves files out of archives or rewrites file contents
(https://claude.com/docs/plugins/pre-submission-checklist), and each one
makes an archive or a checkout differ from the committed files. For the same
reason the directory reports every line that sets ``text``, ``eol`` or
``crlf`` without ``eol=lf`` on that same line, so ``eol=crlf`` fails too. A
file that needs CRLF, such as a batch file, is committed with CRLF bytes under
``-text``, which turns conversion off. A missing element, a refused attribute
or an open line ending is a supply-chain drift class that this validator
surfaces at the pre-emission gate.

Detection strategy. Open ``<root>/.gitattributes``; tokenize on lines
(comments and blanks ignored); look for each required pattern via a
permissive whitespace-tolerant regex, and read the attributes after each
line's pattern for the refused names and the line-ending settings. Each
violation produces a finding whose ``drift_class`` field names it. The
validator does NOT attempt to enforce ordering, repetition, or stylistic
consistency.

Exit semantics. Exits 0 (PASS) when every required contract element is
present, no refused attribute is set and every line-ending setting gives LF;
exits 2 (FAIL) on any drift class. The exit-2 convention matches the
conformity-gate orchestrator's ``EXIT_FAIL`` constant.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Final

from apothem.conformity._grep_base import (
    finish_root_report,
    is_project_file,
    parse_root_args,
)
from apothem.conformity._safe_open import read_project_text

GREP_NAME: Final[str] = "gitattributes-presence-grep"
RULE_ANCHOR: Final[str] = "rules/host-discovery-manifests.md §1 (coding standards)"

EXIT_PASS: Final[int] = 0
EXIT_FAIL: Final[int] = 2

GITATTRIBUTES_FILENAME: Final[str] = ".gitattributes"

# Drift class identifiers — surface in findings so the user can
# route each failure to its remediation path without re-parsing prose.
DRIFT_FILE_ABSENT: Final[str] = "file-absent"
DRIFT_MISSING_TEXT_EOL_BASELINE: Final[str] = "missing-text-eol-baseline"
DRIFT_MISSING_BINARY_DECLARATION: Final[str] = "missing-binary-declaration"
DRIFT_REFUSED_ATTRIBUTE: Final[str] = "refused-attribute"
DRIFT_OPEN_LINE_ENDING: Final[str] = "open-line-ending"

# Required-element regexes. Each pattern is whitespace-tolerant so the
# user may freely align columns; none require a specific order.
# ``re.MULTILINE`` lets ``^`` match at line starts so commented-out
# variants (lines beginning with ``#``) are not matched.
_TEXT_EOL_RE: Final[re.Pattern[str]] = re.compile(
    r"^\s*\*\s+text=auto\s+eol=lf\b",
    re.MULTILINE,
)
_PNG_BINARY_RE: Final[re.Pattern[str]] = re.compile(
    r"^\s*\*\.png\s+binary\b",
    re.MULTILINE,
)
# Accept either ``*.jpg`` or ``*.jpeg`` as the JPEG declaration.
_JPG_BINARY_RE: Final[re.Pattern[str]] = re.compile(
    r"^\s*\*\.jpe?g\s+binary\b",
    re.MULTILINE,
)
_SVG_TEXT_RE: Final[re.Pattern[str]] = re.compile(
    r"^\s*\*\.svg\s+text\b",
    re.MULTILINE,
)

# The plugin directory names the first three and refuses any other attribute
# that rewrites file contents, which the last two do.
REFUSED_ATTRIBUTES: Final[tuple[str, ...]] = (
    "export-ignore",
    "export-subst",
    "filter",
    "ident",
    "working-tree-encoding",
)
# The attributes that decide a file's line endings. ``crlf`` is git's older
# name for ``text`` and ``eol``.
_LINE_ENDING_ATTRIBUTES: Final[frozenset[str]] = frozenset({"text", "eol", "crlf"})
# A line's pattern, in quotes when it holds a space, then its attributes.
_LINE_RE: Final[re.Pattern[str]] = re.compile(
    r"""^\s*(?:"(?:[^"\\]|\\.)*"|[^\s"]\S*)(?P<attributes>.*)$"""
)


def _attribute_lines(content: str) -> list[tuple[int, list[str]]]:
    """Return each rule of *content* as its line number and attribute words.

    Returns:
        ``(line number, words)`` pairs in file order, without comments and
        blank lines. A word keeps its ``-`` or ``!`` prefix and its value.
    """
    return [
        (number, match["attributes"].split())
        for number, line in enumerate(content.splitlines(), start=1)
        if not line.lstrip().startswith("#") and (match := _LINE_RE.match(line))
    ]


def _attribute_name(word: str) -> str:
    """Return the attribute *word* sets or unsets, without prefix and value."""
    return word.lstrip("-!").partition("=")[0]


def refused_attributes(content: str) -> list[tuple[int, str]]:
    """Return each refused attribute *content* names, with its line number.

    A line that unsets one counts too, since the directory asks for the name
    itself to stay out of the file.

    Returns:
        ``(line number, attribute name)`` pairs in file order.
    """
    return [
        (number, name)
        for number, words in _attribute_lines(content)
        for name in map(_attribute_name, words)
        if name in REFUSED_ATTRIBUTES
    ]


def open_line_endings(content: str) -> list[tuple[int, str]]:
    """Return each rule that leaves line endings open or sets them to CRLF.

    A rule passes when ``eol=lf`` is its only ``eol`` setting, or when it
    turns conversion off with ``-text`` and sets no ``eol``. ``binary`` is
    git's name for a macro that holds ``-text``, so it passes as well.

    Args:
        content: The text of a ``.gitattributes`` file.

    Returns:
        ``(line number, settings)`` pairs in file order, where *settings* are
        the rule's own line-ending words.
    """
    found: list[tuple[int, str]] = []
    for number, words in _attribute_lines(content):
        settings = [w for w in words if _attribute_name(w) in _LINE_ENDING_ATTRIBUTES]
        eol = {word for word in settings if _attribute_name(word) == "eol"}
        if settings and eol != {"eol=lf"} and settings != ["-text"]:
            found.append((number, " ".join(settings)))
    return found


@dataclass(frozen=True)
class Finding:
    """One missing contract element, refused attribute or open line ending.

    Attributes:
        drift_class: The kind of problem, one of the ``DRIFT_*`` names.
        detail: What is missing, refused or open, in one sentence.
        rule: The contract the finding cites.
    """

    drift_class: str
    detail: str
    rule: str = RULE_ANCHOR


@dataclass(frozen=True)
class GrepResult:
    """The report on one repository's ``.gitattributes``.

    It has its own shape because the shared base has no ``path``.

    Attributes:
        grep: The validator's name.
        root: The repository root that was checked.
        path: The file it looked for.
        passed: The verdict: True exactly when *findings* is empty.
        findings: One entry per problem.
    """

    grep: str
    root: str
    path: str | None
    passed: bool
    findings: list[Finding] = field(default_factory=list)

    def to_json(self) -> str:
        """Return this report as a two-space-indented JSON string.

        Returns:
            The JSON text. Its payload carries ``{grep, root, path, passed, findings}``;
            each finding is flattened through ``dataclasses.asdict``.
        """
        payload = {
            "grep": self.grep,
            "root": self.root,
            "path": self.path,
            "passed": self.passed,
            "findings": [asdict(f) for f in self.findings],
        }
        return json.dumps(payload, indent=2)


def check(root: Path) -> GrepResult:
    """Check ``<root>/.gitattributes`` against the contract.

    Args:
        root: The repository root.

    Returns:
        The report. It passes only when the file exists, holds every required line, sets
        no refused attribute and leaves no line ending open.
    """
    path = root / GITATTRIBUTES_FILENAME
    if not is_project_file(root, path):
        finding = Finding(
            drift_class=DRIFT_FILE_ABSENT,
            detail=(
                f"{GITATTRIBUTES_FILENAME} is absent at repository root "
                f"({path}), or is a link, which git does not read; the "
                "supply-chain contract requires it"
            ),
        )
        return GrepResult(
            grep=GREP_NAME,
            root=str(root),
            path=str(path),
            passed=False,
            findings=[finding],
        )

    try:
        content = read_project_text(root, path)
    except OSError as exc:
        finding = Finding(
            drift_class=DRIFT_FILE_ABSENT,
            detail=f"{GITATTRIBUTES_FILENAME} unreadable at {path}: {exc}",
        )
        return GrepResult(
            grep=GREP_NAME,
            root=str(root),
            path=str(path),
            passed=False,
            findings=[finding],
        )

    findings: list[Finding] = []

    if not _TEXT_EOL_RE.search(content):
        findings.append(
            Finding(
                drift_class=DRIFT_MISSING_TEXT_EOL_BASELINE,
                detail=(
                    "baseline `* text=auto eol=lf` declaration missing; "
                    "line-ending normalization is unpinned"
                ),
            )
        )

    if not _PNG_BINARY_RE.search(content):
        findings.append(
            Finding(
                drift_class=DRIFT_MISSING_BINARY_DECLARATION,
                detail="`*.png binary` declaration missing",
            )
        )

    if not _JPG_BINARY_RE.search(content):
        findings.append(
            Finding(
                drift_class=DRIFT_MISSING_BINARY_DECLARATION,
                detail="`*.jpg binary` (or `*.jpeg binary`) declaration missing",
            )
        )

    if not _SVG_TEXT_RE.search(content):
        findings.append(
            Finding(
                drift_class=DRIFT_MISSING_BINARY_DECLARATION,
                detail=(
                    "`*.svg text` declaration missing; SVG must be kept "
                    "diffable as text rather than treated as binary"
                ),
            )
        )

    findings.extend(
        Finding(
            drift_class=DRIFT_REFUSED_ATTRIBUTE,
            detail=(
                f"line {number} sets `{name}`; Claude's plugin directory "
                "cannot validate a repository that does"
            ),
        )
        for number, name in refused_attributes(content)
    )
    findings.extend(
        Finding(
            drift_class=DRIFT_OPEN_LINE_ENDING,
            detail=(
                f"line {number} sets `{settings}` without `eol=lf`, so an "
                "installed file could differ from the one Claude's plugin "
                "directory validated; add `eol=lf` to that line, or for a file "
                "that needs CRLF use `-text` and commit it with CRLF"
            ),
        )
        for number, settings in open_line_endings(content)
    )

    return GrepResult(
        grep=GREP_NAME,
        root=str(root),
        path=str(path),
        passed=not findings,
        findings=findings,
    )


def _main(argv: list[str]) -> int:
    """Check the root *argv* names, print the report, return the exit code."""
    root = parse_root_args(argv, prog=GREP_NAME, doc=__doc__).root
    result = check(root)
    return finish_root_report(
        result.to_json(),
        passed=result.passed,
        inspected=int(is_project_file(root, root / GITATTRIBUTES_FILENAME)),
    )


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
