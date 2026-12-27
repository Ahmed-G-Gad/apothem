"""Opt-in continuous-learning loop: capture, extraction, and promotion.

The learning loop ships default-off. Nothing is captured, scored, or promoted
unless the operator has explicitly opted in by setting
``enforcement.learning_loop: true`` in the shared profile. The loop has three
stages:

* **Capture** records one raw :class:`LearningSignal` per observation into an
  append-friendly JSON Lines store under a data home's ``learning`` directory.
  The :func:`capture` gate writes nothing when the opt-in flag is off.
* **Extraction** groups a set of signals and emits one :class:`LearningPattern`
  per group, each carrying a deterministic confidence in the closed interval
  ``[0, 1]``.
* **Promotion** writes a catalog-skill ``SKILL.md`` for any pattern whose
  confidence meets a caller-supplied threshold, validating the synthesized
  frontmatter against the packaged skill schema before it lands on disk.

:func:`run_cycle` runs the three stages end to end: it reads the captured
signals, writes one lessons file per agent (``learning/lessons/<agent>.md``,
``main`` for the main conversation) and promotes each lesson at or above the
``memory.lesson_promote_confidence`` setting to a skill under
``learning/skills/`` for the user to review. :func:`capture_event` is the
stable entry point a hook calls with one plain mapping per observation;
``python -m apothem.lib.learning record`` calls it for a correction or a
confirmed approach the assistant wants to keep, and
``apothem learning review`` (:func:`run_project_cycle`) runs one cycle for a
project when the user asks; the session-start hook names the command while
signals wait.

Signals are neutral: a signal carries no tool-specific or vendor-specific
identifier, so the same signal round-trips between any two installation
targets without loss.
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Final, cast

import yaml
from jsonschema import Draft202012Validator, FormatChecker

from apothem.lib import home_write_guard
from apothem.lib.atomic_io import (
    advisory_lock,
    append_line_durably,
    write_bytes_atomically,
)
from apothem.lib.data_home import (
    DataHome,
    DataHomeError,
    resolve_shared_data_home,
    resolve_workspace_base,
)
from apothem.lib.error_text import error_text
from apothem.lib.profile import (
    CanonicalProfile,
    ProfileValidationError,
    load_profile_file,
    resolve_profile_path,
)
from apothem.lib.schema_errors import format_schema_errors
from apothem.schemas import learning_signal_schema_path, skill_schema_path

#: The canonical filename, under a data home's ``learning`` dir, holding the
#: append-friendly JSON Lines stream of captured signals.
_SIGNALS_FILENAME: Final[str] = "signals.jsonl"

#: The advisory-lock filename guarding the signal-append window.
_SIGNALS_LOCK_FILENAME: Final[str] = ".signals.lock"

#: The catalog-skill entry-point filename written under a promoted skill dir.
_SKILL_FILENAME: Final[str] = "SKILL.md"

#: The SemVer stamp every freshly promoted skill carries.
_PROMOTED_SKILL_VERSION: Final[str] = "0.1.0"

#: Default support count at which confidence saturates to ``1.0``; the
#: ``memory.lesson_full_support`` setting overrides it (same default).
DEFAULT_FULL_SUPPORT: Final[int] = 5

#: Default confidence at which a lesson is promoted to a skill; the
#: ``memory.lesson_promote_confidence`` setting overrides it (same default).
DEFAULT_PROMOTE_CONFIDENCE: Final[float] = 1.0

#: The lessons-file stem for signals that name no agent (the main conversation).
MAIN_AGENT: Final[str] = "main"

#: Folders under a data home's ``learning`` dir for lessons and promoted skills.
_LESSONS_DIRNAME: Final[str] = "lessons"
_PROMOTED_SKILLS_DIRNAME: Final[str] = "skills"

#: Pattern enforcing the kebab-case identifier shape the skill schema requires.
_KEBAB_CASE: Final[re.Pattern[str]] = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


class LearningError(ValueError):
    """Raised when a learning artifact fails validation or synthesis."""


def _signal_schema() -> dict[str, object]:
    """Load and parse the learning-signal JSON schema.

    Returns:
        The parsed schema document.
    """
    raw = learning_signal_schema_path().read_text(encoding="utf-8")
    return cast("dict[str, object]", json.loads(raw))


def _skill_schema() -> dict[str, object]:
    """Load and parse the catalog-skill frontmatter JSON schema.

    Returns:
        The parsed schema document.
    """
    raw = skill_schema_path().read_text(encoding="utf-8")
    return cast("dict[str, object]", json.loads(raw))


def validate_signal(data: Mapping[str, object]) -> None:
    """Validate *data* against the learning-signal schema.

    Args:
        data: The candidate signal mapping to validate.

    Raises:
        LearningError: When *data* violates the schema. The message lists
            every validation error discovered.
    """
    validator = Draft202012Validator(_signal_schema(), format_checker=FormatChecker())
    details = format_schema_errors(validator, dict(data))
    if details:
        raise LearningError(f"invalid learning signal: {details}")


@dataclass(frozen=True)
class LearningSignal:
    """One captured signal in the opt-in continuous-learning loop.

    The signal shape mirrors the learning-signal schema and carries no
    harness-specific or vendor-specific field, so it is portable across any
    installation target.

    Attributes:
        id: Stable signal identifier, unique within a learning store.
        kind: Signal taxonomy; one of ``correction``, ``confirmation``, or
            ``observation``.
        summary: One-line statement of what was observed.
        captured: ISO 8601 date-time the signal was captured.
        tags: Tags used to group related signals during pattern extraction.
        payload: Free-form structured detail accompanying the signal, if any.
        agent: Name of the agent the signal is about (the file stem under
            ``agents/``), or ``None`` for the main conversation.
    """

    id: str
    kind: str
    summary: str
    captured: str
    tags: tuple[str, ...] = ()
    payload: Mapping[str, object] | None = None
    agent: str | None = None

    def to_dict(self) -> dict[str, object]:
        """Render the signal as a schema-conformant mapping.

        Optional keys are omitted when unset (empty ``tags``, ``None``
        ``payload``) so the output validates under
        ``additionalProperties: false`` and round-trips cleanly.

        Returns:
            A JSON-serializable mapping of the signal's set fields.
        """
        data: dict[str, object] = {
            "id": self.id,
            "kind": self.kind,
            "summary": self.summary,
            "captured": self.captured,
        }
        if self.tags:
            data["tags"] = list(self.tags)
        if self.payload is not None:
            data["payload"] = dict(self.payload)
        if self.agent is not None:
            data["agent"] = self.agent
        return data

    @classmethod
    def from_dict(cls, data: Mapping[str, object]) -> LearningSignal:
        """Reconstruct a signal from a schema-conformant mapping.

        Args:
            data: A mapping carrying at least the required signal fields.

        Returns:
            The reconstructed :class:`LearningSignal`.

        Raises:
            LearningError: When ``agent`` is present but not a kebab-case
                name; it becomes a file name, so a hand-edited value such as
                ``../x`` must never reach :func:`lessons_path`.
        """
        raw_tags = data.get("tags", ())
        tags: tuple[str, ...] = ()
        if isinstance(raw_tags, Sequence) and not isinstance(raw_tags, (str, bytes)):
            tags = tuple(str(tag) for tag in raw_tags)

        raw_payload = data.get("payload")
        payload: Mapping[str, object] | None = None
        if isinstance(raw_payload, Mapping):
            payload = {str(key): value for key, value in raw_payload.items()}

        raw_agent = data.get("agent")
        agent = str(raw_agent) if isinstance(raw_agent, str) and raw_agent else None
        if agent is not None and not _KEBAB_CASE.match(agent):
            raise LearningError(
                f"learning signal agent must be kebab-case, got {agent!r}"
            )
        return cls(
            id=str(data["id"]),
            kind=str(data["kind"]),
            summary=str(data["summary"]),
            captured=str(data["captured"]),
            tags=tags,
            payload=payload,
            agent=agent,
        )


def _serialize_line(signal: LearningSignal) -> str:
    """Serialize one signal to a single canonical JSON Lines record (no newline).

    The object is emitted with sorted keys and no embedded newline so each
    on-disk line holds exactly one signal once the durable append adds the
    record terminator.

    Args:
        signal: The signal to serialize.

    Returns:
        The canonical line text, without a trailing newline.
    """
    return json.dumps(signal.to_dict(), sort_keys=True, ensure_ascii=False)


class LearningStore:
    """An append-friendly JSON Lines store of captured learning signals.

    The store persists to a single ``signals.jsonl`` file under a data home's
    ``learning`` directory. Each line is one canonically-serialized signal, so
    a capture appends one line without rewriting the whole file.
    """

    def __init__(self, data_home: DataHome) -> None:
        """Bind the store to *data_home*'s learning directory.

        Args:
            data_home: The per-target data home whose ``learning`` directory
                holds this store's JSON Lines signals file.
        """
        self._learning_dir = data_home.learning
        self._signals_path = data_home.learning / _SIGNALS_FILENAME
        self._lock_path = data_home.learning / _SIGNALS_LOCK_FILENAME

    def signals(self) -> list[LearningSignal]:
        """Load every captured signal from disk.

        Returns:
            The stored signals in capture order, or an empty list when the
            file is absent.

        Raises:
            LearningError: When a line is not valid JSON or not a JSON
                object. A torn final line is tolerated: under the store's
                append-only durable-append model, a crash mid-append can
                only tear the last record, and dropping that one interrupted
                record keeps every completed signal readable.
        """
        if not self._signals_path.exists():
            return []
        signals: list[LearningSignal] = []
        lines = self._signals_path.read_text(encoding="utf-8").splitlines()
        for index, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                loaded = json.loads(stripped)
            except json.JSONDecodeError as exc:
                if index == len(lines) - 1:
                    break
                raise LearningError(
                    f"learning signal line {index + 1} is not valid JSON: {exc}"
                ) from exc
            if not isinstance(loaded, Mapping):
                raise LearningError("each learning signal line must be a JSON object")
            signals.append(LearningSignal.from_dict(loaded))
        return signals

    def count(self) -> int:
        """Count the captured signals.

        Returns:
            The number of signals on disk.
        """
        return len(self.signals())

    def ensure_initialized(self) -> Path:
        """Create the canonical signals file as an empty store when absent.

        Materialization calls this so a freshly-installed target carries a
        concrete, empty learning artifact alongside its memory and contexts
        surfaces. The empty store is a zero-length JSON Lines file (no signals
        captured), which :meth:`signals` reads back as an empty list. The
        operation is idempotent and non-destructive: an existing signals file
        is left untouched, so re-materializing a populated store never loses
        captured signals.

        Seeding the surface captures nothing; capture remains gated on the
        operator's ``enforcement.learning_loop`` opt-in at :func:`capture`.

        Returns:
            The path to the canonical signals file.
        """
        # Serialize the check-then-write under the same lock append_signal() holds, so
        # a concurrent first capture cannot append a signal line between the
        # existence check and the empty-store write that clobbers it.
        with advisory_lock(self._lock_path):
            if not self._signals_path.exists():
                self._learning_dir.mkdir(parents=True, exist_ok=True)
                write_bytes_atomically(self._signals_path, b"")
        return self._signals_path

    def append_signal(self, signal: LearningSignal) -> None:
        """Append *signal* as one JSON Lines record, creating the dir if absent.

        This is the raw durable write. It neither validates *signal* nor
        consults ``enforcement.learning_loop`` — :func:`capture` is the gated
        entry point that does both, and new signals MUST go through it.

        Appending directly is correct only where the opt-in gate does not
        apply because the signal was already captured under it: the workspace
        migration merges previously-captured records, and gating those on the
        operator's *current* flag would silently discard their history.

        Args:
            signal: An already-validated signal to persist verbatim.
        """
        home_write_guard.refuse_real_home_write(self._learning_dir, operation="create")
        self._learning_dir.mkdir(parents=True, exist_ok=True)
        # Hold the advisory lock around the durable O_APPEND so concurrent
        # captures never tear a single JSONL record or interleave bytes.
        with advisory_lock(self._lock_path):
            append_line_durably(self._signals_path, _serialize_line(signal))


def capture(
    signal: LearningSignal,
    *,
    store: LearningStore,
    profile: CanonicalProfile,
) -> LearningSignal | None:
    """Capture *signal* into *store* when the operator has opted in.

    The capture is gated on ``profile.enforcement.learning_loop``. When the
    flag is ``False`` (the default for a clean install), this writes nothing
    and returns ``None``. When the flag is ``True``, the signal is validated
    against the learning-signal schema and appended to the store.

    Args:
        signal: The signal to capture.
        store: The learning store the signal is appended to.
        profile: The shared profile carrying the ``learning_loop`` opt-in flag.

    Returns:
        The captured signal when the flag is on, else ``None``.

    Raises:
        LearningError: When the flag is on and *signal* fails validation.
    """
    if not profile.enforcement.learning_loop:
        return None
    validate_signal(signal.to_dict())
    store.append_signal(signal)
    return signal


@dataclass(frozen=True)
class LearningPattern:
    """A scored pattern extracted across a group of related signals.

    Attributes:
        id: Stable kebab-case identifier derived from the group key.
        summary: One-line statement describing the grouped observation.
        confidence: Numeric confidence in the closed interval ``[0, 1]``.
        support: Count of signals supporting the pattern.
        signal_ids: Identifiers of the supporting signals, in capture order.
    """

    id: str
    summary: str
    confidence: float
    support: int
    signal_ids: tuple[str, ...] = field(default_factory=tuple)


def _score_confidence(support: int, full_support: int = DEFAULT_FULL_SUPPORT) -> float:
    """Score a pattern's confidence from its support count.

    The score is ``support / full_support``, saturating to ``1.0`` once support
    reaches *full_support*. The result is clamped to the closed interval
    ``[0, 1]`` so a malformed (e.g. negative) support count can never produce
    an out-of-range score; a *full_support* below 1 is read as 1.

    Args:
        support: The count of signals supporting the pattern.
        full_support: The support count that scores ``1.0``.

    Returns:
        A confidence in ``[0, 1]``.
    """
    raw = support / max(1, full_support)
    return max(0.0, min(1.0, raw))


def _group_key(signal: LearningSignal) -> str:
    """Derive the grouping key for *signal*.

    Signals carrying at least one tag group by their first tag; otherwise they
    group by ``kind`` plus a whitespace-normalized, lowercased summary. The key
    is rendered kebab-case so it can seed a schema-valid pattern identifier.

    Args:
        signal: The signal to derive a key for.

    Returns:
        A kebab-case grouping key.
    """
    if signal.tags:
        basis = signal.tags[0]
    else:
        normalized_summary = " ".join(signal.summary.lower().split())
        basis = f"{signal.kind} {normalized_summary}"
    return _kebab_case(basis)


def _kebab_case(value: str) -> str:
    """Render *value* as a schema-valid kebab-case identifier.

    Non-alphanumeric runs collapse to single hyphens; the result is lowercased
    and stripped of leading and trailing hyphens. An empty result falls back to
    ``pattern`` so a usable identifier is always produced.

    Args:
        value: The arbitrary basis string.

    Returns:
        A kebab-case identifier matching ``^[a-z0-9]+(-[a-z0-9]+)*$``.
    """
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "pattern"


def extract_patterns(
    signals: Sequence[LearningSignal], *, full_support: int = DEFAULT_FULL_SUPPORT
) -> list[LearningPattern]:
    """Group *signals* and emit one confidence-scored pattern per group.

    Signals group by :func:`_group_key` (first tag, else kind plus normalized
    summary). Each group yields one :class:`LearningPattern`. Confidence is
    scored by :func:`_score_confidence`, which saturates support to ``1.0`` and
    clamps the result to ``[0, 1]``; every returned pattern therefore satisfies
    ``0.0 <= confidence <= 1.0``. Groups are emitted in sorted-key order for
    determinism.

    Args:
        signals: The captured signals to extract patterns from.
        full_support: The support count that scores ``1.0`` (the
            ``memory.lesson_full_support`` setting).

    Returns:
        One pattern per distinct group key, ordered by key.
    """
    groups: dict[str, list[LearningSignal]] = {}
    for signal in signals:
        groups.setdefault(_group_key(signal), []).append(signal)

    patterns: list[LearningPattern] = []
    for key in sorted(groups):
        members = groups[key]
        support = len(members)
        patterns.append(
            LearningPattern(
                id=key,
                summary=members[0].summary,
                confidence=_score_confidence(support, full_support),
                support=support,
                signal_ids=tuple(member.id for member in members),
            )
        )
    return patterns


def _skill_frontmatter(pattern: LearningPattern, *, today: str) -> dict[str, object]:
    """Synthesize catalog-skill frontmatter from *pattern*.

    Args:
        pattern: The pattern being promoted.
        today: ISO 8601 date stamped as the skill's ``updated`` field.

    Returns:
        A mapping carrying every required catalog-skill frontmatter key.
    """
    return {
        "name": pattern.id,
        "description": (
            f"Learned pattern: {pattern.summary} "
            f"(confidence {pattern.confidence:.2f}, support {pattern.support})."
        ),
        "version": _PROMOTED_SKILL_VERSION,
        "updated": today,
        "archetype": "learned-template",
        "userInvocable": True,
        "disable-model-invocation": True,
        "allowed-tools": "Read, Glob, Grep",
    }


def _validate_skill_frontmatter(frontmatter: Mapping[str, object]) -> None:
    """Validate synthesized skill frontmatter against the skill schema.

    Args:
        frontmatter: The candidate frontmatter mapping.

    Raises:
        LearningError: When the frontmatter violates the skill schema.
    """
    validator = Draft202012Validator(_skill_schema(), format_checker=FormatChecker())
    details = format_schema_errors(validator, dict(frontmatter))
    if details:
        raise LearningError(f"invalid promoted skill frontmatter: {details}")


def promote(
    pattern: LearningPattern,
    *,
    threshold: float,
    skills_dir: Path,
    today: str,
) -> Path | None:
    """Promote *pattern* to a catalog skill when it meets *threshold*.

    When ``pattern.confidence >= threshold``, a catalog-skill ``SKILL.md`` is
    written at ``<skills_dir>/<pattern.id>/SKILL.md`` with synthesized
    frontmatter (validated against the skill schema before it lands) plus a
    short Markdown body. When the pattern is below threshold, nothing is
    written.

    Args:
        pattern: The scored pattern to consider for promotion.
        threshold: The minimum confidence at which promotion proceeds.
        skills_dir: The directory under which the promoted skill directory is
            created.
        today: ISO 8601 date stamped as the skill's ``updated`` field.
            Required — the caller supplies the real date explicitly, keeping
            promotion deterministic and testable with no epoch placeholder
            silently stamped into skill metadata.

    Returns:
        The path to the written ``SKILL.md`` when promotion proceeds, else
        ``None``.

    Raises:
        LearningError: When the pattern id is not kebab-case, or the
            synthesized frontmatter fails skill-schema validation.
    """
    if pattern.confidence < threshold:
        return None
    if not _KEBAB_CASE.match(pattern.id):
        raise LearningError(
            f"pattern id must be kebab-case to promote, got {pattern.id!r}"
        )

    frontmatter = _skill_frontmatter(pattern, today=today)
    _validate_skill_frontmatter(frontmatter)

    skill_dir = skills_dir / pattern.id
    home_write_guard.refuse_real_home_write(skill_dir, operation="create")
    skill_dir.mkdir(parents=True, exist_ok=True)
    skill_path = skill_dir / _SKILL_FILENAME

    yaml_block = yaml.safe_dump(frontmatter, sort_keys=True, default_flow_style=False)
    body = (
        f"# {pattern.id}\n\n"
        f"{pattern.summary}\n\n"
        f"Promoted from {pattern.support} learning signal(s) at "
        f"confidence {pattern.confidence:.2f}.\n"
    )
    write_bytes_atomically(skill_path, f"---\n{yaml_block}---\n\n{body}".encode())
    return skill_path


def _signal_id(kind: str, summary: str, captured: str, agent: str | None) -> str:
    """Return a stable id for a signal built from its content."""
    basis = "\x1f".join((kind, summary, captured, agent or ""))
    return "sig-" + hashlib.sha256(basis.encode("utf-8")).hexdigest()[:16]


def _string_tuple(value: object) -> tuple[str, ...]:
    """Return *value* as a tuple of non-empty strings, else an empty tuple."""
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        return tuple(str(item) for item in value if str(item))
    return ()


def capture_event(
    event: Mapping[str, object],
    *,
    profile: CanonicalProfile,
    data_home: DataHome,
    now: datetime | None = None,
) -> LearningSignal | None:
    """Capture one observation a hook reports, when the learning loop is on.

    This is the stable entry point for hooks. *event* is a plain mapping with
    ``kind`` (``correction``, ``confirmation`` or ``observation``) and
    ``summary``, and optionally ``agent``, ``tags``, ``payload``, ``id`` and
    ``captured``. A missing ``captured`` is the current UTC time (or *now*); a
    missing ``id`` is derived from the content, so a repeated report of the
    same event at the same time carries the same id.

    Args:
        event: The observation to capture.
        profile: The shared profile carrying ``enforcement.learning_loop``.
        data_home: The data home whose ``learning`` store receives the signal.
        now: The time stamped when *event* has no ``captured`` value.

    Returns:
        The captured signal, or ``None`` when the learning loop is off.

    Raises:
        LearningError: When the loop is on and *event* does not make a valid
            signal. A hook SHOULD catch it and fail open.
    """
    if not profile.enforcement.learning_loop:
        return None
    kind = str(event.get("kind") or "")
    summary = " ".join(str(event.get("summary") or "").split())
    raw_agent = event.get("agent")
    agent = raw_agent if isinstance(raw_agent, str) and raw_agent else None
    raw_captured = event.get("captured")
    captured = (
        raw_captured
        if isinstance(raw_captured, str) and raw_captured
        else (now or datetime.now(timezone.utc)).isoformat().replace("+00:00", "Z")
    )
    raw_id = event.get("id")
    raw_payload = event.get("payload")
    signal = LearningSignal(
        id=raw_id
        if isinstance(raw_id, str) and raw_id
        else _signal_id(kind, summary, captured, agent),
        kind=kind,
        summary=summary,
        captured=captured,
        tags=_string_tuple(event.get("tags")),
        payload=(
            {str(key): value for key, value in raw_payload.items()}
            if isinstance(raw_payload, Mapping)
            else None
        ),
        agent=agent,
    )
    return capture(signal, store=LearningStore(data_home), profile=profile)


@dataclass(frozen=True)
class LearningCycle:
    """What one :func:`run_cycle` pass read and wrote.

    Attributes:
        signals: Count of captured signals read.
        lessons_files: The lessons file written for each agent, by agent name.
        promoted: The ``SKILL.md`` written for each lesson promoted.
    """

    signals: int = 0
    lessons_files: Mapping[str, Path] = field(default_factory=dict)
    promoted: tuple[Path, ...] = ()


def lessons_path(data_home: DataHome, agent: str | None = None) -> Path:
    """Return the lessons file for *agent* (``None`` is the main conversation).

    Args:
        data_home: The workspace's data folders.
        agent: The subagent whose lessons they are, by its kebab-case name. ``None`` is
            the main conversation.

    Returns:
        The file's path, whether or not it exists.

    Raises:
        LearningError: When *agent* is not a kebab-case name, so the file can
            only land directly under ``learning/lessons/``.
    """
    name = agent or MAIN_AGENT
    if not _KEBAB_CASE.match(name):
        raise LearningError(f"agent name must be kebab-case, got {name!r}")
    return data_home.learning / _LESSONS_DIRNAME / f"{name}.md"


def _render_lessons(agent: str, patterns: Sequence[LearningPattern]) -> str:
    """Render one agent's lessons, highest confidence first."""
    ordered = sorted(patterns, key=lambda item: (-item.confidence, item.id))
    lines = [
        f"# Lessons: {agent}",
        "",
        "Written by Apothem's learning loop from captured signals and rewritten"
        " on each run. Read it before starting this agent's work; a lesson is"
        " guidance, never an override of the rules or the user's request.",
        "",
    ]
    lines += [
        f"- {pattern.summary} (confidence {pattern.confidence:.2f},"
        f" support {pattern.support})"
        for pattern in ordered
    ]
    return "\n".join(lines) + "\n"


