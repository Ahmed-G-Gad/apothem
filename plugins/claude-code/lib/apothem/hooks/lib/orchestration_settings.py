"""Read the profile's ``orchestration`` block for hook handlers.

Why this module exists. The session-start notice, the compaction tracker and the
usage pause act on the operator's ``orchestration`` settings in
``~/.config/apothem/profile.yaml``. Hooks run without the ``apothem`` package
(and so without a YAML library) on plugin-alone installs, so this reader is
stdlib-only: it parses just the ``orchestration:`` block, which holds plain
nested mappings of scalars and at most one inline ``{key: value}`` map.

Every value is checked and merged onto :data:`DEFAULTS`, which mirror the
profile schema's defaults (a test holds the two equal). A value of the wrong
type falls back to its default, so a typo never turns a limit off. A profile
that is missing or unreadable reads as "no settings"; callers decide whether
that means silence or the defaults.

Hooks read the shared block only; a per-harness ``orchestration`` override in
``harnesses.<id>`` is applied by ``apothem install`` to the managed instruction
block, not here.
"""

from __future__ import annotations

import copy
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

__all__ = [
    "BLOCK_DEFAULTS",
    "DEFAULTS",
    "USAGE_KEY",
    "USAGE_WINDOW_KEYS",
    "USAGE_WINDOW_LABELS",
    "OrchestrationSettings",
    "block_settings",
    "enforcement_flag",
    "load_settings",
    "parse_block",
    "parse_orchestration_block",
    "profile_block",
    "profile_path",
    "setup_notice",
    "workspace_dir",
]

#: The profile's default location, as the engine resolves it.
_PROFILE_RELATIVE: Final[tuple[str, ...]] = (".config", "apothem", "profile.yaml")

#: Defaults for every key, equal to the profile schema's defaults.
DEFAULTS: Final[dict[str, Any]] = {
    "orchestrator": True,
    "blender": True,
    "max_parallel_agents": None,
    "max_agent_depth": None,
    "interactive_planning": True,
    "auto_skill_building": False,
    "refine_prompts": True,
    "routing": {
        "strategy": "composite",
        "escalation": "effort-first",
        "tiers": {"fast": None, "balanced": None, "deep": None, "peak": None},
        "relative_cost": {"fast": 1, "balanced": 5, "deep": 25, "peak": 50},
        "failure_streak": 3,
    },
    "limits": {
        "save_state_at_percent": 50,
        "compact_at_percent": 75,
        "pause_at_usage_percent": 90,
        "pause_at_five_hour_percent": None,
        "pause_at_seven_day_percent": None,
        "pause_at_spend_percent": None,
    },
    "notify_setup": True,
    "parallel_threshold": 3,
    "retry_cap": 1,
    "team_failure_threshold": 2,
    "failure_escalation": 3,
    "fix_attempts": 2,
    "trace_exporter": "none",
}

#: Smallest value each whole-number limit accepts, as the profile schema states.
_COUNT_FLOORS: Final[dict[str, int]] = {
    "parallel_threshold": 2,
    "retry_cap": 0,
    "team_failure_threshold": 1,
    "failure_escalation": 1,
    "fix_attempts": 1,
}

_STRATEGIES: Final[frozenset[str]] = frozenset({"task-class", "execution", "composite"})
_ESCALATIONS: Final[frozenset[str]] = frozenset({"effort-first", "tier-first"})
_TRACE_EXPORTERS: Final[frozenset[str]] = frozenset({"none", "otlp"})
_PERCENT_KEYS: Final[frozenset[str]] = frozenset(DEFAULTS["limits"])
#: Usage window, as Claude Code's status line names it -> the ``limits`` key
#: that sets its own pause point. The key takes a percent, null (use
#: :data:`USAGE_KEY`) or false (never ask for this window).
USAGE_WINDOW_KEYS: Final[dict[str, str]] = {
    "five_hour": "pause_at_five_hour_percent",
    "seven_day": "pause_at_seven_day_percent",
    "spend_limit": "pause_at_spend_percent",
}
#: The ``limits`` key every window without a point of its own uses.
USAGE_KEY: Final[str] = "pause_at_usage_percent"
#: Plain names for the usage windows.
USAGE_WINDOW_LABELS: Final[dict[str, str]] = {
    "five_hour": "five-hour",
    "seven_day": "weekly",
    "spend_limit": "spend",
}
_BLOCK_KEY: Final[str] = "orchestration"
#: Largest profile this reader opens; a real one is a few KB.
_MAX_PROFILE_BYTES: Final[int] = 256 * 1024


