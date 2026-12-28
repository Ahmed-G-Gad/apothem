"""What an install would do to each target of a manifest entry, without writing.

Each function mirrors the ``apply_*`` function of its mode in
:mod:`install_driver_apply` and says whether the target would be created,
updated or left unchanged. The dry run
(:func:`install_driver_planvalidation._dry_run_results`) builds its results
from these; a merge into a file the user owns is previewed by
:func:`install_driver_merge._operator_owned_preview` instead.
"""

from __future__ import annotations

import contextlib
import json
from collections.abc import Callable
from pathlib import Path
from typing import Final

from apothem.lib.propagation import (
    InstallEntry,
)

from .install_driver_agent_emitters import AGENT_EMITTERS, AgentEmitter
from .install_driver_apply import RULE_RENDERERS, _cohort_members
from .install_driver_converters import (
    _gemini_command_text,
    _native_markdown_command_text,
)
from .install_driver_jsonmerge import in_own_newlines
from .install_driver_merge import (
    _merged_json_text,
    render_content_tokens,
)
from .install_driver_preview import aggregate_dir_outcome as _aggregate_dir_outcome
from .install_driver_preview import (
    prospective_file_outcome as _prospective_file_outcome,
)
from .install_driver_shared import (
    emission_name,
)
from .install_driver_skill_emission import (
    _command_skill_files,
)
from .install_driver_treeops import (
    SkillFolderGuard,
    _directory_contents_equal,
    _generated_directory_matches,
    preview_native_skills,
)
from .install_driver_types import (
    IgnoreFn,
    MaterializationOutcome,
    _is_excluded_path,
)

#: Per-file directory modes whose native target keeps the source basename and
#: whose body is a pure (source_path -> text) conversion. ``gemini_commands``
#: is excluded — it renames to a ``.toml`` target and is handled inline — and
#: so is every agent mode, which :data:`AGENT_EMITTERS` describes.
_NATIVE_FILE_CONVERTERS: Final[dict[str, Callable[[Path], str]]] = {
    "markdown_commands": _native_markdown_command_text,
    **RULE_RENDERERS,
}


def _prospective_merge_tree_outcomes(
    *,
    src: Path,
    dst: Path,
    ignore: IgnoreFn,
    exclude: list[str],
    harness_root: Path | None,
    project_root: Path | None,
    render_tokens: bool = True,
) -> list[MaterializationOutcome]:
    """Classify each child of a ``merge_tree_entries`` entry without writing.

    Mirrors the merge-tree apply: excluded and ignored children are skipped, a
    child directory compares by contents, and a child file compares by its
    token-rendered bytes (its own bytes, for a user-level target).
    """
    outcomes: list[MaterializationOutcome] = []
    for source_path in sorted(src.iterdir()):
        if _is_excluded_path(source_path, exclude):
            continue
        if source_path.name in ignore(str(src), [source_path.name]):
            continue
        target = dst / source_path.name
        if source_path.is_dir():
            if _directory_contents_equal(source_path, target, ignore):
                outcomes.append("unchanged")
            else:
                outcomes.append("updated" if target.exists() else "created")
        elif source_path.is_file():
            data = source_path.read_bytes()
            if render_tokens and b"${" in data:
                with contextlib.suppress(UnicodeDecodeError):
                    data = render_content_tokens(
                        data.decode("utf-8"),
                        harness_root=harness_root,
                        project_root=project_root,
                    ).encode("utf-8")
            outcomes.append(_prospective_file_outcome(target, data))
    return outcomes


def _prospective_agent_outcome(
    emitter: AgentEmitter, source_path: Path, *, dst: Path
) -> MaterializationOutcome:
    """Classify one agent source against the file its emission would write."""
    outcome = _prospective_file_outcome(
        dst / emitter.target_name(source_path),
        emitter.renderer(source_path).encode("utf-8"),
    )
    # A stale ``.md`` from a prior layout is removed before the renamed target
    # is written, so its presence makes the child a change even when the
    # rendered target already matches.
    if (
        outcome == "unchanged"
        and emitter.remove_stale_markdown
        and (dst / source_path.name).exists()
    ):
        outcome = "updated"
    return outcome


