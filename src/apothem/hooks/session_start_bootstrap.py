"""Session-start bootstrap hook for the Apothem ecosystem.

Gathers ecosystem context at SessionStart and emits a single-line JSON
envelope: ``{"hookSpecificOutput":{"hookEventName":"SessionStart",...}}``.

The bootstrap produces a plaintext `additionalContext` payload composed
of these blocks, each present only when it applies, in this order:

* **Plugin posture** — a pointer to the bundled rules when Apothem runs as a
  plugin alone.
* **Session bootstrap** — source, model, and agent-type echoed back from
  the hook's stdin JSON (optional).
* **Post-compaction recovery** — the recovery read sequence, after a
  compaction only.
* **Skill index** — the generated ``hooks/messages/skill-index.md`` (Claude
  Code only, when the file exists): the shipped skills grouped by task, so
  discovery survives the harness dropping skill descriptions from its listing.
* **Memory summary** — the first paragraph of ``## Project Overview``,
  ``**Latest:**`` value, topic file names, and top bullets from
  ``## Key Conventions``, one block per ``MEMORY.md`` index of the project: the
  harness's own, unless the running tool loads it itself, and the shared one
  under ``.apothem/memory/``. Each block names its index.
* **Shared project memory** — one line that names the shared index, whenever it
  has entries. It stays when the summary is left out for size.
* **Plan summary** — the most recently modified plan suite (if any) and
  key fields pulled from its ``PROGRESS.md``, plus one line suggesting
  ``apothem migrate-workspace --adopt --dry-run`` when the project holds work
  from before Apothem (:func:`adoption_notice`).
* **Open items** — the still-open entries of ``.apothem/open-items.md``, so
  work carried over from an earlier session is seen at start and after a
  compaction. ``.apothem/signals.md`` is listed the same way as **Open signals**.
* **Knowledge-base drift** — one line when the project's knowledge base (made
  by the ``knowledge-wiki`` skill) changed since its recorded baseline.
* **Learning capture** — with ``enforcement.learning_loop`` on, the command
  that records a correction on this install
  (:func:`execution_signals.record_notice`).
* **Lessons** — with ``enforcement.learning_loop`` on, the lessons file to read
  before starting, when it has text (:func:`execution_signals.lessons_notice`).
* **Learning review** — with ``enforcement.learning_loop`` on, one line at a
  new session when captured lessons wait for the user, at most once every
  ``memory.review_notice_days`` days (default 7) per project
  (:func:`execution_signals.review_notice`).
* **Memory upkeep** — one line at a new session when the memory index is over
  its size limit or a consolidation pass is due (:func:`memory_upkeep_notice`).
* **Conformity posture** — the standing session-start posture message.

Any unexpected exception is caught at the outermost boundary; a valid
failure envelope is emitted and the process exits 0.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

_HOOKS_DIR: Final[Path] = Path(__file__).resolve().parent
_LIB_DIR: Final[Path] = _HOOKS_DIR / "lib"

# Cap on how many bulleted items (topic files, key conventions) the
# bootstrap surfaces. Both the display slices in the summary
# dataclasses and the parser-function defaults below pull from this
# constant, so the slice acts as a safety belt: if a parser is later
# called with a wider limit elsewhere, the bootstrap output still
# stays bounded at this width.
_BULLET_PREVIEW_LIMIT: Final[int] = 3

# Cap on one value of the memory summary, in characters. It keeps the longest
# summary of two indexes well under the session-start size limit, so one long
# paragraph cannot push a block out.
_MEMORY_VALUE_MAX_CHARS: Final[int] = 400

# Cap on how many numbered items (critical files for the next phase)
# the bootstrap surfaces. Larger than the bullet cap because the
# critical-files list is the manifest a fresh session reads first to
# pick up where the last session left off; five items keeps that
# surface useful without bloating the SessionStart envelope.
_NUMBERED_PREVIEW_LIMIT: Final[int] = 5
# Insert both paths so ``from emit_hook_context import …`` works whether
# this script is invoked directly or via ``dispatch.py`` (which adds
# ``_HOOKS_DIR`` itself). Without the hooks-dir entry, direct invocation
# raises ``ModuleNotFoundError`` because ``emit_hook_context`` lives in
# ``hooks/``, not ``hooks/lib/``.
for _path in (_HOOKS_DIR, _LIB_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from emit_hook_context import (
    build_envelope,
    emit_failure_envelope,
    emit_hook_envelope,
    normalize_ascii,
    read_hook_stdin,
)
from execution_signals import lessons_notice, record_notice, review_notice
from log import get_logger
from message_text import strip_maintainer_text

_logger = get_logger(__name__)

_H2 = re.compile(r"^##\s+(.+?)\s*$")
_BOLD_FIELD = re.compile(r"^\*\*([^:*]+):\*\*\s*(.*?)\s*$")
_BULLET = re.compile(r"^\s*-\s+(.+?)\s*$")
_NUMBERED = re.compile(r"^\s*\d+\.\s+(.+?)\s*$")
_MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\(([^)]+\.md)\)")


@dataclass(frozen=True)
class SessionMeta:
    """What the hook's stdin payload says about the session.

    Each field is ``""`` when the payload does not carry it.

    Attributes:
        source: How the session started, for example ``startup``, ``resume`` or
            ``compact``.
        model: The model's id.
        agent_type: The agent the session runs as.
    """

    source: str = ""
    model: str = ""
    agent_type: str = ""

    @classmethod
    def from_payload(cls, payload: dict[str, object] | None) -> SessionMeta:
        """Extract session-bootstrap fields from a stdin payload.

        Args:
            payload: The hook's stdin payload, or None when there is none.

        Returns:
            The fields, each ``""`` when the payload does not carry it as text.
        """
        if not payload:
            return cls()
        return cls(
            source=_as_str(payload.get("source")),
            model=_as_str(payload.get("model")),
            agent_type=_as_str(payload.get("agent_type")),
        )

    def lines(self) -> list[str]:
        """Return the bullet-list lines for this metadata block.

        Returns:
            One line per known field; empty when none is known.
        """
        rows: list[str] = []
        if self.source:
            rows.append(f"- Session source: {self.source}")
        if self.model:
            rows.append(f"- Model: {self.model}")
        if self.agent_type:
            rows.append(f"- Agent: {self.agent_type}")
        return rows


@dataclass
class MemorySummary:
    """What the session start shows of a ``MEMORY.md`` index.

    Attributes:
        overview: The first paragraph of its project overview.
        latest: The value of its ``**Latest:**`` line.
        topic_files: The topic files it links to.
        key_conventions: The first bullets of its key conventions.
    """

    overview: str = ""
    latest: str = ""
    topic_files: list[str] = field(default_factory=list)
    key_conventions: list[str] = field(default_factory=list)

    def lines(self) -> list[str]:
        """Return the bullet-list lines for this memory block.

        Returns:
            One line per known field and convention, each value cut at
            :data:`_MEMORY_VALUE_MAX_CHARS`; empty when there is nothing to show.
        """
        rows: list[str] = []
        if self.overview:
            rows.append(f"- Project overview: {_shortened(self.overview)}")
        if self.latest:
            rows.append(f"- Latest memory entry: {_shortened(self.latest)}")
        if self.topic_files:
            preview = ", ".join(self.topic_files[:_BULLET_PREVIEW_LIMIT])
            rows.append(f"- Topic files: {_shortened(preview)}")
        for convention in self.key_conventions[:_BULLET_PREVIEW_LIMIT]:
            rows.append(f"- Convention: {_shortened(convention)}")
        return rows


@dataclass
class PlanSummary:
    """What the session start shows of the active plan suite.

    Each text is ``""`` when the suite does not give it.

    Attributes:
        suite_name: The suite's folder name.
        status: The suite's status.
        phase_in_progress: The phase under way.
        task_in_progress: The task under way.
        next_action: What to do next.
        blockers: What the work waits for.
        critical_files: The files to read first, in the suite's order.
    """

    suite_name: str = ""
    status: str = ""
    phase_in_progress: str = ""
    task_in_progress: str = ""
    next_action: str = ""
    blockers: str = ""
    critical_files: list[str] = field(default_factory=list)

    def lines(self) -> list[str]:
        """Return the bullet-list lines for this plan block.

        Returns:
            One line per known field and critical file; empty when there is nothing to
            show.
        """
        rows: list[str] = []
        if self.suite_name:
            rows.append(f"- Active suite: {self.suite_name}")
        if self.status:
            rows.append(f"- Suite status: {self.status}")
        if self.phase_in_progress:
            rows.append(f"- Phase in progress: {self.phase_in_progress}")
        if self.task_in_progress:
            rows.append(f"- Task in progress: {self.task_in_progress}")
        if self.next_action:
            rows.append(f"- Next action: {self.next_action}")
        if self.blockers:
            rows.append(f"- Blockers: {self.blockers}")
        for path in self.critical_files[:_NUMBERED_PREVIEW_LIMIT]:
            rows.append(f"- Critical file: {path}")
        return rows


def _as_str(value: object) -> str:
    """Return `value` as a string, or empty when not a string."""
    return value if isinstance(value, str) else ""


def _shortened(value: str) -> str:
    """Return *value*, cut at :data:`_MEMORY_VALUE_MAX_CHARS` with ``...`` last."""
    if len(value) <= _MEMORY_VALUE_MAX_CHARS:
        return value
    return value[: _MEMORY_VALUE_MAX_CHARS - 3].rstrip() + "..."


def _iter_lines(path: Path) -> Iterator[str]:
    """Yield stripped lines from `path`, or nothing if unreadable."""
    try:
        with path.open(encoding="utf-8", errors="replace") as handle:
            for raw in handle:
                yield raw.rstrip("\r\n")
    except OSError as exc:
        _logger.debug("Unable to read %s: %s", path, exc)


def _section_lines(path: Path, heading: str) -> Iterator[str]:
    """Yield lines that appear under `heading` until the next H2."""
    in_section = False
    for line in _iter_lines(path):
        if not in_section:
            if line.strip() == heading:
                in_section = True
            continue
        if _H2.match(line):
            return
        yield line


def first_paragraph(path: Path, heading: str) -> str:
    """Return the first paragraph under `heading`, its lines joined by a space.

    Args:
        path: The Markdown file.
        heading: The whole heading line, such as ``## Project Overview``.

    Returns:
        The text up to the next blank line or heading, or ``""``.
    """
    lines: list[str] = []
    for line in _section_lines(path, heading):
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            lines.append(stripped)
        elif lines:
            break
    return " ".join(lines)


def bold_field(path: Path, key: str) -> str:
    """Return the value of ``**Key:** value`` (first occurrence).

    Args:
        path: The Markdown file to read.
        key: The field's name, matched exactly.

    Returns:
        The value without surrounding spaces, or ``""`` when the field is absent.
    """
    for line in _iter_lines(path):
        match = _BOLD_FIELD.match(line)
        if match and match.group(1).strip() == key:
            return match.group(2).strip()
    return ""


def heading_value(path: Path, prefix: str) -> str:
    """Return the tail of the first line starting with `prefix`.

    Args:
        path: The Markdown file.
        prefix: The start of the line, for example a heading with its colon.

    Returns:
        The text after the prefix, or ``""``.
    """
    for line in _iter_lines(path):
        if line.startswith(prefix):
            return line[len(prefix) :].strip()
    return ""


def topic_file_names(
    path: Path, heading: str, limit: int = _BULLET_PREVIEW_LIMIT
) -> list[str]:
    """Return up to `limit` linked ``.md`` filenames found under `heading`.

    Args:
        path: The Markdown file.
        heading: The whole heading line.
        limit: The most names to return.

    Returns:
        The link targets in file order; empty when the heading is absent.
    """
    names: list[str] = []
    for line in _section_lines(path, heading):
        for match in _MARKDOWN_LINK.finditer(line):
            names.append(match.group(1))
            if len(names) >= limit:
                return names
    return names


def bullets_under(
    path: Path, heading: str, limit: int = _BULLET_PREVIEW_LIMIT
) -> list[str]:
    """Return up to `limit` bullet items under `heading`.

    Args:
        path: The Markdown file.
        heading: The whole heading line.
        limit: The most items to return.

    Returns:
        The items' text in file order; empty when the heading is absent.
    """
    out: list[str] = []
    for line in _section_lines(path, heading):
        match = _BULLET.match(line)
        if match:
            out.append(match.group(1).strip())
            if len(out) >= limit:
                break
    return out


def numbered_under(
    path: Path, heading: str, limit: int = _NUMBERED_PREVIEW_LIMIT
) -> list[str]:
    """Return up to `limit` numbered-list items under `heading`.

    Args:
        path: The Markdown file.
        heading: The whole heading line.
        limit: The most items to return.

    Returns:
        The items' text in file order; empty when the heading is absent.
    """
    out: list[str] = []
    for line in _section_lines(path, heading):
        match = _NUMBERED.match(line)
        if match:
            out.append(match.group(1).strip())
            if len(out) >= limit:
                break
    return out


#: Every character Claude Code replaces with ``-`` in a project folder name.
_SLUG_UNSAFE: Final[re.Pattern[str]] = re.compile(r"[^A-Za-z0-9]")


def project_slug(root: Path) -> str:
    """Convert an absolute path to Claude Code's project-directory slug.

    Claude Code names a project's folder under ``<root>/projects/`` by keeping
    every ASCII letter and digit, case included, and turning every other
    character into ``-`` (``/work/my_app v2`` becomes ``-work-my-app-v2``).
    Runs of ``-`` are kept, as on disk.

    Known limit: Claude Code may shorten the folder name of a very long
    project path and add a hash to it. That rule is not reproduced here, so
    the memory index of such a project is not found and no summary loads. The
    lookup only misses; it never loads another project's memory.
    """
    return _SLUG_UNSAFE.sub("-", str(root).rstrip("/\\"))


def _claude_config_dir() -> Path:
    """Return the Claude Code config root (``CLAUDE_CONFIG_DIR`` or ``~/.claude``)."""
    override = os.environ.get("CLAUDE_CONFIG_DIR", "").strip()
    return Path(override).expanduser() if override else Path.home() / ".claude"


def _shared_memory_index(project: Path) -> Path | None:
    """Return the project's shared ``.apothem/memory/MEMORY.md``, if it exists."""
    shared = project / ".apothem" / "memory" / "MEMORY.md"
    return shared if shared.is_file() else None


