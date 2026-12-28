"""Require the five-direction Bindings section on every rule, command, agent, and skill.

Why this enforcement exists. The bidirectional-binding rule (M10) closes every
structural artifact with a ``## Bindings`` section that
places it in the reference graph. The rules, commands, agents, and skills carry
the full set — **Drives →**, **Satisfies →**, **Established by ↑**, **Gated by
←**, **Cross-bound with ↔** — and each hook-message context carries the subset
its event shape supports (**Drives →**, **Established by ↑**, **Cross-bound with
↔**). The per-file ``binding_reciprocity_grep`` checks the arrow notation inside
a section that exists, and ``binding_reciprocity_corpus_grep`` checks ↔
reciprocity between rules; neither notices a section that is missing. This
corpus walker does, so a new rule or agent without bindings fails ``gate --all
--strict`` instead of passing silently.

Scope. The walker resolves the content root from a repository checkout
(``<root>/src/apothem``) or an installed harness tree (``<root>``) and inspects
``rules/*.md``, ``commands/*.md``, ``agents/*.md``, ``skills/**/SKILL.md``, and
``hooks/messages/*.md``. A folder ``README.md`` in the rules, commands, or
agents directory is in scope too: it is that folder's operating contract and
binds the folder into the same graph. The section is located outside fenced
code, and each direction is looked up as a bullet label inside the section,
so a fenced example or a direction named in the body prose does not count.

Shipped form. The Claude Code install writes its rule copies and its
command-skill copies without the ``## Bindings`` section, which is
maintainer-only text that would otherwise load into every session. In an
installed tree (a flat root that holds the Apothem support subtree
``.apothem/support``) an absent section on a ``rules/*.md`` or
``skills/**/SKILL.md`` copy is therefore the shipped form and is not a finding;
a section that is present must still carry every direction. The source corpus
(a checkout, or a flat ``src/apothem`` content root with no support subtree)
keeps the full requirement.

Posture — blocking. The corpus ships with every section present, so a finding
fails the validator and ``gate --all --strict`` exits non-zero on it. The
developer-script check ``scripts/dev/validate_ecosystem.py --check
binding-five-direction`` delegates here.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

from apothem.conformity._grep_base import (
    RootGrepResult,
    finish_root_report,
    is_project_dir,
    is_project_file,
    iter_prose_lines,
    iter_tree_files,
    parse_root_args,
)
from apothem.conformity._safe_open import read_project_text

__all__ = ["DIRECTIONS_FULL", "DIRECTIONS_HOOK_MESSAGE", "Finding", "check"]

GREP_NAME: Final[str] = "binding-five-direction-grep"
RULE_ANCHOR: Final[str] = (
    "rules/bidirectional-binding.md §1 (five-direction Bindings section)"
)

# Content-root candidates, tried in order: the repository checkout keeps the
# convention directories under ``src/apothem``; an installed harness tree
# keeps them at its root.
_CONTENT_SUBTREES: Final[tuple[tuple[str, ...], ...]] = (("src", "apothem"), ())

# An installed harness tree holds the Apothem support subtree beside its
# convention directories (``<root>/.apothem/support``); a source corpus never
# does. The marker tells a flat installed root from a flat ``src/apothem``.
_INSTALL_MARKER: Final[tuple[str, ...]] = (".apothem", "support")

# Strata whose installed copies the Claude Code install writes without the
# Bindings section (rule copies and command skills; see the module docstring).
_SHIPPED_WITHOUT_BINDINGS: Final[frozenset[str]] = frozenset({"rules", "skills"})

# The direction labels each stratum requires, in canonical order. Hook messages
# are directional outputs of hook events, so Satisfies and Gated by collapse.
DIRECTIONS_FULL: Final[tuple[str, ...]] = (
    "Drives →",
    "Satisfies →",
    "Established by ↑",
    "Gated by ←",
    "Cross-bound with ↔",
)
DIRECTIONS_HOOK_MESSAGE: Final[tuple[str, ...]] = (
    "Drives →",
    "Established by ↑",
    "Cross-bound with ↔",
)

_BINDINGS_HEADING_RE: Final[re.Pattern[str]] = re.compile(r"^##\s+Bindings\b")
_NEXT_HEADING_RE: Final[re.Pattern[str]] = re.compile(r"^##?\s+\S")
_CODE_FENCE_RE: Final[re.Pattern[str]] = re.compile(r"^[ \t]*(```|~~~)")
# A direction bullet opens with a bold label, e.g. ``- **Gated by ←** ...``.
_DIRECTION_BULLET_RE: Final[re.Pattern[str]] = re.compile(
    r"^\s*[-*]\s*\*\*\s*(?P<label>[^*]+?)\s*\*\*"
)
_WHITESPACE_RE: Final[re.Pattern[str]] = re.compile(r"\s+")


@dataclass(frozen=True)
class Finding:
    """One artifact whose Bindings section is absent or incomplete.

    Attributes:
        path: The file, relative to the content root (``rules/x.md``).
        detail: What is wrong, in one sentence.
        missing: The labels of the directions that are absent: every required one when
            the section itself is.
        rule: The rule the finding cites.
    """

    path: str
    detail: str
    missing: list[str] = field(default_factory=list)
    rule: str = RULE_ANCHOR


def _content_root(root: Path) -> Path | None:
    """Return the directory holding the convention strata, or None."""
    for parts in _CONTENT_SUBTREES:
        candidate = root.joinpath(*parts)
        if any(
            is_project_dir(root, candidate / name)
            for name in ("rules", "commands", "agents")
        ):
            return candidate
    return None


def _is_installed_tree(root: Path, content: Path) -> bool:
    """Return True when *content* is the flat root of an installed harness tree.

    The checkout layout is never an installed tree, whatever sits beside it, so
    the source-corpus requirement cannot be relaxed by a stray directory.
    """
    return content == root and is_project_dir(root, root.joinpath(*_INSTALL_MARKER))


def _targets(content: Path) -> list[tuple[Path, tuple[str, ...]]]:
    """Return every in-scope artifact paired with its required directions."""
    targets: list[tuple[Path, tuple[str, ...]]] = []
    for stratum in ("rules", "commands", "agents"):
        targets.extend(
            (path, DIRECTIONS_FULL) for path in _markdown_in(content, content / stratum)
        )
    skills = content / "skills"
    if is_project_dir(content, skills):
        targets.extend(
            (path, DIRECTIONS_FULL)
            for path in sorted(
                iter_tree_files(skills, names=("SKILL.md",), prune=False)
            )
        )
    targets.extend(
        (path, DIRECTIONS_HOOK_MESSAGE)
        for path in _markdown_in(content, content / "hooks" / "messages")
    )
    return targets


def _markdown_in(content: Path, folder: Path) -> list[Path]:
    """Return the ``*.md`` regular files directly inside *folder*, sorted.

    A folder or file that is a link, or a folder reached through one, counts
    as missing (see ``_grep_base.is_project_file``).
    """
    if not is_project_dir(content, folder):
        return []
    return sorted(p for p in folder.glob("*.md") if is_project_file(content, p))


def _section_labels(text: str) -> set[str] | None:
    """Return the direction labels of the Bindings section, or None if absent.

    The section is the first ``## Bindings`` heading outside fenced code and
    runs to the next ``#`` / ``##`` heading. Labels are whitespace-normalised.
    """
    inside = False
    found = False
    labels: set[str] = set()
    for _number, line, _scanned in iter_prose_lines(
        text.splitlines(), fence_re=_CODE_FENCE_RE
    ):
        if _BINDINGS_HEADING_RE.match(line):
            if found:
                break
            inside = found = True
            continue
        if inside and _NEXT_HEADING_RE.match(line):
            break
        if not inside:
            continue
        match = _DIRECTION_BULLET_RE.match(line)
        if match:
            labels.add(_WHITESPACE_RE.sub(" ", match.group("label").strip()))
    return labels if found else None


def check(root: Path) -> RootGrepResult:
    """Walk the content strata under *root*; report every incomplete section.

    The report passes when every artifact names the directions its kind requires
    inside a ``## Bindings`` section. In an installed tree a rule or skill copy
    with no section at all is the shipped form and passes (see the module
    docstring).

    Args:
        root: A repository root, or an installed harness tree.

    Returns:
        The report, with one finding per file that is unreadable or lacks a direction.
        ``inspected`` is 0 when *root* holds none of the folders.
    """
    content = _content_root(root)
    if content is None:
        return RootGrepResult(grep=GREP_NAME, root=str(root), passed=True)
    installed = _is_installed_tree(root, content)
    findings: list[Finding] = []
    targets = _targets(content)
    for path, required in targets:
        rel = path.relative_to(content).as_posix()
        try:
            text = read_project_text(root, path)
        except (OSError, UnicodeDecodeError) as exc:
            findings.append(
                Finding(path=rel, detail=f"unreadable: {exc}", missing=list(required))
            )
            continue
        labels = _section_labels(text)
        if labels is None:
            if installed and rel.split("/", 1)[0] in _SHIPPED_WITHOUT_BINDINGS:
                continue
            findings.append(
                Finding(
                    path=rel,
                    detail=(
                        "no ## Bindings section; close the file with one carrying "
                        + ", ".join(required)
                    ),
                    missing=list(required),
                )
            )
            continue
        missing = [label for label in required if label not in labels]
        if missing:
            findings.append(
                Finding(
                    path=rel,
                    detail="Bindings section lacks " + ", ".join(missing),
                    missing=missing,
                )
            )
    return RootGrepResult(
        grep=GREP_NAME,
        root=str(root),
        passed=not findings,
        findings=findings,
        inspected=len(targets),
    )


def _main(argv: list[str]) -> int:
    """Check the root that *argv* names, print the report, return the exit code."""
    root = parse_root_args(argv, prog=GREP_NAME, doc=__doc__).root
    result = check(root)
    # Blocking posture: a missing or incomplete section is a gating
    # regression. A root with no content strata inspects nothing and fails.
    return finish_root_report(
        result.to_json(), passed=result.passed, inspected=result.inspected
    )


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
