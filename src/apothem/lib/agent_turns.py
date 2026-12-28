"""Per-agent turn limits from the shared profile's ``agents.max_turns`` setting.

Each shipped agent states its turn limit in its ``maxTurns`` frontmatter field. The
profile's ``agents.max_turns`` maps an agent name to another limit, and an install
writes that number instead on the harnesses whose agent files have a turn field:
Claude Code, CodeBuddy and Qwen Code (``maxTurns``) and Gemini CLI
(``max_turns``). An agent the setting does not list keeps its own number, so with an
empty map every agent file is the same as without the setting.

The limits reach the renderers through a context variable set for the length of one
install pass, as the MCP grants do (:mod:`apothem.lib.claude_agent_mcp`). The plugin
tree is assembled without a profile, so there each agent keeps its own number.
"""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from typing import Any, Final

from apothem.lib.frontmatter import field_value, split_frontmatter

__all__ = [
    "agent_turn_limits",
    "profile_turn_limits",
    "turn_limit",
    "unknown_agent_problems",
    "with_turn_limit",
]

_TURNS_LINE: Final[re.Pattern[str]] = re.compile(
    r"^(?P<key>maxTurns[ \t]*:[ \t]*)\d+", re.MULTILINE
)
_LIMITS: ContextVar[Mapping[str, int] | None] = ContextVar(
    "apothem_agent_turn_limits", default=None
)


def profile_turn_limits(profile_for_harness: Mapping[str, Any]) -> dict[str, int]:
    """Return the ``agents.max_turns`` map of a profile resolved for one harness.

    Args:
        profile_for_harness: A profile :meth:`CanonicalProfile.for_harness` returned.

    Returns:
        Agent name to turn limit; empty when the profile sets none.
    """
    return dict((profile_for_harness.get("agents") or {}).get("max_turns") or {})


@contextmanager
def agent_turn_limits(limits: Mapping[str, int]) -> Iterator[None]:
    """Render agents with *limits* for the length of the block.

    Args:
        limits: Agent name to turn limit (:func:`profile_turn_limits`).

    Yields:
        Nothing; :func:`turn_limit` reads the limits while the block runs.
    """
    token = _LIMITS.set(limits)
    try:
        yield
    finally:
        _LIMITS.reset(token)


def turn_limit(source_path: Path) -> int | None:
    """Return the turn limit to write for an agent.

    Args:
        source_path: The shipped agent file; its stem is the agent's name.

    Returns:
        The profile's limit for the agent, else the file's own ``maxTurns``, else
        ``None`` when the file states no whole number.
    """
    limit = (_LIMITS.get() or {}).get(source_path.stem)
    if limit is not None:
        return limit
    own = (field_value(source_path, "maxTurns") or "").strip()
    return int(own) if own.isdigit() else None


def with_turn_limit(text: str, agent: str) -> str:
    """Return the agent file *text* with the profile's turn limit for *agent*.

    Args:
        text: The agent file's text, with a ``maxTurns`` frontmatter line.
        agent: The agent's name.

    Returns:
        *text* with only that number changed; *text* itself when the profile sets no
        limit for the agent.
    """
    limit = (_LIMITS.get() or {}).get(agent)
    split = split_frontmatter(text)
    if limit is None or split is None:
        return text
    head, body = split
    return _TURNS_LINE.sub(rf"\g<key>{limit}", head, count=1) + body


def unknown_agent_problems(agents_dir: Path, limits: Mapping[str, int]) -> list[str]:
    """Return one message per limit that names no shipped agent.

    Args:
        agents_dir: The folder of shipped agent files, one ``<agent>.md`` each.
        limits: Agent name to turn limit.

    Returns:
        The messages in agent-name order; empty when every name is known.
    """
    return [
        f"agents.max_turns names unknown agent '{agent}'; ignored"
        for agent in sorted(limits)
        if not (agents_dir / f"{agent}.md").is_file()
    ]