def _memory_indexes(project: Path, memory_index: Path | None) -> list[Path]:
    """Return *memory_index* and the shared index, each once, those that exist."""
    found = (memory_index, _shared_memory_index(project))
    return list(dict.fromkeys(index for index in found if index is not None))


def _index_name(project: Path, index: Path) -> str:
    """Return *index* as shown to the model: from the project, else from ``~``."""
    if index.is_relative_to(project):
        return index.relative_to(project).as_posix()
    home = Path.home()
    if index.is_relative_to(home):
        return f"~/{index.relative_to(home).as_posix()}"
    return index.as_posix()


def find_memory_index(
    project: Path, harness_roots: tuple[Path, ...] = ()
) -> Path | None:
    """Locate ``MEMORY.md`` for *project*.

    The memory store is keyed by the slug of the **project** directory under
    each candidate harness root's ``projects/`` folder (the Claude Code config
    root first, then any extra roots the caller passes, such as the installed
    tree). A harness with no per-project memory folder keeps the index in the
    project's shared working directory,
    ``<project>/.apothem/memory/MEMORY.md``, which is read last.

    Args:
        project: The user's project folder.
        harness_roots: Other folders whose ``projects/`` may hold the memory.

    Returns:
        The index file, or None when the project has none.
    """
    roots = (_claude_config_dir(), *harness_roots)
    for root in roots:
        found = _memory_index_under(root / "projects", project)
        if found is not None:
            return found
    return _shared_memory_index(project)


def _memory_index_under(projects_root: Path, project: Path) -> Path | None:
    """Return the project's ``MEMORY.md`` under *projects_root*, or None."""
    if not projects_root.is_dir():
        return None
    # Only the project's own folder counts. There is no partial-name fallback:
    # ``-`` is also the slug's separator, so a match on the last segment takes
    # ``.../other-proj`` for ``.../proj`` and loads another project's memory.
    # The lookup follows the file system's case rule, so a folder whose name
    # differs only in case is found where the file system ignores case.
    direct = projects_root / project_slug(project) / "memory" / "MEMORY.md"
    return direct if direct.is_file() else None


