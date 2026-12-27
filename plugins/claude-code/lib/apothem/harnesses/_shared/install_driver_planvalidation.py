"""Propagation-plan construction, validation, dry-run classification, profile projection."""

from __future__ import annotations

import fnmatch
from pathlib import Path
from typing import Any, Final

from apothem.lib.harness_builtin_names import reserved_names
from apothem.lib.install_ledger import ledger_path
from apothem.lib.propagation import (
    HarnessRules,
    InstallEntry,
    load_manifest,
    resolve_target,
)

from .install_driver_agent_emitters import AGENT_EMITTERS
from .install_driver_apply import RULE_RENDERERS, _cohort_members
from .install_driver_folders import blocked_folder
from .install_driver_hookfile import (
    HOOK_FILE_MODE,
    preview_native_hooks,
    unsafe_command_path,
)
from .install_driver_jsonmerge import CONFIG_UNPARSEABLE_CODE
from .install_driver_merge import (
    PROFILE_DOCUMENT_RELATIVE,
    _operator_owned_preview,
)
from .install_driver_pathsafety import (
    _allowed_write_root,
    _normalized,
    _validate_target_path,
)
from .install_driver_preview import (
    DRY_RUN_MESSAGE,
    preview_data_surfaces,
)
from .install_driver_prospects import (
    _prospective_child_outcomes,
    _prospective_entry_outcome,
)
from .install_driver_shared import (
    SKILL_MODES,
    _protected_targets,
    check_resolved_target,
    entry_write_root,
)
from .install_driver_skillguard import SkillGuard, user_level_folders_ok
from .install_driver_sweep import preview_stale_sweep, stale_blocker
from .install_driver_types import (
    _INSTALL_ENTRY_MODES,
    _REFUSED_OWNERSHIP_CLASSES,
    IgnoreFn,
    MaterializationOutcome,
    MaterializationResult,
    _is_excluded_path,
    _result,
    _with_detail,
    entry_exclude,
    names_left_out,
    resolve_source,
)


def load_rules(harness_name: str) -> HarnessRules:
    """Load a harness's part of the install manifest.

    Args:
        harness_name: The adapter's folder name.

    Returns:
        The harness's rules, as the driver applies them.

    Raises:
        RuntimeError: When the manifest has no entry for *harness_name*.
    """
    manifest = load_manifest()
    if harness_name not in manifest:
        raise RuntimeError(
            f"propagation manifest is missing the '{harness_name}' harness entry"
        )
    return manifest[harness_name]


def make_ignore(exclude: list[str], per_dir_filters: dict[str, list[str]]) -> IgnoreFn:
    """Return a filter for ``shutil.copytree`` from the manifest's lists.

    The returned function strips every ``exclude`` glob from any directory
    walked by ``shutil.copytree`` and additionally strips
    ``per_dir_filters[<basename>]`` filenames from a directory whose basename
    matches a key in ``per_dir_filters``. Manifest-driven; no hardcoded
    patterns.

    Args:
        exclude: Patterns of names to leave out of every folder.
        per_dir_filters: Folder name -> file names to leave out of a folder with that
            name.

    Returns:
        A function of a folder and its names that gives the names to leave out.
    """

    def _ignore(directory: str, contents: list[str]) -> list[str]:
        excluded: list[str] = []
        for name in contents:
            if any(fnmatch.fnmatch(name, pattern) for pattern in exclude):
                excluded.append(name)
                continue
            dir_basename = Path(directory).name
            if (
                dir_basename in per_dir_filters
                and name in per_dir_filters[dir_basename]
            ):
                excluded.append(name)
        return excluded

    return _ignore


