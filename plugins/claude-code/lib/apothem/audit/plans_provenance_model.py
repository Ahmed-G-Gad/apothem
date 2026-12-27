"""Why this module exists — the shapes every provenance stage speaks in.

Three dataclasses carry a plan file's provenance from the body scan to the
emitted documents: what a scan observed, what a suite was judged to be, and
what a single file's record says. Every stage of the pipeline reads or writes
one of them, and none of the stages needs to know how the others work.

Scope. Pure declaration, no behavior. ``ProvenanceRecord`` in particular is
the source of truth for the JSON envelope — each field surfaces in the output
document under a kebab-cased spelling of its name — so a change here is a
change to a published contract, not an internal detail.

Holding them here is also what keeps the pipeline acyclic. The builder
resolves records and the renderer emits them; both depend on these shapes, and
neither has to depend on the other's module to name them.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Signals:
    """What the body of one plan file says about the project it belongs to.

    Attributes:
        repo_urls: The repository addresses in it.
        abs_paths: The absolute paths in it.
        file_refs: The source files it names.
        frameworks: The build files it names, such as ``pyproject.toml``.
        eco_path_hits: How often it names a part of the ecosystem itself.
    """

    repo_urls: list[str] = field(default_factory=list)
    abs_paths: list[str] = field(default_factory=list)
    file_refs: list[str] = field(default_factory=list)
    frameworks: list[str] = field(default_factory=list)
    eco_path_hits: int = 0


@dataclass
class SuiteVerdict:
    """Where a suite belongs, how sure that is, and why.

    It is worked out once per suite, and every file of the suite takes it over.

    Attributes:
        suite: The suite's name.
        file_count: Its number of files.
        destination: The project or folder it belongs to.
        confidence: One of the confidence levels in ``plans_provenance_vocabulary``.
        rationale: The reasons, one sentence each.
        aggregate_repo_urls: The repository addresses of all its files.
        aggregate_abs_paths: The absolute paths of all its files.
        eco_signal_density: How much its files write about the ecosystem itself, from 0
            to 1.
    """

    suite: str
    file_count: int
    destination: str
    confidence: str
    rationale: list[str]
    aggregate_repo_urls: list[str]
    aggregate_abs_paths: list[str]
    eco_signal_density: float


@dataclass
class ProvenanceRecord:
    """Everything the report says about one plan file.

    Each field appears in the JSON report under its name with hyphens.

    Attributes:
        path: The file, relative to the root.
        suite: The suite it is part of.
        mtime: When it was last changed, in ISO 8601 form.
        sha256: The hash of its content.
        line_count: Its number of lines.
        frontmatter_project: The project its frontmatter names, or None.
        signals: What its body says about its project.
        inferred_destination: Where its suite belongs.
        confidence: How sure that is.
        proposed_destination_filename: The new path, or a note that the file stays.
        notes: The reasons for the suite's verdict.
    """

    path: str
    suite: str
    mtime: str
    sha256: str
    line_count: int
    frontmatter_project: str | None
    signals: Signals
    inferred_destination: str
    confidence: str
    proposed_destination_filename: str
    notes: list[str] = field(default_factory=list)