def resolve_project_dir(payload: dict[str, object] | None) -> Path:
    """Return the user's project directory, as data for plans and memory.

    Order: ``CLAUDE_PROJECT_DIR`` (the project root where the session started),
    ``LLM_PROJECT_DIR`` (vendor-neutral alias), the payload ``cwd`` ascended to
    its git root, then the process working directory. The result is only ever
    read as data; no code is loaded from it.

    Args:
        payload: The hook's stdin payload, or None when there is none.

    Returns:
        The folder's absolute path.
    """
    for name in ("CLAUDE_PROJECT_DIR", "LLM_PROJECT_DIR"):
        value = os.environ.get(name, "").strip()
        if value and Path(value).is_dir():
            return Path(value).resolve()
    cwd_value = payload.get("cwd") if isinstance(payload, dict) else None
    start = Path(cwd_value) if isinstance(cwd_value, str) and cwd_value else Path.cwd()
    start = start.resolve()
    for candidate in (start, *start.parents):
        if (candidate / ".git").exists():
            return candidate
    return start


def read_memory_summary(memory_path: Path) -> MemorySummary:
    """Parse a ``MEMORY.md`` index into a `MemorySummary`."""
    return MemorySummary(
        overview=first_paragraph(memory_path, "## Project Overview"),
        latest=bold_field(memory_path, "Latest"),
        topic_files=topic_file_names(memory_path, "## Topic Files"),
        key_conventions=bullets_under(memory_path, "## Key Conventions"),
    )


#: Hook state folder with one session counter per project, kept only while
#: ``memory.consolidate_after_sessions`` is set.
_MEMORY_STATE_DIRNAME: Final[str] = "memory-sessions"


def _count_session(project_root: Path, every: int) -> bool:
    """Count one new session for *project_root*; return True on the *every*-th.

    The count starts again after it is reached, so the request comes back only
    after as many sessions again. A state folder that cannot be written gives
    False: without the counter the line would repeat at every session.
    """
    try:
        from state_dir import hook_state_dir

        name = hashlib.sha256(str(project_root.resolve()).encode("utf-8"))
        counter = hook_state_dir(_MEMORY_STATE_DIRNAME) / name.hexdigest()[:32]
        try:
            seen = int(counter.read_text(encoding="ascii"))
        except (FileNotFoundError, ValueError):
            seen = 0
        due = seen + 1 >= every
        counter.write_text("0" if due else str(seen + 1), encoding="ascii")
    except (OSError, RuntimeError, ValueError):
        return False
    return due


def memory_upkeep_notice(project_root: Path, *indexes: Path) -> str:
    """Return one line asking for a memory consolidation pass, or ``""``.

    The line comes when an index passes ``memory.index_max_lines``, once per
    index and size, and at every ``memory.consolidate_after_sessions``-th new session
    when that setting is set. The caller calls this for a new session only.
    Never raises.

    Args:
        project_root: The project's root folder.
        indexes: The project's ``MEMORY.md`` files.

    Returns:
        The line, or ``""``.
    """
    try:
        every = _block_setting("memory", "consolidate_after_sessions")
        limit = _block_setting("memory", "index_max_lines")
        reasons: list[str] = []
        if every is not None and _count_session(project_root, every):
            reasons.append(f"{every} session(s) have passed since the last request")
        for index in indexes if limit is not None else ():
            size = sum(1 for _ in _iter_lines(index))
            if size > limit:
                name = _index_name(project_root, index)
                reasons.extend(
                    first_showing(
                        project_root,
                        [f"{name} has {size} lines, over the limit of {limit}"],
                    )
                )
    except Exception:  # noqa: BLE001, RUF100 - a notice never breaks session start
        return ""
    if not reasons:
        return ""
    return (
        "Memory upkeep: "
        + " and ".join(reasons)
        + ". When the current request allows, run the consolidation pass of the "
        "auto-memory rule (merge, prune, re-index) and show the user the "
        "planned changes first."
    )


def _new_session_notices(project: Path, memory_index: Path | None) -> list[list[str]]:
    """Return the one-line blocks shown only when a session is new."""
    lines = [review_notice(project)]
    indexes = _memory_indexes(project, memory_index)
    if indexes:
        lines.append(memory_upkeep_notice(project, *indexes))
    return [[line] for line in lines if line]


def _resolve_plan_suites_root(project_root: Path) -> Path:
    """Resolve the plans-suite root for the session-start Plan summary.

    The ``LLM_PLAN_SUITES_DIR`` override wins when set. Otherwise the root is
    chosen by where a suite is, not by which folder exists: every install
    creates an empty ``.apothem/plans``, so the canonical tree is used when it
    holds a suite (or when there is no legacy tree), and the legacy ``.plans``
    tree of a workspace not yet upgraded with ``apothem migrate-workspace`` is
    used otherwise. The statusline resolver in :mod:`apothem.statuslines.render`
    reads the canonical tree only; it shows a status, not the recovery state.
    """
    override = os.environ.get("LLM_PLAN_SUITES_DIR")
    if override:
        return project_root / override
    canonical = project_root / ".apothem" / "plans"
    legacy = project_root / ".plans"
    if find_active_suite(canonical) is not None or not legacy.is_dir():
        return canonical
    return legacy


#: The command the adoption line names. It only reports; the user runs the real
#: move (the same command without ``--dry-run``) when they choose to.
ADOPT_COMMAND: Final[str] = "apothem migrate-workspace --adopt --dry-run"

#: Name patterns (case-insensitive, project root only) of loose working files
#: the adoption line looks for. The hook runs without the ``apothem`` package,
#: so the list is repeated here; a test keeps it equal to
#: ``DEFAULT_PATTERNS`` in ``apothem.lib.workspace_adoption``.
LOOSE_FILE_PATTERNS: Final[tuple[str, ...]] = (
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
#: Most loose files the adoption line names before it says "and N more".
_LOOSE_PLAN_PREVIEW: Final[int] = 3
#: Hook state folder holding one marker per adoption line already shown.
_ADOPTION_STATE_DIRNAME: Final[str] = "adoption-notice"


def _loose_plan_files(project_root: Path) -> list[str]:
    """Return the root-level plan, spec, task and notes files, sorted by name."""
    try:
        entries = list(project_root.iterdir())
    except OSError:
        return []
    found: list[str] = []
    for entry in entries:
        name = entry.name.casefold()
        if any(fnmatch.fnmatchcase(name, item) for item in LOOSE_FILE_PATTERNS):
            try:
                if entry.is_file():
                    found.append(entry.name)
            except OSError:
                continue
    return sorted(found)


def _repository_root(project: Path) -> Path:
    """Return the main checkout of the repository around *project*, else *project*."""
    resolved = project.resolve()
    for folder in (resolved, *resolved.parents):
        if os.path.lexists(folder / ".git"):
            return _main_checkout(folder)
    return resolved


def _vendor_project_path(project: Path) -> str:
    """Return the absolute path as Gemini CLI and Qwen Code key a project."""
    path = str(project.resolve())
    return path.lower() if os.name == "nt" else path


def _gemini_memory_folder(project: Path) -> Path | None:
    """Return Gemini CLI's memory folder for *project*, named in its registry."""
    configured = os.environ.get("GEMINI_CLI_HOME", "").strip()
    root = (Path(configured).expanduser() if configured else Path.home()) / ".gemini"
    try:
        registry = json.loads((root / "projects.json").read_text(encoding="utf-8"))
        name = registry["projects"][_vendor_project_path(project)]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9-]+", name):
        return None
    return root / "tmp" / name / "memory"


def _qwen_memory_folder(project: Path) -> Path:
    """Return Qwen Code's memory folder for *project*, named after its path."""
    root = Path.home() / ".qwen"
    for name in ("QWEN_HOME", "QWEN_RUNTIME_DIR", "QWEN_CODE_MEMORY_BASE_DIR"):
        configured = os.environ.get(name, "").strip()
        if configured:
            root = Path(configured).expanduser()
    path = _vendor_project_path(project)
    prefix = _SLUG_UNSAFE.sub("-", path)[:120] or "root"
    digest = hashlib.sha256(path.encode("utf-8")).hexdigest()[:16]
    return root / "projects" / f"{prefix}-{digest}" / "memory"


def memory_folders(project: Path) -> list[Path]:
    """Return the folders Claude Code, Gemini CLI and Qwen Code keep memory in.

    The hook runs without the ``apothem`` package, so the rules that name them are
    repeated here; a test keeps them equal to the ones the adoption command
    uses (``_memory_sources`` in ``apothem.lib.workspace_adoption``).

    Args:
        project: The project's root folder.

    Returns:
        The folders for *project*, whether or not they exist.
    """
    slug = _SLUG_UNSAFE.sub("-", str(_repository_root(project)))
    folders = [_claude_config_dir() / "projects" / slug / "memory"]
    gemini = _gemini_memory_folder(project)
    if gemini is not None:
        folders.append(gemini)
    return [*folders, _qwen_memory_folder(project)]


