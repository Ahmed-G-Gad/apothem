"""Compare a session's token use under the routing map with a single-tier run.

``apothem routing evaluate`` reads the usage records a harness writes to its
session transcripts (Claude Code writes one JSON object per line, and each
assistant message carries ``message.model`` and ``message.usage``), maps every
model to a generic tier through the profile's ``orchestration.routing.tiers``,
and prices the tokens with ``orchestration.routing.relative_cost``. The same
tokens priced as if every one had run on a single baseline tier give the
comparison.

The cost is relative, not money: one token on a tier costs that tier's
``relative_cost``. Input, output, cache-write and cache-read tokens count
equally, so the ratio compares tier mixes, not bills.

A message id counts once across every file read: a resumed or forked session
copies the earlier messages into its new transcript, and scanning a folder
would otherwise count those messages twice.

Cost alone cannot say whether routing was worth it, so the report also counts
outcomes per tier: each tool call's result in the transcript (an error result
is a failure), plus the execution signals Apothem's tool-call hook records (one
JSON object per line with an ``outcome`` of ``ok``, ``error`` or
``interrupted``, the ``session`` and the ``model``; see
:func:`read_execution_signals`). The hook writes one signal per tool call, so a
signal from a session whose tool results the transcripts already gave is the
same step seen twice and is not counted again. A signal from a session of the
baseline run is never counted for the routed run, and the hook's default file,
which holds every session of the project, counts only the sessions in the given
transcripts. Transcripts of a run made on one
model can be passed as a baseline run, so the routed success rate is shown next
to that run's.

Only the Claude Code transcript shape is read. Other harnesses write their
sessions in other shapes or not at all; their execution signals still count.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

from apothem.lib.profile import ROUTING_TIERS

__all__ = [
    "OUTCOMES",
    "TOKEN_FIELDS",
    "UNMAPPED",
    "BaselineRun",
    "Outcome",
    "RoutingReport",
    "TierUsage",
    "UsageRecord",
    "evaluate",
    "expand_paths",
    "read_execution_signals",
    "read_session_ids",
    "read_tool_outcomes",
    "read_usage_records",
    "tier_for_model",
]

#: The usage fields read from each record, in report order.
TOKEN_FIELDS: Final[tuple[str, ...]] = (
    "input_tokens",
    "output_tokens",
    "cache_creation_input_tokens",
    "cache_read_input_tokens",
)
#: The bucket for a model no tier names.
UNMAPPED: Final[str] = "unmapped"
#: The outcome values an execution signal may carry, as the hook writes them.
#: ``ok`` counts as a success and ``error`` as a failure; ``interrupted`` (the
#: user stopped the call) says nothing about the model and is not counted.
OUTCOMES: Final[tuple[str, ...]] = ("ok", "error", "interrupted")
_SUCCESS: Final[str] = "ok"
_FAILURE: Final[str] = "error"


@dataclass(frozen=True)
class UsageRecord:
    """One assistant message's token use.

    Attributes:
        model: The model id the transcript names.
        tokens: The count for each of :data:`TOKEN_FIELDS`.
        message_id: The message's id, or None when the transcript gives none.
    """

    model: str
    tokens: Mapping[str, int]
    message_id: str | None = None

    @property
    def total(self) -> int:
        """Sum of every counted token field."""
        return sum(self.tokens.values())


@dataclass(frozen=True)
class Outcome:
    """One finished step: the model or tier that ran it, and whether it worked.

    Attributes:
        succeeded: True when the step worked.
        model: The model that ran it, when known.
        tier: The tier that ran it, when the source names tiers and no models.
        key: What deduplicates the same step seen in two files (a tool call id, or an
            execution signal's ``id``); ``None`` counts every time.
        session: The harness session the step ran in, when known.
    """

    succeeded: bool
    model: str | None = None
    tier: str | None = None
    key: str | None = None
    session: str | None = None


@dataclass
class TierUsage:
    """Token totals and outcomes for one tier (or the unmapped bucket).

    Attributes:
        messages: How many assistant messages ran on the tier.
        tokens: The total for each of :data:`TOKEN_FIELDS`.
        models: The model ids seen.
        succeeded: How many steps worked.
        failed: How many did not.
    """

    messages: int = 0
    tokens: dict[str, int] = field(
        default_factory=lambda: dict.fromkeys(TOKEN_FIELDS, 0)
    )
    models: set[str] = field(default_factory=set)
    succeeded: int = 0
    failed: int = 0

    @property
    def total(self) -> int:
        """Sum of every counted token field."""
        return sum(self.tokens.values())

    @property
    def success_rate(self) -> float | None:
        """Share of counted outcomes that succeeded, or None with none counted."""
        counted = self.succeeded + self.failed
        return self.succeeded / counted if counted else None

    def count(self, outcome: Outcome) -> None:
        """Count *outcome* in this bucket.

        Args:
            outcome: A step that ran on this tier.
        """
        if outcome.succeeded:
            self.succeeded += 1
        else:
            self.failed += 1

    def add(self, record: UsageRecord) -> None:
        """Count *record* in this bucket.

        Args:
            record: A message that ran on this tier.
        """
        self.messages += 1
        self.models.add(record.model)
        for name, value in record.tokens.items():
            self.tokens[name] = self.tokens.get(name, 0) + value

    def to_dict(self) -> dict[str, object]:
        """Serialize with models sorted."""
        return {
            "messages": self.messages,
            "tokens": dict(self.tokens),
            "total_tokens": self.total,
            "models": sorted(self.models),
            "succeeded": self.succeeded,
            "failed": self.failed,
            "success_rate": self.success_rate,
        }


@dataclass(frozen=True)
class BaselineRun:
    """A run made on one model, read to compare outcomes with the routed run.

    Attributes:
        files: The transcripts read.
        total_tokens: All their tokens together.
        cost: What those tokens cost at the baseline tier.
        succeeded: How many steps worked.
        failed: How many did not.
    """

    files: tuple[str, ...]
    total_tokens: int
    cost: float
    succeeded: int
    failed: int

    @property
    def success_rate(self) -> float | None:
        """Share of counted outcomes that succeeded, or None with none counted."""
        counted = self.succeeded + self.failed
        return self.succeeded / counted if counted else None

    def to_dict(self) -> dict[str, object]:
        """Serialize for ``--json``."""
        return {
            "files": list(self.files),
            "total_tokens": self.total_tokens,
            "cost": self.cost,
            "succeeded": self.succeeded,
            "failed": self.failed,
            "success_rate": self.success_rate,
        }


@dataclass(frozen=True)
class RoutingReport:
    """The comparison for one set of transcripts.

    Costs are relative, in the unit the profile's ``relative_cost`` uses, not in
    money.

    Attributes:
        files: The transcripts read.
        tiers: Tier -> its use. :data:`UNMAPPED` holds the models no tier names.
        relative_cost: The cost of one token on each tier, as given.
        baseline_tier: The tier the comparison prices every token at.
        routed_cost: The cost with each message on the tier that ran it.
        baseline_cost: The cost with every message on the baseline tier.
        skipped_lines: Lines that could not be read.
        repeated_messages: Messages seen again in another file and counted once.
        signal_files: The execution-signal files read.
        overlapping_signals: Signals for a step the transcripts already gave.
        other_session_signals: Signals left out because they belong to another session.
        baseline_run: The single-model run to compare with, when one was given.
    """

    files: tuple[str, ...]
    tiers: Mapping[str, TierUsage]
    relative_cost: Mapping[str, float]
    baseline_tier: str
    routed_cost: float
    baseline_cost: float
    skipped_lines: int
    repeated_messages: int = 0
    signal_files: tuple[str, ...] = ()
    overlapping_signals: int = 0
    other_session_signals: int = 0
    baseline_run: BaselineRun | None = None

    @property
    def saving_percent(self) -> float | None:
        """Share of the baseline cost the routed run saved, or None with no baseline."""
        if self.baseline_cost <= 0:
            return None
        return (1 - self.routed_cost / self.baseline_cost) * 100

    @property
    def succeeded(self) -> int:
        """Outcomes that succeeded, across every tier."""
        return sum(usage.succeeded for usage in self.tiers.values())

    @property
    def failed(self) -> int:
        """Outcomes that failed, across every tier."""
        return sum(usage.failed for usage in self.tiers.values())

    @property
    def success_rate(self) -> float | None:
        """Share of the routed run's outcomes that succeeded, or None."""
        counted = self.succeeded + self.failed
        return self.succeeded / counted if counted else None

    def to_dict(self) -> dict[str, object]:
        """Serialize for ``--json``."""
        return {
            "files": list(self.files),
            "baseline_tier": self.baseline_tier,
            "relative_cost": dict(self.relative_cost),
            "tiers": {name: usage.to_dict() for name, usage in self.tiers.items()},
            "routed_cost": self.routed_cost,
            "baseline_cost": self.baseline_cost,
            "saving_percent": self.saving_percent,
            "skipped_lines": self.skipped_lines,
            "repeated_messages": self.repeated_messages,
            "succeeded": self.succeeded,
            "failed": self.failed,
            "success_rate": self.success_rate,
            "signal_files": list(self.signal_files),
            "overlapping_signals": self.overlapping_signals,
            "other_session_signals": self.other_session_signals,
            "baseline_run": (
                self.baseline_run.to_dict() if self.baseline_run is not None else None
            ),
        }


def expand_paths(paths: Iterable[Path]) -> list[Path]:
    """Return the transcript files named by *paths*, a folder giving its ``*.jsonl``.

    A folder is searched recursively, so a session's subagent transcripts are
    included. The result is sorted and has no duplicates.

    Args:
        paths: Transcript files, folders, or both.

    Returns:
        The files in path order; a path that does not exist adds nothing.
    """
    found: set[Path] = set()
    for path in paths:
        if path.is_dir():
            found.update(item for item in path.rglob("*.jsonl") if item.is_file())
        elif path.is_file():
            found.add(path)
    return sorted(found)


def _usage_tokens(usage: Mapping[str, object]) -> dict[str, int]:
    """Return each of :data:`TOKEN_FIELDS` from *usage*, 0 for a missing or bad one."""
    tokens: dict[str, int] = {}
    for name in TOKEN_FIELDS:
        value = usage.get(name)
        if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
            tokens[name] = value
        else:
            tokens[name] = 0
    return tokens


def read_usage_records(path: Path) -> tuple[list[UsageRecord], int]:
    """Return the usage records in one transcript and the count of skipped lines.

    A line that is not JSON is skipped and counted. A line without a
    ``message.usage`` object is not a usage record and is ignored. Claude Code
    can write one assistant message over several lines that share a
    ``message.id`` and repeat its usage; each id counts once, at its last line
    (which carries the final output count).

    Args:
        path: A Claude Code session transcript (``*.jsonl``).

    Returns:
        The records, those with a message id first, and the number of lines that were
        not JSON.

    Raises:
        OSError: The file cannot be read.
    """
    by_id: dict[str, UsageRecord] = {}
    order: list[str] = []
    anonymous: list[UsageRecord] = []
    skipped = 0
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            try:
                entry = json.loads(text)
            except ValueError:
                skipped += 1
                continue
            message = entry.get("message") if isinstance(entry, dict) else None
            if not isinstance(message, dict):
                continue
            usage = message.get("usage")
            if not isinstance(usage, dict):
                continue
            model = message.get("model")
            if not isinstance(model, str) or not model or model.startswith("<"):
                # Claude Code marks locally made messages with a model such
                # as "<synthetic>"; they cost nothing.
                continue
            raw_id = message.get("id")
            message_id = raw_id if isinstance(raw_id, str) and raw_id else None
            record = UsageRecord(
                model=model, tokens=_usage_tokens(usage), message_id=message_id
            )
            if message_id is not None:
                if message_id not in by_id:
                    order.append(message_id)
                by_id[message_id] = record
            else:
                anonymous.append(record)
    return [by_id[key] for key in order] + anonymous, skipped


def _names_model(model_id: str, model: str) -> bool:
    """Return True when the tier's *model_id* names the recorded *model*.

    It does when the two are equal, when the model starts with the id (a dated
    id under an undated one), or when the id is a run of whole hyphen-separated
    parts of the model: a family alias such as ``fast-model`` that the harness
    resolves to its newest release, recorded as ``vendor-fast-model-2``.
    """
    if model == model_id or model.startswith(model_id):
        return True
    return f"-{model_id}-" in f"-{model}-"


def tier_for_model(model: str, tiers: Mapping[str, str | None]) -> str:
    """Return the tier whose model id matches *model*, else :data:`UNMAPPED`.

    A tier matches when its id equals the model, when the model starts with
    the id (a dated model id under an undated alias), or when the id is a
    family alias made of whole parts of the model id (see :func:`_names_model`).
    The longest matching id wins, so a specific id beats a shorter alias.

    Args:
        model: The model id a transcript names.
        tiers: Tier -> model id or alias, or None for a tier that names none.

    Returns:
        A name from :data:`ROUTING_TIERS`, or :data:`UNMAPPED`.

    Example:
        >>> tier_for_model("claude-haiku-4-5", {"fast": "haiku", "deep": "opus"})
        'fast'
    """
    best = UNMAPPED
    best_length = -1
    for tier in ROUTING_TIERS:
        model_id = tiers.get(tier)
        if not model_id:
            continue
        if _names_model(model_id, model) and len(model_id) > best_length:
            best, best_length = tier, len(model_id)
    return best


def _json_lines(path: Path) -> Iterator[object | None]:
    """Yield each non-blank line of *path* parsed as JSON, ``None`` when not JSON."""
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            try:
                yield json.loads(text)
            except ValueError:
                yield None


def _content_blocks(message: Mapping[str, object]) -> list[Mapping[str, object]]:
    content = message.get("content")
    if not isinstance(content, list):
        return []
    return [block for block in content if isinstance(block, Mapping)]


def read_tool_outcomes(path: Path) -> list[Outcome]:
    """Return one outcome per tool call whose result is in the transcript.

    An assistant message's ``tool_use`` block names the call and, through the
    message's ``model``, who made it; the later ``tool_result`` block with the
    same id is a failure when it carries ``is_error: true``. A call with no
    result in the file is not counted. Each outcome carries the ``sessionId``
    of the line holding the result, when the line names one.

    Args:
        path: A Claude Code session transcript.

    Returns:
        The outcomes in file order; empty when no call has a result.
    """
    model_by_call: dict[str, str] = {}
    outcomes: list[Outcome] = []
    for entry in _json_lines(path):
        message = entry.get("message") if isinstance(entry, dict) else None
        if not isinstance(message, dict):
            continue
        raw_session = entry.get("sessionId") if isinstance(entry, dict) else None
        session = raw_session if isinstance(raw_session, str) and raw_session else None
        model = message.get("model")
        for block in _content_blocks(message):
            kind = block.get("type")
            if kind == "tool_use" and isinstance(model, str) and model:
                call_id = block.get("id")
                if isinstance(call_id, str) and call_id:
                    model_by_call[call_id] = model
            elif kind == "tool_result":
                call_id = block.get("tool_use_id")
                if isinstance(call_id, str) and call_id in model_by_call:
                    outcomes.append(
                        Outcome(
                            succeeded=block.get("is_error") is not True,
                            model=model_by_call[call_id],
                            key=call_id,
                            session=session,
                        )
                    )
    return outcomes


def read_execution_signals(path: Path) -> tuple[list[Outcome], int]:
    """Return the outcomes in one execution-signal file and the lines skipped.

    Each line is a JSON object as the tool-call hook writes it: ``outcome``
    (one of :data:`OUTCOMES`), ``session`` (the harness session id, or null),
    ``model`` (the harness's model id, mapped through the tier map, or null),
    ``tool``, ``duration_ms`` and ``ts``. An optional ``tier`` (one of the
    generic tiers) names the tier outright, and an optional ``id`` keeps a
    signal seen in two files from counting twice. A signal with neither a
    model nor a tier counts in the unmapped bucket. An ``interrupted`` signal
    is read but not returned. A line that is not a JSON object or has no known
    outcome is skipped and counted.

    Args:
        path: An execution-signal file, one JSON object per line.

    Returns:
        The outcomes in file order and the number of lines skipped.
    """
    outcomes: list[Outcome] = []
    skipped = 0
    for entry in _json_lines(path):
        if not isinstance(entry, dict) or entry.get("outcome") not in OUTCOMES:
            skipped += 1
            continue
        if entry["outcome"] not in (_SUCCESS, _FAILURE):
            continue
        tier = entry.get("tier") if entry.get("tier") in ROUTING_TIERS else None
        model = entry.get("model")
        session = entry.get("session")
        key = entry.get("id")
        outcomes.append(
            Outcome(
                succeeded=entry["outcome"] == _SUCCESS,
                model=model if isinstance(model, str) and model else None,
                tier=tier,
                key=f"signal:{key}" if isinstance(key, str) and key else None,
                session=session if isinstance(session, str) and session else None,
            )
        )
    return outcomes, skipped


def read_session_ids(paths: Iterable[Path]) -> frozenset[str]:
    """Return every ``sessionId`` named in the transcripts at *paths*.

    Args:
        paths: The transcript files. A line that is not JSON is passed over.

    Returns:
        The distinct ids; empty when no line names one.
    """
    found: set[str] = set()
    for path in paths:
        for entry in _json_lines(path):
            session = entry.get("sessionId") if isinstance(entry, dict) else None
            if isinstance(session, str) and session:
                found.add(session)
    return frozenset(found)


def _in_run(
    signals: list[Outcome],
    *,
    baseline_sessions: frozenset[str],
    run_sessions: frozenset[str] | None,
) -> tuple[list[Outcome], int]:
    """Drop the signals of other runs; return the kept ones and the count dropped.

    A signal of a baseline session belongs to the baseline run. With
    *run_sessions* given, a signal counts only when it names one of them.
    """
    kept = [
        signal
        for signal in signals
        if signal.session not in baseline_sessions
        and (run_sessions is None or signal.session in run_sessions)
    ]
    return kept, len(signals) - len(kept)


def _new_signals(
    signals: list[Outcome], transcript_outcomes: Iterable[list[Outcome]]
) -> tuple[list[Outcome], int]:
    """Drop the signals the transcripts already counted; return kept and dropped.

    The hook writes one signal per tool call and the transcript holds the same
    call's result, so a signal from a session that has a transcript result is
    counted there already. A signal with no session cannot be matched to one,
    so it counts only when the transcripts gave no result at all.
    """
    sessions: set[str] = set()
    any_result = False
    for group in transcript_outcomes:
        for outcome in group:
            any_result = True
            if outcome.session is not None:
                sessions.add(outcome.session)
    kept: list[Outcome] = []
    dropped = 0
    for signal in signals:
        seen = signal.session in sessions if signal.session else any_result
        if seen:
            dropped += 1
        else:
            kept.append(signal)
    return kept, dropped


def _unique_outcomes(groups: Iterable[list[Outcome]]) -> list[Outcome]:
    """Flatten *groups*, keeping each keyed outcome once (the first seen)."""
    seen: set[str] = set()
    kept: list[Outcome] = []
    for group in groups:
        for outcome in group:
            if outcome.key is not None:
                if outcome.key in seen:
                    continue
                seen.add(outcome.key)
            kept.append(outcome)
    return kept


def _outcome_tier(outcome: Outcome, tiers: Mapping[str, str | None]) -> str:
    if outcome.tier is not None:
        return outcome.tier
    return tier_for_model(outcome.model or "", tiers)


def _records(paths: Iterable[Path]) -> Iterator[tuple[list[UsageRecord], int]]:
    for path in paths:
        yield read_usage_records(path)


def _unique_records(
    files: Iterable[Path],
) -> tuple[list[UsageRecord], int, int]:
    """Return every file's records with each message id once, plus counts.

    The counts are the skipped lines and the repeated messages dropped. When
    one id appears in several files (a resumed or forked transcript repeats the
    earlier messages), the copy with the most tokens is kept: a copy cut short
    can only carry fewer.
    """
    by_id: dict[str, UsageRecord] = {}
    order: list[str] = []
    anonymous: list[UsageRecord] = []
    skipped = 0
    repeated = 0
    for records, bad_lines in _records(files):
        skipped += bad_lines
        for record in records:
            key = record.message_id
            if key is None:
                anonymous.append(record)
                continue
            kept = by_id.get(key)
            if kept is None:
                order.append(key)
                by_id[key] = record
                continue
            repeated += 1
            if record.total > kept.total:
                by_id[key] = record
    return [by_id[key] for key in order] + anonymous, skipped, repeated


def _baseline_run(files: tuple[Path, ...], *, price: float) -> tuple[BaselineRun, int]:
    """Read a single-model run: its tokens priced at *price*, and its outcomes."""
    records, skipped, _repeated = _unique_records(files)
    outcomes = _unique_outcomes(read_tool_outcomes(path) for path in files)
    total = sum(record.total for record in records)
    succeeded = sum(1 for outcome in outcomes if outcome.succeeded)
    return (
        BaselineRun(
            files=tuple(str(path) for path in files),
            total_tokens=total,
            cost=total * price,
            succeeded=succeeded,
            failed=len(outcomes) - succeeded,
        ),
        skipped,
    )


def evaluate(
    paths: Iterable[Path],
    *,
    tiers: Mapping[str, str | None],
    relative_cost: Mapping[str, float],
    baseline_tier: str,
    signals: Iterable[Path] = (),
    baseline_run: Iterable[Path] = (),
    only_transcript_sessions: bool = False,
) -> RoutingReport:
    """Price the transcripts' tokens under the routing map and the baseline tier.

    A model no tier names is priced at the baseline tier in both columns, so it
    neither adds nor removes a saving; the report lists it under
    :data:`UNMAPPED` so the map can be completed. A message id seen in more than
    one file counts once (see the module docstring).

    Args:
        paths: The routed run's transcripts. Their tool results are counted as outcomes
            per tier.
        tiers: Tier -> model id or alias, or None for a tier that names none.
        relative_cost: The cost of one token on each tier.
        baseline_tier: The tier to compare with.
        signals: Execution-signal files, whose outcomes are counted per tier. A signal
            counts only for a step the transcripts did not give (see
            :func:`_new_signals`).
        baseline_run: Transcripts of a single-model run whose cost and success rate are
            reported next to the routed run's. Its sessions' signals are never counted
            for the routed run.
        only_transcript_sessions: Count a signal only when its session is in the given
            transcripts: pass it for a file that holds every session of a project.

    Returns:
        The token counts, costs and success rates per tier, with the counts of what was
        skipped or repeated.

    Raises:
        OSError: A transcript cannot be read.
    """
    files = tuple(paths)
    baseline_files = tuple(baseline_run)
    signal_files = tuple(signals)
    buckets: dict[str, TierUsage] = {
        tier: TierUsage() for tier in (*ROUTING_TIERS, UNMAPPED)
    }
    records, skipped, repeated = _unique_records(files)
    for record in records:
        buckets[tier_for_model(record.model, tiers)].add(record)
    outcome_groups = [read_tool_outcomes(path) for path in files]
    signal_outcomes: list[Outcome] = []
    for path in signal_files:
        found, bad_lines = read_execution_signals(path)
        signal_outcomes.extend(found)
        skipped += bad_lines
    other_sessions = 0
    if signal_outcomes:
        signal_outcomes, other_sessions = _in_run(
            signal_outcomes,
            baseline_sessions=read_session_ids(baseline_files),
            run_sessions=read_session_ids(files) if only_transcript_sessions else None,
        )
    new_signals, overlapping = _new_signals(signal_outcomes, outcome_groups)
    for outcome in _unique_outcomes([*outcome_groups, new_signals]):
        buckets[_outcome_tier(outcome, tiers)].count(outcome)
    baseline_price = relative_cost[baseline_tier]
    routed = 0.0
    baseline = 0.0
    for name, usage in buckets.items():
        price = baseline_price if name == UNMAPPED else relative_cost[name]
        routed += usage.total * price
        baseline += usage.total * baseline_price
    run: BaselineRun | None = None
    if baseline_files:
        run, bad_lines = _baseline_run(baseline_files, price=baseline_price)
        skipped += bad_lines
    return RoutingReport(
        files=tuple(str(path) for path in files),
        tiers=buckets,
        relative_cost=dict(relative_cost),
        baseline_tier=baseline_tier,
        routed_cost=routed,
        baseline_cost=baseline,
        skipped_lines=skipped,
        repeated_messages=repeated,
        signal_files=tuple(str(path) for path in signal_files),
        overlapping_signals=overlapping,
        other_session_signals=other_sessions,
        baseline_run=run,
    )
