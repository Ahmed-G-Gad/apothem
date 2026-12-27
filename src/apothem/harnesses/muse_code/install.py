"""Install logic for the muse-code harness adapter.

Muse Code walks up from the workspace root to the nearest ``.git`` folder and,
in each folder, reads the first file that exists of ``AGENTS.md``,
``CLAUDE.md``, ``.agents/AGENTS.md`` and ``.claude/CLAUDE.md``; project files
load only in a workspace the user trusts
(https://dev.meta.ai/docs/muse-code/configuration, retrieved 2026-12-21). The
install writes the Apothem managed block into ``<project>/.agents/AGENTS.md``,
so:

* a project ``AGENTS.md`` or ``CLAUDE.md`` hides that block from Muse Code. The
  install never edits those files; it reports the hiding file in an
  ``instruction_shadowing`` warning on every install and update.
* a new ``.agents/AGENTS.md`` hides ``.claude/CLAUDE.md`` from Muse Code. The
  install reports that too when ``.claude/CLAUDE.md`` holds text outside an
  Apothem block and ``.agents/AGENTS.md`` holds none, before or after the run.

The propagation contract is declared in the canonical manifest at
``src/apothem/lib/propagation-manifest.yaml`` under the ``muse_code`` key: the
user-level entries for ``~/.agents/skills/`` and ``~/.config/apothem/`` first,
then the ``sentinel_merge`` entry for ``${PROJECT_ROOT}/.agents/AGENTS.md``. The
shared driver at ``apothem.harnesses._shared.install_driver`` applies it and
backs up an existing ``.agents/AGENTS.md`` before it changes.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any

from apothem.harnesses._shared.install_driver import (
    MaterializationResult,
    MaterializationRun,
)
from apothem.harnesses._shared.install_driver_blockfiles import without_block
from apothem.harnesses._shared.install_driver_types import ADVISORY
from apothem.harnesses._shared.wrapper_factories import (
    make_project_scope_install,
    make_project_scope_plan,
)
from apothem.harnesses.muse_code.uninstall import RELATIVE_TARGET
from apothem.lib.harness_materializer import APOTHEM_BLOCK_BEGIN

# Manifest harness key for this adapter.
_HARNESS_NAME: str = "muse_code"

#: The files Muse Code checks in a folder, in its documented order; it reads
#: only the first one that exists (https://dev.meta.ai/docs/muse-code/configuration).
INSTRUCTION_FILE_ORDER: tuple[str, ...] = (
    "AGENTS.md",
    "CLAUDE.md",
    RELATIVE_TARGET.as_posix(),
    ".claude/CLAUDE.md",
)

_TARGET_NAME: str = RELATIVE_TARGET.as_posix()
_AHEAD: tuple[str, ...] = INSTRUCTION_FILE_ORDER[
    : INSTRUCTION_FILE_ORDER.index(_TARGET_NAME)
]
_BEHIND: tuple[str, ...] = INSTRUCTION_FILE_ORDER[
    INSTRUCTION_FILE_ORDER.index(_TARGET_NAME) + 1 :
]
_ORDER_TEXT: str = (
    ", ".join(INSTRUCTION_FILE_ORDER[:-1]) + " and " + INSTRUCTION_FILE_ORDER[-1]
)

_install_anchor = make_project_scope_install(
    _HARNESS_NAME,
    error_message="muse_code adapter requires --project <path>; CLI must thread it through",
)

plan = make_project_scope_plan(_HARNESS_NAME)


def _read(path: Path) -> str | None:
    """Return the text of the file at *path*, or ``None`` when it cannot be read."""
    if not path.is_file():
        return None
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def _has_operator_text(path: Path) -> bool:
    """Return True when *path* is a file with text outside the Apothem block."""
    text = _read(path)
    return text is not None and bool(without_block(path, text).strip())


def _warning(project: Path, message: str, hidden: str) -> MaterializationResult:
    """Return one ``instruction_shadowing`` warning for *project*.

    It carries :data:`ADVISORY`: the install is complete, so the CLI reports it
    as a ``Note:`` and an ``advisory`` entry, as the other install advisories.
    """
    return MaterializationResult(
        outcome="warning",
        operation="instruction_shadowing",
        path=str(project / RELATIVE_TARGET),
        message=message,
        detail={"hidden": hidden, ADVISORY: "1"},
    )


def _hidden_block_warning(project: Path) -> MaterializationResult | None:
    """Return the warning for a file Muse Code reads instead of the Apothem one.

    Returns ``None`` when the project folder holds none of the files Muse Code
    checks ahead of ``.agents/AGENTS.md``. Muse Code takes the first file that
    exists, so an empty one hides the Apothem block too.
    """
    hiding = next((name for name in _AHEAD if (project / name).is_file()), None)
    if hiding is None:
        return None
    text = _read(project / hiding)
    if text is not None and APOTHEM_BLOCK_BEGIN in text:
        remedy = (
            f"{hiding} holds an Apothem block another install wrote, which Muse "
            "Code reads in its place."
        )
    else:
        remedy = (
            f"To have Muse Code read the Apothem block, move the text of {hiding} "
            f"into {_TARGET_NAME} outside the block and delete {hiding}; other "
            f"tools that read {hiding} then miss that text."
        )
    message = (
        f"Muse Code reads only the first of {_ORDER_TEXT} that exists in a "
        f"folder, so in this project it reads {hiding} and the Apothem block in "
        f"{_TARGET_NAME} does not reach it. {remedy}"
    )
    return _warning(project, message, hiding)


def _hiding_warning(project: Path) -> MaterializationResult | None:
    """Return the warning for an operator file the new Apothem file hides.

    Returns ``None`` when no file Muse Code checks after ``.agents/AGENTS.md``
    holds text outside an Apothem block.
    """
    hidden = [name for name in _BEHIND if _has_operator_text(project / name)]
    if not hidden:
        return None
    names = " and ".join(hidden)
    message = (
        f"Muse Code reads only the first of {_ORDER_TEXT} that exists in a "
        f"folder, so it now reads the Apothem {_TARGET_NAME} instead of {names}. "
        f"To have Muse Code read the instructions in {names}, copy them into "
        f"{_TARGET_NAME} outside the Apothem managed block."
    )
    return _warning(project, message, ", ".join(hidden))


def install(
    output_path: Path,
    profile: dict[str, Any],
    *,
    project: Path | None = None,
    dry_run: bool = False,
) -> MaterializationRun:
    """Install Apothem into a project for Muse Code.

    Muse Code reads one instruction file, so the run can end with an
    ``instruction_shadowing`` warning. There is one when ``AGENTS.md`` or
    ``CLAUDE.md`` in the project hides ``.agents/AGENTS.md``. There is another
    when a new ``.agents/AGENTS.md`` hides the user's text in
    ``.claude/CLAUDE.md``. The latter is repeated on every run while the file
    holds only Apothem's block; a file that already held text of the user's
    outranked the other one before.

    Args:
        output_path: Apothem's file in the project.
        profile: The shared profile.
        project: The project folder.
        dry_run: True for a preview, which gives the same warnings.

    Returns:
        The run of the shared install, with at most one such warning last.

    Raises:
        ValueError: Without a project.
    """
    operator_anchor = project is not None and _has_operator_text(
        project / RELATIVE_TARGET
    )
    run = _install_anchor(output_path, profile, project=project, dry_run=dry_run)
    if project is None:
        return run
    warning = _hidden_block_warning(project)
    if warning is None and not operator_anchor:
        warning = _hiding_warning(project)
    if warning is None:
        return run
    return replace(run, results=(*run.results, warning))