def _holds_a_file(folder: Path) -> bool:
    """Return True when *folder* holds a file at any depth."""
    try:
        return any(entry.is_file() for entry in folder.rglob("*"))
    except OSError:
        return False


def adoption_notice(
    project_root: Path, harness_roots: tuple[Path, ...] = ()
) -> list[str]:
    """Return one line suggesting the adoption dry run, or ``[]``.

    The line appears when the project holds work begun outside Apothem's
    workspace: a legacy ``.plans/`` tree, or, until something was adopted, plan,
    spec or notes files at its root or assistant memory kept for it: a file in a
    folder :func:`memory_folders` names, or an index under *harness_roots*.
    ``migrate-workspace --adopt`` writes ``.apothem/adopted/``, so that folder,
    or one in the workspace the profile names, marks an adopted project; a
    ``.apothem/`` folder alone, which every install makes, does not. The hook
    never moves anything; it names the dry run that shows what would be copied.
    :func:`first_showing` keeps the line from repeating at every session start.

    Args:
        project_root: The user's project folder.
        harness_roots: Other folders whose ``projects/`` may hold the project's memory.

    Returns:
        A list of one line, or an empty list.
    """
    if os.environ.get("LLM_PLAN_SUITES_DIR"):
        return []
    reasons: list[str] = []
    if (project_root / ".plans").is_dir():
        reasons.append("a legacy .plans/ folder")
    if not any(
        (workspace / "adopted").is_dir()
        for workspace in (project_root / ".apothem", _workspace_dir(project_root))
    ):
        loose = _loose_plan_files(project_root)
        if loose:
            shown = ", ".join(loose[:_LOOSE_PLAN_PREVIEW])
            extra = len(loose) - _LOOSE_PLAN_PREVIEW
            more = f" and {extra} more" if extra > 0 else ""
            reasons.append(f"plan, spec or notes files at the root ({shown}{more})")
        if any(_holds_a_file(folder) for folder in memory_folders(project_root)) or any(
            _memory_index_under(root / "projects", project_root)
            for root in harness_roots
        ):
            reasons.append("assistant memory kept for this project")
    if not reasons:
        return []
    return [
        "- This project holds work from before Apothem ("
        + "; ".join(reasons)
        + f"). Run `{ADOPT_COMMAND}` to see what would be copied into .apothem/; "
        "nothing changes until you run it without --dry-run."
    ]


def first_showing(project_root: Path, lines: list[str]) -> list[str]:
    """Return *lines* the first time they are seen for *project_root*, else ``[]``.

    A marker named by a hash of the project path and the text is kept in the
    per-user hook state directory, so the same line is shown once and comes
    back only when its text changes (a new reason, or other loose files). When
    the state directory cannot be written the lines are returned, so a notice
    is never lost to a state error.

    Args:
        project_root: The user's project folder.
        lines: The lines to show, or an empty list.

    Returns:
        *lines* itself, or an empty list.
    """
    if not lines:
        return []
    try:
        from state_dir import hook_state_dir

        key = f"{project_root.resolve()}\0" + "\n".join(lines)
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:32]
        marker = hook_state_dir(_ADOPTION_STATE_DIRNAME) / f"{digest}.seen"
        if marker.exists():
            return []
        marker.touch()
    except (OSError, RuntimeError, ValueError):
        return lines
    return lines


def find_active_suite(plans_root: Path) -> Path | None:
    """Return the most recently updated plan suite, or None.

    Args:
        plans_root: The folder that holds one folder per suite.

    Returns:
        The suite whose ``PROGRESS.md`` changed last. A folder counts only when it also
        has a ``PLAN-NOTES.md``.
    """
    if not plans_root.is_dir():
        return None
    best: tuple[float, Path] | None = None
    for entry in plans_root.iterdir():
        if not entry.is_dir():
            continue
        progress = entry / "PROGRESS.md"
        notes = entry / "PLAN-NOTES.md"
        if not (progress.is_file() and notes.is_file()):
            continue
        mtime = progress.stat().st_mtime
        if best is None or mtime > best[0]:
            best = (mtime, entry)
    return best[1] if best else None


def read_plan_summary(suite_dir: Path) -> PlanSummary:
    """Parse a plan suite's ``PROGRESS.md`` into a `PlanSummary`.

    Args:
        suite_dir: The suite's folder.

    Returns:
        The summary; a field the file does not give is empty.
    """
    progress = suite_dir / "PROGRESS.md"
    return PlanSummary(
        suite_name=suite_dir.name,
        status=heading_value(progress, "## Status:"),
        phase_in_progress=bold_field(progress, "Phase in progress"),
        task_in_progress=bold_field(progress, "Task in progress"),
        next_action=bold_field(progress, "Next action"),
        blockers=bold_field(progress, "Blockers"),
        critical_files=numbered_under(progress, "### Critical Files for Next Phase"),
    )


#: The workspace file that carries open items from one session to the next:
#: a Markdown list, one item per line, each naming an owner and a date.
OPEN_ITEMS_RELATIVE: Final[tuple[str, ...]] = (".apothem", "open-items.md")
#: The project's open signals: what a check after a release or a publication
#: found, one item per line, until a stage takes it.
SIGNALS_NAME: Final[str] = "signals.md"
#: Largest open-items file read; a longer one is read up to this size.
_OPEN_ITEMS_MAX_BYTES: Final[int] = 64 * 1024
_LIST_ITEM = re.compile(r"^\s*[-*+]\s+(?:\[(?P<mark>[ xX])\]\s+)?(?P<text>\S.*?)\s*$")


def _workspace_dir(project_root: Path) -> Path:
    """Return the workspace folder the profile names (default ``.apothem``)."""
    try:
        from orchestration_settings import workspace_dir

        return workspace_dir(project_root)
    except (ImportError, OSError, RuntimeError):
        return project_root / OPEN_ITEMS_RELATIVE[0]


def _block_setting(block: str, key: str) -> int | None:
    """Return the profile's whole-number ``<block>.<key>`` setting."""
    from orchestration_settings import block_settings

    value: int | None = block_settings(block)[key]
    return value


def read_open_items(project_root: Path) -> list[str]:
    """Return the open-items block lines for *project_root*, or ``[]``."""
    return _open_lines(
        project_root,
        OPEN_ITEMS_RELATIVE[-1],
        "carry them forward and update the file as each one closes.",
    )


def read_open_signals(project_root: Path) -> list[str]:
    """Return the open-signals block lines for *project_root*, or ``[]``."""
    return _open_lines(
        project_root,
        SIGNALS_NAME,
        "take the ones this session's work covers, and check each off with "
        "the file that took it.",
    )


def _open_lines(project_root: Path, name: str, advice: str) -> list[str]:
    """Return the open entries of the workspace file *name*, or ``[]``.

    Reads *name* in the workspace the profile's ``workspace`` block names, else
    in the project's ``.apothem/``: every Markdown list item is one open entry,
    except one checked off (``- [x]``). A missing, unreadable or empty file, or
    one with no open entry, gives ``[]``, so a project without the file pays
    one existence check. The first line names the file and gives *advice*; up
    to ``context.open_items_shown`` entries follow and the rest are counted.
    """
    default = project_root / OPEN_ITEMS_RELATIVE[0] / name
    path = _workspace_dir(project_root) / name
    try:
        if not path.is_file():
            path = default
        if not path.is_file():
            return []
        with path.open("rb") as handle:
            raw = handle.read(_OPEN_ITEMS_MAX_BYTES)
    except OSError:
        return []
    items: list[str] = []
    for line in raw.decode("utf-8", errors="replace").splitlines():
        match = _LIST_ITEM.match(line)
        if match is None or (match.group("mark") or " ") != " ":
            continue
        items.append(match.group("text"))
    if not items:
        return []
    shown = (
        path.relative_to(project_root).as_posix()
        if path.is_relative_to(project_root)
        else str(path)
    )
    limit = _block_setting("context", "open_items_shown") or len(items)
    rows = [f"- {len(items)} open in {shown}; {advice}"]
    rows.extend(f"- Open: {item}" for item in items[:limit])
    hidden = len(items) - limit
    if hidden > 0:
        rows.append(f"- ...and {hidden} more in the file.")
    return rows


#: Heading in ``hooks/messages/sessionstart.md`` above the paragraphs that apply
#: only while a plan suite is active. The heading line never reaches the model.
PLAN_POSTURE_HEADING: Final[str] = "### With an active plan suite"


