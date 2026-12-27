"""Check the whole ``.apothem/`` workspace tree against the canonical layout.

Why this validator exists. ``rules/canonical-layout.md`` makes
``<project-root>/.apothem/`` the sole structured workspace: every working file
has a defined place, and nothing loose sits beside the defined folders. The
plans validators look only at ``plans/``; this one looks at the rest of the
tree, so a stray file at the workspace root, a loose file in ``goals/`` or a
trace file with the wrong extension is reported before it turns into clutter
that the next session has to sort out.

What it checks. Each top-level entry of ``.apothem/`` is matched against
:data:`TOP_LEVEL`, the layout ``rules/canonical-layout.md`` §8
and ``site/content/docs/reference/directory-tree.mdx`` describe. A folder
with a declared shape has its direct children checked too: ``goals/`` and
``adopted/`` hold folders only (one per goal slug, one per adoption date),
``traces/`` and ``routing/`` hold ``.jsonl`` files and their lock files, and
``handoffs/`` holds ``.md`` files. ``plans/`` is left to
``plan-suite-structure-grep`` and the data stores to their own code.

Posture. Advisory: findings are reported and never fail ``gate --all``. A
project with no ``.apothem/`` folder is a legitimate empty scope.

Exit semantics. Exits 0 (advisory); exits 2 only when the check could not run.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Final

from apothem.conformity._grep_base import finish_root_report, parse_root_args
from apothem.conformity._project_paths import (
    DIR_ENTRY,
    FILE_ENTRY,
    is_project_dir,
    scan_entries,
)

GREP_NAME: Final[str] = "workspace-tree-grep"
RULE_ANCHOR: Final[str] = "rules/canonical-layout.md §8 (sole structured workspace)"

EXIT_PASS: Final[int] = 0
EXIT_FAIL: Final[int] = 2

#: The workspace folder name under the project root.
WORKSPACE: Final[str] = ".apothem"

#: Top-level entries of ``.apothem/``: name -> ``"dir"`` or ``"file"``.
TOP_LEVEL: Final[dict[str, str]] = {
    "plans": DIR_ENTRY,
    "goals": DIR_ENTRY,
    "docs": DIR_ENTRY,
    "adopted": DIR_ENTRY,
    "traces": DIR_ENTRY,
    "handoffs": DIR_ENTRY,
    "routing": DIR_ENTRY,
    "memory": DIR_ENTRY,
    "contexts": DIR_ENTRY,
    "learning": DIR_ENTRY,
    "support": DIR_ENTRY,
    "providers": DIR_ENTRY,
    "backups": DIR_ENTRY,
    "ui-design": DIR_ENTRY,
    "private": DIR_ENTRY,
    "open-items.md": FILE_ENTRY,
    "signals.md": FILE_ENTRY,
    ".keep": FILE_ENTRY,
    ".gitignore": FILE_ENTRY,
}

#: Folders whose direct children must all be folders.
_FOLDERS_ONLY: Final[frozenset[str]] = frozenset({"goals", "adopted"})

#: Folders whose direct children must be files matching a pattern.
_FILE_PATTERNS: Final[dict[str, re.Pattern[str]]] = {
    "traces": re.compile(r"^[a-z0-9][a-z0-9._-]*\.jsonl(?:\.lock)?$"),
    "routing": re.compile(r"^[a-z0-9][a-z0-9._-]*\.jsonl(?:\.lock)?$"),
    "handoffs": re.compile(r"^[a-z0-9][a-z0-9._-]*\.md$"),
}

#: ``adopted/`` children are dated folders.
_DATE: Final[re.Pattern[str]] = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@dataclass(frozen=True)
class Finding:
    """One workspace entry outside the canonical layout.

    Attributes:
        path: The file, relative to the root.
        detail: What is wrong, in one sentence.
        rule: The rule the finding cites.
    """

    path: str
    detail: str
    rule: str = RULE_ANCHOR


@dataclass(frozen=True)
class GrepResult:
    """The result of one workspace sweep.

    Attributes:
        grep: The validator's name.
        root: The folder it inspected.
        files_inspected: How many entries it looked at, folders included. The name is
            the one the other root validators use.
        passed: The verdict.
        findings: One entry per problem.
    """

    grep: str
    root: str
    files_inspected: int
    passed: bool
    findings: list[Finding] = field(default_factory=list)

    def to_json(self) -> str:
        """Return the report as two-space-indented JSON (``advisory: true``)."""
        return json.dumps(
            {
                "grep": self.grep,
                "root": self.root,
                "files_inspected": self.files_inspected,
                "passed": self.passed,
                "findings": [asdict(f) for f in self.findings],
                "advisory": True,
            },
            indent=2,
        )


#: Entry kinds the sweep reads; any other kind counts as absent.
_REAL_KINDS: Final[frozenset[str]] = frozenset({DIR_ENTRY, FILE_ENTRY})


def _kind_label(kind: str) -> str:
    if kind == DIR_ENTRY:
        return "folder"
    if kind == FILE_ENTRY:
        return "file"
    return kind


def _check_children(folder: Path, name: str, rel: str, findings: list[Finding]) -> int:
    """Check the direct children of a shaped folder; return how many were seen."""
    entries = [(p, k) for p, k in scan_entries(folder) if k in _REAL_KINDS]
    for path, kind in entries:
        child = f"{rel}/{path.name}"
        if name in _FOLDERS_ONLY:
            if kind != DIR_ENTRY:
                findings.append(
                    Finding(child, f"{name}/ holds folders only; move this file")
                )
            elif name == "adopted" and not _DATE.match(path.name):
                findings.append(Finding(child, "adopted/ folders are named YYYY-MM-DD"))
        elif name in _FILE_PATTERNS:
            pattern = _FILE_PATTERNS[name]
            if kind != FILE_ENTRY or not pattern.match(path.name):
                findings.append(
                    Finding(
                        child,
                        f"{name}/ holds files named like {pattern.pattern}",
                    )
                )
    return len(entries)


def check(root: Path) -> GrepResult:
    """Sweep ``<root>/.apothem/`` and return the findings.

    Args:
        root: The project root.

    Returns:
        The :class:`GrepResult`; ``files_inspected`` is 0 when the project
        has no workspace folder.

    Example:
        >>> check(Path("/nonexistent")).passed
        True
    """
    workspace = root / WORKSPACE
    findings: list[Finding] = []
    inspected = 0
    if is_project_dir(root, workspace):
        for path, kind in scan_entries(workspace):
            if kind not in _REAL_KINDS:
                # A link, a pipe or an entry the scan skipped counts as
                # missing, as in every other validator: none is followed.
                continue
            inspected += 1
            rel = f"{WORKSPACE}/{path.name}"
            expected = TOP_LEVEL.get(path.name)
            if expected is None:
                findings.append(
                    Finding(
                        rel,
                        "not part of the workspace layout; move it into the "
                        "folder that owns it (see rules/canonical-layout.md §8)",
                    )
                )
                continue
            if kind != expected:
                findings.append(
                    Finding(
                        rel,
                        f"expected a {_kind_label(expected)}, found a "
                        f"{_kind_label(kind)}",
                    )
                )
                continue
            if path.name in _FOLDERS_ONLY or path.name in _FILE_PATTERNS:
                inspected += _check_children(path, path.name, rel, findings)
    return GrepResult(
        grep=GREP_NAME,
        root=str(root),
        files_inspected=inspected,
        passed=not findings,
        findings=findings,
    )


def _main(argv: list[str]) -> int:
    """Check the root that *argv* names, print the report, return the exit code."""
    root = parse_root_args(argv, prog=GREP_NAME, doc=__doc__).root
    result = check(root)
    return finish_root_report(
        result.to_json(),
        passed=result.passed,
        inspected=result.files_inspected,
        empty_scope_expected=True,
        advisory=True,
    )


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
