"""A message shows the path of a system error as the user would type it."""

from __future__ import annotations

import pytest

from apothem.cli._helpers import _refused_by_system
from apothem.cli._ledger_state import ledger_error
from apothem.lib.error_text import error_text

_PATH = r"C:\Users\me\.codex\config.toml"


@pytest.mark.parametrize(
    ("exc", "expected"),
    [
        (
            PermissionError(13, "Permission denied", _PATH),
            f"[Errno 13] Permission denied: '{_PATH}'",
        ),
        (
            PermissionError(13, "Permission denied", "/home/me/.codex"),
            "[Errno 13] Permission denied: '/home/me/.codex'",
        ),
        (OSError("no space"), "no space"),
        (ValueError(r"a\\b"), r"a\\b"),
    ],
    ids=["windows", "posix", "no-path", "another-error"],
)
def test_the_path_reads_as_typed(exc: Exception, expected: str) -> None:
    assert error_text(exc) == expected


def test_both_paths_of_a_move_read_as_typed() -> None:
    refused = PermissionError(13, "Permission denied", _PATH, None, r"D:\kept")

    # Windows puts its own error number before the text.
    assert error_text(refused).endswith(rf": '{_PATH}' -> 'D:\kept'")


def test_a_control_character_stays_escaped() -> None:
    """A file name cannot move the cursor of the terminal that prints it."""
    said = error_text(PermissionError(13, "Permission denied", "a\x1b[2Jb\n"))

    assert said == r"[Errno 13] Permission denied: 'a\x1b[2Jb\n'"


def test_the_commands_name_a_windows_path_as_typed() -> None:
    refused = PermissionError(13, "Permission denied", _PATH)

    assert _PATH in str(_refused_by_system(refused)["reason"])
    assert _PATH in str(ledger_error("codex", refused).reason)