def _posture_parts(root: Path) -> tuple[list[str], list[str]]:
    """Split the posture message into its standing and plan-suite lines."""
    lines = _message_lines(root / "hooks" / "messages" / "sessionstart.md")
    if PLAN_POSTURE_HEADING not in lines:
        return lines, []
    cut = lines.index(PLAN_POSTURE_HEADING)
    return lines[:cut], lines[cut + 1 :]


def read_conformity_posture(root: Path) -> list[str]:
    """Read the standing conformity-posture lines (the pre-emission gate pointer).

    The posture lives at ``hooks/messages/sessionstart.md``. The bootstrap
    degrades gracefully when the file is absent or unreadable; a missing
    posture file does not break SessionStart.
    """
    return _posture_parts(root)[0]


def read_plan_posture(root: Path) -> list[str]:
    """Read the posture lines that apply only while a plan suite is active.

    They name the suite's pickup point and its unresolved inquiries, so the
    bootstrap adds them only when :func:`find_active_suite` finds a suite.
    """
    return _posture_parts(root)[1]


def _message_lines(path: Path) -> list[str]:
    """Return a message file's model-facing lines, or [] when unreadable."""
    if not path.is_file():
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return []
    return strip_maintainer_text(text).splitlines()


def read_compaction_recovery(root: Path) -> list[str]:
    """Return the post-compaction recovery lines for a ``source: compact`` start.

    Claude Code discards the ``systemMessage`` of ``PreCompact`` and
    ``PostCompact`` hooks and accepts no ``additionalContext`` from them, so the
    recovery guidance in ``hooks/messages/postcompact.md`` reaches the model
    through the ``SessionStart`` event that follows compaction instead.
    """
    return _message_lines(root / "hooks" / "messages" / "postcompact.md")


#: Prefix the skill index writes before a manual skill's name. Plugin skills,
#: from either install path, are namespaced; bare skill copies are not.
_INDEX_MANUAL_PREFIX: Final[str] = "/apothem:"

#: Under the plugin, every skill is invoked by its namespaced name.
_PLUGIN_NAME_HINT: Final[str] = (
    "Each name above is invoked as apothem:<name> under this plugin."
)


def _claude_code_session(root: Path) -> bool:
    """Return whether this SessionStart runs under Claude Code.

    Claude Code exports ``CLAUDE_PLUGIN_ROOT`` to a plugin's hooks, and a
    CLI install lives under its configuration directory (``~/.claude``, or
    ``CLAUDE_CONFIG_DIR`` when set). ``CLAUDE_PROJECT_DIR`` is no signal: Qwen
    Code sets it for every hook as well, and runs this same bootstrap.
    """
    if os.environ.get("CLAUDE_PLUGIN_ROOT", "").strip() or ".claude" in root.parts:
        return True
    config_dir = os.environ.get("CLAUDE_CONFIG_DIR", "").strip()
    if not config_dir:
        return False
    # Windows paths compare case-insensitively; another drive is never inside.
    return root.absolute().is_relative_to(Path(config_dir).expanduser().absolute())


#: Start of each memory summary's title; the index it reads follows.
_MEMORY_TITLE: Final[str] = "Memory summary ("
_SHARED_MEMORY_TITLE: Final[str] = f"{_MEMORY_TITLE}.apothem/memory/MEMORY.md):"

#: Kept when the memory summary is dropped for size, and shown for an index
#: whose headings the summary does not know.
_SHARED_MEMORY_LINE: Final[str] = (
    "Shared project memory: .apothem/memory/MEMORY.md holds the project facts "
    "kept for every tool. Read it for what is not shown here."
)


def _host_loads_memory(root: Path, memory_index: Path) -> bool:
    """Return whether the running tool loads *memory_index* into context itself.

    Claude Code loads its own ``MEMORY.md`` at launch and again after a
    compaction while auto memory is on. A summary would repeat it, or bring
    back what the user turned off. The project's shared index under
    ``.apothem/memory/`` is loaded by no tool, so its summary stays.
    """
    return _claude_code_session(root) and memory_index.is_relative_to(
        _claude_config_dir() / "projects"
    )


def _memory_blocks(
    root: Path, project: Path, memory_index: Path | None
) -> list[list[str]]:
    """Return one summary per memory index and the line naming the shared index.

    Each summary's title names its index, so a topic file's folder is known. The
    shared index is read whatever *memory_index* is: no tool loads it, so an
    index a harness keeps for the project must not hide it. *memory_index* is
    left out when the running tool loads it itself.
    """
    shared = _shared_memory_index(project)
    blocks: list[list[str]] = []
    for index in _memory_indexes(project, memory_index):
        if _host_loads_memory(root, index):
            continue
        rows = read_memory_summary(index).lines()
        if rows:
            title = (
                _SHARED_MEMORY_TITLE
                if index == shared
                else f"{_MEMORY_TITLE}{_index_name(project, index)}):"
            )
            blocks.append([title, *rows])
    if shared is not None and any(
        line.strip() and not line.startswith("#") for line in _iter_lines(shared)
    ):
        blocks.append([_SHARED_MEMORY_LINE])
    return blocks


def _main_checkout(repo: Path) -> Path:
    """Return the main checkout's root for the repository whose ``.git`` is in ``repo``.

    A ``.git`` folder marks the main checkout itself. In a linked worktree
    ``.git`` is a file whose ``gitdir:`` line names the worktree's folder
    inside the main repository, and that folder's ``commondir`` file names the
    main ``.git`` folder, whose parent is the main checkout. A ``.git`` file
    without ``commondir`` (a submodule, or a separate git folder) and a
    common folder not named ``.git`` (a bare repository, which has no main
    checkout) leave ``repo`` as the root, as does any file that cannot be read.
    """
    marker = repo / ".git"
    if not marker.is_file():
        return repo
    try:
        lines = marker.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return repo
    first = lines[0].strip() if lines else ""
    if not first.startswith("gitdir:"):
        return repo
    gitdir = Path(first.removeprefix("gitdir:").strip())
    if not gitdir.is_absolute():
        gitdir = repo / gitdir
    try:
        common_value = (gitdir / "commondir").read_text(encoding="utf-8").strip()
    except (OSError, UnicodeDecodeError):
        return repo
    if not common_value:
        return repo
    common = Path(common_value)
    if not common.is_absolute():
        common = gitdir / common
    common = common.resolve()
    if common.name != ".git":
        return repo
    return common.parent


def _owned_by_user(root: Path) -> bool:
    """Return whether ``root`` and its ``.git`` and ``.claude`` entries are the user's.

    An entry that does not exist counts as the user's, and a platform without
    user ids (Windows) owns everything.
    """
    getuid = getattr(os, "getuid", None)
    if getuid is None:
        return True
    uid = getuid()
    for path in (root, root / ".git", root / ".claude"):
        try:
            owner = path.lstat().st_uid
        except FileNotFoundError:
            continue
        except OSError:
            return False
        if owner != uid:
            return False
    return True


def _local_settings_root(project: Path) -> Path | None:
    """Return the folder whose local settings file Claude Code reads for ``project``.

    Claude Code's settings page says that in a git repository it reads the
    local file at the repository root, and in a worktree at the main
    checkout's root. It keeps the file beside the shared project file instead
    (``None`` here) outside a git repository, when that root is the home
    folder, or when the root or its ``.git`` or ``.claude`` entry is not the
    user's. On Windows the file always stays beside the shared file; the
    caller checks that, so this function can be tested on any platform.
    """
    repo = next(
        (
            folder
            for folder in (project, *project.parents)
            if (folder / ".git").exists()
        ),
        None,
    )
    if repo is None:
        return None
    root = _main_checkout(repo)
    try:
        if root.resolve() == Path.home().resolve():
            return None
    except (OSError, RuntimeError):
        return None
    if not _owned_by_user(root):
        return None
    return root


def _settings_files() -> list[Path]:
    """Return the Claude Code settings files this session reads, highest first.

    The order is Claude Code's own: project local settings, shared project
    settings, then the user settings of the active profile (``CLAUDE_CONFIG_DIR``
    when set, else ``~/.claude``). The project is ``CLAUDE_PROJECT_DIR``, which
    Claude Code exports to every hook; without it no project file is read.
    Outside Windows Claude Code keeps the project local file at the root
    :func:`_local_settings_root` finds (the main checkout's root in a
    worktree), and a file an earlier release left in the starting folder still
    loads beneath it, so both are listed. Managed settings and ``--settings``
    are not read; a hook cannot see the second, and the first is an
    organization's.
    """
    files: list[Path] = []
    project_value = os.environ.get("CLAUDE_PROJECT_DIR", "").strip()
    if project_value:
        project = Path(project_value).expanduser()
        if os.name != "nt":
            root = _local_settings_root(project)
            if root is not None and root != project:
                files.append(root / ".claude" / "settings.local.json")
        files.append(project / ".claude" / "settings.local.json")
        files.append(project / ".claude" / "settings.json")
    files.append(_claude_config_dir() / "settings.json")
    return files