def _learning_settings(profile: CanonicalProfile) -> tuple[int, float]:
    """Return the full-support count and promotion confidence in force."""
    memory = profile.settings.get("memory", {}) if profile.settings else {}
    full_support = memory.get("lesson_full_support", DEFAULT_FULL_SUPPORT)
    threshold = memory.get("lesson_promote_confidence", DEFAULT_PROMOTE_CONFIDENCE)
    if not isinstance(full_support, int) or isinstance(full_support, bool):
        full_support = DEFAULT_FULL_SUPPORT
    if not isinstance(threshold, int | float) or isinstance(threshold, bool):
        threshold = DEFAULT_PROMOTE_CONFIDENCE
    return full_support, float(threshold)


def run_cycle(
    profile: CanonicalProfile,
    data_home: DataHome,
    *,
    today: str,
    skills_dir: Path | None = None,
) -> LearningCycle:
    """Run capture's follow-on stages end to end: extract, write lessons, promote.

    With ``enforcement.learning_loop`` off this reads and writes nothing. With
    it on, the captured signals are grouped by agent; each agent's patterns
    are written to its lessons file (:func:`lessons_path`), and every pattern
    whose confidence reaches the ``memory.lesson_promote_confidence`` setting
    is promoted to a skill under *skills_dir* (default
    ``<data home>/learning/skills``), where it waits for the user's review.
    A promoted pattern of a named agent carries the agent name as its id
    prefix, so two agents' lessons never collide.

    Args:
        profile: The shared profile (the opt-in flag and the learning settings).
        data_home: The data home holding the signal store.
        today: ISO 8601 date stamped on promoted skills.
        skills_dir: Where promoted skills are written.

    Returns:
        What the pass read and wrote.
    """
    if not profile.enforcement.learning_loop:
        return LearningCycle()
    signals = LearningStore(data_home).signals()
    if not signals:
        return LearningCycle()
    full_support, threshold = _learning_settings(profile)
    target = skills_dir or data_home.learning / _PROMOTED_SKILLS_DIRNAME
    by_agent: dict[str, list[LearningSignal]] = {}
    for signal in signals:
        by_agent.setdefault(signal.agent or MAIN_AGENT, []).append(signal)
    written: dict[str, Path] = {}
    promoted: list[Path] = []
    for agent in sorted(by_agent):
        patterns = extract_patterns(by_agent[agent], full_support=full_support)
        path = lessons_path(data_home, agent)
        home_write_guard.refuse_real_home_write(path.parent, operation="create")
        path.parent.mkdir(parents=True, exist_ok=True)
        write_bytes_atomically(path, _render_lessons(agent, patterns).encode())
        written[agent] = path
        for pattern in patterns:
            named = (
                pattern
                if agent == MAIN_AGENT
                else dataclasses.replace(
                    pattern, id=_kebab_case(f"{agent}-{pattern.id}")
                )
            )
            skill = promote(named, threshold=threshold, skills_dir=target, today=today)
            if skill is not None:
                promoted.append(skill)
    return LearningCycle(
        signals=len(signals), lessons_files=written, promoted=tuple(promoted)
    )


