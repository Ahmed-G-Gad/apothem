"""The DeepSeek Harness folders: ``$DSH_HOME`` and ``$DSH_AGENTS_HOME``.

DeepSeek Harness keeps its global ``AGENTS.md``, its own skills folder and its
home-level ``cordis.patch.yml`` in one folder, ``$DSH_HOME`` (default
``<home>/.dsh``). It reads the second global ``AGENTS.md`` and the shared skills
folder from the shared agents root, ``$DSH_AGENTS_HOME`` (default
``<home>/.agents``). The adapter writes into the first and checks the second, so
both resolve here.

Each value is taken the way the vendor's ``@deepseek-ai/dsh-home-paths`` package
takes it: a value that is empty or only whitespace counts as unset; a leading
``~``, ``~/`` or ``~\\`` is expanded against the user home, while a named-user
form such as ``~alice/x`` is kept as written; and the result is made absolute
against the current folder and normalized without following links.
"""

from __future__ import annotations

import os
from pathlib import Path

#: The environment variable that moves the DeepSeek Harness home.
DSH_HOME_ENV = "DSH_HOME"

#: The environment variable that moves the shared agents root.
DSH_AGENTS_HOME_ENV = "DSH_AGENTS_HOME"


def _expand(value: str, home: Path) -> str:
    """Expand a bare ``~`` or a ``~/`` / ``~\\`` prefix against *home*."""
    if value == "~":
        return str(home)
    if value.startswith(("~/", "~\\")):
        return str(home / value[2:])
    return value


def _resolve(env_name: str, default: Path, home: Path) -> Path:
    """Return the folder *env_name* names, or *default* when it is unset."""
    configured = os.environ.get(env_name)
    if configured is None or not configured.strip():
        return Path(os.path.abspath(default))  # noqa: PTH100  # lexical, like Node's path.resolve
    return Path(os.path.abspath(_expand(configured, home)))  # noqa: PTH100


def dsh_home(home: Path) -> Path:
    """Return the DeepSeek Harness home for a user whose home folder is *home*."""
    return _resolve(DSH_HOME_ENV, home / ".dsh", home)


def dsh_agents_home(home: Path) -> Path:
    """Return the shared agents root DeepSeek Harness reads for *home*."""
    return _resolve(DSH_AGENTS_HOME_ENV, home / ".agents", home)