def _apothem_plugin_enabled() -> bool:
    """Return whether Claude Code's settings turn an Apothem plugin on.

    Both install paths register the plugin: a plugin manager install, and
    ``apothem install``, through ``claude plugin install`` or the two settings
    entries it writes. Either way the settings enable an
    ``apothem@<marketplace>`` id, so the skills load as ``/apothem:<name>``.
    Each ``enabledPlugins`` entry takes its value from the highest file in
    :func:`_settings_files` that sets it, so a ``false`` in project or local
    settings turns off a plugin the user settings turn on. A file that cannot
    be read counts as setting nothing. Only the active profile is read, never
    the ``.claude`` folder an installed tree sits in.
    """
    resolved: dict[str, object] = {}
    for path in _settings_files():
        try:
            settings = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        enabled = settings.get("enabledPlugins") if isinstance(settings, dict) else None
        if not isinstance(enabled, dict):
            continue
        for key, value in enabled.items():
            if isinstance(key, str) and key.split("@", 1)[0] == "apothem":
                resolved.setdefault(key, value)
    return any(value is True for value in resolved.values())


def read_skill_index(root: Path) -> list[str]:
    """Return the session-start skill index lines, or [] when not applicable.

    The index is generated at build time (``lib/skill_index.py``) into
    ``hooks/messages/skill-index.md``; this reads it, never scans the catalog.
    It is emitted only for a Claude Code session and only when the file exists,
    so a tree without the index, or another harness, is unchanged. While the
    Apothem plugin is on, from either install path, a manual skill is typed
    ``/apothem:<name>`` and the index keeps that form; only a tree whose skills
    carry no plugin namespace has the prefix dropped.

    Args:
        root: The installed tree that ships this hook.

    Returns:
        The lines, or an empty list.
    """
    if not _claude_code_session(root):
        return []
    lines = _message_lines(root / "hooks" / "messages" / "skill-index.md")
    if not lines:
        return []
    if os.environ.get("CLAUDE_PLUGIN_ROOT", "").strip():
        lines.append(_PLUGIN_NAME_HINT)
    elif not _apothem_plugin_enabled():
        lines = [line.replace(_INDEX_MANUAL_PREFIX, "/") for line in lines]
    return lines


#: File name of the rule that names every rule and when to read it.
_RULE_INDEX_NAME: Final[str] = "apothem-rule-index.md"

#: The rules that apply in every session, in the order the pointer names them.
#: ``tests/hooks/test_session_start_bootstrap.py`` holds this tuple to the rules
#: whose frontmatter sets ``alwaysApply: true``.
_CORE_RULES: Final[tuple[str, ...]] = (
    "agnostic-posture",
    "authority-inquiry",
    "session-closure",
    "context-management",
)

#: One line per core rule, carried in the plugin-alone pointer so a session
#: starts with the core in hand instead of reading about 35 KB of rule files
#: before its first task. Each line restates its rule's obligations; the rule
#: file stays the authority and is read in full before work it governs.
#: ``tests/hooks/test_session_start_bootstrap.py`` holds the keys to
#: ``_CORE_RULES``.
_CORE_DIGEST: Final[dict[str, str]] = {
    "agnostic-posture": (
        "workflow behaviors stay off until the user opts in; lint, test and "
        "other gates report findings with a next step but never block; no "
        "surface is tailored to one harness; the user's explicit choice of "
        "model or effort wins, otherwise model-routing decides."
    ),
    "authority-inquiry": (
        "never invent names, emails, handles, hosts, organizations, scope, "
        "security posture, naming, infrastructure or version pins; find them "
        "in the project or ask the user. State what was checked behind every "
        "done or pass."
    ),
    "session-closure": (
        "end every session, ad-hoc ones included, with a Recommended Next "
        "Step, a done / deferred ledger covering every item the request "
        "named, and an attestation of what was checked and how it came out."
    ),
    "context-management": (
        "keep working state in durable files so a fresh session could resume "
        "from them alone; write state out before the context runs low or is "
        "compacted."
    ),
}

#: How every request is handled, after the core lines: the parts of the core
#: rules a user notices first, which one line per rule leaves no room for.
_POSTURE_DIGEST: Final[tuple[str, ...]] = (
    "Advise, question and argue; never follow blindly. Check the premises, "
    "watch for logical and operational errors, propose the better option with "
    "its reason, and ask only when truly in doubt.",
    "This codebase, study, manuscript, design or plan is yours: what it's for "
    "and how it's built are your call, and you'll keep building on it.",
    "Put the user's experience first: lead with the answer, and make every "
    "error say what to do next.",
    "Keep one copy of everything, in parts that each have one job; search for "
    "what exists before adding.",
    "Restate each request first (goal, deliverable, what done looks like), keep "
    "every requirement, and fit it to the model and effort in use, following "
    "the vendor's current prompting guide, unless the profile's "
    "orchestration.refine_prompts is false.",
    "Choose the method, depth and process that fit the task, and record the "
    "choice and its reason; the same inputs give the same choice.",
    "Work moves intent > spec > design > plan > model > build > verify > review "
    "> release > signal; each stage writes one file that reads the one before "
    "(stage-files.md in the rules folder).",
)


def plugin_alone_pointer() -> list[str]:
    """Return a lean rules-pointer block when running plugin-alone, else [].

    When the SessionStart hook fires from the Claude Code plugin installed
    *alone* (via the marketplace, with no separate Apothem CLI install),
    Claude Code exports ``CLAUDE_PLUGIN_ROOT`` to the spawned hook process and
    the bundled behavioral rules sit under that root but cannot load as
    always-on plugin context. The CLI install, by contrast, projects the
    rules through the harness root and leaves ``CLAUDE_PLUGIN_ROOT`` unset — so
    this block is emitted only for the plugin-alone posture and never regresses
    the CLI install's session-start summary.

    The block is a short POINTER, never the full rule bodies (which are large):
    it names where the bundled rules live and states that the mechanical
    conformity hooks remain active. It locates the bundled ``rules/`` directory
    under the plugin root (``rules/`` in the assembled bundle, or
    ``src/apothem/rules/`` when the repository root is the plugin root) and
    cites whichever exists, falling back to the assembled location. When that
    directory holds the rule index it adds the four core rules in short (one
    line each from ``_CORE_DIGEST``) and how requests are handled
    (``_POSTURE_DIGEST``), since nothing loads them in this posture,
    tells the session to read a core rule in full before work it governs, and
    names the index, so the session learns which rule to read for a task.
    Reading all four files up front cost about 35 KB of context and a turn
    before the session's first task.
    The index body is not inlined: the SessionStart context is shared with
    other blocks.

    Returns:
        The pointer block's lines, or an empty list when not plugin-alone.
    """
    plugin_root = os.environ.get("CLAUDE_PLUGIN_ROOT")
    if not plugin_root:
        return []
    base = Path(plugin_root).resolve()
    for rel in ("rules", "src/apothem/rules"):
        if (base / rel).is_dir():
            rules_dir = base / rel
            break
    else:
        rules_dir = base / "rules"
    lines = [
        "Apothem plugin posture:",
        (
            "- Apothem is installed as a Claude Code plugin alone (no `apothem "
            "install`). Its behavioral rules are bundled at "
            f"{rules_dir}{os.sep} (the rules folder below; read them with the "
            "file tools when a task needs them; they are not loaded as always-on "
            "context in this posture)."
        ),
    ]
    rule_index = rules_dir / _RULE_INDEX_NAME
    if rule_index.is_file():
        # The folder is named once, above: an install path can run to hundreds
        # of characters, and every SessionStart pays for each repetition.
        lines.append(
            "- Four core rules apply in every session and nothing loads them "
            "in this posture, so here they are in short. You MUST read a "
            "core rule in full (<name>.md in the rules folder) before work it "
            "governs: session-closure governs your closing message, so read "
            "it when you close, not at the start. Use the rule index, "
            f"{_RULE_INDEX_NAME} in the same folder, to find when to read "
            "every other rule:"
        )
        lines.extend(f"  - {name}: {_CORE_DIGEST[name]}" for name in _CORE_RULES)
        lines.append("- On every request:")
        lines.extend(f"  - {line}" for line in _POSTURE_DIGEST)
    lines.append(
        "- Advisory hooks remain active on tool use: plan-term leak, "
        "the plans-locality guard on writes, dependency "
        "and dynamic-eval guards when a write or command matches, a git-"
        "mutation reminder on shell commands, and post-compaction recovery "
        "at session start."
    )
    return lines


