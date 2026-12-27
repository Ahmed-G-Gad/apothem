"""Verify the canonical Plans Discipline language reaches every required surface.

Why this validator exists. An agent may read only one of the project's
instruction files, so each of these four MUST carry the Plans Discipline
directive:

* ``AGENTS.md`` — the canonical project instruction surface.
* ``CLAUDE.md`` — the Claude Code mirror.
* ``src/apothem/output-styles/baseline.md`` — the tone the other styles build on.
* ``.github/copilot-instructions.md`` — the Copilot-side mirror.

Each surface MUST contain either (a) the byte-exact fixture sentence
at ``tests/fixtures/plans-discipline.txt``, or (b) a semantic-paraphrase
that covers the canonical token set with sufficient density. The
two-mode admission honors the multi-surface-coherence comparator's
semantic-equivalence-token approach: byte-exact reproduction is
strongest, paraphrase with token coverage is acceptable.

Detection strategy. The validator walks the four surfaces from
``--root`` (the repository root). Per surface, it first probes for
byte-exact fixture presence; on miss, it computes a token-coverage
score against the canonical token set. A coverage of ``COVERAGE_FLOOR``
(0.6) admits the surface; below the floor is a finding.

Exit semantics. Exits 0 when every surface passes; exits 2 on any
finding. The exit-2 convention matches the conformity-gate
orchestrator's EXIT_FAIL constant.
"""

from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Final

from apothem.conformity._grep_base import (
    finish_root_report,
    parse_root_args,
    project_file_target,
)
from apothem.conformity._safe_open import (
    REFUSED_OR_GONE,
    read_project_text,
)

GREP_NAME: Final[str] = "plans-discipline-language-grep"
RULE_ANCHOR: Final[str] = "CLAUDE.md Plans Discipline (multi-surface language)"

EXIT_PASS: Final[int] = 0
EXIT_FAIL: Final[int] = 2

# Surfaces that MUST carry the Plans Discipline directive. Paths are
# relative to the repository root supplied at invocation.
REQUIRED_SURFACES: Final[tuple[str, ...]] = (
    "AGENTS.md",
    "CLAUDE.md",
    "src/apothem/output-styles/baseline.md",
    ".github/copilot-instructions.md",
)

# Path to the byte-exact fixture relative to the repository root.
FIXTURE_PATH: Final[str] = "tests/fixtures/plans-discipline.txt"

# Canonical token set the paraphrase tolerance scores against. Each entry is a
# tuple of accepted alternatives; the entry counts toward coverage when ANY of
# its alternatives appears (case-insensitive substring). The tokens capture the
# parts of the directive that must survive a rewording: the canonical destination, the negative
# claim, the global ban, and the non-negotiability frame.
#
# The canonical-destination entry is the sole project-local plans location
# ``<project-root>/.apothem/plans/``; a legacy ``<project-root>/.plans/`` tree
# is no longer canonical — users upgrade it via ``apothem migrate-workspace``.
CANONICAL_TOKENS: Final[tuple[tuple[str, ...], ...]] = (
    ("<project-root>/.apothem/plans/",),
    ("~/.codex/",),
    ("~/.claude/",),
    ("never",),
    ("global",),
    ("plans discipline",),
)
COVERAGE_FLOOR: Final[float] = 0.6


@dataclass(frozen=True)
class Finding:
    """One surface that lacks the directive at admission strength.

    Attributes:
        surface: The file, relative to the root.
        detail: What is wrong, in one sentence.
        coverage: The share of the directive's words the file holds, from 0 to 1.
        rule: The rule the finding cites.
    """

    surface: str
    detail: str
    coverage: float
    rule: str = RULE_ANCHOR


@dataclass(frozen=True)
class SurfaceVerdict:
    """How well one file carries the directive, whether it passes or not.

    Attributes:
        surface: The file, relative to the root.
        mode: How the file was compared.
        coverage: The share of the directive's words it holds, from 0 to 1.
        admitted: True when that is enough.
    """

    surface: str
    mode: str
    coverage: float
    admitted: bool


@dataclass(frozen=True)
class GrepResult:
    """Aggregated multi-surface sweep result.

    Attributes:
        grep: The validator's name.
        root: The folder it inspected.
        fixture_present: True when the reference text could be read.
        surfaces: One verdict per file.
        passed: The verdict.
        findings: One entry per problem.
    """

    grep: str
    root: str
    fixture_present: bool
    surfaces: list[SurfaceVerdict]
    passed: bool
    findings: list[Finding] = field(default_factory=list)

    def to_json(self) -> str:
        """Return this report as a two-space-indented JSON string.

        Returns:
            The JSON text. Its payload carries ``{grep, root, fixture_present, surfaces,
            passed, findings}``; each finding is flattened through
            ``dataclasses.asdict``.
        """
        payload = {
            "grep": self.grep,
            "root": self.root,
            "fixture_present": self.fixture_present,
            "surfaces": [asdict(s) for s in self.surfaces],
            "passed": self.passed,
            "findings": [asdict(f) for f in self.findings],
        }
        return json.dumps(payload, indent=2)


