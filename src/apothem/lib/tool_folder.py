"""Checks shared by the lookups of a folder an environment variable can move.

:mod:`apothem.lib.claude_config_dir` and :mod:`apothem.lib.hermes_home` use them:
a relative value names a different folder from each current folder, and a value
that names the home, a folder above it or a whole drive would mix an install
into files no tool folder holds. This module only finds the problem and words
it; the adapters decide what to do with it.
"""

from __future__ import annotations

import contextlib
import os
from pathlib import Path


def absolute_folder(value: str) -> Path:
    """Return *value* as an absolute path, against the current folder; no link followed."""
    return Path(os.path.abspath(value))  # noqa: PTH100  # lexical, no link followed


def relative_folder_note(variable: str, value: str) -> str | None:
    """Return the warning for a relative *value* of *variable*, else ``None``.

    A Windows path without a drive or without a root (``C:tools``) counts as
    relative too: it depends on the current drive or folder.

    Args:
        variable: The environment variable, for the text.
        value: Its value, with ``~`` and variables already expanded.

    Returns:
        One or two sentences that say what the value means here and how to fix it, or
        ``None``.
    """
    if Path(value).is_absolute():
        return None
    return (
        f"{variable} is a relative path ({value}), so it names a different "
        f"folder from each folder you run a command in; here it is "
        f"{absolute_folder(value)}. Set {variable} to a full path."
    )


def same_folder(left: Path, right: Path) -> bool:
    """Return True when *left* and *right* name one folder, links included.

    Args:
        left: One folder.
        right: The other.

    Returns:
        False also when either path cannot be read and their texts differ.
    """
    if os.path.normcase(str(left)) == os.path.normcase(str(right)):
        return True
    try:
        return left.samefile(right)
    except OSError:
        return False


def whole_folder_problem(variable: str, folder: Path, home: Path) -> str | None:
    """Say why *folder*, which *variable* gives, is too wide to install into.

    That is the home folder itself, a folder above it, or the root of a drive
    or file system, by path or through a link. ``None`` for any other folder.

    Args:
        variable: The environment variable, for the text.
        folder: The folder its value gives.
        home: The user's home folder.

    Returns:
        A clause naming *variable*, *folder* and what it is, or ``None``.
    """
    above = "the folder that holds your home folder, or one above it"
    named = [(home, "your home folder"), *((p, above) for p in home.parents)]
    drive = "the root of a drive or file system"
    named.insert(0, (Path(folder.anchor), drive))
    with contextlib.suppress(OSError, RuntimeError):  # a link loop leads nowhere
        named.insert(1, (Path(folder.resolve().anchor), drive))
    for wide, what in named:
        if same_folder(folder, wide):
            return f"{variable} gives {folder}, which is {what}"
    return None