#: Directories under the project root where the ``knowledge-wiki`` skill keeps a
#: knowledge base, in probe order. The skill documents the same list, so the
#: session-start check looks at these four paths and never searches the tree.
_KB_LOCATIONS: Final[tuple[str, ...]] = (
    "knowledge-base",
    "wiki",
    "docs/knowledge-base",
    "docs/wiki",
)

#: The page directories the fingerprint counts, directly inside the base.
_KB_PAGE_DIRS: Final[tuple[str, ...]] = ("sources", "entities", "syntheses", "notes")

#: Log operations that change no page, so the newest-entry key skips them.
#: ``baseline`` is skipped too, where the scan reads the stored fingerprint.
_KB_CHECK_OPERATIONS: Final[frozenset[str]] = frozenset({"lint", "review"})

#: How much of the end of ``log.md`` the check reads: the first size covers the
#: usual case (a baseline within the last hundred or so lines), the second is
#: the ceiling (about 2,500 lines) for a log that grew since the last baseline.
_KB_LOG_WINDOWS: Final[tuple[int, ...]] = (16 * 1024, 256 * 1024)

#: Page count past which the check gives up rather than keep counting.
_KB_PAGE_LIMIT: Final[int] = 20_000

#: A stored fingerprint, as the skill's drift mode writes it into ``log.md``.
_KB_BASELINE_DETAIL = re.compile(r"pages=(\d{1,7}); last=(\S.*)")
_KB_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


@dataclass(frozen=True)
class KbBaseline:
    """The fingerprint recorded by the newest ``baseline`` line of a ``log.md``.

    Attributes:
        date: The day it was recorded, as ``YYYY-MM-DD``.
        pages: How many pages the knowledge base had.
        last: The newest entry then, as ``<date>|<operation>|<id>``, or ``none``.
    """

    date: str
    pages: int
    last: str


def _log_fields(raw: str) -> tuple[str, str, str, str] | None:
    """Split ``- <date> | <operation> | <id> | <detail>`` into its four fields."""
    if not raw.startswith("- "):
        return None
    parts = [part.strip() for part in raw[2:].split(" | ", 3)]
    if len(parts) < 3:
        return None
    return parts[0], parts[1], parts[2], parts[3] if len(parts) > 3 else ""


def _log_tail(log: Path, window: int) -> tuple[list[str], bool]:
    """Return the last *window* bytes of *log* as lines, and whether that is all."""
    with log.open("rb") as handle:
        size = handle.seek(0, os.SEEK_END)
        start = max(0, size - window)
        handle.seek(start)
        data = handle.read()
    lines = data.decode("utf-8", errors="replace").split("\n")
    if start > 0:
        lines = lines[1:]  # the first line of a mid-file read is cut off
    return [line.rstrip("\r") for line in lines], start == 0


def _parse_baseline(date: str, detail: str) -> KbBaseline | None:
    """Return the baseline a log line records, or None when it is malformed."""
    match = _KB_BASELINE_DETAIL.fullmatch(detail)
    if match is None or _KB_DATE.fullmatch(date) is None:
        return None
    return KbBaseline(date=date, pages=int(match.group(1)), last=match.group(2))


def _scan_log(lines: list[str]) -> tuple[bool, KbBaseline | None, str | None]:
    """Scan *lines* from the newest one for the stored baseline and newest entry.

    Returns whether a baseline line was seen, its parsed value (None when that
    line is malformed), and the ``<date>|<operation>|<id>`` key of the newest
    line that changed a page, so not a ``lint``, ``review`` or ``baseline`` one
    (None if unseen).
    """
    seen_baseline = False
    baseline: KbBaseline | None = None
    newest: str | None = None
    for raw in reversed(lines):
        fields = _log_fields(raw)
        if fields is None:
            continue
        date, operation, entry_id, detail = fields
        if operation == "baseline":
            if entry_id == "all" and not seen_baseline:
                seen_baseline = True
                baseline = _parse_baseline(date, detail)
                if baseline is None:
                    break
        elif operation not in _KB_CHECK_OPERATIONS and newest is None:
            newest = f"{date}|{operation}|{entry_id}"
        if seen_baseline and newest is not None:
            break
    return seen_baseline, baseline, newest


def _read_log_state(log: Path) -> tuple[KbBaseline, str] | None:
    """Return the stored baseline and the current newest-entry key of *log*.

    The key is ``none`` when the log has no entry other than ``lint``,
    ``review`` and ``baseline`` lines. Returns None when either part cannot be told: no
    baseline, a malformed newest baseline, or one further back than the
    largest window read.
    """
    for window in _KB_LOG_WINDOWS:
        lines, complete = _log_tail(log, window)
        seen, baseline, newest = _scan_log(lines)
        if seen and baseline is None:
            return None
        if baseline is not None and (newest is not None or complete):
            return baseline, newest if newest is not None else "none"
        if complete:
            return None
    return None


def _count_kb_pages(base: Path) -> int | None:
    """Count ``.md`` files directly inside the page directories, or None if huge."""
    total = 0
    for name in _KB_PAGE_DIRS:
        try:
            with os.scandir(base / name) as entries:
                for entry in entries:
                    if entry.name.endswith(".md") and entry.is_file():
                        total += 1
                        if total > _KB_PAGE_LIMIT:
                            return None
        except FileNotFoundError:
            continue
    return total


def _kb_drift_line(project: Path, location: str) -> str:
    """Return the line about the knowledge base at *location*, or an empty string."""
    base = project / location
    log = base / "log.md"
    if not (log.is_file() and (base / "index.md").is_file()):
        return ""
    state = _read_log_state(log)
    if state is None:
        return ""
    baseline, newest = state
    pages = _count_kb_pages(base)
    if pages is None or (pages == baseline.pages and newest == baseline.last):
        return ""
    if pages != baseline.pages:
        detail = f"pages {baseline.pages} -> {pages}"
    else:
        detail = "newer log entries"
    return (
        f"Knowledge base: {location}/ changed since its baseline of "
        f"{baseline.date} ({detail}). To see what moved, use the knowledge-wiki "
        f"skill in drift mode: --mode drift --kb {location}."
    )


def read_knowledge_base_drift(project: Path) -> str:
    """Return one line when a project knowledge base changed since its baseline.

    A knowledge base is a directory the ``knowledge-wiki`` skill created, found
    only at the conventional paths in ``_KB_LOCATIONS`` (a stat of ``log.md``
    each, so a project without one pays a few microseconds). Its fingerprint is
    the page count plus the newest log entry; the stored copy is the newest
    ``baseline`` line in ``log.md``, which only the skill's drift mode writes.
    This reads the tail of that one file and lists four flat directories; it
    never walks the tree and writes nothing. The line carries only the fixed
    location, a validated date and two integers, never text taken from the base.

    Args:
        project: The user's project folder.

    Returns:
        The line, or an empty string for no base, no baseline, an unchanged
        fingerprint, or any file that cannot be read. A fault here must not cost
        the session its other context, so every error is swallowed.
    """
    for location in _KB_LOCATIONS:
        try:
            line = _kb_drift_line(project, location)
        except Exception as exc:
            _logger.debug("Knowledge-base drift check skipped %s: %s", location, exc)
            continue
        if line:
            return line
    return ""


#: Ceiling on the assembled SessionStart context, in characters. Claude Code
#: caps ``additionalContext`` at 10,000 characters and replaces a longer one
#: with a file path and a 2,000-character preview, which would lose the posture.
#: The margin covers the failure envelope's own text and a vendor contract's
#: reshaping.
SESSION_CONTEXT_MAX_CHARS: Final[int] = 8000

#: Starts of the block titles in the order they are dropped when the context is
#: over budget: the skill index first (the harness lists skills itself), then the
#: static posture, then the summary of the shared memory index, which a line of
#: its own still names, then the summary of the harness's index. That line, the
#: plan summary and the session metadata are kept.
_DROP_ORDER: Final[tuple[str, ...]] = (
    "Skill index:",
    "Conformity posture:",
    _SHARED_MEMORY_TITLE,
    _MEMORY_TITLE,
)

