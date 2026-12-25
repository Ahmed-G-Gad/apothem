"""PostToolUse handler that mechanically operationalizes the CM-19 proactive-
compaction triggers.

Why this handler exists. The compaction-trigger catalog
(``rules/context-management-protocol.md`` §2 — ~18 tool calls since the last
externalization, a large cumulative emission, a heavy-read run) was
agent-discipline only: nothing *measured* per-session activity, so the
"compact before context fills" advisory fired solely on the agent's own
vigilance. The harness ``PreCompact`` event fires only once compaction has
already been initiated — too late to be proactive. This module is the
dispatch-routed ``PostToolUse`` handler that closes that gap: it keys off the
``session_id`` in the hook stdin payload, maintains a tiny per-session counter
file, and once a threshold from the §2 catalog is crossed it surfaces a concise
proactive-compaction advisory (externalize state + compact now) and then resets
the counter so the advisory does not fire on every subsequent tool call.

What it guarantees.

* **Advisory-only.** It NEVER blocks. A PostToolUse hook cannot block the tool
  call that already ran; the envelope only ever carries a ``systemMessage`` plus
  ``additionalContext`` nudge, or is empty.
* **Fast.** A single small-file read + write (a JSON counter object keyed by
  session id). No project scan, no engine import on the hot path.
* **Fail-open.** Any exception -> emit nothing (an empty envelope), never
  disrupt the session. A tracker bug must never cost the operator a tool call.
* **Low-noise / anti-spam.** It emits at most once per threshold window: when a
  threshold crosses, the per-session counters reset (back-off), so the next
  advisory is at least another full window away.

Signal. The primary signal is the measured context size: the newest assistant
``usage`` record in the transcript tail (input + cache-read + cache-creation
tokens). With a known context-window size the tracker asks the agent to save
state at ``orchestration.limits.save_state_at_percent`` of the window (default
50) and to compact at ``orchestration.limits.compact_at_percent`` (default 75),
read from the shared profile; a null value turns that advisory off. The size
comes from ``APOTHEM_CONTEXT_WINDOW_TOKENS``, else Claude Code's
``CLAUDE_CODE_AUTO_COMPACT_WINDOW``, else the size Apothem's status line
recorded for this session: the window Claude Code measures its own
``context_window.used_percentage`` against (its auto-compact window, which on
a 1M-token model is far below ``context_window_size``), worked out by
:func:`measured_window` and saved by :func:`record_context_window` in the
shared per-user state directory. Only with no size from any of the three (no
variable, no status-line record yet, or no usable session id) does the
tracker fall back to fixed marks: 120K and 250K tokens. A sharp
drop in the measured size marks a compaction and restarts the advisory
budget. Claude Code runs this hook in the background
(``async``), so it never delays a tool result.

Cache timing. Past the save-state point, when the prompt cache has expired
(the time since the model's last answer, which asked for this tool, is at
least the cache lifetime from :func:`prompt_cache_ttl`), the next request
re-reads the whole context at full price, and so does a compaction, so the
advisory goes straight to its second level and says why: a fresh session that
starts from the saved state costs less than either.

Fallback. When no context size is measurable (a harness without a transcript,
or no usage record yet) the tracker counts activity instead, with two
thresholds. Each comes from its environment variable, then from the profile's
``context`` block, then from a default grounded in the §2 catalog:

* ``APOTHEM_PROACTIVE_COMPACTION_TOOL_THRESHOLD``, else
  ``context.advisory_tool_calls`` (default ``18``) — tool calls
  since the last advisory; mirrors the §2 "~18 tool calls" trigger.
* ``APOTHEM_PROACTIVE_COMPACTION_OUTPUT_THRESHOLD``, else
  ``context.advisory_output_bytes`` (default ``20000``) —
  cumulative tool-output bytes since the last advisory; a mechanical proxy for
  the §2 "large cumulative emission" / heavy-read triggers (~20 KB ≈ the
  500-line emission band the catalog names).

A non-positive or unparseable override falls back to the default, so a typo in
the environment can never disable or zero-out the tracker silently.
"""

from __future__ import annotations

import contextlib
import json
import os
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Final

