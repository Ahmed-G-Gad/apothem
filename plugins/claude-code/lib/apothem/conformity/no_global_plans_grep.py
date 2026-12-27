"""Check the git index and the disk for misplaced plans and private state.

Why this validator exists. Plans live at the sole canonical
``<project-root>/.apothem/plans/`` tree, never at a global location or in a
second tree. That tree can be committed, so a later session on any machine can
resume from it, while private and machine-local state beside it must not be.
The canonical ``.gitignore`` block keeps the two apart; this check catches what
gets past it: a missing block, ``git add --force``, a nested or legacy plans
tree, or a credential written into a file that is committed.

Git-index check. The validator runs ``git ls-files`` from the root and reports:

* a tracked path in a legacy ``.plans/`` tree, or in an ``.apothem/plans/`` tree
  that is not the root's own;
* a tracked path under the root's ``.apothem/`` that the canonical block does
  not let back in (:data:`_COMMITTABLE_FOLDERS`, :data:`_COMMITTABLE_FILES` and
  the Markdown files directly in ``memory/`` are let in), or that it keeps out
  by name wherever it is: a ``private/`` folder and
  :data:`_NEVER_COMMITTED_NAMES`. Letter case is ignored, because the common
  Windows and macOS disks ignore it;
* a credential of a known issuer in any other tracked file under the root's
  ``.apothem/``, in the content git holds or, when that differs, in the file on
  disk. The match is redacted. The entropy heuristic of ``secret-leak-grep`` is
  left out: notes quote hashes and ids.

The index holds staged files too, so running the check before a commit is
enough to stop it, also when the file on disk was cleaned or removed after it
was staged.

Filesystem stray-suite sweep (additive). The git-index check above is
blind to a plans directory that exists on disk but is untracked — a
stray suite materialized at a non-canonical location (a nested sub-tree,
a sibling tree, or a legacy ``<root>/.plans`` that has not yet been
upgraded) escapes ``git ls-files`` entirely because it is ignored or
simply not yet added. The suite-locality invariant fixes exactly one
canonical plans tree per project: ``<root>/.apothem/plans/``. Any other
on-disk plans directory under the root — including a legacy
``<root>/.plans`` an operator upgrades via ``apothem migrate-workspace``
— is a stray suite and a Plans-Locality violation. The sweep walks the
filesystem (skipping the vendored / generated / VCS trees that carry
upstream conventions or machine state, and any nested git checkout) and
flags every plans directory that is not the canonical
``<root>/.apothem/plans``. The two checks are complementary: the git-index
check catches a *tracked* path; the filesystem sweep catches an
*untracked stray* plans directory the index check is blind to.

Exit semantics. Exits 0 when no findings; exits 2 on any finding.
The exit-2 convention matches the conformity-gate orchestrator's
EXIT_FAIL constant.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Final

from apothem.conformity._bounded_run import encode_output
from apothem.conformity._git import run_git, split_names
from apothem.conformity._grep_base import (
    GIT_LS_FILES_TIMEOUT_SECONDS,
    GitCheckError,
    GitTimeoutError,
    finish_root_report,
    git_entry_unreadable,
    is_git_entry,
    linked_git_label,
    linked_git_message,
    nearest_linked_git_entry,
    nested_checkout,
    parse_root_args,
)
from apothem.conformity._project_paths import (
    DIR_ENTRY,
    LINK_ENTRY,
    SKIPPED_FOLDER_ENTRY,
    note_skipped,
    path_kind,
    scan_entries,
)
from apothem.conformity._safe_open import read_project_bytes
from apothem.conformity.secret_leak_grep import decode_any_text, named_credentials

GREP_NAME: Final[str] = "no-global-plans-grep"
RULE_ANCHOR: Final[str] = "CLAUDE.md Plans Discipline (no global plans)"

EXIT_PASS: Final[int] = 0
EXIT_FAIL: Final[int] = 2

# Pattern for any path containing a plans-suite directory segment. The sole
# canonical project-local plans location is `.apothem/plans/` (the shared
# Apothem working directory's plans child); the legacy `.plans/` layout is no
# longer canonical — operators upgrade an existing `.plans` tree via
# `apothem migrate-workspace`. A tracked path under either is flagged, except
# under the root's own `.apothem/plans/`, which can be committed.
#
# Matches `.plans/foo`, `subdir/.plans/bar`, `.apothem/plans/foo`,
# `subdir/.apothem/plans/bar`, but does NOT match `plans-discipline.md` (no
# trailing slash), `my.plans/x.md` (no leading boundary), or a non-`plans`
# child of `.apothem/` such as `.apothem/memory/` (operator data, not a plan).
_PLANS_PATH_RE: Final[re.Pattern[str]] = re.compile(
    r"(?:^|/)(?:\.plans|\.apothem/plans)/", re.IGNORECASE
)

# The root's own workspace, and what the canonical .gitignore block in
# site/content/docs/reference/plans-discipline.mdx lets into git from it. The
# self-tests hold these to that block. All names are in lower case.
_WORKSPACE_PREFIX: Final[str] = ".apothem/"
_COMMITTABLE_FOLDERS: Final[frozenset[str]] = frozenset(
    {"plans", "goals", "docs", "handoffs"}
)
_COMMITTABLE_FILES: Final[frozenset[str]] = frozenset(
    {".keep", "open-items.md", "signals.md"}
)
# A file or folder with one of these names is kept out at every depth.
_NEVER_COMMITTED_NAMES: Final[tuple[str, ...]] = (
    "*-audit-findings.md",
    "audit-report-*.md",
    "elevate-*.md",
    ".env*",
    "*.pem",
    "*.key",
    "*.log",
)
# The index mode of a submodule entry, which has no content of its own.
_GITLINK_MODE: Final[str] = "160000"

# Directory names the filesystem stray-suite sweep does NOT descend into.
# Vendored / generated / VCS / cache trees carry upstream or machine state, not
# Apothem's own content; a `.plans/` directory inside any of them is not a
# stray Apothem plan suite. Pruning them also keeps the walk fast.
_SWEEP_SKIP_DIRS: Final[frozenset[str]] = frozenset(
    {
        ".git",
        "_vendor",
        "node_modules",
        "dist",
        "site/dist",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        ".hypothesis",
        "__pycache__",
        ".venv",
        "venv",
    }
)


@dataclass(frozen=True)
class Finding:
    """One misplaced plans path, or one workspace file git must not hold.

    Attributes:
        path: The path, relative to the root, or the ``.git`` entry that kept git from
            running.
        detail: What is wrong, in one sentence.
        rule: The rule the finding cites.
    """

    path: str
    detail: str
    rule: str = RULE_ANCHOR


@dataclass(frozen=True)
class GrepResult:
    """Aggregated walk result for a single git-index + filesystem sweep.

    Attributes:
        grep: The validator's name.
        root: The folder it inspected.
        tracked_count: How many paths the git index lists.
        passed: The verdict.
        stray_plans_count: How many plans folders on disk are in the wrong place.
        findings: One entry per problem.
    """

    grep: str
    root: str
    tracked_count: int
    passed: bool
    stray_plans_count: int = 0
    findings: list[Finding] = field(default_factory=list)

    def to_json(self) -> str:
        """Return this report as a two-space-indented JSON string.

        Returns:
            The JSON text. Its payload carries ``{grep, root, tracked_count,
            stray_plans_count, passed, findings}``; each finding is flattened through
            ``dataclasses.asdict``.
        """
        payload = {
            "grep": self.grep,
            "root": self.root,
            "tracked_count": self.tracked_count,
            "stray_plans_count": self.stray_plans_count,
            "passed": self.passed,
            "findings": [asdict(f) for f in self.findings],
        }
        return json.dumps(payload, indent=2)


def _git_ls_files(root: Path) -> list[str]:
    """Return the git-tracked file list under root.

    Raises ``RuntimeError`` when ``git`` is unavailable, root is not a git
    repository, or a ``.git`` entry in root or a folder above it that git
    searches is a link (git is then not run), all errors the caller
    surfaces, and
    :class:`~apothem.conformity._grep_base.GitTimeoutError` when git runs past
    :data:`GIT_LS_FILES_TIMEOUT_SECONDS` (the repository's own configuration
    can make git wait for ever), which the report carries as its
    ``check_error``. A failure names git's exit code, not git's own text,
    which can name files outside the project; a linked entry is named by its
    own path (see :func:`linked_git_message`). git runs through
    :func:`run_git`, so the repository's own settings cannot make it start a
    program. ``-z`` ends each name with NUL, unquoted, and the output is read
    as file names, so a name comes back with every byte it holds.
    """
    return _list_index(root)


def _list_index(root: Path, *options: str) -> list[str]:
    """Return the records of ``git ls-files -z`` with *options*, run in *root*.

    Raises what :func:`_git_ls_files` describes.
    """
    linked = nearest_linked_git_entry(root)
    if linked is not None:
        raise RuntimeError(linked_git_message(root, linked))
    try:
        completed = run_git(
            ["ls-files", "-z", *options],
            cwd=root,
            check=True,
            timeout=GIT_LS_FILES_TIMEOUT_SECONDS,
            discover=True,
            file_names=True,
        )
    except FileNotFoundError as exc:
        raise RuntimeError(
            "git not found in a full-path entry of PATH; relative and empty "
            "entries are skipped"
        ) from exc
    except subprocess.TimeoutExpired as exc:
        raise GitTimeoutError("git ls-files", GIT_LS_FILES_TIMEOUT_SECONDS) from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(
            f"git ls-files failed under {root!s} with exit code {exc.returncode}; "
            "run it there to see why"
        ) from exc
    return split_names(completed.stdout)


# Finding text for a .git entry that is a link or a junction.
_LINKED_GIT_DETAIL: Final[str] = (
    "a .git entry on git's search path is a link, so the gate does not run "
    "git; the tracked-plans check did not run, and the project is treated "
    "as having no checkout — replace the link with a real .git folder or "
    "file"
)
# Finding text for a .git entry on git's search path that os.lstat could
# not look at (a path too long, a share that cannot be reached, no access).
_UNREADABLE_GIT_DETAIL: Final[str] = (
    "a .git entry on git's search path could not be looked at, so the gate "
    "does not run git; the tracked-plans check did not run, and the project "
    "is treated as having no checkout"
)

# Finding text for a plans location that is a link or a junction.
_LINKED_PLANS_DETAIL: Final[str] = (
    "a plans location is a link: its plans tree lives wherever the link "
    "leads, and the gate does not follow links; the sole "
    "canonical plans tree is a real folder at <root>/.apothem/plans inside "
    "the project per the suite-locality invariant — replace the link with a "
    "real folder there, or remove it"
)

# Finding text for an Apothem working folder (.apothem) that is a link.
_LINKED_APOTHEM_DETAIL: Final[str] = (
    "the Apothem working folder, which holds the plans tree, is a link: what "
    "it holds lives wherever the link leads, and the "
    "gate does not follow links; the sole canonical plans tree is a real "
    "folder at <root>/.apothem/plans inside the project per the "
    "suite-locality invariant — replace the link with a real folder, or "
    "remove it"
)


def _sweep_stray_plans_dirs(
    root: Path, tracked_plans_dirs: frozenset[str]
) -> list[Finding]:
    """Walk the filesystem under root; flag *untracked* stray plans dirs.

    A stray suite is any on-disk plans directory that is not the sole canonical
    project-local location ``<root>/.apothem/plans`` (the shared Apothem working
    directory's plans child). Any ``.plans`` directory (including a legacy
    ``<root>/.plans`` — operators upgrade it via ``apothem migrate-workspace``),
    or any ``.apothem/plans`` directory under a non-root ``.apothem`` (e.g. a
    nested ``sub/.apothem/plans`` analogous to a global ``~/.apothem/plans``),
    is a stray and a Plans-Locality violation.

    The walk prunes the vendored / generated / VCS / cache trees in
    ``_SWEEP_SKIP_DIRS`` so a plans directory inside one of those (upstream or
    machine state, never an Apothem plan suite) is not flagged, and it does not
    enter a nested git checkout (a directory below the root whose ``.git``
    file or directory holds or names a repository: a worktree, a submodule, a
    nested clone), which owns its own plans tree. It descends into
    ``.apothem`` directories (they hold operator memory/learning/contexts data
    alongside plans) but never descends into a plans tree itself or into the
    ``.apothem`` data children — only the ``plans`` child of an ``.apothem``
    directory is plans-relevant. The check is **additive and non-overlapping**
    with the git-index check: a plans directory whose contents are already
    git-tracked is reported there, so the sweep skips it via
    ``tracked_plans_dirs`` to avoid double-reporting. The sweep's unique value is
    the *untracked* stray. Returns an empty list when the filesystem is
    unreadable (the git-index check still carries the verdict).

    Links. The sweep never enters a link or a Windows junction, so it never
    lists a tree outside the project. A link named ``.plans`` or ``.apothem``,
    and a ``plans`` link inside an ``.apothem`` folder, the canonical one
    included, is reported by name: its plans tree lives wherever the link
    leads, not in the real folder the invariant names. The canonical location
    is compared by name, never resolved, so no link is followed to decide it.
    """
    findings: list[Finding] = []
    try:
        resolved_root = root.resolve()
    except (OSError, RuntimeError):
        return findings
    canonical = resolved_root / ".apothem" / "plans"

    def _record_stray(entry: Path, rel: str, *, link: bool = False) -> None:
        """Append a stray finding for a plans directory unless it is canonical
        or already covered by the git-index check. A *link* at a plans
        location is reported wherever it is, the canonical one included."""
        if rel in tracked_plans_dirs or (not link and entry == canonical):
            return
        if link:
            detail = (
                _LINKED_APOTHEM_DETAIL
                if entry.name == ".apothem"
                else _LINKED_PLANS_DETAIL
            )
            findings.append(Finding(path=f"{rel}/", detail=detail))
            return
        findings.append(
            Finding(
                path=f"{rel}/",
                detail=(
                    "an untracked stray plans directory exists on disk outside "
                    "the sole canonical project-local <root>/.apothem/plans tree; "
                    "there is exactly one plans tree per project per the "
                    "suite-locality invariant — relocate the stray suite, or run "
                    "`apothem migrate-workspace` to upgrade a legacy <root>/.plans "
                    "tree"
                ),
            )
        )

    stack: list[Path] = [resolved_root]
    while stack:
        current = stack.pop()
        # Every entry is classified without following it; a link is never
        # entered, but one at a plans location is reported by name.
        entries = scan_entries(current)
        # A nested git checkout (a worktree, a submodule, a nested clone) is
        # another repository with its own plans tree, not a stray suite of
        # this project. A ``.git`` that is a link or a special file marks one
        # too, but the folder is then left out because of it, so the report
        # names that entry as the folder lists it (:func:`nested_checkout`).
        if current != resolved_root and nested_checkout(
            current, entries, root=resolved_root
        ):
            continue
        listed = frozenset(entry.name for entry, _ in entries)
        for entry, kind in entries:
            name = entry.name
            if name in _SWEEP_SKIP_DIRS or is_git_entry(entry, listed):
                continue
            rel = entry.relative_to(resolved_root).as_posix()
            if kind == LINK_ENTRY:
                if name in (".plans", ".apothem"):
                    _record_stray(entry, rel, link=True)
                else:
                    # Not searched, so a plans tree behind it would go
                    # unseen: the report names it under skipped_links.
                    note_skipped(entry)
                continue
            if kind == SKIPPED_FOLDER_ENTRY:
                # Not searched (Win32 would reopen another entry), so a
                # plans tree inside it would go unseen: name it.
                note_skipped(entry)
                continue
            if kind != DIR_ENTRY:
                continue
            if name == ".plans":
                _record_stray(entry, rel)
                # Do not descend into a .plans/ tree (it is suite content, not a
                # place a nested .plans/ should appear).
                continue
            if name == ".apothem":
                # An ``.apothem`` directory holds operator data
                # (memory/learning/contexts) plus the plans child. Inspect only
                # the ``plans`` child for stray-suite detection; descend no
                # further into the data children.
                plans_child = entry / "plans"
                child_kind = path_kind(plans_child)
                if child_kind in (DIR_ENTRY, LINK_ENTRY):
                    _record_stray(
                        plans_child,
                        f"{rel}/plans",
                        link=child_kind == LINK_ENTRY,
                    )
                continue
            stack.append(entry)
    return findings


def _tracked_plans_dirs(tracked: list[str]) -> frozenset[str]:
    """Return the set of plans-segment directory paths the git index covers.

    For each tracked path matching ``(.../)?(.plans|.apothem/plans)/...``,
    extract the directory portion up to and including the plans segment (e.g.
    ``subdir/.plans/x.md`` -> ``subdir/.plans``; ``.plans/a.md`` -> ``.plans``;
    ``sub/.apothem/plans/x.md`` -> ``sub/.apothem/plans``;
    ``.apothem/plans/a.md`` -> ``.apothem/plans``). The sweep uses this set to
    skip already-tracked plans directories so they are not double-counted across
    the git-index check and the filesystem sweep.
    """
    dirs: set[str] = set()
    for path in tracked:
        match = _PLANS_PATH_RE.search(path)
        if not match:
            continue
        # The match spans the leading-boundary slash (when present) plus the
        # plans segment and its trailing slash, e.g. "/.apothem/plans/" or
        # "/.plans/". Trim the trailing slash to leave the directory path up to
        # and including the plans segment.
        end = match.end() - 1  # drop the trailing '/'
        dir_path = path[:end]
        # Strip a leading separator the boundary group may have consumed when the
        # segment was not at the path start.
        dirs.add(dir_path.lstrip("/") if match.start() != 0 else dir_path)
    return frozenset(dirs)


def _stays_local(path: str) -> bool:
    """Return True when the canonical block keeps *path*, a workspace file, out.

    *path* starts with :data:`_WORKSPACE_PREFIX`, in any letter case.
    """
    parts = path.lower().split("/")[1:]
    if "private" in parts[:-1] or any(
        fnmatchcase(part, pattern)
        for part in parts
        for pattern in _NEVER_COMMITTED_NAMES
    ):
        return True
    if len(parts) == 1:
        return parts[0] not in _COMMITTABLE_FILES
    if parts[0] == "memory":
        return len(parts) != 2 or not parts[1].endswith(".md")
    return parts[0] not in _COMMITTABLE_FOLDERS


def _workspace_blobs(root: Path) -> dict[str, list[str]]:
    """Return the object ids git holds for each workspace file, by path.

    A path in a merge conflict has one id per side. A submodule entry has none.
    """
    blobs: dict[str, list[str]] = {}
    for record in _list_index(root, "--stage"):
        # "<mode> <object id> <stage>", a tab, and the path.
        entry, _, path = record.partition("\t")
        mode, object_id, _ = entry.split(" ")
        if path.lower().startswith(_WORKSPACE_PREFIX) and mode != _GITLINK_MODE:
            blobs.setdefault(path, []).append(object_id)
    return blobs


def _is_blob(data: bytes, object_id: str) -> bool:
    """Return True when *data* is the content git stores as *object_id*."""
    # 40 digits name a SHA-1 object, 64 a SHA-256 one.
    digest = hashlib.new(
        "sha1" if len(object_id) == 40 else "sha256", usedforsecurity=False
    )
    digest.update(b"blob %d\0" % len(data))
    digest.update(data)
    return digest.hexdigest() == object_id


def _read_blob(root: Path, object_id: str) -> bytes | None:
    """Return the content of the git object *object_id*, or None when git has none.

    Raises :class:`~apothem.conformity._grep_base.GitTimeoutError` when git
    runs past :data:`GIT_LS_FILES_TIMEOUT_SECONDS`.
    """
    try:
        completed = run_git(
            ["cat-file", "blob", object_id],
            cwd=root,
            timeout=GIT_LS_FILES_TIMEOUT_SECONDS,
            discover=True,
            file_names=True,
        )
    except subprocess.TimeoutExpired as exc:
        raise GitTimeoutError("git cat-file", GIT_LS_FILES_TIMEOUT_SECONDS) from exc
    if completed.returncode != 0:
        return None
    return encode_output(completed.stdout)


def _credential_detail(data: bytes, where: str) -> str | None:
    """Return the first credential of a known issuer in *data*, described."""
    for finding in named_credentials(decode_any_text(data)):
        return (
            f"line {finding.line} holds a credential ({finding.label}, "
            f"{finding.redacted_match}){where}; remove it, and rotate it if it was "
            "ever pushed"
        )
    return None


def _workspace_detail(root: Path, path: str, object_ids: Sequence[str]) -> str | None:
    """Return why git must not hold *path*, a file of the root's workspace.

    What git holds decides, since that is what a commit takes. git is asked for
    it only when the file on disk is not the same. The file on disk is checked
    too, since the next ``git add`` takes it. Returns None when nothing is
    wrong.
    """
    if _stays_local(path):
        return (
            "private or machine-local workspace state is tracked in git; run "
            "`git rm --cached` on it and add the canonical .gitignore block"
        )
    try:
        on_disk = read_project_bytes(root, root / path)
    except OSError:
        on_disk = None
    for object_id in object_ids:
        if on_disk is not None and _is_blob(on_disk, object_id):
            continue
        held = _read_blob(root, object_id)
        if held is None:
            return (
                "git could not give back the content it tracks here, so it was "
                "not checked for credentials"
            )
        detail = _credential_detail(held, " in the version git holds")
        if detail is not None:
            return f"{detail}; stage the cleaned file or run `git rm --cached` on it"
    return None if on_disk is None else _credential_detail(on_disk, "")


def check(root: Path) -> GrepResult:
    """Find plans and private state in the wrong place, in the git index and on disk.

    Two checks complete each other. The index check flags a tracked plans path
    outside the root's own ``.apothem/plans/``, and any file under the root's
    ``.apothem/`` that the canonical block keeps out of git or that holds a
    credential. The sweep of the disk flags a plans folder git does not track
    that is not ``<root>/.apothem/plans``. A finding of either one fails the
    validator.

    Args:
        root: The repository root, or another folder to inspect.

    Returns:
        The report, with one finding per tracked path and per stray folder.
    """
    findings: list[Finding] = []
    linked = nearest_linked_git_entry(root)
    if linked is not None:
        # A .git entry on git's search path is a link, or could not be
        # looked at, so git is not run; the sweep still runs.
        # The finding names the entry as the skip log does: ``.git`` at the
        # root, its full path above it.
        tracked: list[str] = []
        detail = (
            _UNREADABLE_GIT_DETAIL
            if git_entry_unreadable(linked)
            else _LINKED_GIT_DETAIL
        )
        findings.append(Finding(path=linked_git_label(root, linked), detail=detail))
    else:
        tracked = _git_ls_files(root)
    # A path in a merge conflict is listed once per side; it is judged once.
    names = list(dict.fromkeys(tracked))
    in_workspace = any(name.lower().startswith(_WORKSPACE_PREFIX) for name in names)
    blobs = _workspace_blobs(root) if in_workspace else {}
    for path in names:
        if path.lower().startswith(_WORKSPACE_PREFIX):
            detail_here = _workspace_detail(root, path, blobs.get(path, ()))
            if detail_here is not None:
                findings.append(Finding(path=path, detail=detail_here))
        elif _PLANS_PATH_RE.search(path):
            findings.append(
                Finding(
                    path=path,
                    detail=(
                        "plans path is tracked in git outside the one place for "
                        "plans; planning artifacts MUST live in "
                        "<project-root>/.apothem/plans/"
                    ),
                )
            )
    stray = _sweep_stray_plans_dirs(root, _tracked_plans_dirs(tracked))
    findings.extend(stray)
    return GrepResult(
        grep=GREP_NAME,
        root=str(root),
        tracked_count=len(tracked),
        stray_plans_count=len(stray),
        passed=not findings,
        findings=findings,
    )


def _main(argv: list[str]) -> int:
    """Check the root that *argv* names, print the report, return the exit code."""
    root = parse_root_args(argv, prog=GREP_NAME, doc=__doc__).root
    try:
        result = check(root)
    except GitCheckError as exc:
        # The listing did not finish, so nothing was inspected and the
        # report, carrying the reason as ``check_error``, does not pass.
        unfinished = GrepResult(
            grep=GREP_NAME, root=str(root), tracked_count=0, passed=False
        )
        return finish_root_report(
            unfinished.to_json(), passed=False, inspected=0, check_error=str(exc)
        )
    except RuntimeError as exc:
        sys.stderr.write(f"{GREP_NAME}: {exc}\n")
        return EXIT_FAIL
    return finish_root_report(
        result.to_json(), passed=result.passed, inspected=result.tracked_count
    )


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