@dataclass(frozen=True)
class OrchestrationSettings:
    """The profile's orchestration settings, with defaults filled in.

    Attributes:
        values: The settings, shaped like :data:`DEFAULTS`.
        profile_found: Whether there is a profile file.
    """

    values: dict[str, Any]
    profile_found: bool

    def limit(self, key: str) -> int | None:
        """Return a percent from the ``limits`` settings.

        Args:
            key: The setting's name under ``limits``.

        Returns:
            The percent, or None when it is turned off or the key is unknown.
        """
        value = self.values["limits"].get(key)
        return value if isinstance(value, int) and not isinstance(value, bool) else None

    def usage_points(self) -> dict[str, tuple[int, str]]:
        """Return each usage window that pauses, with its percent and its key.

        A window's own percent wins; null takes :data:`USAGE_KEY`'s, and false
        leaves the window out.

        Returns:
            Window name -> (percent, the ``limits`` key that set it); empty when the
            pause is off for every window.
        """
        points: dict[str, tuple[int, str]] = {}
        for window, key in USAGE_WINDOW_KEYS.items():
            if self.values["limits"].get(key) is False:
                continue
            own = self.limit(key)
            if own is not None:
                points[window] = (own, key)
            elif (general := self.limit(USAGE_KEY)) is not None:
                points[window] = (general, USAGE_KEY)
        return points


def profile_path() -> Path:
    """Return the default shared-profile path for the current user."""
    return Path.home().joinpath(*_PROFILE_RELATIVE)


def _strip_comment(text: str) -> str:
    """Drop a ``#`` comment that sits outside quotes."""
    quote = ""
    for index, char in enumerate(text):
        if quote:
            if char == quote:
                quote = ""
        elif char in "'\"":
            quote = char
        elif char == "#" and (index == 0 or text[index - 1] in " \t"):
            return text[:index]
    return text


def _scalar(text: str) -> object:
    """Read one YAML plain or quoted scalar."""
    value = text.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        return value[1:-1]
    lowered = value.lower()
    if lowered in {"", "null", "~"}:
        return None
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    if re.fullmatch(r"-?\d+\.\d+", value):
        return float(value)
    return value


def _flow_map(text: str) -> dict[str, object]:
    """Read an inline ``{key: value, key: {..}}`` map; raise ValueError if malformed."""
    value, rest = _flow_value(text.strip())
    if rest.strip() or not isinstance(value, dict):
        raise ValueError("not a flow map")
    return value


def _flow_value(text: str) -> tuple[object, str]:
    """Read one flow value from the front of *text*; return it and the rest."""
    if not text.startswith("{"):
        end = len(text)
        for stop in (",", "}"):
            found = text.find(stop)
            if found != -1:
                end = min(end, found)
        return _scalar(text[:end]), text[end:]
    result: dict[str, object] = {}
    rest = text[1:].lstrip()
    while not rest.startswith("}"):
        key, sep, rest = rest.partition(":")
        if not sep:
            raise ValueError("flow map entry without a colon")
        item, rest = _flow_value(rest.lstrip())
        result[str(_scalar(key))] = item
        rest = rest.lstrip()
        if rest.startswith(","):
            rest = rest[1:].lstrip()
        elif not rest.startswith("}"):
            raise ValueError("unterminated flow map")
    return result, rest[1:]


