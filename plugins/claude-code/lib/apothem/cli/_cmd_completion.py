"""``apothem completion`` — emit a sourceable shell-completion script."""

from __future__ import annotations

import os

import click
from click.shell_completion import (
    CompletionItem,
    ShellComplete,
    add_completion_class,
    get_completion_class,
    split_arg_string,
)

from apothem.cli import main
from apothem.cli._epilogs import _EP_COMPLETION

_NATIVE_COMPLETION_SHELLS: tuple[str, ...] = ("bash", "zsh", "fish")


_COMPLETION_SHELLS: tuple[str, ...] = (*_NATIVE_COMPLETION_SHELLS, "powershell")


_COMPLETION_PROG_NAME = "apothem"


_COMPLETION_COMPLETE_VAR = "_APOTHEM_COMPLETE"


class _PowerShellComplete(ShellComplete):
    """PowerShell completion over Click's env-var protocol.

    Click ships no PowerShell completion class, so this one closes the loop
    the emitted script drives: ``Register-ArgumentCompleter`` invokes the
    program with ``%(complete_var)s=powershell_complete``, passing the whole
    command line in ``COMP_WORDS`` and the CHARACTER cursor offset in
    ``COMP_CWORD`` (unlike bash, where ``COMP_CWORD`` is a word index).
    Responses are ``type,value,help`` lines the script maps to
    ``CompletionResult`` objects.
    """

    name = "powershell"
    source_template = """\
# Apothem shell completion for PowerShell.
# Append to your PowerShell profile ($PROFILE) to enable, then restart the shell:
#   apothem completion powershell >> $PROFILE
Register-ArgumentCompleter -Native -CommandName %(prog_name)s -ScriptBlock {
    param($wordToComplete, $commandAst, $cursorPosition)
    $env:%(complete_var)s = "powershell_complete"
    $env:COMP_WORDS = $commandAst.ToString()
    $env:COMP_CWORD = $cursorPosition
    try {
        %(prog_name)s | ForEach-Object {
            $type, $value, $help = $_ -split ",", 3
            if ($value) {
                $tooltip = if ($help) { $help } else { $value }
                [System.Management.Automation.CompletionResult]::new(
                    $value, $value, 'ParameterValue', $tooltip
                )
            }
        }
    } finally {
        Remove-Item Env:%(complete_var)s
        Remove-Item Env:COMP_WORDS
        Remove-Item Env:COMP_CWORD
    }
}
"""

    def get_completion_args(self) -> tuple[list[str], str]:
        """Read the words typed so far from the script's variables.

        The script sets ``COMP_WORDS`` to the whole line and ``COMP_CWORD`` to
        the cursor's place in it. A place that is missing or not a number counts
        as the end of the line.

        Returns:
            The words after the program's name, and the word being typed. That one is
            empty when the cursor stands behind a blank, since the next word has not
            begun.
        """
        command_line = os.environ.get("COMP_WORDS", "")
        try:
            cursor = int(os.environ.get("COMP_CWORD", ""))
        except ValueError:
            cursor = len(command_line)
        text = command_line[:cursor]
        words = split_arg_string(text)
        args = words[1:] if words else []
        incomplete = ""
        if args and text and not text[-1].isspace():
            incomplete = args.pop()
        return args, incomplete

    def format_completion(self, item: CompletionItem) -> str:
        """Return one candidate as ``type,value,help``.

        Args:
            item: The candidate; without a help text the last field is empty.
        """
        # One completion per line; the script splits on the first two commas,
        # so a help text containing commas survives intact.
        return f"{item.type},{item.value},{item.help or ''}"


add_completion_class(_PowerShellComplete)


@main.command(epilog=_EP_COMPLETION)
@click.argument(
    "shell",
    type=click.Choice(_COMPLETION_SHELLS, case_sensitive=False),
)
def completion(shell: str) -> None:
    """Print a shell-completion script for SHELL to stdout.

    Supported shells: bash, zsh, fish, powershell. This command only prints the
    script; append it to your shell's completion file yourself.
    """
    target = shell.lower()
    completion_cls = get_completion_class(target)
    if completion_cls is None:  # pragma: no cover - guarded by click.Choice
        raise click.ClickException(
            f"Completion is not supported for {shell!r}. "
            f"Supported shells: {', '.join(_COMPLETION_SHELLS)}."
        )
    comp = completion_cls(main, {}, _COMPLETION_PROG_NAME, _COMPLETION_COMPLETE_VAR)
    # Every source template already ends in a newline. Click's own
    # ``<shell>_source`` instruction prints it with nl=False, so do the same:
    # a second newline left a trailing blank line in the emitted script.
    click.echo(comp.source(), nl=False)
