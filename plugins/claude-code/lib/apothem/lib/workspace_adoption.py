"""Adopt work already in progress into the project's ``.apothem/`` workspace.

``apothem migrate-workspace --adopt`` calls this module. When Apothem joins a
project partway through a task, the task's state is scattered: plan, spec and
notes files at the project root, and memories a harness keeps for this project
in its own folder. Adoption finds them and brings them under
``<project-root>/.apothem/adopted/<YYYY-MM-DD>/`` with a ``REPORT.md`` that
maps each source to its new place, so the next session reads one workspace.

Safety:

* **Copy by default.** A source is copied; nothing is deleted. ``move=True``
  removes a project-root source after its copy is verified, and the caller
  asks the user first. A harness memory is never moved: the harness still
  reads it.
* **Tracked files are left alone.** A file git tracks is part of the project,
  not working state, so it is never a candidate. When git cannot say what it
  tracks, no project-root file is a candidate.
* **Private files stay private.** Inside a git repository nothing is copied
  unless git ignores the workspace, and files named like keys or environment
  files are never candidates.
* **No links.** A linked file or folder is never read, and nothing is written
  through one.
* **No overwrite.** Content already in any dated folder is skipped as already
  adopted; a target with different bytes is reported as a conflict.
* **Copy, report, then remove.** Sources are removed only after every copy is
  made and the report is written; one failing file does not stop the rest.
* **Dry run.** ``survey_adoptable`` only reads; it feeds ``--dry-run``.
"""

from __future__ import annotations

import contextlib
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import date
from pathlib import Path
from typing import Final, Literal

from apothem.lib import home_write_guard
from apothem.lib.atomic_io import write_bytes_atomically
from apothem.lib.links import is_link

#: Folder under ``.apothem/`` that holds adopted material, one dated folder
#: per adoption run.
ADOPTED_DIR: Final[str] = "adopted"

#: The report written into each dated adoption folder.
REPORT_NAME: Final[str] = "REPORT.md"

#: Default name patterns (case-insensitive, project root only) of loose
#: working files that belong to a task in progress. The ``patterns`` argument
#: of :func:`discover_adoptable` replaces them. The session-start hook repeats
#: this list (``LOOSE_FILE_PATTERNS``); a test keeps the two equal.
DEFAULT_PATTERNS: Final[tuple[str, ...]] = (
    "plan.md",
    "plans.md",
    "*-plan.md",
    "*_plan.md",
    "*.plan.md",
    "master-plan.md",
    "spec.md",
    "specs.md",
    "*-spec.md",
    "*_spec.md",
    "requirements.md",
    "roadmap.md",
    "tasks.md",
    "notes.md",
    "*-notes.md",
    "*_notes.md",
    "todo.md",
    "progress.md",
    "handoff.md",
    "open-items.md",
)

#: Names that usually hold a secret; never adopted, whatever the patterns.
_SECRET_NAMES: Final[tuple[str, ...]] = (".env*", "*.pem", "*.key", "id_*")

Kind = Literal["file", "memory"]


class WorkspaceAdoptionError(OSError):
    """The workspace cannot safely hold adopted work; nothing was copied.

    Built from its message alone, so ``str()`` is that message.
    """


@dataclass(frozen=True)
class AdoptionItem:
    """One source adoption brings into the workspace.

    Attributes:
        kind: ``"file"`` for a loose project-root file, ``"memory"`` for a
            harness memory file kept for this project.
        source: The file as found.
        target: Where the copy lands under ``.apothem/adopted/<date>/``.
        origin: A short label: ``project root`` or the harness name.
    """

    kind: Kind
    source: Path
    target: Path
    origin: str


@dataclass(frozen=True)
class AdoptionFailure:
    """One source that could not be read, copied or removed.

    Attributes:
        path: The source.
        reason: Why, in the system's words.
    """

    path: Path
    reason: str


@dataclass
class AdoptionSurvey:
    """What adoption would take, and what it leaves out.

    Attributes:
        items: The sources to copy.
        notes: Why something the user may expect is not in ``items``.
    """

    items: list[AdoptionItem] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass
class AdoptionOutcome:
    """What one adoption pass did.

    Attributes:
        base: The project root.
        folder: The dated adoption folder.
        adopted: Items copied (or moved) in this pass.
        moved: Sources removed after a verified copy (``move=True`` only).
        skipped: Items already adopted, on this or an earlier date; the
            target is the copy found.
        conflicts: Items whose target exists with different bytes.
        failed: Sources that could not be read, copied or removed.
        notes: What was left out, and why.
        report: The report path, or ``None`` when this run wrote none.
    """

    base: Path
    folder: Path
    adopted: list[AdoptionItem] = field(default_factory=list)
    moved: list[Path] = field(default_factory=list)
    skipped: list[AdoptionItem] = field(default_factory=list)
    conflicts: list[AdoptionItem] = field(default_factory=list)
    failed: list[AdoptionFailure] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    report: Path | None = None

    def to_dict(self) -> dict[str, object]:
        """Return the outcome as JSON-ready data (paths as strings).

        Returns:
            A dict with ``base``, ``folder``, ``adopted``, ``moved``,
            ``skipped``, ``conflicts``, ``failed``, ``notes`` and ``report``.
        """

        def rows(items: Iterable[AdoptionItem]) -> list[dict[str, str]]:
            return [
                {
                    "kind": item.kind,
                    "origin": item.origin,
                    "source": str(item.source),
                    "target": str(item.target),
                }
                for item in items
            ]

        return {
            "base": str(self.base),
            "folder": str(self.folder),
            "adopted": rows(self.adopted),
            "moved": [str(path) for path in self.moved],
            "skipped": rows(self.skipped),
            "conflicts": rows(self.conflicts),
            "failed": [
                {"path": str(item.path), "reason": item.reason} for item in self.failed
            ],
            "notes": list(self.notes),
            "report": str(self.report) if self.report is not None else None,
        }


def claude_project_slug(project_root: Path) -> str:
    """Return the folder name Claude Code keeps a project's memory under.

    Claude Code names a project's folder under ``~/.claude/projects/`` after
    the project's absolute path with every character other than a letter or
    a digit replaced by ``-``.

    Example:
        >>> claude_project_slug(Path("/home/u/my.proj"))
        '-home-u-my-proj'
    """
    return re.sub(r"[^A-Za-z0-9]", "-", str(project_root))


def _claude_home(environ: Mapping[str, str], home: Path) -> Path:
    configured = environ.get("CLAUDE_CONFIG_DIR", "").strip()
    return Path(configured).expanduser() if configured else home / ".claude"


def git_root(base: Path) -> Path | None:
    """Return the nearest folder at or above *base* that holds a ``.git`` entry.

    Args:
        base: The folder to start from; it need not exist.

    Returns:
        The folder with links resolved, or ``None`` outside a git repository.

    Example:
        >>> git_root(Path("/nonexistent/project")) is None
        True
    """
    resolved = base.resolve()
    for folder in (resolved, *resolved.parents):
        if os.path.lexists(folder / ".git"):
            return folder
    return None


def main_repository_root(base: Path) -> Path:
    """Return the folder Claude Code derives a project's memory folder from.

    That is the root of the main checkout, which every subfolder and linked
    worktree of a repository shares, or *base* itself outside git.

    Args:
        base: Any folder of the project.

    Returns:
        The folder's absolute path with links resolved.
    """
    root = git_root(base)
    if root is None:
        return base.resolve()
    entry = root / ".git"
    if not entry.is_file():
        return root
    # A linked worktree's .git file names its own git folder, whose commondir
    # file names the shared one. A submodule has no commondir file.
    try:
        pointer = entry.read_text(encoding="utf-8").strip()
        git_dir = root / pointer.removeprefix("gitdir:").strip()
        shared = (git_dir / "commondir").read_text(encoding="utf-8").strip()
        common = (git_dir / shared).resolve()
    except (OSError, UnicodeDecodeError, ValueError):
        return root
    return common.parent if common.name == ".git" else root


