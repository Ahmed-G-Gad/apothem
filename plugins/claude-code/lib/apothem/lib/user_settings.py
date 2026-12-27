"""Settings an install adds to a tool's own user settings file.

Some tools credit themselves on commits and pull requests unless a setting in
the user's own settings file turns that off, and read the setting nowhere else.
This table names each one. :mod:`apothem.harnesses._shared.user_setting` adds
it where the user has not set it, and takes it out again.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from apothem.lib.propagation import user_home
from apothem.lib.tool_presence import expand_path


@dataclass(frozen=True)
class UserSetting:
    """One top-level key of a tool's user settings file, and the value to give it."""

    #: The tool's name, for messages.
    tool: str
    #: The setting's name.
    key: str
    #: The value an install writes.
    value: bool
    #: The settings file, starting with a token :func:`expand_path` knows.
    path: str
    #: The file on Windows, when the tool keeps it elsewhere there.
    windows_path: str | None = None
    #: Write only when the file's folder exists. For a folder whose presence
    #: tells Apothem the tool is installed (``harness-presence.yaml``), so an
    #: install never makes that evidence itself.
    needs_folder: bool = False

    def file(self, *, windows: bool | None = None) -> Path:
        """Return the settings file on this machine; it need not exist.

        Args:
            windows: Answer for Windows or not; by default, for this machine.

        Returns:
            The file's path.
        """
        on_windows = sys.platform == "win32" if windows is None else windows
        raw = self.windows_path if on_windows and self.windows_path else self.path
        env: Mapping[str, str] = os.environ
        return expand_path(raw, home=user_home(), env=env)


#: The setting of each harness that needs one, by package key.
USER_SETTINGS: Final[dict[str, UserSetting]] = {
    # https://www.codebuddy.ai/docs/cli/settings, retrieved 2026-12-22.
    "codebuddy": UserSetting(
        tool="CodeBuddy",
        key="includeCoAuthoredBy",
        value=False,
        path="~/.codebuddy/settings.json",
    ),
    # https://docs.devin.ai/cli/reference/configuration/config-file, retrieved
    # 2026-12-25: a user-only key; a project config cannot hold it.
    "windsurf": UserSetting(
        tool="Devin",
        key="attribution",
        value=False,
        path="~/.config/devin/config.json",
        windows_path="%APPDATA%/devin/config.json",
        needs_folder=True,
    ),
}


#: The files above, relative to the home, for the real-home guard. The Windows
#: one is where ``%APPDATA%`` points by default.
HOME_PATHS: Final[tuple[str, ...]] = (
    "~/.codebuddy/settings.json",
    "~/.config/devin/config.json",
    "~/AppData/Roaming/devin/config.json",
)

__all__ = ["HOME_PATHS", "USER_SETTINGS", "UserSetting"]