def _project_data_home(profile: CanonicalProfile, project: Path) -> DataHome:
    """Return the data home the ``workspace`` settings name for *project*."""
    base = resolve_workspace_base(
        workspace=profile.workspace, project_root=project.resolve(), home=Path.home()
    )
    return resolve_shared_data_home(
        base=base, directory_name=profile.workspace.directory_name
    )


def run_project_cycle(
    profile: CanonicalProfile, project: Path, *, today: str
) -> LearningCycle:
    """Run one :func:`run_cycle` over the store *project*'s hooks write to.

    The store is in the working directory the profile's ``workspace`` settings
    name for *project*.

    Args:
        profile: The shared profile.
        project: The project folder.
        today: ISO 8601 date stamped on promoted skills.

    Returns:
        What the pass read and wrote.

    Raises:
        DataHomeError: When the ``workspace`` settings name no usable folder.
        LearningError: When the signal store cannot be read.
    """
    return run_cycle(profile, _project_data_home(profile, project), today=today)


#: The word that makes :func:`main` record one signal instead of reviewing.
_RECORD_COMMAND: Final[str] = "record"


def _record(argv: Sequence[str]) -> int:
    """Record the one signal *argv* describes; return the exit code."""
    parser = argparse.ArgumentParser(
        prog=f"python -m apothem.lib.learning {_RECORD_COMMAND}",
        description="Record one correction, confirmed approach or observation "
        "as a learning signal.",
    )
    parser.add_argument(
        "--kind",
        choices=("correction", "confirmation", "observation"),
        default="correction",
        help="What happened (default: correction).",
    )
    parser.add_argument(
        "--summary", required=True, help="What was learned, in one sentence."
    )
    parser.add_argument(
        "--topic",
        help="Short kebab-case name; signals with the same topic form one lesson.",
    )
    parser.add_argument(
        "--agent", help="Subagent it applies to (default: the main conversation)."
    )
    parser.add_argument("--profile", help="Shared profile path.")
    parser.add_argument(
        "--project", default=".", help="Project folder (default: current folder)."
    )
    args = parser.parse_args(argv)
    path = resolve_profile_path(args.profile)
    if not path.exists():
        print(f"No profile at {path}: the learning loop is off, nothing recorded.")
        return 0
    try:
        profile = load_profile_file(path)
        if not profile.enforcement.learning_loop:
            print("enforcement.learning_loop is off: nothing recorded.")
            return 0
        signal = capture_event(
            {
                "kind": args.kind,
                "summary": args.summary,
                "agent": args.agent,
                "tags": [args.topic] if args.topic else [],
            },
            profile=profile,
            data_home=_project_data_home(profile, Path(args.project)).ensure(),
        )
    except (ProfileValidationError, LearningError, DataHomeError, OSError) as exc:
        print(f"Nothing recorded: {error_text(exc)}")
        return 1
    print(f"Recorded {signal.id if signal else 'nothing'}.")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run one learning cycle, or with ``record`` first record one signal.

    The cycle runs here where the full CLI cannot run.

    ``apothem learning review`` is the command for users; the hook module calls
    this one where the package has no CLI libraries beside it, as in a plugin.
    Reads the shared profile (``--profile``, else the default path) and runs
    :func:`run_project_cycle` for ``--project`` (default: the current folder).
    With no profile, or with ``enforcement.learning_loop`` off, nothing is
    read or written. It runs when the user asks for the lessons to be brought up
    to date, or agrees to the session-start notice that names it.

    Args:
        argv: The arguments without the program name; None reads the command line.

    Returns:
        ``0`` when the cycle ran or had nothing to do, ``1`` when the profile
        or the signal store could not be read.
    """
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments[:1] == [_RECORD_COMMAND]:
        return _record(arguments[1:])
    parser = argparse.ArgumentParser(
        prog="python -m apothem.lib.learning",
        description="Rewrite each agent's lessons file from the captured "
        "learning signals and promote the lessons that qualify.",
    )
    parser.add_argument("--profile", help="Shared profile path.")
    parser.add_argument(
        "--project", default=".", help="Project folder (default: current folder)."
    )
    args = parser.parse_args(arguments)
    path = resolve_profile_path(args.profile)
    if not path.exists():
        print(f"No profile at {path}: the learning loop is off, nothing ran.")
        return 0
    try:
        profile = load_profile_file(path)
        if not profile.enforcement.learning_loop:
            print("enforcement.learning_loop is off: nothing ran.")
            return 0
        cycle = run_project_cycle(
            profile, Path(args.project), today=date.today().isoformat()
        )
    except (ProfileValidationError, LearningError, DataHomeError, OSError) as exc:
        print(f"Learning cycle failed: {error_text(exc)}")
        return 1
    print(
        f"Read {cycle.signals} signal(s); wrote {len(cycle.lessons_files)} "
        f"lessons file(s); promoted {len(cycle.promoted)} skill(s)."
    )
    for written in (*cycle.lessons_files.values(), *cycle.promoted):
        print(written)
    return 0


__all__ = [
    "DEFAULT_FULL_SUPPORT",
    "DEFAULT_PROMOTE_CONFIDENCE",
    "MAIN_AGENT",
    "LearningCycle",
    "LearningError",
    "LearningPattern",
    "LearningSignal",
    "LearningStore",
    "capture",
    "capture_event",
    "extract_patterns",
    "lessons_path",
    "main",
    "promote",
    "run_cycle",
    "run_project_cycle",
    "validate_signal",
]


if __name__ == "__main__":  # pragma: no cover - exercised via main() in tests
    raise SystemExit(main())