_LEFT_OUT_NOTE: Final[str] = (
    "(Left out to fit the session-start size limit: {names}. Read the "
    "installed files for them.)"
)


def _fit_blocks(blocks: list[list[str]], limit: int) -> str:
    """Join *blocks* into at most *limit* characters, dropping low-priority ones.

    Drops whole blocks in :data:`_DROP_ORDER` until the text fits and names
    what it left out; text still over the limit after that is cut at the limit.
    """
    kept = list(blocks)
    dropped: list[str] = []

    def render() -> str:
        flat = [line for block in kept for line in block]
        if dropped:
            flat.append(_LEFT_OUT_NOTE.format(names=", ".join(dropped)))
        return normalize_ascii("\n".join(flat))

    text = render()
    for title in _DROP_ORDER:
        if len(text) <= limit:
            break
        out = [block for block in kept if block and block[0].startswith(title)]
        if out:
            kept = [block for block in kept if block not in out]
            dropped.extend(
                f"{block[0][:1].lower()}{block[0][1:].rstrip(':')}" for block in out
            )
            text = render()
    return text[:limit]


def build_context(
    root: Path,
    payload: dict[str, object] | None,
    project: Path | None = None,
    *,
    setup: str | None = None,
) -> str:
    """Assemble the full additionalContext string.

    The result holds at most :data:`SESSION_CONTEXT_MAX_CHARS` characters
    (:func:`_fit_blocks`).

    Args:
        root: The installed tree that ships this hook. Its message files are read from
            there.
        payload: The hook's stdin payload, or None when there is none.
        project: The user's project folder, read as data for the plan and memory
            summaries. By default it is found from the environment and the payload.
        setup: The orchestration setup notice, when the caller has read it already
            (:func:`read_setup_notice`). By default it is read here.

    Returns:
        The text to inject.
    """
    project_dir = project if project is not None else resolve_project_dir(payload)
    blocks: list[list[str]] = []

    pointer = plugin_alone_pointer()
    if pointer:
        blocks.append(pointer)

    meta = SessionMeta.from_payload(payload)
    meta_lines = meta.lines()
    if meta_lines:
        blocks.append(["Session bootstrap:", *meta_lines])

    if meta.source == "compact":
        recovery = read_compaction_recovery(root)
        if recovery:
            blocks.append(["Post-compaction recovery:", *recovery])

    skill_index = read_skill_index(root)
    if skill_index:
        blocks.append(["Skill index:", *skill_index])

    memory_index = find_memory_index(project_dir, (root,))
    blocks.extend(_memory_blocks(root, project_dir, memory_index))

    active_suite = find_active_suite(_resolve_plan_suites_root(project_dir))
    notice = first_showing(project_dir, adoption_notice(project_dir, (root,)))
    if active_suite is not None:
        plan_lines = read_plan_summary(active_suite).lines()
        blocks.append(["Plan summary:", *plan_lines, *notice])
    else:
        blocks.append(
            [
                "Plan summary:",
                "- No active plan suite detected. Ready for ad-hoc work.",
                *notice,
            ]
        )

    open_items = read_open_items(project_dir)
    if open_items:
        blocks.append(["Open items:", *open_items])

    open_signals = read_open_signals(project_dir)
    if open_signals:
        blocks.append(["Open signals:", *open_signals])

    kb_line = read_knowledge_base_drift(project_dir)
    if kb_line:
        blocks.append([kb_line])

    record_line = record_notice(project_dir)
    if record_line:
        blocks.append([record_line])

    lessons_line = lessons_notice(project_dir)
    if lessons_line:
        blocks.append([lessons_line])

    if not _continues_a_session(payload):
        blocks.extend(_new_session_notices(project_dir, memory_index))

    if setup is None:
        setup = read_setup_notice(payload)
    if setup:
        if not user_sees_system_message(payload):
            # No channel shows the user a system message here, so the
            # model is asked to pass the line on once.
            setup = f"{RELAY_PREFIX}{setup}"
        blocks.append([setup])

    posture_lines = read_conformity_posture(root)
    if active_suite is not None:
        posture_lines = [*posture_lines, *read_plan_posture(root)]
    if posture_lines:
        blocks.append(["Conformity posture:", *posture_lines])

    return _fit_blocks(blocks, SESSION_CONTEXT_MAX_CHARS)


#: Session-start sources that continue a session already under way: the setup
#: notice was shown when that session began, so it is not shown again.
_CONTINUED_SOURCES: Final[frozenset[str]] = frozenset(
    {"resume", "clear", "compact", "fork"}
)


#: Payload key the vendor-contract shim adds to name the contract it runs.
CONTRACT_PAYLOAD_KEY: Final[str] = "apothem_contract"
#: Contracts whose host shows the user a hook's ``systemMessage``: Claude
#: Code (the default command line and the ``claude`` contract) and CodeBuddy,
#: which documents the field as shown to the user. The other contracts
#: either drop it (Copilot, Grok Build, Kiro) or do not document it (Devin).
_SYSTEM_MESSAGE_CONTRACTS: Final[frozenset[str]] = frozenset(
    {"", "claude", "codebuddy"}
)
#: Prefix asking the model to relay the setup line where the host has no
#: channel to the user.
RELAY_PREFIX: Final[str] = "Tell the user this once, in your first reply: "


def user_sees_system_message(payload: dict[str, object] | None) -> bool:
    """Return True when the host shows the user a hook's system message.

    Args:
        payload: The hook's stdin object, which carries the host's contract name, or
            None.

    Returns:
        False for a contract that is not known to show it.
    """
    contract = payload.get(CONTRACT_PAYLOAD_KEY) if isinstance(payload, dict) else None
    name = contract.strip() if isinstance(contract, str) else ""
    return name in _SYSTEM_MESSAGE_CONTRACTS


def _continues_a_session(payload: dict[str, object] | None) -> bool:
    """Return True when the payload's ``source`` continues an earlier session."""
    source = payload.get("source") if isinstance(payload, dict) else None
    return isinstance(source, str) and source.strip().casefold() in _CONTINUED_SOURCES


def read_setup_notice(payload: dict[str, object] | None = None) -> str:
    """Return the one-line orchestration-setup notice, or ``""``.

    Read once per call from the shared profile's ``orchestration`` block, and
    only for a new session: a payload whose ``source`` is ``resume``,
    ``clear``, ``compact`` or ``fork`` gets ``""``. Silent when ``notify_setup`` is
    false or on any read error: the notice is a courtesy and never costs the
    session its start. With no profile yet it names the defaults in force.

    Args:
        payload: The hook's stdin payload, or None when there is none.

    Returns:
        The line, or ``""``.
    """
    if _continues_a_session(payload):
        return ""
    try:
        from orchestration_settings import load_settings, setup_notice

        return setup_notice(load_settings())
    except Exception:  # noqa: BLE001, RUF100 - a courtesy line never breaks session start
        _logger.debug("orchestration setup notice skipped")
        return ""


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments.

    Args:
        argv: The arguments without the program name; None reads the command line.

    Returns:
        The parsed arguments, with ``quiet``.
    """
    parser = argparse.ArgumentParser(prog="session_start_bootstrap")
    parser.add_argument("--quiet", "-q", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    """Entry point. Emits a hook envelope (success or failure) and returns.

    Args:
        argv: The arguments without the program name; None reads the command line.
    """
    args = parse_args(argv)
    try:
        # The installed tree that ships this hook, never the opened project:
        # message files are injected as guidance, so they must come from the
        # install, not from a directory the session happens to open.
        root = _HOOKS_DIR.parent
        payload = read_hook_stdin()
        # The profile is read once: the same notice goes into the context and,
        # for the user, into the system message.
        setup = read_setup_notice(payload)
        context = build_context(root, payload, setup=setup)
        if setup and not args.quiet and user_sees_system_message(payload):
            # The notice is for the user too: the model gets it in the
            # context, the user sees it as the session's system message.
            envelope = build_envelope("SessionStart", context)
            envelope["systemMessage"] = normalize_ascii(setup)
            sys.stdout.write(json.dumps(envelope, separators=(",", ":")) + "\n")
            return
        emit_hook_envelope("SessionStart", context, args.quiet)
    except Exception as exc:
        # Outermost boundary. Emit a failure envelope so the harness
        # always sees a structurally valid SessionStart response, never
        # a traceback.
        emit_failure_envelope("SessionStart", str(exc))


if __name__ == "__main__":
    main()