def _generated_targets_for_entry(
    entry: InstallEntry,
    *,
    harness_root: Path | None,
    project_root: Path | None,
    exclude: list[str],
) -> list[Path]:
    """Return concrete generated targets for non-single-file install modes."""
    src = resolve_source(entry.source)
    dst = resolve_target(
        entry.target,
        harness_root=harness_root,
        project_root=project_root,
    )
    if entry.mode == "replace_tree":
        return [dst]
    if not src.is_dir():
        return []
    if entry.mode in {"merge_tree_entries", "native_skills"}:
        return [
            dst / source_path.name
            for source_path in sorted(src.iterdir())
            if not _is_excluded_path(source_path, exclude)
        ]
    emitter = AGENT_EMITTERS.get(entry.mode)
    if emitter is not None:
        return [
            dst / emitter.target_name(source_path)
            for source_path in _cohort_members(src, emitter.exclude)
        ]
    if entry.mode == "command_skills":
        return [dst / source_path.stem for source_path in _cohort_members(src)]
    if entry.mode == "gemini_commands":
        return [
            dst / f"{source_path.stem}.toml" for source_path in _cohort_members(src)
        ]
    if entry.mode in {"markdown_commands", *RULE_RENDERERS}:
        return [dst / source_path.name for source_path in _cohort_members(src)]
    return []


#: Public name of :func:`_generated_targets_for_entry` for callers outside the
#: driver (the user-level report lists the folders an entry should hold).
generated_targets_for_entry = _generated_targets_for_entry


def _validate_ownership_class(
    entry: InstallEntry, target: Path
) -> MaterializationResult | None:
    """Return an error when an entry targets a refused ownership class.

    A manifest entry whose ``ownership_class`` is ``vendor-reserved`` (a
    vendor-managed path) or ``immutable`` (an append-only record) is a defect:
    the propagation driver must never write such a path.
    The guard fires before the first write.
    """
    if entry.ownership_class in _REFUSED_OWNERSHIP_CLASSES:
        return _result(
            "error",
            entry.mode,
            target,
            f"{entry.ownership_class} path is not a write target",
            source=resolve_source(entry.source),
            detail={"ownership_class": entry.ownership_class},
        )
    return None


def _validate_source(entry: InstallEntry, src: Path) -> MaterializationResult | None:
    """Return an error result when a manifest source does not match its mode."""
    if entry.mode in {"write_text", "sentinel_merge", HOOK_FILE_MODE}:
        if not src.is_file():
            return _result(
                "error",
                entry.mode,
                src,
                "manifest source must be an existing file",
                source=src,
            )
        return None
    if not src.is_dir():
        return _result(
            "error",
            entry.mode,
            src,
            "manifest source must be an existing directory",
            source=src,
        )
    return None


def _validate_install_plan(
    rules: HarnessRules,
    *,
    root: Path,
    harness_root: Path | None,
    project_root: Path | None,
) -> list[MaterializationResult]:
    """Validate all sources and targets before the first write starts."""
    errors: list[MaterializationResult] = []
    allowed_root = _allowed_write_root(harness_root, project_root)
    protect = _protected_targets(
        rules, harness_root=harness_root, project_root=project_root
    )
    for legacy in rules.stale_sweep:
        # The sweep's own check: a stale path that names a live target or is a
        # link is kept, not refused, so a real run and a dry run agree.
        blocker = stale_blocker(root / legacy, protect, allowed_root)
        if blocker is not None and blocker.outcome == "error":
            errors.append(blocker)
    for entry in rules.install:
        target = resolve_target(
            entry.target, harness_root=harness_root, project_root=project_root
        )
        if entry.mode not in _INSTALL_ENTRY_MODES:
            errors.append(
                _result(
                    "error",
                    entry.mode,
                    target,
                    "unknown install entry mode",
                    source=resolve_source(entry.source),
                )
            )
            continue
        ownership_error = _validate_ownership_class(entry, target)
        if ownership_error is not None:
            errors.append(ownership_error)
            continue
        placeholder_error = check_resolved_target(entry, target)
        if placeholder_error is not None:
            errors.append(placeholder_error)
            continue
        source_error = _validate_source(entry, resolve_source(entry.source))
        if source_error is not None:
            errors.append(source_error)
        path_error = unsafe_command_path(
            entry, harness_root=harness_root, project_root=project_root
        )
        if path_error is not None:
            errors.append(path_error)
        target_error = _validate_target_path(
            target,
            allowed_root=entry_write_root(entry, harness_root, project_root),
            operation=entry.mode,
            mutating=False,
        )
        if target_error is not None:
            errors.append(target_error)
    return errors


