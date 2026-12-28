"""Single source of truth for the supported hook-event vocabulary.

Both ``hooks/dispatch.py`` and ``hooks/emit_hook_context.py`` import
their event-vocabulary sets from this module. Future event additions
land here only; both consumers re-derive at import time.

Three sets and one helper are exposed:

* ``SUPPORTED_EVENTS`` — the whitelist of every hook event the
  dispatcher accepts. Adding an event here makes it routable; removing
  it forces a ``ValueError`` on dispatch attempt. Events listed here
  that are not yet wired in a harness settings file are accepted for
  forward compatibility — the dispatcher routes them the moment a
  settings entry materializes.

* ``HOOK_SPECIFIC_OUTPUT_EVENTS`` — the subset of ``SUPPORTED_EVENTS``
  whose envelope schema accepts the ``hookSpecificOutput`` shape.
  Events outside this subset (currently ``PreCompact``, ``PostCompact``
  and ``Notification``) fail strict schema validation on that shape and
  must use the top-level ``systemMessage`` field instead. Claude Code
  takes no ``hookSpecificOutput`` from a ``Notification`` hook and
  discards its ``systemMessage``, so the top-level field is the
  harmless shape there.

* ``CONTINUING_CONTEXT_EVENTS`` — the subset of
  ``HOOK_SPECIFIC_OUTPUT_EVENTS`` whose ``additionalContext`` keeps the
  conversation going (Claude Code's ``Stop``: the model takes another
  turn on the text). A hook *failure* on these events is reported in the
  top-level ``systemMessage`` instead, so a crashing hook never makes the
  model act on an error message; :func:`failure_envelope` applies that
  rule for every Python failure writer.

* ``failure_envelope`` — the helper that builds the failure envelope for
  an event, choosing ``hookSpecificOutput.additionalContext`` or the
  top-level ``systemMessage`` by the rules above.
"""

from __future__ import annotations

from typing import Final

SUPPORTED_EVENTS: Final[frozenset[str]] = frozenset(
    {
        "SessionStart",
        "PreCompact",
        "PostCompact",
        "Stop",
        "PreToolUse",
        "PostToolUse",
        "PostToolUseFailure",
        "UserPromptSubmit",
        "Notification",
    }
)

HOOK_SPECIFIC_OUTPUT_EVENTS: Final[frozenset[str]] = frozenset(
    {
        "SessionStart",
        "Stop",
        "PreToolUse",
        "PostToolUse",
        "PostToolUseFailure",
        "UserPromptSubmit",
    }
)

CONTINUING_CONTEXT_EVENTS: Final[frozenset[str]] = frozenset({"Stop"})


def failure_envelope(event_name: str, text: str) -> dict[str, object]:
    """Return the JSON object that reports a hook's own failure.

    The text goes in ``hookSpecificOutput.additionalContext`` where the event
    takes it. On a :data:`CONTINUING_CONTEXT_EVENTS` event that would continue
    the conversation, so there, and on every other event, it goes in
    ``systemMessage``.

    Args:
        event_name: The event that failed, in Claude Code's spelling.
        text: What went wrong.

    Returns:
        The JSON object to print.
    """
    if (
        event_name in HOOK_SPECIFIC_OUTPUT_EVENTS
        and event_name not in CONTINUING_CONTEXT_EVENTS
    ):
        return {
            "hookSpecificOutput": {
                "hookEventName": event_name,
                "additionalContext": text,
            }
        }
    return {"systemMessage": text}