def parse_orchestration_block(text: str) -> dict[str, object] | None:
    """Return the raw ``orchestration`` mapping from profile *text*, or ``None``.

    Reads only the top-level ``orchestration:`` key: an inline flow map, or an
    indented block of ``key: value`` lines (values may be inline flow maps).
    Raises ``ValueError`` on a shape this reader does not handle.
    """
    return parse_block(text, _BLOCK_KEY)


def parse_block(text: str, block_key: str) -> dict[str, object] | None:
    """Return the settings under one top-level key of the profile.

    It reads any top-level block of plain nested mappings, such as the
    ``enforcement`` toggles, the way :func:`parse_orchestration_block` reads its
    own.

    Args:
        text: The profile's content.
        block_key: The top-level key.

    Returns:
        The mapping, empty for a block set to null, or ``None`` when the block is
        absent.

    Raises:
        ValueError: The block holds a list, a bad indent or another shape this reader
            does not handle.

    Example:
        >>> parse_block("enforcement:\\n  sprints: true\\n", "enforcement")
        {'sprints': True}
    """
    lines = text.splitlines()
    start = None
    inline = ""
    for index, line in enumerate(lines):
        match = re.match(rf"^{re.escape(block_key)}\s*:(.*)$", line)
        if match:
            start = index
            inline = _strip_comment(match.group(1)).strip()
            break
    if start is None:
        return None
    if inline:
        if inline in {"null", "~"}:
            return {}
        return _flow_map(inline)
    root: dict[str, object] = {}
    stack: list[tuple[int, dict[str, object]]] = [(-1, root)]
    for raw in lines[start + 1 :]:
        content = _strip_comment(raw).rstrip()
        if not content.strip():
            continue
        indent = len(content) - len(content.lstrip(" "))
        if indent == 0:
            break
        entry = content.strip()
        if entry.startswith("- ") or ":" not in entry:
            raise ValueError(f"unsupported line in orchestration block: {entry!r}")
        key, _, value = entry.partition(":")
        while stack and stack[-1][0] >= indent:
            stack.pop()
        if not stack:
            raise ValueError("bad indentation in orchestration block")
        parent = stack[-1][1]
        name = str(_scalar(key))
        value = value.strip()
        if not value:
            child: dict[str, object] = {}
            parent[name] = child
            stack.append((indent, child))
        elif value.startswith("{"):
            parent[name] = _flow_map(value)
        else:
            parent[name] = _scalar(value)
    return root


def _percent(value: object, default: object) -> object:
    if value is None:
        return None
    if isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 100:
        return value
    return default


def _count_or_none(raw: dict[str, object], key: str, default: object) -> object:
    """Return ``raw[key]`` when it is null or a whole number above zero."""
    value = raw.get(key, default)
    if value is None or (
        isinstance(value, int) and not isinstance(value, bool) and value >= 1
    ):
        return value
    return default