def _read_project_file(root: Path, path: Path) -> str | None:
    """Return the text of the fixed file *path*, or None when it is absent.

    A link to a regular file in the project is read at that file (see
    ``project_file_target``). A file that a link or a special file replaced
    since it was looked at, or that is gone, counts as absent too. Any other
    ``OSError`` (a file that is there but cannot be read) is raised for the
    caller to report as unreadable.
    """
    source = project_file_target(root, path)
    if source is None:
        return None
    try:
        return read_project_text(root, source)
    except REFUSED_OR_GONE:
        return None


def _read_fixture(root: Path) -> str | None:
    """Return the fixture body, or None when the fixture file is absent."""
    body = _read_project_file(root, root / FIXTURE_PATH)
    return None if body is None else body.strip()


def _coverage(body: str, tokens: tuple[tuple[str, ...], ...]) -> float:
    """Fraction of token entries present in body (case-insensitive substring).

    Each entry is a tuple of accepted alternatives; an entry counts when ANY of
    its alternatives appears. The canonical-destination entry admits the sole
    project-local ``<project-root>/.apothem/plans/`` phrasing.
    """
    if not tokens:
        return 1.0
    lowered = body.lower()
    matched = sum(
        1
        for alternatives in tokens
        if any(alt.lower() in lowered for alt in alternatives)
    )
    return matched / len(tokens)


def _verdict_for_surface(
    surface_path: str,
    body: str,
    fixture_text: str | None,
) -> tuple[SurfaceVerdict, Finding | None]:
    """Score one surface; return its verdict and any finding."""
    if fixture_text and fixture_text in body:
        verdict = SurfaceVerdict(
            surface=surface_path, mode="byte-exact", coverage=1.0, admitted=True
        )
        return verdict, None
    coverage = _coverage(body, CANONICAL_TOKENS)
    admitted = coverage >= COVERAGE_FLOOR
    verdict = SurfaceVerdict(
        surface=surface_path,
        mode="paraphrase",
        coverage=round(coverage, 3),
        admitted=admitted,
    )
    if admitted:
        return verdict, None
    finding = Finding(
        surface=surface_path,
        detail=(
            f"plans-discipline language insufficient: coverage "
            f"{coverage:.2f} < floor {COVERAGE_FLOOR:.2f} and "
            f"byte-exact fixture absent"
        ),
        coverage=round(coverage, 3),
    )
    return verdict, finding


def check(root: Path) -> GrepResult:
    """Sweep the four required surfaces under root for the directive.

    Args:
        root: The repository root, or another folder to inspect.

    Returns:
        The report, with one verdict per surface.
    """
    fixture_error: OSError | None = None
    try:
        fixture_text = _read_fixture(root)
    except OSError as exc:
        fixture_text, fixture_error = None, exc
    fixture_present = fixture_text is not None
    verdicts: list[SurfaceVerdict] = []
    findings: list[Finding] = []
    if not fixture_present:
        why = (
            "byte-exact fixture absent at canonical path, or a link to something other than a regular file in the project; "
            if fixture_error is None
            else f"byte-exact fixture unreadable: {fixture_error}; "
        )
        findings.append(
            Finding(
                surface=FIXTURE_PATH,
                detail=why + "byte-exact admission disabled for every surface",
                coverage=0.0,
            )
        )
    for surface_path in REQUIRED_SURFACES:
        try:
            body = _read_project_file(root, root / surface_path)
        except OSError as exc:
            verdicts.append(
                SurfaceVerdict(
                    surface=surface_path,
                    mode="unreadable",
                    coverage=0.0,
                    admitted=False,
                )
            )
            findings.append(
                Finding(
                    surface=surface_path,
                    detail=f"surface file unreadable: {exc}",
                    coverage=0.0,
                )
            )
            continue
        if body is None:
            verdicts.append(
                SurfaceVerdict(
                    surface=surface_path,
                    mode="absent",
                    coverage=0.0,
                    admitted=False,
                )
            )
            findings.append(
                Finding(
                    surface=surface_path,
                    detail="surface file absent at canonical path, or a link to something other than a regular file in the project",
                    coverage=0.0,
                )
            )
            continue
        verdict, finding = _verdict_for_surface(surface_path, body, fixture_text)
        verdicts.append(verdict)
        if finding is not None:
            findings.append(finding)
    return GrepResult(
        grep=GREP_NAME,
        root=str(root),
        fixture_present=fixture_present,
        surfaces=verdicts,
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
        inspected=len(result.surfaces),
    )


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