def _prospective_markdown_child_outcome(
    mode: str,
    source_path: Path,
    *,
    dst: Path,
    root: Path,
    harness_name: str,
    guard: SkillFolderGuard | None = None,
) -> MaterializationOutcome | None:
    """Classify one markdown source child of a per-file directory mode.

    Returns ``None`` for a mode with no per-file conversion, which contributes
    no child outcome. A *guard* that objects to a command-skill folder keeps it
    out of the changes: the install would leave that folder alone.
    """
    if mode == "command_skills":
        skill_dir = dst / source_path.stem
        files = _command_skill_files(
            source_path, harness_name=harness_name, install_root=root
        )
        matches = _generated_directory_matches(skill_dir, files)
        if matches or (guard is not None and guard(skill_dir, matches) is not None):
            return "unchanged"
        return "updated" if skill_dir.exists() else "created"
    emitter = AGENT_EMITTERS.get(mode)
    if emitter is not None:
        return _prospective_agent_outcome(emitter, source_path, dst=dst)
    if mode == "gemini_commands":
        return _prospective_file_outcome(
            dst / f"{source_path.stem}.toml",
            _gemini_command_text(source_path).encode("utf-8"),
        )
    converter = _NATIVE_FILE_CONVERTERS.get(mode)
    if converter is None:
        return None
    return _prospective_file_outcome(
        dst / source_path.name, converter(source_path).encode("utf-8")
    )


def _prospective_child_outcomes(
    entry: InstallEntry,
    *,
    src: Path,
    dst: Path,
    ignore: IgnoreFn,
    exclude: list[str],
    root: Path,
    harness_root: Path | None,
    project_root: Path | None,
    harness_name: str,
    skip: frozenset[str] = frozenset(),
    guard: SkillFolderGuard | None = None,
) -> list[MaterializationOutcome]:
    """Classify each child of a per-file directory mode without writing.

    Each branch mirrors the matching ``apply_*`` function in
    :mod:`install_driver_apply` — the same source enumeration, the same
    cohort-doc exclusion, the same native-text conversion — so the no-write
    classification tracks what the real install would decide. *skip* names
    the commands the install leaves out (see :func:`names_left_out`), and
    *guard* the user-level skill folders the install would leave alone.
    """
    emission = emission_name(entry, harness_name)
    if entry.mode == "native_skills":
        return preview_native_skills(
            src=src,
            dst=dst,
            ignore=ignore,
            exclude=exclude,
            harness_name=emission,
            guard=guard,
        )
    if entry.mode == "merge_tree_entries":
        return _prospective_merge_tree_outcomes(
            src=src,
            dst=dst,
            ignore=ignore,
            exclude=exclude,
            harness_root=harness_root,
            project_root=project_root,
            render_tokens=not entry.user_level,
        )
    outcomes: list[MaterializationOutcome] = []
    emitter = AGENT_EMITTERS.get(entry.mode)
    members = _cohort_members(
        src, emitter.exclude if emitter is not None else frozenset()
    )
    for source_path in members:
        if source_path.stem in skip:
            continue
        outcome = _prospective_markdown_child_outcome(
            entry.mode,
            source_path,
            dst=dst,
            root=root,
            harness_name=emission,
            guard=guard,
        )
        if outcome is not None:
            outcomes.append(outcome)
    return outcomes


def _prospective_entry_outcome(
    entry: InstallEntry,
    *,
    target: Path,
    src: Path,
    ignore: IgnoreFn,
    exclude: list[str],
    root: Path,
    harness_root: Path | None,
    project_root: Path | None,
    harness_name: str,
    skip: frozenset[str] = frozenset(),
    guard: SkillFolderGuard | None = None,
) -> MaterializationOutcome:
    """Classify an Apothem-owned ``write_text`` or any tree entry, no writes.

    Operator-owned ``write_text`` / ``sentinel_merge`` entries route through
    :func:`_operator_owned_preview` instead (it also yields the unified diff);
    this covers the Apothem-owned ``write_text`` direct copy and every directory
    mode. The plan validator guarantees each source exists.
    """
    if entry.mode == "write_text":
        content = render_content_tokens(
            src.read_text(encoding="utf-8"),
            harness_root=harness_root,
            project_root=project_root,
        )
        output = content.encode("utf-8")
        if target.suffix.lower() == ".json" and target.exists():
            with contextlib.suppress(json.JSONDecodeError, OSError):
                merged = _merged_json_text(target, content, prefer_existing=True)
                output = in_own_newlines(target, merged)
        return _prospective_file_outcome(target, output)
    if entry.mode == "replace_tree":
        if target.exists() and _directory_contents_equal(src, target, ignore):
            return "unchanged"
        return "updated" if target.exists() else "created"
    return _aggregate_dir_outcome(
        _prospective_child_outcomes(
            entry,
            src=src,
            dst=target,
            ignore=ignore,
            exclude=exclude,
            root=root,
            harness_root=harness_root,
            project_root=project_root,
            harness_name=harness_name,
            skip=skip,
            guard=guard,
        ),
        target_dir=target,
    )