def _projected_profile_body(
    harness_name: str, profile: dict[str, Any] | None, root: Path | None = None
) -> str | None:
    """Return the projected managed-block body for *profile*, or None.

    *root* is the folder an install in the home writes in.

    Resolves the manifest *harness_name* to its public adapter id, applies the
    per-harness override, and renders the shared profile's managed block. None
    when no profile is supplied (the static-only install path).
    """
    if not profile:
        return None
    from apothem.lib.harness_registry import get_harness_entry
    from apothem.lib.profile import coerce_profile
    from apothem.lib.profile_projection import project

    try:
        public_id = get_harness_entry(harness_name).public_id
    except KeyError:
        public_id = harness_name.replace("_", "-")
    for_harness = coerce_profile(profile).for_harness(public_id)
    return project(for_harness, public_id, root).managed_block_body


_DRY_RUN_MESSAGE: Final[str] = DRY_RUN_MESSAGE


def user_level_entry_ok(
    entry: InstallEntry,
    rules: HarnessRules,
    *,
    root: Path,
    harness_root: Path | None,
    project_root: Path | None,
    harness_name: str,
    guard: SkillGuard | None = None,
) -> bool:
    """Tell whether a user-level entry's folders are in place and Apothem's.

    Every folder must exist, a skill folder with a ``SKILL.md``, whichever
    harness wrote it. A skill folder that differs from what would be written and
    that :class:`SkillGuard` does not accept fails, because someone else holds
    the name. An unreadable ledger skips that test.

    Args:
        entry: The manifest entry to apply.
        rules: The harness's part of the manifest.
        root: The folder the harness is installed in.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.
        harness_name: The adapter's folder name.
        guard: The guard to ask, which keeps its conflicts; None makes one.

    Returns:
        False when a folder is missing, incomplete or held by someone else.
    """
    folders = _generated_targets_for_entry(
        entry,
        harness_root=harness_root,
        project_root=project_root,
        exclude=entry_exclude(entry, rules, harness_name),
    )
    reserved = reserved_names(harness_name, entry)
    folders = [folder for folder in folders if folder.name not in reserved]
    if not user_level_folders_ok(entry, folders):
        return False
    if entry.mode not in SKILL_MODES:
        return True
    guard = SkillGuard.load() if guard is None else guard
    _prospective_child_outcomes(
        entry,
        src=resolve_source(entry.source),
        dst=resolve_target(
            entry.target, harness_root=harness_root, project_root=project_root
        ),
        ignore=make_ignore(rules.exclude, rules.per_directory_filters),
        exclude=entry_exclude(entry, rules, harness_name),
        root=root,
        harness_root=harness_root,
        project_root=project_root,
        harness_name=harness_name,
        skip=names_left_out(entry, rules, harness_name),
        guard=guard.check,
    )
    return not guard.readable or not guard.conflicts