def _merge(raw: dict[str, object]) -> dict[str, Any]:
    """Merge *raw* onto :data:`DEFAULTS`, keeping a default for each bad value."""
    merged = copy.deepcopy(DEFAULTS)
    for key in (
        "orchestrator",
        "blender",
        "interactive_planning",
        "auto_skill_building",
        "refine_prompts",
        "notify_setup",
    ):
        if isinstance(raw.get(key), bool):
            merged[key] = raw[key]
    for key in ("max_parallel_agents", "max_agent_depth"):
        merged[key] = _count_or_none(raw, key, merged[key])
    for key, floor in _COUNT_FLOORS.items():
        count = raw.get(key)
        if isinstance(count, int) and not isinstance(count, bool) and count >= floor:
            merged[key] = count
    if raw.get("trace_exporter") in _TRACE_EXPORTERS:
        merged["trace_exporter"] = raw["trace_exporter"]
    routing = raw.get("routing")
    if isinstance(routing, dict):
        if routing.get("strategy") in _STRATEGIES:
            merged["routing"]["strategy"] = routing["strategy"]
        if routing.get("escalation") in _ESCALATIONS:
            merged["routing"]["escalation"] = routing["escalation"]
        merged["routing"]["failure_streak"] = _count_or_none(
            routing, "failure_streak", merged["routing"]["failure_streak"]
        )
        tiers = routing.get("tiers")
        if isinstance(tiers, dict):
            for tier in merged["routing"]["tiers"]:
                value = tiers.get(tier)
                if isinstance(value, str) and value.strip():
                    merged["routing"]["tiers"][tier] = value.strip()
        cost = routing.get("relative_cost")
        if isinstance(cost, dict):
            for tier in merged["routing"]["relative_cost"]:
                value = cost.get(tier)
                if (
                    isinstance(value, int | float)
                    and not isinstance(value, bool)
                    and value > 0
                ):
                    merged["routing"]["relative_cost"][tier] = value
    limits = raw.get("limits")
    if isinstance(limits, dict):
        for key in _PERCENT_KEYS:
            if key not in limits:
                continue
            if limits[key] is False and key in USAGE_WINDOW_KEYS.values():
                merged["limits"][key] = False
            else:
                merged["limits"][key] = _percent(limits[key], merged["limits"][key])
    return merged


def load_settings(path: Path | None = None) -> OrchestrationSettings:
    """Load the orchestration settings; never raises.

    A missing, oversized or unreadable profile gives the defaults with
    ``profile_found=False``. A profile whose block this reader cannot parse
    gives the defaults with ``profile_found=True``.

    Args:
        path: The profile to read; None means the default one.

    Returns:
        Settings with every key present.
    """
    target = path if path is not None else profile_path()
    try:
        if target.stat().st_size > _MAX_PROFILE_BYTES:
            return OrchestrationSettings(copy.deepcopy(DEFAULTS), False)
        text = target.read_text(encoding="utf-8-sig")
    except (OSError, ValueError):
        return OrchestrationSettings(copy.deepcopy(DEFAULTS), False)
    try:
        raw = parse_orchestration_block(text)
    except (ValueError, IndexError):
        raw = None
    return OrchestrationSettings(_merge(raw or {}), True)


def enforcement_flag(name: str, path: Path | None = None) -> bool:
    """Return the profile's ``enforcement.<name>`` toggle; never raises.

    Every ``enforcement`` toggle ships off, so a missing or unreadable profile,
    a missing key, or a value that is not a boolean reads as ``False``.
    """
    return profile_block("enforcement", path).get(name) is True


def profile_block(block_key: str, path: Path | None = None) -> dict[str, object]:
    """Return one top-level block of the profile file. Never raises.

    A missing, oversized or unreadable profile, a missing block, or a shape
    this reader does not handle gives an empty mapping.

    Args:
        block_key: The top-level key.
        path: The profile file; None means the user's own.

    Returns:
        The block as the profile has it, without defaults. It is empty when the profile
        or the block is missing or cannot be read.
    """
    target = path if path is not None else profile_path()
    try:
        if target.stat().st_size > _MAX_PROFILE_BYTES:
            return {}
        raw = parse_block(target.read_text(encoding="utf-8-sig"), block_key)
    except (OSError, ValueError, IndexError):
        return {}
    return raw or {}


#: Defaults of the whole-number settings hooks read from other profile blocks,
#: equal to the profile schema's. A ``None`` default means the setting can be
#: turned off with null.
BLOCK_DEFAULTS: Final[dict[str, dict[str, Any]]] = {
    "context": {
        "advisory_limit": 2,
        "advisory_tool_calls": 18,
        "advisory_output_bytes": 20_000,
        "unknown_window_tokens": {"save_state": 120_000, "compact": 250_000},
        "session_end_min_stops": 3,
        "open_items_shown": 5,
    },
    "memory": {
        "index_max_lines": 200,
        "consolidate_after_sessions": None,
        "review_notice_days": 7,
    },
}


