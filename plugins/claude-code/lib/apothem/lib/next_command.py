"""Build the ``apothem`` commands a message tells the reader to run.

A printed command has to run as it is typed: ``apothem update`` without
``--harness`` is a usage error, and a project-scope harness also needs
``--project``. A module that does not know the harness writes one of the
``ANY_*`` commands, whose ``<name>`` the reader fills in. The CLI, which knows
the harness, the folder and the profile of the run, replaces them with the
whole command (:func:`fill_commands`).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Final

from apothem.lib.shell_quote import shell_quoted

__all__ = [
    "ANY_UNINSTALL",
    "ANY_UPDATE",
    "command_parts",
    "fill_commands",
    "inline_command",
]

#: What stands for the harness in a command written where it is not known.
_ANY_HARNESS: Final[str] = "--harness <name>"

#: The update of a harness the message cannot name.
ANY_UPDATE: Final[str] = f"apothem update {_ANY_HARNESS}"
#: The uninstall of a harness the message cannot name.
ANY_UNINSTALL: Final[str] = f"apothem uninstall {_ANY_HARNESS}"

_FILLABLE_RE: Final[re.Pattern[str]] = re.compile(
    rf"apothem (?P<action>update|uninstall) {re.escape(_ANY_HARNESS)}"
)


def command_parts(
    action: str,
    *,
    harness: str | None = None,
    project: Path | None = None,
    profile: Path | None = None,
) -> tuple[str, str]:
    """Return an ``apothem`` command and the words for what it cannot carry.

    Each path is quoted for the shell
    (:func:`~apothem.lib.shell_quote.shell_quoted`). One those quotes cannot
    carry is left out of the command and named in the words.

    Args:
        action: The Apothem command (``update``).
        harness: The harness to name; None for a command that takes none.
        project: The project folder; None for a user-scope harness.
        profile: The profile file; None when the default one applies.

    Returns:
        The command, and ``""`` or words such as ``--project set to /a'b``.

    Example:
        >>> command_parts("update", harness="codex")
        ('apothem update --harness codex', '')
    """
    command = f"apothem {action}"
    if harness is not None:
        command += f" --harness {harness}"
    in_words: list[str] = []
    for option, path in (("--project", project), ("--profile", profile)):
        if path is None:
            continue
        quoted = shell_quoted(str(path))
        if quoted is None:
            in_words.append(f"{option} set to {path}")
        else:
            command += f" {option} {quoted}"
    return command, " and ".join(in_words)


def inline_command(
    action: str,
    *,
    harness: str | None = None,
    project: Path | None = None,
    profile: Path | None = None,
) -> str:
    """Return the command of :func:`command_parts` for use inside a sentence.

    Args:
        action: The subcommand to name, such as ``update``.
        harness: The tool to name in it, or ``None``.
        project: The project folder to name in it, or ``None``.
        profile: The profile file to name in it, or ``None``.

    Returns:
        The command, followed by ``with`` and the words when there are any.
    """
    command, words = command_parts(
        action, harness=harness, project=project, profile=profile
    )
    return f"{command} with {words}" if words else command


def fill_commands(
    text: str,
    *,
    harness: str,
    project: Path | None = None,
    profile: Path | None = None,
) -> str:
    """Return *text* with each ``ANY_*`` command replaced by the whole one.

    Args:
        text: A message that may hold ``ANY_*`` commands.
        harness: The harness id each command gets.
        project: The project folder each command gets. The default adds none.
        profile: The profile file an update gets; ``uninstall`` takes no profile. The
            default adds none.

    Returns:
        The text; unchanged when it holds no such command.

    Example:
        >>> fill_commands("run apothem update --harness <name>", harness="codex")
        'run apothem update --harness codex'
    """

    def whole(match: re.Match[str]) -> str:
        action = match.group("action")
        return inline_command(
            action,
            harness=harness,
            project=project,
            profile=profile if action == "update" else None,
        )

    return _FILLABLE_RE.sub(whole, text)