def _dry_run_results(
    rules: HarnessRules,
    *,
    root: Path,
    harness_root: Path | None,
    project_root: Path | None,
    harness_name: str,
    profile_body: str | None,
    profile: dict[str, Any] | None = None,
) -> list[MaterializationResult]:
    """Return prospective no-write results for the validated plan.

    Each install entry is classified against its current on-disk target —
    ``created`` (target absent), ``updated`` (target present and differing), or
    ``unchanged`` (target present and already matching) — by mirroring what the
    matching ``apply_*`` function would decide, without touching the filesystem.
    A re-preview after install therefore reports the unchanged targets as no-ops
    instead of phantom writes. The plan validator has already run, so every
    entry's source exists; *profile_body* is folded into ``sentinel_merge``
    anchors so their classification matches the projected managed block. A file
    where the install needs a folder is the error the install stops with. The
    shared data stores the install seeds are previewed last, as the install
    writes them.
    """
    ignore = make_ignore(rules.exclude, rules.per_directory_filters)
    results: list[MaterializationResult] = []
    record = blocked_folder(
        ledger_path(harness_name).parent, operation="record_install"
    )
    if record is not None:
        return [record]
    preserve = _preserved_paths(root)
    protect = _protected_targets(
        rules, harness_root=harness_root, project_root=project_root
    )
    boundary = _allowed_write_root(harness_root, project_root)
    for legacy in rules.stale_sweep:
        results.extend(
            preview_stale_sweep(
                root / legacy,
                preserve=preserve,
                protect=protect,
                allowed_root=boundary,
                message=_DRY_RUN_MESSAGE,
            )
        )
    for entry in rules.install:
        target = resolve_target(
            entry.target,
            harness_root=harness_root,
            project_root=project_root,
        )
        src = resolve_source(entry.source)
        folder = target if src.is_dir() else target.parent
        blocked = blocked_folder(folder, operation=entry.mode)
        if blocked is not None:
            results.append(blocked)
            continue
        detail: dict[str, str] = {"ownership_class": entry.ownership_class}
        conflicts: list[MaterializationResult] = []
        outcome: MaterializationOutcome
        message = _DRY_RUN_MESSAGE
        operator_owned_write = entry.mode == "sentinel_merge" or (
            entry.mode == "write_text" and entry.ownership_class == "operator-owned"
        )
        if entry.mode == HOOK_FILE_MODE:
            hooks = preview_native_hooks(
                entry, harness_root=harness_root, project_root=project_root
            )
            outcome = hooks.outcome
            if hooks.diff:
                detail["diff"] = hooks.diff
            if hooks.refusal is not None:
                message = hooks.refusal.reason
                detail["code"] = CONFIG_UNPARSEABLE_CODE
                detail["fix"] = hooks.refusal.fix
        elif operator_owned_write:
            preview = _operator_owned_preview(
                entry,
                harness_root=harness_root,
                project_root=project_root,
                profile_body=profile_body,
                harness_name=harness_name,
            )
            if preview is None:
                outcome = "skipped"
            elif preview.refusal is not None:
                target, outcome = preview.target, "error"
                message = preview.refusal.reason
                detail["code"] = CONFIG_UNPARSEABLE_CODE
                detail["fix"] = preview.refusal.fix
            else:
                target, outcome = preview.target, preview.outcome
                if entry.ownership_class == "operator-owned":
                    if preview.diff:
                        detail["diff"] = preview.diff
                    if preview.gate_required:
                        detail["destructive_gate"] = "required"
        else:
            skill_guard = SkillGuard.for_entry(entry)
            outcome = _prospective_entry_outcome(
                entry,
                target=target,
                src=src,
                ignore=ignore,
                exclude=entry_exclude(entry, rules, harness_name),
                root=root,
                harness_root=harness_root,
                project_root=project_root,
                harness_name=harness_name,
                skip=names_left_out(entry, rules, harness_name),
                guard=skill_guard.check if skill_guard is not None else None,
            )
            if skill_guard is not None:
                conflicts = skill_guard.conflicts
        results.append(
            _with_detail(
                _result(outcome, entry.mode, target, message, source=src),
                detail,
            )
        )
        results.extend(conflicts)
    results.extend(preview_data_surfaces(root, profile=profile))
    return results


def _preserved_paths(root: Path) -> frozenset[Path]:
    """Return the current files a stale-sweep entry must not remove.

    The single-file-config adapters project the profile document into
    ``apothem/rules/``, a directory earlier layouts used for copied rules.
    """
    return frozenset({_normalized(root / PROFILE_DOCUMENT_RELATIVE)})