def _gemini_memory(
    project_root: Path, *, home: Path, environ: Mapping[str, str]
) -> Path | None:
    """Return Gemini CLI's private memory folder for *project_root*, if any.

    Gemini CLI gives each project a short name in ``~/.gemini/projects.json``
    and keeps the memory under ``~/.gemini/tmp/<name>/memory``. A project it
    never opened has no entry and gives ``None``.
    """
    configured = environ.get("GEMINI_CLI_HOME", "").strip()
    root = (Path(configured).expanduser() if configured else home) / ".gemini"
    try:
        registry = json.loads((root / "projects.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    projects = registry.get("projects") if isinstance(registry, dict) else None
    if not isinstance(projects, dict):
        return None
    name = projects.get(_vendor_project_path(project_root))
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9-]+", name):
        return None
    return root / "tmp" / name / "memory"


def _vendor_project_path(project_root: Path) -> str:
    """Return the absolute path as Gemini CLI and Qwen Code key it."""
    path = str(project_root.resolve())
    return path.lower() if os.name == "nt" else path


def _qwen_memory(project_root: Path, *, home: Path, environ: Mapping[str, str]) -> Path:
    """Return Qwen Code's private memory folder for *project_root*.

    Qwen Code names it after the path, with every character other than an
    ASCII letter or digit replaced by ``-``, plus a hash of the path. A folder
    set through its ``runtimeOutputDir`` setting is not read, nor is
    ``<project>/.qwen/memory``, which ``QWEN_CODE_MEMORY_LOCAL=1`` selects.
    """
    root = home / ".qwen"
    for name in ("QWEN_HOME", "QWEN_RUNTIME_DIR", "QWEN_CODE_MEMORY_BASE_DIR"):
        configured = environ.get(name, "").strip()
        if configured:
            root = Path(configured).expanduser()
    path = _vendor_project_path(project_root)
    prefix = re.sub(r"[^a-zA-Z0-9]", "-", path)[:120] or "root"
    digest = hashlib.sha256(path.encode("utf-8")).hexdigest()[:16]
    return root / "projects" / f"{prefix}-{digest}" / "memory"


def _memory_sources(
    project_root: Path, *, home: Path, environ: Mapping[str, str]
) -> list[tuple[str, Path]]:
    """Return ``(harness, memory folder)`` pairs that belong to *project_root*.

    Only harnesses that keep a private memory folder per project are listed.
    The others keep theirs in the project's own instruction file, in one
    user-wide or per-agent file, or not at all.
    """
    claude = _claude_home(environ, home) / "projects"
    slug = claude_project_slug(main_repository_root(project_root))
    sources = [("claude-code", claude / slug / "memory")]
    gemini = _gemini_memory(project_root, home=home, environ=environ)
    if gemini is not None:
        sources.append(("gemini-cli", gemini))
    sources.append(
        ("qwen-code", _qwen_memory(project_root, home=home, environ=environ))
    )
    return sources


def _run_git(base: Path, *arguments: str) -> tuple[int, bytes] | None:
    """Run git in *base*; return its exit code and output, or ``None``."""
    git = shutil.which("git")
    if git is None:
        return None
    # A git hook sets these to its own repository, which may not be this one.
    redirects = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX")
    try:
        completed = subprocess.run(  # noqa: S603 — literal argv; git resolved to a full path
            [git, *arguments],
            cwd=base,
            env={k: v for k, v in os.environ.items() if k not in redirects},
            capture_output=True,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return completed.returncode, completed.stdout


def _tracked_files(base: Path) -> set[str] | None:
    """Return the project-root names git tracks.

    An empty set means no git repository; ``None`` means there is one but git
    could not list its files, so any file may be tracked.
    """
    if git_root(base) is None:
        return set()
    answer = _run_git(base, "ls-files", "-z", "--", ".")
    if answer is None or answer[0] != 0:
        return None
    names = os.fsdecode(answer[1]).split("\0")
    return {name.lower() for name in names if name and "/" not in name}


def _memory_files(folder: Path, notes: list[str]) -> Iterator[Path]:
    """Yield the regular files under *folder* without entering any link."""
    try:
        entries = sorted(folder.iterdir())
    except OSError as exc:
        notes.append(f"{folder} could not be read: {_reason(exc)}")
        return
    for entry in entries:
        if is_link(entry):
            notes.append(f"{entry} is a link; not adopted")
        elif entry.is_dir():
            yield from _memory_files(entry, notes)
        elif entry.is_file():
            yield entry


def _matches(name: str, patterns: Sequence[str]) -> bool:
    lowered = name.lower()
    return any(fnmatch.fnmatchcase(lowered, pattern.lower()) for pattern in patterns)


def adoption_folder(base: Path, *, today: date | None = None) -> Path:
    """Return ``<base>/.apothem/adopted/<YYYY-MM-DD>`` for *today*.

    Example:
        >>> adoption_folder(Path("p"), today=date(2026, 12, 22)).as_posix()
        'p/.apothem/adopted/2026-12-22'

    Args:
        base: The project root.
        today: The adoption date. Default ``None`` means today.

    Returns:
        The dated folder path; nothing is created.
    """
    day = today or date.today()
    return base / ".apothem" / ADOPTED_DIR / day.isoformat()


def survey_adoptable(
    base: Path,
    *,
    home: Path | None = None,
    environ: Mapping[str, str] | None = None,
    patterns: Sequence[str] = DEFAULT_PATTERNS,
    today: date | None = None,
) -> AdoptionSurvey:
    """List the loose working files and harness memories *base* can adopt.

    Reads only. Loose files are regular files directly in *base* whose name
    matches *patterns* and that git does not track. Memories are the files
    in each harness's memory folder for this project. Links, and files named
    like keys or environment files, are left out.

    Args:
        base: The project root.
        home: The account home holding harness folders. Default ``None``
            means :meth:`Path.home`.
        environ: Environment for ``CLAUDE_CONFIG_DIR``. Default ``None``
            means :data:`os.environ`.
        patterns: Case-insensitive ``fnmatch`` patterns for loose files.
            Default :data:`DEFAULT_PATTERNS`.
        today: The date that names the adoption folder. Default today.

    Returns:
        The items in a stable order (loose files by name, then memories by
        harness and name) and notes on what was left out.

    Raises:
        OSError: When *base* cannot be listed.

    Example:
        >>> survey_adoptable(Path("/nonexistent"), home=Path("/nonexistent")).items
        []
    """
    survey = AdoptionSurvey()
    if not base.is_dir():
        return survey
    folder = adoption_folder(base, today=today)
    loose = [
        path
        for path in sorted(base.iterdir(), key=lambda p: p.name.lower())
        if _matches(path.name, patterns) and path.is_file() and not is_link(path)
    ]
    tracked = _tracked_files(base) if loose else set()
    if tracked is None:
        survey.notes.append(
            "git could not list the files it tracks, so no file in the project "
            f"folder was adopted: {', '.join(path.name for path in loose)}"
        )
        loose = []
    found = [
        AdoptionItem("file", path, folder / "files" / path.name, "project root")
        for path in loose
        if path.name.lower() not in (tracked or set())
    ]
    env = os.environ if environ is None else environ
    for harness, memory_dir in _memory_sources(
        base, home=home or Path.home(), environ=env
    ):
        if is_link(memory_dir):
            survey.notes.append(f"{memory_dir} is a link; its memories were left out")
            continue
        if not memory_dir.is_dir():
            continue
        found += [
            AdoptionItem(
                "memory",
                path,
                folder / "memories" / harness / path.relative_to(memory_dir),
                harness,
            )
            for path in _memory_files(memory_dir, survey.notes)
        ]
    for item in found:
        if _matches(item.source.name, _SECRET_NAMES):
            survey.notes.append(f"{item.source} may hold a secret; not adopted")
        else:
            survey.items.append(item)
    return survey


def discover_adoptable(
    base: Path,
    *,
    home: Path | None = None,
    environ: Mapping[str, str] | None = None,
    patterns: Sequence[str] = DEFAULT_PATTERNS,
    today: date | None = None,
) -> list[AdoptionItem]:
    """Return only the items of :func:`survey_adoptable`, without its notes.

    Example:
        >>> discover_adoptable(Path("/nonexistent"), home=Path("/nonexistent"))
        []
    """
    return survey_adoptable(
        base, home=home, environ=environ, patterns=patterns, today=today
    ).items


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _cell(value: object) -> str:
    """Return *value* as text that stays on one line of a Markdown table."""
    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def _table(items: Sequence[AdoptionItem], folder: Path) -> list[str]:
    """Return the Markdown table of *items*, with each copy named from *folder*."""
    lines = ["| Kind | From | Source | Copy |", "|---|---|---|---|"]
    for item in items:
        # An earlier adoption's copy sits in a sibling folder: ../<date>/...
        target = Path(os.path.relpath(item.target, folder)).as_posix()
        lines.append(
            f"| {item.kind} | {item.origin} | `{_cell(item.source)}` "
            f"| `{_cell(target)}` |"
        )
    return lines


def _failure_lines(failures: Sequence[AdoptionFailure]) -> list[str]:
    """Return the report's section on the sources that failed."""
    return [
        f"### Failed ({len(failures)})",
        "",
        *(f"- `{_cell(item.path)}`: {_cell(item.reason)}" for item in failures),
        "",
    ]


def render_run(outcome: AdoptionOutcome, *, run: int = 1) -> str:
    """Return the ``REPORT.md`` section that describes one adoption run.

    Lists each adopted source and its new place, what was already adopted,
    the conflicts left for the user and what could not be read or copied.

    Args:
        outcome: The pass to describe.
        run: The run's number within its dated folder. Default ``1``.

    Returns:
        The Markdown text, ending with a newline.
    """
    lines = [
        f"## Run {run}",
        "",
        f"### Adopted ({len(outcome.adopted)})",
        "",
        *(_table(outcome.adopted, outcome.folder) if outcome.adopted else ["None."]),
        "",
    ]
    if outcome.skipped:
        lines += [
            f"### Already adopted ({len(outcome.skipped)})",
            "",
            *_table(outcome.skipped, outcome.folder),
            "",
        ]
    if outcome.conflicts:
        lines += [
            f"### Conflicts ({len(outcome.conflicts)})",
            "",
            "A different file already has this name here. Neither was changed; "
            "merge them by hand.",
            "",
            *_table(outcome.conflicts, outcome.folder),
            "",
        ]
    if outcome.failed:
        lines += _failure_lines(outcome.failed)
    if outcome.notes:
        lines += ["### Notes", "", *(f"- {_cell(note)}" for note in outcome.notes), ""]
    return "\n".join(lines)


def _report_header(day: date) -> str:
    """Return the opening of a new adoption report for *day*."""
    return "\n".join(
        [
            f"# Adopted work, {day.isoformat()}",
            "",
            "`apothem migrate-workspace --adopt` copied the work below into this "
            "folder. Plans, specs and notes are under `files/`; harness memories "
            "for this project are under `memories/<harness>/`. Start the next "
            "plan or goal from these files (for example, give them to `/plan-spec` "
            "as inputs), then keep new state in the workspace folders. Each run "
            "adds a section.",
            "",
        ]
    )


def _append_report(report: Path, text: str) -> None:
    """Append *text* to *report*, leaving what is there as it is."""
    # A file name can hold a byte sequence that is not text, so it is escaped.
    with report.open(
        "a", encoding="utf-8", errors="backslashreplace", newline="\n"
    ) as handle:
        handle.write(text)


def _write_run(outcome: AdoptionOutcome, day: date) -> None:
    """Add this run's section to ``REPORT.md``, creating the file when needed."""
    report = outcome.folder / REPORT_NAME
    home_write_guard.refuse_real_home_write(report, operation="write")
    report.parent.mkdir(parents=True, exist_ok=True)
    if is_link(report):
        raise WorkspaceAdoptionError(f"{report} is a link; it was not written")
    if report.exists():
        known = report.read_text(encoding="utf-8", errors="replace")
        run = len(re.findall(r"^## Run \d+", known, re.MULTILINE)) + 1
        lead = "\n" if known.endswith("\n") else "\n\n"
    else:
        run = 1
        lead = _report_header(day) + "\n"
    _append_report(report, lead + render_run(outcome, run=run))
    outcome.report = report


def _linked_part(base: Path, target: Path) -> Path | None:
    """Return the first part of *target* below *base* that is a link, if any."""
    current = base
    for part in target.relative_to(base).parts:
        current = current / part
        if is_link(current):
            return current
    return None


def check_workspace(base: Path, *, today: date | None = None) -> None:
    """Raise unless adopted work can be kept safely under *base*.

    Reads only. The dated folder and its parents must not be links, which
    would send private files somewhere else. Inside a git repository the
    folder must also be ignored, so a copied memory cannot be committed.

    Args:
        base: The project root.
        today: The date that names the adoption folder. Default today.

    Raises:
        WorkspaceAdoptionError: When a part of the path is a link, git does
            not ignore the folder, or git cannot be asked.

    Example:
        >>> check_workspace(Path("/nonexistent"))
    """
    folder = adoption_folder(base, today=today)
    linked = _linked_part(base, folder)
    if linked is not None:
        raise WorkspaceAdoptionError(
            f"{linked} is a link, so nothing was copied; adopted work must stay "
            "inside the project"
        )
    if git_root(base) is None:
        return
    answer = _run_git(base, "check-ignore", "-q", "--", str(folder / REPORT_NAME))
    if answer is None or answer[0] not in (0, 1):
        raise WorkspaceAdoptionError(
            "git could not be asked whether .apothem/adopted/ is ignored, so nothing was "
            "copied; check that 'git status' works in this folder"
        )
    if answer[0] == 1:
        raise WorkspaceAdoptionError(
            "git does not ignore .apothem/adopted/, so nothing was copied: harness "
            "memories are private and could be committed. Add these two lines "
            f"to {base / '.gitignore'} and run the command again: "
            "'.apothem/*' and '!.apothem/.keep'. They keep all of .apothem/ out "
            "of git; the plans-discipline page has the longer block that lets "
            "plans be committed"
        )


def _earlier_copy(base: Path, item: AdoptionItem) -> Path | None:
    """Return a copy of *item* with the same bytes from any adoption date."""
    root = base / ".apothem" / ADOPTED_DIR
    relative = Path(*item.target.relative_to(root).parts[1:])
    candidates = [item.target]
    if root.is_dir():
        candidates += [
            folder / relative
            for folder in sorted(root.iterdir(), reverse=True)
            if folder.is_dir() and not is_link(folder)
        ]
    wanted: str | None = None
    for candidate in candidates:
        if _linked_part(base, candidate) is None and candidate.is_file():
            wanted = wanted or _digest(item.source)
            if _digest(candidate) == wanted:
                return candidate
    return None


def _copy(item: AdoptionItem) -> None:
    """Copy *item* whole or not at all, readable by its owner, with its times."""
    times = item.source.stat()
    data = item.source.read_bytes()
    item.target.parent.mkdir(parents=True, exist_ok=True)
    write_bytes_atomically(item.target, data)
    with contextlib.suppress(OSError):
        os.utime(item.target, ns=(times.st_atime_ns, times.st_mtime_ns))


def _adopt_one(base: Path, item: AdoptionItem, outcome: AdoptionOutcome) -> None:
    """Copy *item* unless a copy exists, and record what happened."""
    linked = _linked_part(base, item.target)
    if linked is not None:
        outcome.failed.append(AdoptionFailure(item.source, f"{linked} is a link"))
        return
    earlier = _earlier_copy(base, item)
    if earlier is not None:
        outcome.skipped.append(replace(item, target=earlier))
    elif item.target.exists():
        outcome.conflicts.append(item)
    else:
        home_write_guard.refuse_real_home_write(item.target, operation="write")
        _copy(item)
        outcome.adopted.append(item)


def adopt_workspace(
    base: Path,
    *,
    move: bool = False,
    home: Path | None = None,
    environ: Mapping[str, str] | None = None,
    patterns: Sequence[str] = DEFAULT_PATTERNS,
    today: date | None = None,
) -> AdoptionOutcome:
    """Copy (or, with *move*, move) the adoptable work into the workspace.

    Each item from :func:`survey_adoptable` is copied to its target, unless
    any dated folder already holds the same content under that name. Then
    ``REPORT.md`` gets a section for this run when anything was adopted, in
    conflict or failed. Only after that, with *move*, is each project-root
    source with a verified copy removed; memories are always copied. A file
    that cannot be read, copied or removed is listed in ``failed`` and the
    rest go on.

    Args:
        base: The project root; must be an existing folder.
        move: Remove each project-root source after a verified copy. Default
            ``False``; the caller asks the user before passing ``True``.
        home: As in :func:`survey_adoptable`.
        environ: As in :func:`survey_adoptable`.
        patterns: As in :func:`survey_adoptable`.
        today: As in :func:`survey_adoptable`.

    Returns:
        The :class:`AdoptionOutcome`.

    Raises:
        FileNotFoundError: When *base* is not a folder.
        WorkspaceAdoptionError: When :func:`check_workspace` refuses the
            workspace; nothing was copied.
        OSError: When the report cannot be written; no source was removed.
        RealHomeWriteError: While a pytest test runs, when a target is in a
            protected folder of the real home.
    """
    if not base.is_dir():
        raise FileNotFoundError(f"project folder does not exist: {base}")
    day = today or date.today()
    survey = survey_adoptable(
        base, home=home, environ=environ, patterns=patterns, today=day
    )
    outcome = AdoptionOutcome(
        base=base, folder=adoption_folder(base, today=day), notes=list(survey.notes)
    )
    if not survey.items:
        return outcome
    check_workspace(base, today=day)
    for item in survey.items:
        try:
            _adopt_one(base, item, outcome)
        except home_write_guard.RealHomeWriteError:
            raise
        except OSError as exc:
            outcome.failed.append(AdoptionFailure(item.source, _reason(exc)))
    if outcome.adopted or outcome.conflicts or outcome.failed:
        _write_run(outcome, day)
    if move:
        _remove_sources(outcome, day)
    return outcome


def _reason(exc: OSError) -> str:
    return f"{type(exc).__name__}: {exc.strerror or exc}"


def _remove_sources(outcome: AdoptionOutcome, day: date) -> None:
    """Remove each project-root source whose copy has the same content."""
    failed: list[AdoptionFailure] = []
    for item in (*outcome.adopted, *outcome.skipped):
        if item.kind != "file":
            continue
        home_write_guard.refuse_real_home_write(item.source, operation="remove")
        try:
            if _digest(item.target) != _digest(item.source):
                failed.append(
                    AdoptionFailure(
                        item.source, "changed after it was copied; not removed"
                    )
                )
                continue
            item.source.unlink()
        except OSError as exc:
            failed.append(
                AdoptionFailure(item.source, f"copied but not removed: {_reason(exc)}")
            )
            continue
        outcome.moved.append(item.source)
    outcome.failed += failed
    if not outcome.moved and not failed:
        return
    lines = [""]
    if outcome.moved:
        lines += [
            f"### Moved ({len(outcome.moved)})",
            "",
            "These sources were removed after their copy was checked:",
            "",
            *(f"- `{_cell(path)}`" for path in outcome.moved),
            "",
        ]
    if failed:
        lines += _failure_lines(failed)
    try:
        if outcome.report is None:
            _write_run(outcome, day)
        if outcome.report is not None:
            _append_report(outcome.report, "\n".join(lines))
    except OSError as exc:
        outcome.notes.append(f"the report does not list the moves: {_reason(exc)}")


__all__ = [
    "ADOPTED_DIR",
    "DEFAULT_PATTERNS",
    "REPORT_NAME",
    "AdoptionFailure",
    "AdoptionItem",
    "AdoptionOutcome",
    "AdoptionSurvey",
    "WorkspaceAdoptionError",
    "adopt_workspace",
    "adoption_folder",
    "check_workspace",
    "claude_project_slug",
    "discover_adoptable",
    "git_root",
    "main_repository_root",
    "render_run",
    "survey_adoptable",
]