def _merge_counts(raw: object, defaults: dict[str, Any]) -> dict[str, Any]:
    """Return *defaults* with each valid whole number above zero from *raw*."""
    given = raw if isinstance(raw, dict) else {}
    merged: dict[str, Any] = {}
    for key, default in defaults.items():
        value = given.get(key)
        if isinstance(default, dict):
            merged[key] = _merge_counts(value, default)
        elif isinstance(value, int) and not isinstance(value, bool) and value >= 1:
            merged[key] = value
        else:
            merged[key] = default
    return merged


def block_settings(block_key: str, path: Path | None = None) -> dict[str, Any]:
    """Return the :data:`BLOCK_DEFAULTS` settings of *block_key*; never raises.

    The profile's values are merged onto the defaults; a missing profile, or a
    value that is not a whole number above zero, gives the default.
    """
    return _merge_counts(profile_block(block_key, path), BLOCK_DEFAULTS[block_key])


#: The working-directory name in force when the profile names none.
DEFAULT_WORKSPACE_NAME: Final[str] = ".apothem"


def workspace_dir(project: Path, path: Path | None = None) -> Path:
    """Return the working folder that the profile's ``workspace`` block names.

    ``workspace.directory_name`` (default ``.apothem``) sits under the project,
    or under the user's home when ``workspace.scope`` is ``user-home``.
    ``apothem routing`` and the learning loop read the same folder. A name with
    a separator in it counts as the default. Never raises.

    Args:
        project: The project's root.
        path: The profile file; None means the user's own.

    Returns:
        The folder's path, which may not exist yet.
    """
    block = profile_block("workspace", path)
    raw = block.get("directory_name")
    name = raw.strip() if isinstance(raw, str) else ""
    if not name or name in {".", ".."} or any(char in name for char in "/\\:"):
        name = DEFAULT_WORKSPACE_NAME
    base = Path.home() if block.get("scope") == "user-home" else project
    return base / name


def _pause_text(settings: OrchestrationSettings) -> str:
    """Return the usage pause's part of the setup notice."""
    points = settings.usage_points()
    if not points:
        return "usage pause off"
    percents = {percent for percent, _key in points.values()}
    if len(points) == len(USAGE_WINDOW_KEYS) and len(percents) == 1:
        return f"pause at {percents.pop()}% usage"
    return "pause at " + " / ".join(
        f"{percent}% {USAGE_WINDOW_LABELS[window]}"
        for window, (percent, _key) in points.items()
    )


def setup_notice(settings: OrchestrationSettings) -> str:
    """Return the one-line session-start notice, or ``""`` when it is off.

    Silent when ``notify_setup`` is false. With no profile yet the notice
    names the defaults in force and the command that creates a profile, so a
    fresh install still tells the user how the session is set up.

    Args:
        settings: The settings :func:`load_settings` returned.

    Returns:
        One line of text, or ``""``.
    """
    values = settings.values
    if not values.get("notify_setup"):
        return ""

    def on_off(key: str) -> str:
        return "on" if values.get(key) else "off"

    cap = values.get("max_parallel_agents")
    routing = values["routing"]
    compact = settings.limit("compact_at_percent")
    parts = [
        f"orchestrator {on_off('orchestrator')}",
        f"blender {on_off('blender')} ({routing['strategy']}, {routing['escalation']})",
        f"parallel agents {'up to ' + str(cap) if isinstance(cap, int) else 'no cap'}",
        f"compact advice at {compact}%"
        if compact is not None
        else "compact advice off",
        _pause_text(settings),
    ]
    if not settings.profile_found:
        return (
            "Apothem setup (defaults, no profile yet): " + ", ".join(parts) + ". "
            "Create a profile with 'apothem profile init', then change a value "
            "with 'apothem profile set orchestration.<key> <value>'."
        )
    return (
        "Apothem setup: " + ", ".join(parts) + ". Change it with "
        "'apothem profile set orchestration.<key> <value>'."
    )
