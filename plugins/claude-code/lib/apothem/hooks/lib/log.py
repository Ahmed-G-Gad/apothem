"""Shared logger factory for the Apothem hook scripts.

Purpose: a single source of truth for how hook modules acquire a logger.
``hooks/emit_hook_context.py`` and ``hooks/session_start_bootstrap.py`` both
call ``get_logger(__name__)``, so the call sites stay uniform and a future
change to hook diagnostics lands in this one file.

Why it does not use the standard ``logging`` package. The PreToolUse hooks run
before every Write, Edit and Bash call, and importing ``logging`` (which pulls in
``traceback``, ``inspect`` and ``dataclasses``) cost about a quarter of each
call's latency for three diagnostic lines. Nothing in the hook runtime attaches
a handler, so ``logging`` only ever did what its last-resort handler does: write
a warning's message to stderr and drop a debug message. This writer does exactly
that with the standard library's ``sys`` alone.

Sibling files in hooks/lib/: events.py (event-name single source of
truth), resolve_root.py (project-root resolver), bootstrap.sh (the
plugin's entry stub that execs the Python hook scripts this logger
serves), find-python.sh + find-python.ps1 (interpreter locators).

Note on module name: this file is `log.py` rather than `logging.py`
because ``hooks/lib/`` is inserted at ``sys.path[0]`` by the
dispatcher; a sibling named ``logging.py`` would shadow the stdlib
``logging`` module on first ``import logging`` and break every
caller.
"""

from __future__ import annotations

import contextlib
import sys


class HookLogger:
    """A minimal logger: warnings go to stderr, debug messages are dropped.

    The two methods take the ``logging`` calling convention (a ``%`` format
    string plus its arguments), so the call sites read as they did.
    """

    def __init__(self, name: str) -> None:
        self.name = name

    def warning(self, message: str, *args: object) -> None:
        """Write one line to stderr.

        Args:
            message: The text, with ``%`` placeholders when *args* are given.
            *args: The values for the placeholders.
        """
        try:
            text = message % args if args else message
        except (TypeError, ValueError):
            text = f"{message} {args!r}"
        # A closed or detached stderr must not turn a diagnostic into a crash.
        with contextlib.suppress(OSError, ValueError, AttributeError):
            sys.stderr.write(text + "\n")

    def debug(self, message: str, *args: object) -> None:
        """Drop the message, as ``logging`` does without a configuration.

        Args:
            message: Not used.
            *args: Not used.
        """


def get_logger(name: str) -> HookLogger:
    """Return a logger named ``name``, typically the caller's ``__name__``."""
    return HookLogger(name)
