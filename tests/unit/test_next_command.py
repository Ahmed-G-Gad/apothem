"""The commands a message prints run as they are typed."""

from __future__ import annotations

import shlex
from functools import partial
from pathlib import Path

import click
import pytest

from apothem.cli import main
from apothem.lib import next_command
from apothem.lib.next_command import (
    ANY_UNINSTALL,
    ANY_UPDATE,
    fill_commands,
    inline_command,
)
from apothem.lib.shell_quote import shell_quoted


@pytest.mark.parametrize("action", ["install", "update", "uninstall", "verify"])
def test_each_command_parses(
    action: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        next_command, "shell_quoted", partial(shell_quoted, windows=False)
    )
    folder = tmp_path / "a folder"
    command = inline_command(
        action,
        harness="grok-build",
        project=folder,
        profile=None if action == "uninstall" else folder / "p.yaml",
    )

    program, name, *args = shlex.split(command)

    assert program == "apothem"
    parsed = main.get_command(click.Context(main), name)
    assert parsed is not None
    assert parsed.make_context(name, [*args]).params["harness"] == "grok-build"
    assert args[args.index("--project") + 1] == str(folder)


def test_fill_puts_the_profile_in_the_update_only() -> None:
    text = f"run {ANY_UPDATE}, then {ANY_UNINSTALL} again"

    assert fill_commands(text, harness="codex", profile=Path("p.yaml")) == (
        f"run {inline_command('update', harness='codex', profile=Path('p.yaml'))}, "
        "then apothem uninstall --harness codex again"
    )


def test_a_path_the_quotes_cannot_carry_is_named_in_words(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(next_command, "shell_quoted", lambda _text: None)

    assert inline_command("update", harness="zed", project=Path("it's")) == (
        "apothem update --harness zed with --project set to it's"
    )


def test_text_without_a_command_is_unchanged() -> None:
    assert fill_commands("nothing to run", harness="codex") == "nothing to run"