_HOOKS_DIR: Final[Path] = Path(__file__).resolve().parent
_LIB_DIR: Final[Path] = _HOOKS_DIR / "lib"
for _path in (_HOOKS_DIR, _LIB_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from orchestration_settings import (  # noqa: E402
    BLOCK_DEFAULTS,
    block_settings,
    load_settings,
)
from state_dir import (  # noqa: E402
    SHARED_RECORD_TTL_SECONDS,
    hook_state_dir,
    session_key,
    shared_usage_file_text,
)

#: Environment overrides for the two thresholds. Each falls back to its default
#: when unset, non-numeric, or non-positive.
TOOL_THRESHOLD_ENV: Final[str] = "APOTHEM_PROACTIVE_COMPACTION_TOOL_THRESHOLD"
#: On/off switch for the whole tracker. Default on; ``0``, ``false``, ``no`` or
#: ``off`` (case-folded) silence it without editing installed hook configuration.
ENABLED_ENV: Final[str] = "APOTHEM_PROACTIVE_COMPACTION_ENABLED"
_DISABLED_VALUES: Final[frozenset[str]] = frozenset({"0", "false", "no", "off"})
#: Advisories allowed per compaction cycle (per session when the context size is
#: not measurable). Without a cap the tracker re-fires for the life of the
#: session and has no fixed point: complying (writing PROGRESS.md) does not
#: change what it asserts next time. Two advisories ("save state", then "compact
#: now") bound the cost; a measured compaction restarts the budget. The
#: profile's ``context.advisory_limit`` changes it.
MAX_ADVISORIES_PER_SESSION: Final[int] = BLOCK_DEFAULTS["context"]["advisory_limit"]
OUTPUT_THRESHOLD_ENV: Final[str] = "APOTHEM_PROACTIVE_COMPACTION_OUTPUT_THRESHOLD"

#: Default thresholds, grounded in the §2 compaction-trigger catalog.
#: ``18`` mirrors the "~18 tool calls" trigger; ``20000`` bytes is a mechanical
#: proxy for the "500-line emission" / heavy-read band (~20 KB). The profile's
#: ``context.advisory_tool_calls`` and ``context.advisory_output_bytes`` change
#: them; the environment variables win over the profile.
DEFAULT_TOOL_THRESHOLD: Final[int] = BLOCK_DEFAULTS["context"]["advisory_tool_calls"]
DEFAULT_OUTPUT_THRESHOLD: Final[int] = BLOCK_DEFAULTS["context"][
    "advisory_output_bytes"
]

#: Minimum number of tool calls that must accumulate before the cumulative-output
#: threshold may fire. Without this floor a single tool output at or above the
#: output threshold would cross on its very next call, so N consecutive large
#: outputs each raise their own advisory — defeating the once-per-window back-off.
#: The floor makes the output threshold mean "a large emission spread across a
#: run", not "one big response". A window's first large output still counts, but
#: it cannot trigger until at least this many calls have accrued since the last
#: advisory.
_MIN_CALLS_FOR_OUTPUT_TRIGGER: Final[int] = 3

#: Per-session state lives in the per-user hook state directory
#: (``hooks/lib/state_dir.py``): never inside a checkout, never in a directory
#: shared by every user on the host.
_STATE_DIRNAME: Final[str] = "proactive-compaction"

#: Age past which a per-session counter file is considered stale and purged on
#: the next write. A session's counters are only meaningful within one live
#: session; a file untouched for this long belongs to an ended session and would
#: otherwise accumulate unbounded. 24 hours is far longer than any live
#: session yet bounds the directory's growth. Purge is best-effort: a failure to
#: remove a stale file never disturbs the tracker (fail-open).
_STATE_TTL_SECONDS: Final[float] = 24 * 60 * 60


@dataclass(frozen=True)
class Thresholds:
    """Resolved tool-call and output-byte thresholds for one invocation."""

    tool_calls: int
    output_bytes: int


@dataclass
class SessionState:
    """Mutable per-session counters since the last advisory.

    ``tool_calls`` counts PostToolUse firings; ``output_bytes`` accumulates the
    estimated size of each tool's output. Both reset to zero when an advisory
    fires (the anti-spam back-off). ``context_tokens`` is the last measured
    context size (0 when unmeasured); a sharp drop marks a compaction.
    """

    tool_calls: int = 0
    output_bytes: int = 0
    advisories: int = 0
    context_tokens: int = 0

    def to_dict(self) -> dict[str, int]:
        """Serialize to the on-disk JSON shape."""
        return {
            "tool_calls": self.tool_calls,
            "output_bytes": self.output_bytes,
            "advisories": self.advisories,
            "context_tokens": self.context_tokens,
        }

    @classmethod
    def from_obj(cls, obj: object) -> SessionState:
        """Reconstruct from a parsed JSON object, tolerating shape drift.

        A garbage or partial object yields zeroed counters (fail-open): a
        corrupt state file degrades to "start counting again", never a crash.

        Args:
            obj: What the state file parsed to.

        Returns:
            The counters; a field that is not a whole number of 0 or more reads as 0.
        """
        if not isinstance(obj, dict):
            return cls()
        tool_calls = obj.get("tool_calls")
        output_bytes = obj.get("output_bytes")
        advisories = obj.get("advisories")
        context_tokens = obj.get("context_tokens")
        return cls(
            context_tokens=context_tokens
            if isinstance(context_tokens, int) and context_tokens >= 0
            else 0,
            advisories=advisories
            if isinstance(advisories, int) and advisories >= 0
            else 0,
            tool_calls=tool_calls
            if isinstance(tool_calls, int) and tool_calls >= 0
            else 0,
            output_bytes=(
                output_bytes
                if isinstance(output_bytes, int) and output_bytes >= 0
                else 0
            ),
        )


def _positive_int_env(name: str, default: int) -> int:
    """Return a positive integer from environment variable *name*, else *default*.

    A non-positive or unparseable value falls back to *default* so a typo can
    never silently disable or zero-out the threshold.
    """
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        return default
    return value if value > 0 else default


def resolve_thresholds() -> Thresholds:
    """Resolve both thresholds: environment, then profile, then the defaults.

    Returns:
        Both thresholds, each at least 1.
    """
    context = block_settings("context")
    return Thresholds(
        tool_calls=_positive_int_env(
            TOOL_THRESHOLD_ENV, context["advisory_tool_calls"]
        ),
        output_bytes=_positive_int_env(
            OUTPUT_THRESHOLD_ENV, context["advisory_output_bytes"]
        ),
    )


def is_enabled() -> bool:
    """Return False when :data:`ENABLED_ENV` reads as an explicit "off" value.

    Returns:
        True when the variable is unset or holds any other value.
    """
    raw = os.environ.get(ENABLED_ENV, "").strip().casefold()
    return raw not in _DISABLED_VALUES if raw else True


def state_path_for(session_id: object) -> Path:
    """Return the counter-file path for *session_id* (per-user, never in a checkout)."""
    return hook_state_dir(_STATE_DIRNAME) / f"{session_key(session_id)}.json"


def _read_state(path: Path) -> SessionState:
    """Load per-session counters from *path*, fail-open to zero on any error."""
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError:
        return SessionState()
    try:
        return SessionState.from_obj(json.loads(raw))
    except (json.JSONDecodeError, ValueError):
        return SessionState()


def _write_state(path: Path, state: SessionState) -> None:
    """Persist per-session counters to *path* atomically, creating the dir.

    Writes to a sibling temp file and renames it over *path* in one atomic
    ``os.replace`` (mirroring ``apothem.lib.atomic_io`` inline, since this
    standalone hook ships without the ``apothem`` package on plugin-alone
    installs). A crash mid-write leaves the prior counter file intact — never a
    truncated JSON blob that ``_read_state`` would silently treat as zeroed and
    that would reset the window under the operator.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(state.to_dict(), separators=(",", ":")) + "\n").encode(
        "utf-8"
    )
    handle, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(handle, "wb") as tmp_file:
            tmp_file.write(payload)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())
        os.replace(tmp_path, path)  # noqa: PTH105 — same-filesystem atomic rename
    finally:
        with contextlib.suppress(FileNotFoundError):
            tmp_path.unlink()


def _write_json(path: Path, payload: object) -> None:
    """Write *payload* to *path* atomically (temp file, then rename)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8")
    handle, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(handle, "wb") as tmp_file:
            tmp_file.write(data)
        os.replace(tmp_path, path)  # noqa: PTH105 - same-filesystem atomic rename
    finally:
        with contextlib.suppress(FileNotFoundError):
            tmp_path.unlink()


def _purge_old(directory: Path, ttl_seconds: float) -> None:
    """Remove ``*.json`` files in *directory* untouched for *ttl_seconds*."""
    cutoff = time.time() - ttl_seconds
    with contextlib.suppress(OSError):
        for entry in directory.glob("*.json"):
            with contextlib.suppress(OSError):
                if entry.stat().st_mtime < cutoff:
                    entry.unlink()


def _purge_stale_state(state_dir: Path, *, now: float | None = None) -> None:
    """Remove counter files untouched for longer than ``_STATE_TTL_SECONDS``.

    Best-effort and fail-open: every filesystem error is suppressed, so a purge
    failure never disturbs the advisory. Bounds the state directory's growth so
    an ended session's counter file does not accumulate unbounded.
    """
    cutoff = (time.time() if now is None else now) - _STATE_TTL_SECONDS
    try:
        entries = list(state_dir.glob("*.json"))
    except OSError:
        return
    for entry in entries:
        with contextlib.suppress(OSError):
            if entry.stat().st_mtime < cutoff:
                entry.unlink()


def estimate_output_bytes(payload: dict[str, object] | None) -> int:
    """Estimate the byte size of a PostToolUse tool result from the payload.

    The harness PostToolUse stdin carries ``tool_response`` (the tool's output).
    Its shape varies by tool, so the estimate serializes whatever is present to
    a JSON string and measures its UTF-8 length — a stable, tool-agnostic proxy
    for "how much did this tool emit". An absent or unserializable response
    contributes zero (fail-open).

    Returns:
        The size in bytes; 0 when there is nothing to measure.
    """
    if not payload:
        return 0
    response = payload.get("tool_response")
    if response is None:
        return 0
    try:
        if isinstance(response, str):
            text = response
        else:
            text = json.dumps(response, separators=(",", ":"), default=str)
    except (TypeError, ValueError):
        return 0
    return len(text.encode("utf-8"))


#: How much of the transcript's end is scanned for the latest usage record. One
#: assistant line is a few KB; the tail covers many turns while keeping the read
#: constant-time however long the session grows.
_TRANSCRIPT_TAIL_BYTES: Final[int] = 256 * 1024
#: Usage fields whose sum is the prompt the model last saw: the context size.
_CONTEXT_USAGE_FIELDS: Final[tuple[str, ...]] = (
    "input_tokens",
    "cache_read_input_tokens",
    "cache_creation_input_tokens",
)
#: Context-window size override, in tokens. Falls back to Claude Code's own
#: auto-compact window variable when that is set, then to the window the status
#: line recorded for the session; otherwise the window is unknown and the policy
#: decides on absolute size alone.
CONTEXT_WINDOW_ENV: Final[str] = "APOTHEM_CONTEXT_WINDOW_TOKENS"
_HARNESS_WINDOW_ENV: Final[str] = "CLAUDE_CODE_AUTO_COMPACT_WINDOW"
#: Shared state folder for the per-session window size the status line records.
#: Shared (no ``CLAUDE_PLUGIN_DATA``) because the status line runs without that
#: variable and the plugin hook runs with it.
_WINDOW_DIRNAME: Final[str] = "context-window"
#: How far a status-line ``used_percentage`` may be from the exact share:
#: Claude Code may round it to a whole percent. Within this margin of the
#: model's full window the percentage is read as a share of that window.
_PERCENT_ROUNDING: Final[float] = 0.5
#: A measured context below this share of the last one means the conversation
#: was compacted (or cleared): the advisory budget starts over.
_COMPACTION_DROP_RATIO: Final[float] = 0.5
#: Context-fill policy. With a known window the two points are shares of it,
#: set by the profile's ``orchestration.limits`` (these fractions are the
#: schema defaults, used when no profile is found). Without a window, absolute
#: sizes: quality degrades with prompt length whatever the window, and 120K /
#: 250K tokens sit below the auto-compaction point of the common 200K window
#: and well inside a 1M one. ``context.unknown_window_tokens`` changes the sizes.
_SAVE_STATE_FRACTION: Final[float] = 0.50
_COMPACT_NOW_FRACTION: Final[float] = 0.75
_UNKNOWN_WINDOW: Final[dict[str, int]] = BLOCK_DEFAULTS["context"][
    "unknown_window_tokens"
]


def context_tokens(payload: dict[str, object] | None) -> int | None:
    """Return the session's current context size in tokens, or ``None``.

    Reads the newest main-thread assistant ``usage`` record from the tail of the
    payload's ``transcript_path``: input plus cache-read plus cache-creation
    tokens is exactly the prompt the model last received. A harness without a
    transcript, a transcript with no usage yet, or any read error yields
    ``None`` and the caller falls back to activity counting.
    """
    return latest_usage(payload)[0]


def _timestamp(value: object) -> float | None:
    """Return the Unix time of an ISO 8601 transcript timestamp, or ``None``."""
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        stamp = datetime.fromisoformat(text)
    except ValueError:
        return None
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.timestamp()


def latest_usage(payload: dict[str, object] | None) -> tuple[int | None, float | None]:
    """Return the newest context size and that record's time, each or ``None``.

    The record is the one :func:`context_tokens` reads; its ``timestamp`` is
    when the model last answered, which :func:`idle_seconds` measures from.

    Args:
        payload: The hook's stdin object, or None.

    Returns:
        ``(tokens, time)``, the time in seconds since the epoch. Both are None when the
        transcript is missing or holds no usage record.
    """
    path = payload.get("transcript_path") if payload else None
    if not isinstance(path, str) or not path:
        return None, None
    try:
        with open(path, "rb") as handle:  # noqa: PTH123 - binary tail read
            handle.seek(0, os.SEEK_END)
            size = handle.tell()
            handle.seek(max(0, size - _TRANSCRIPT_TAIL_BYTES))
            tail = handle.read()
    except OSError:
        return None, None
    for line in reversed(tail.splitlines()):
        if b'"usage"' not in line or b'"isSidechain":true' in line:
            continue
        try:
            record = json.loads(line)
        except ValueError:
            continue  # the first line of the tail is usually cut mid-record
        message = record.get("message") if isinstance(record, dict) else None
        usage = message.get("usage") if isinstance(message, dict) else None
        if not isinstance(usage, dict):
            continue
        total = sum(
            value
            for field in _CONTEXT_USAGE_FIELDS
            if isinstance(value := usage.get(field), int)
        )
        if total > 0:
            return total, _timestamp(record.get("timestamp"))
    return None, None


#: Claude Code's prompt-cache lifetimes. The main conversation is cached for
#: five minutes, or for one hour on a subscription within its included usage,
#: with ``ENABLE_PROMPT_CACHING_1H``, or with ``CLAUDE_CODE_PROMPT_CACHE_TTL``
#: (``5m`` or ``1h``), which wins over the others.
_CACHE_TTL_SHORT: Final[float] = 5 * 60
_CACHE_TTL_LONG: Final[float] = 60 * 60
_CACHE_TTL_ENV: Final[str] = "CLAUDE_CODE_PROMPT_CACHE_TTL"
_CACHE_1H_ENV: Final[str] = "ENABLE_PROMPT_CACHING_1H"


def prompt_cache_ttl() -> float:
    """Return the main conversation's prompt-cache lifetime in seconds.

    ``CLAUDE_CODE_PROMPT_CACHE_TTL`` first, then ``ENABLE_PROMPT_CACHING_1H``.
    Without either, a usage record from Apothem's status line shows a
    subscription, which gets the hour; otherwise five minutes, the shorter
    lifetime, so an expiry is never assumed later than it happens.

    Returns:
        3600 or 300 seconds.
    """
    chosen = os.environ.get(_CACHE_TTL_ENV, "").strip().casefold()
    if chosen == "1h":
        return _CACHE_TTL_LONG
    if chosen == "5m":
        return _CACHE_TTL_SHORT
    if os.environ.get(_CACHE_1H_ENV, "").strip().casefold() not in (
        "",
        *_DISABLED_VALUES,
    ):
        return _CACHE_TTL_LONG
    with contextlib.suppress(OSError):
        if Path(shared_usage_file_text()).is_file():
            return _CACHE_TTL_LONG
    return _CACHE_TTL_SHORT


def idle_seconds(
    payload: dict[str, object] | None,
    answered_at: float | None,
    *,
    now: float | None = None,
) -> float | None:
    """Return how long the cache has gone unused before this tool result, or ``None``.

    Measured from *answered_at*, the time of the model's last answer (the one
    that asked for this tool): the tool's run and any permission prompt both
    count. Without that time, the payload's ``duration_ms`` (the tool's run
    alone) is used.

    Returns:
        Seconds of 0 or more, or ``None`` when neither time is known.
    """
    current = time.time() if now is None else now
    if answered_at is not None and answered_at <= current:
        return current - answered_at
    duration = payload.get("duration_ms") if isinstance(payload, dict) else None
    if (
        isinstance(duration, int | float)
        and not isinstance(duration, bool)
        and duration >= 0
    ):
        return float(duration) / 1000
    return None


def _window_path(session_id: str) -> Path:
    directory = hook_state_dir(_WINDOW_DIRNAME, shared=True)
    return directory / f"{session_key(session_id)}.json"


def _session_text(session_id: object) -> str | None:
    """Return *session_id* when it names a session, else ``None``.

    The window size is recorded per session; without a real id the
    parent-process fallback of :func:`session_key` could differ between the
    status line and the hook, so nothing is recorded or read.
    """
    if not isinstance(session_id, str) or not session_id.strip():
        return None
    # session_key falls back to the parent process id only for an unusable id.
    return None if session_key(session_id) == session_key(None) else session_id


def _positive_number(value: object) -> float | None:
    if isinstance(value, int | float) and not isinstance(value, bool) and value > 0:
        return float(value)
    return None


def measured_window(context: object) -> int | None:
    """Return the window Claude Code measures the context against, or ``None``.

    *context* is the status line's ``context_window`` object. Claude Code
    gives ``used_percentage`` as ``total_input_tokens`` over its auto-compact
    window (over ``context_window_size``, the model's full window, when
    auto-compact is off or before v2.1.336). On a model with a 1,000,000-token
    window the auto-compact window is far smaller by default, so the full size
    would put the save-state and compact points past the point where the
    session compacts. The window is therefore ``total_input_tokens * 100 /
    used_percentage``. A percentage within rounding of the full size's share
    gives the full size; the result never exceeds the full size. With no
    usable percentage (missing, null early in a session, or zero) the full
    size is used.

    Returns:
        The window in tokens, or ``None``.

    Example:
        >>> measured_window({"total_input_tokens": 50_000, "used_percentage": 25})
        200000
    """
    if not isinstance(context, dict):
        return None
    full = _positive_number(context.get("context_window_size"))
    tokens = _positive_number(context.get("total_input_tokens"))
    used = _positive_number(context.get("used_percentage"))
    if tokens is None or used is None:
        return int(full) if full is not None else None
    if full is not None:
        lowest = tokens * 100 / (used + _PERCENT_ROUNDING)
        highest = (
            tokens * 100 / (used - _PERCENT_ROUNDING)
            if used > _PERCENT_ROUNDING
            else float("inf")
        )
        if lowest <= full <= highest:
            return int(full)
    window = round(tokens * 100 / used)
    if full is not None:
        window = min(window, int(full))
    return window if window > 0 else None


def record_context_window(payload: object) -> bool:
    """Save the window the status line's ``context_window`` is measured against.

    Called by Apothem's status line with its input JSON; never raises. The
    size comes from :func:`measured_window`. Returns True when a size was
    written. A payload without a usable size or a session id writes nothing;
    an unchanged size is not written again.

    Returns:
        False when nothing was written, whatever the reason.
    """
    try:
        if not isinstance(payload, dict):
            return False
        size = measured_window(payload.get("context_window"))
        session = _session_text(payload.get("session_id"))
        if size is None or session is None:
            return False
        path = _window_path(session)
        if recorded_context_window(session) == size:
            return False
        _purge_old(path.parent, SHARED_RECORD_TTL_SECONDS)
        _write_json(path, {"window_tokens": size, "written_at": time.time()})
        return True
    except Exception:  # noqa: BLE001, RUF100 - the status line must never break
        return False


def recorded_context_window(session_id: object) -> int | None:
    """Return the window size the status line recorded for *session_id*, or None.

    Returns:
        The size in tokens, or None.
    """
    session = _session_text(session_id)
    if session is None:
        return None
    try:
        data = json.loads(_window_path(session).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    size = data.get("window_tokens") if isinstance(data, dict) else None
    if isinstance(size, int) and not isinstance(size, bool) and size > 0:
        return size
    return None


def context_window(session_id: object = None) -> int | None:
    """Return the context-window size in tokens, or ``None`` when unknown.

    The environment wins (``APOTHEM_CONTEXT_WINDOW_TOKENS``, then
    ``CLAUDE_CODE_AUTO_COMPACT_WINDOW``); then the size the status line
    recorded for *session_id*.

    Returns:
        A positive token count, or ``None``.
    """
    for name in (CONTEXT_WINDOW_ENV, _HARNESS_WINDOW_ENV):
        value = _positive_int_env(name, 0)
        if value > 0:
            return value
    return recorded_context_window(session_id)


@dataclass(frozen=True)
class ContextPoints:
    """The two context-fill points as fractions of the window; ``None`` is off."""

    save_state: float | None = _SAVE_STATE_FRACTION
    compact_now: float | None = _COMPACT_NOW_FRACTION


def resolve_context_points() -> ContextPoints:
    """Read the two points from the profile's ``orchestration.limits``.

    No profile, or a profile without the block, gives the schema defaults.

    Returns:
        Each point as a share of the window (0 to 1), or None where it is turned off.
    """
    settings = load_settings()
    save = settings.limit("save_state_at_percent")
    compact = settings.limit("compact_at_percent")
    return ContextPoints(
        save_state=None if save is None else save / 100,
        compact_now=None if compact is None else compact / 100,
    )


def advisory_level(
    tokens: int,
    window: int | None,
    advisories_sent: int,
    points: ContextPoints | None = None,
    *,
    cache_cold: bool = False,
    unknown_window: dict[str, int] | None = None,
) -> int | None:
    """Decide whether this tool call should raise a context advisory.

    Args:
        tokens: The measured context size in tokens (always > 0 here).
        window: The context-window size in tokens, or ``None`` when unknown.
        advisories_sent: Advisories already raised since the last compaction.
            The caller stops calling once they reach
            ``context.advisory_limit``, which "compact now" always does.
        points: The save-state and compact points as window fractions
            (default: the schema defaults). A point set to ``None`` never
            fires, with or without a known window.
        cache_cold: The prompt cache has expired. The next request then
            re-reads the whole context at full price whatever happens, so past
            the save-state point the advisory goes straight to its second
            level, which points to a fresh session.
        unknown_window: The ``save_state`` and ``compact`` token sizes used
            when *window* is unknown (default: the schema defaults).

    Returns:
        The 1-based advisory to raise now (1 = "externalize state",
        2 = "compact now"), or ``None`` to stay silent.
    """
    points = points if points is not None else ContextPoints()
    if window:
        compact_now = (
            points.compact_now is not None and tokens >= window * points.compact_now
        )
        save_state = (
            points.save_state is not None and tokens >= window * points.save_state
        )
    else:
        sizes = unknown_window if unknown_window is not None else _UNKNOWN_WINDOW
        compact_now = points.compact_now is not None and tokens >= sizes["compact"]
        save_state = points.save_state is not None and tokens >= sizes["save_state"]
    # A session resumed already large may skip straight to level 2, and so
    # does one past the save-state point whose cache has gone cold.
    if compact_now or (save_state and cache_cold):
        return 2
    if save_state and advisories_sent == 0:
        return 1
    return None


def _cold_minutes(idle: float | None) -> int:
    return max(1, int((idle or 0) // 60))


def _advisory_text(
    level: int = 1,
    tokens: int | None = None,
    window: int | None = None,
    idle: float | None = None,
) -> str:
    """Return the model-facing advisory: the step the model can take itself.

    *idle* is set when the prompt cache has expired (the seconds since the
    model last answered); the text then says why a fresh session costs less.
    """
    if tokens is None:
        measured = "Activity since the last checkpoint is high"
    elif window:
        measured = f"Context is about {tokens:,} tokens ({tokens * 100 // window}% of the window)"
    else:
        measured = f"Context is about {tokens:,} tokens"
    # The model is told only what it can do itself; compacting the conversation
    # is the operator's action and lives in the operator note.
    urgency = (
        " Do this before the next step: the operator has been told the session is long."
        if level >= 2
        else ""
    )
    if idle is not None:
        urgency += (
            f" The prompt cache has expired after {_cold_minutes(idle)} idle "
            "minutes, so the next request re-reads the whole context at full "
            "price whatever happens; with state saved, the operator can go on in "
            "a fresh session instead."
        )
    return (
        f"Apothem proactive-compaction advisory: {measured}. Externalize "
        "in-conversation state to durable files now: update the active plan's "
        "PROGRESS.md Resumption Contract (phase, task, next action, critical files) "
        "and record decisions in PLAN-NOTES.md; with no active suite, write a short "
        f"plan under <project-root>/.apothem/plans/.{urgency} Advisory only."
    )


def _operator_text(
    level: int = 1, tokens: int | None = None, idle: float | None = None
) -> str:
    """Return the operator-facing note: compaction is the operator's action."""
    size = f" (about {tokens:,} tokens of context)" if tokens else ""
    if idle is not None:
        return (
            f"Apothem: the prompt cache expired after {_cold_minutes(idle)} idle "
            f"minutes{size}, so the next message re-reads all of it, and so would "
            "compacting. Once the current step is saved, a fresh session that "
            "starts from the saved state costs less."
        )
    if level >= 2:
        return (
            f"Apothem: this session is long{size}. Once the current step is saved, "
            "compact at the next break between tasks, or start a fresh session for "
            "new work. Automatic compaction, where the tool has it, stays as set."
        )
    return (
        f"Apothem: this session is growing{size}; the agent is saving state to files."
    )


def build_envelope(state: SessionState, thresholds: Thresholds) -> dict[str, object]:
    """Map current counters to a hook-output envelope.

    Returns the advisory envelope when either threshold is crossed (the caller
    has already reset the counters on the crossing path), or an empty envelope
    when below both thresholds (the silent, low-noise default).

    The output threshold is additionally gated on the tool-call floor
    (``_MIN_CALLS_FOR_OUTPUT_TRIGGER``): a single large tool response cannot
    cross on its own next call, so N consecutive large outputs raise at most one
    advisory per window rather than one per output. The tool-call threshold is
    unaffected — it already implies a multi-call window.

    Returns:
        The JSON object to print; empty below the thresholds.
    """
    output_crossed = (
        state.output_bytes >= thresholds.output_bytes
        and state.tool_calls >= _MIN_CALLS_FOR_OUTPUT_TRIGGER
    )
    crossed = state.tool_calls >= thresholds.tool_calls or output_crossed
    if not crossed:
        return {}
    return {
        "systemMessage": _operator_text(),
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": _advisory_text(),
        },
    }


def _read_payload() -> dict[str, object] | None:
    """Read and parse the hook's stdin JSON payload, fail-open on any error."""
    try:
        if sys.stdin.isatty():
            return None
        raw = sys.stdin.read()
    except (OSError, ValueError):
        # ValueError covers a read from an already-closed stdin. Matches
        # lib/stdin_json.read_stdin_json; catching only OSError let that case
        # crash a hook whose whole contract is to fail open.
        return None
    if not raw or not raw.strip():
        return None
    try:
        parsed = json.loads(raw)
    except (json.JSONDecodeError, ValueError):
        return None
    return parsed if isinstance(parsed, dict) else None


def evaluate(payload: dict[str, object] | None) -> dict[str, object]:
    """Increment the per-session counters and return the advisory envelope.

    Pre-condition: *payload* is the harness PostToolUse stdin object (or
    ``None``). Post-condition: the per-session counter file reflects this tool
    call; when a threshold crosses, the counters are reset to zero and the
    advisory envelope is returned; otherwise an empty envelope is returned and
    the counters carry forward.

    Returns:
        The JSON object to print; empty when there is no advice to give.
    """
    if not is_enabled():
        return {}
    points = resolve_context_points()
    if points.save_state is None and points.compact_now is None:
        # Both context points are turned off in the profile: no advice at all.
        return {}
    session_id = payload.get("session_id") if isinstance(payload, dict) else None
    path = state_path_for(session_id)
    thresholds = resolve_thresholds()
    context = block_settings("context")
    limit = context["advisory_limit"]

    # Bound the state directory's growth: sweep counter files from ended sessions before writing
    # this session's. Best-effort — a purge failure never disturbs the advisory.
    _purge_stale_state(path.parent)

    state = _read_state(path)
    tokens, answered_at = latest_usage(payload)
    if tokens is not None:
        if (
            state.context_tokens
            and tokens < state.context_tokens * _COMPACTION_DROP_RATIO
        ):
            # The context shrank sharply: compacted or cleared. Start over.
            state = SessionState()
        state.context_tokens = tokens
        if state.advisories >= limit:
            _write_state(path, state)
            return {}
        window = context_window(session_id)
        idle = idle_seconds(payload, answered_at)
        cold = idle is not None and idle >= prompt_cache_ttl()
        level = advisory_level(
            tokens,
            window,
            state.advisories,
            points,
            cache_cold=cold,
            unknown_window=context["unknown_window_tokens"],
        )
        if level is not None:
            # "Compact now" ends the cycle's budget, so it is never repeated.
            state.advisories = limit if level == 2 else state.advisories + 1
        _write_state(path, state)
        if level is None:
            return {}
        cold_idle = idle if cold else None
        return {
            "systemMessage": _operator_text(level, tokens, cold_idle),
            "hookSpecificOutput": {
                "hookEventName": "PostToolUse",
                "additionalContext": _advisory_text(level, tokens, window, cold_idle),
            },
        }

    # No measurable context (no transcript, or no usage record yet): fall back
    # to counting activity since the last advisory.
    if state.advisories >= limit:
        return {}
    state.tool_calls += 1
    state.output_bytes += estimate_output_bytes(payload)

    envelope = build_envelope(state, thresholds)
    if envelope:
        # Threshold crossed: reset the window so the advisory does not fire on
        # the next tool call (anti-spam back-off), and count it against the
        # per-session cap.
        _write_state(path, SessionState(advisories=state.advisories + 1))
    else:
        _write_state(path, state)
    return envelope


def _with_failure_advice(
    envelope: dict[str, object], payload: dict[str, object] | None
) -> dict[str, object]:
    """Return *envelope* with the repeated-failure line added when one is due.

    Harnesses that send a failed call to PostToolUse get the line here; Claude
    Code sends it to PostToolUseFailure. Successful calls end a streak here on
    every harness. Any failure leaves *envelope* as it was.
    """
    try:
        import execution_signals

        advice = execution_signals.failure_advice(payload)
    except Exception:  # noqa: BLE001, RUF100 - advice never breaks the tracker
        return envelope
    if not advice:
        return envelope
    output = envelope.get("hookSpecificOutput")
    earlier = output.get("additionalContext") if isinstance(output, dict) else None
    text = f"{earlier}\n\n{advice}" if isinstance(earlier, str) else advice
    return {
        **envelope,
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": text,
        },
    }


def _observe_execution(payload: dict[str, object] | None) -> None:
    """Hand the payload to the execution-signal recorder; never raises.

    The recorder (``hooks/execution_signals.py``) writes the routing signal and
    the opt-in learning capture. It is imported here, after the payload is
    read, and any failure is ignored: it never changes this hook's answer.
    """
    try:
        import execution_signals

        execution_signals.observe(payload)
    except Exception:  # noqa: BLE001, RUF100 - best effort: signals never break the tracker
        return


def main(argv: list[str] | None = None) -> None:
    """Entry point. Tracks activity and emits one envelope; never raises.

    The ``argv`` parameter is accepted for signature parity with the sibling
    dispatch handlers (the dispatcher calls ``main([])``); this handler reads no
    flags, so it is intentionally unused.

    FAIL-OPEN: any unexpected exception is swallowed and an empty (no-op)
    envelope is written, so a tracker bug never disrupts the session.
    """
    try:
        payload = _read_payload()
        envelope = _with_failure_advice(evaluate(payload), payload)
        # The answer goes out before the signal is recorded, and the slow part,
        # the learning capture, runs in a separate background process, so
        # recording does not use up the time limit of a harness that runs this
        # hook in the foreground. Under ``--contract`` the dispatcher holds the
        # answer until this function returns, after one small file append.
        sys.stdout.write(json.dumps(envelope, separators=(",", ":")) + "\n")
        sys.stdout.flush()
        _observe_execution(payload)
    except Exception:  # noqa: BLE001, RUF100 - fail-open boundary: a tracker error must never disrupt the session; emit an empty envelope and proceed (BLE001 is the intent marker; RUF100 self-suppresses because ruff's BLE family is not active)
        sys.stdout.write("{}\n")


if __name__ == "__main__":
    main()
