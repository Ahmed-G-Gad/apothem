"""Install dispatch and the run_install orchestration entrypoint."""

from __future__ import annotations

import contextlib
from collections.abc import Callable, Iterable
from dataclasses import replace
from pathlib import Path
from typing import Any

from apothem.lib import atomic_io, home_write_guard, install_ledger
from apothem.lib.data_home import resolve_install_data_home
from apothem.lib.error_text import error_text
from apothem.lib.install_ledger import LedgerRecord
from apothem.lib.propagation import (
    HarnessRules,
    InstallEntry,
)

from .install_driver_agent_apply import apply_agent_emitter
from .install_driver_agent_emitters import AGENT_EMITTERS
from .install_driver_apply import (
    HARNESS_EMISSION_APPLIERS,
    apply_command_skills,
    apply_gemini_commands,
    apply_markdown_commands,
    apply_merge_tree_entries,
    apply_replace_tree,
    apply_write_text,
)
from .install_driver_backup import (
    _install_lock_path,
    backup_ledger_targets,
)
from .install_driver_blocks import stray_begin_install_warnings
from .install_driver_folders import ensure_directory
from .install_driver_hookfile import HOOK_FILE_MODE, apply_native_hooks
from .install_driver_merge import (
    apply_sentinel_merge,
)
from .install_driver_pathsafety import (
    _allowed_write_root,
    _root_for,
)
from .install_driver_planvalidation import (
    _dry_run_results,
    _preserved_paths,
    _projected_profile_body,
    _validate_install_plan,
    make_ignore,
)
from .install_driver_replaced import ReplacedFiles
from .install_driver_retire import retire_earlier_names
from .install_driver_shared import UserLevelGate, _protected_targets, entry_scope
from .install_driver_sweep import kept_link_warnings, sweep_stale
from .install_driver_types import (
    AuthorizeFn,
    IgnoreFn,
    MaterializationError,
    MaterializationOutcome,
    MaterializationResult,
    MaterializationRun,
    _result,
    backup_session,
    entry_exclude,
    names_left_out,
    recording_writes,
)
from .install_driver_undo import _compensating_rollback, unlisted_added


def capability_projection_results(harness_name: str) -> list[MaterializationResult]:
    """Return registry capability warnings for unsupported projection cells.

    Args:
        harness_name: The harness's package name.

    Returns:
        One warning per capability the harness does not support; empty for a harness the
        registry does not list.
    """
    from apothem.lib.harness_registry import get_harness_entry

    try:
        entry = get_harness_entry(harness_name)
    except KeyError:
        return []
    results: list[MaterializationResult] = []
    for capability in sorted(entry.capability_status):
        status = entry.capability_status[capability]
        if status not in {"unsupported", "discovery-pending"}:
            continue
        rationale = entry.unsupported_rationale.get(
            capability,
            f"{capability} is not installed for {entry.public_id}.",
        )
        results.append(
            MaterializationResult(
                outcome="warning",
                operation="capability_projection",
                path=entry.capabilities_path,
                message=rationale,
                detail={"capability": capability, "status": status},
            )
        )
    return results


def _dispatch_install_entry(
    entry: InstallEntry,
    ignore: IgnoreFn,
    rules: HarnessRules,
    *,
    harness_root: Path | None,
    project_root: Path | None,
    harness_name: str,
    authorize: AuthorizeFn | None = None,
    profile_body: str | None = None,
) -> list[MaterializationResult]:
    """Apply one validated install entry and return structured results."""
    if entry.mode == "write_text":
        return apply_write_text(
            entry,
            harness_root=harness_root,
            project_root=project_root,
            harness_name=harness_name,
            authorize=authorize,
        )
    if entry.mode == HOOK_FILE_MODE:
        return apply_native_hooks(
            entry,
            harness_root=harness_root,
            project_root=project_root,
            harness_name=harness_name,
        )
    if entry.mode == "sentinel_merge":
        return apply_sentinel_merge(
            entry,
            harness_root=harness_root,
            project_root=project_root,
            harness_name=harness_name,
            authorize=authorize,
            profile_body=profile_body,
        )
    if entry.mode == "replace_tree":
        return apply_replace_tree(
            entry,
            ignore,
            harness_root=harness_root,
            project_root=project_root,
            harness_name=harness_name,
        )
    if entry.mode == "merge_tree_entries":
        return apply_merge_tree_entries(
            entry,
            ignore,
            entry_exclude(entry, rules, harness_name),
            harness_root=harness_root,
            project_root=project_root,
            harness_name=harness_name,
        )
    if entry.mode == "command_skills":
        return apply_command_skills(
            entry,
            harness_root=harness_root,
            project_root=project_root,
            harness_name=harness_name,
            skip=names_left_out(entry, rules, harness_name),
        )
    emitter = AGENT_EMITTERS.get(entry.mode)
    if emitter is not None:
        return apply_agent_emitter(
            emitter,
            entry,
            harness_root=harness_root,
            project_root=project_root,
            harness_name=harness_name,
        )
    if entry.mode == "gemini_commands":
        return apply_gemini_commands(
            entry,
            harness_root=harness_root,
            project_root=project_root,
            harness_name=harness_name,
            exclude=names_left_out(entry, rules, harness_name),
        )
    if entry.mode == "markdown_commands":
        return apply_markdown_commands(
            entry,
            harness_root=harness_root,
            project_root=project_root,
            harness_name=harness_name,
            exclude=names_left_out(entry, rules, harness_name),
        )
    applier = HARNESS_EMISSION_APPLIERS.get(entry.mode)
    if applier is not None:
        return applier(
            entry,
            ignore=ignore,
            exclude=entry_exclude(entry, rules, harness_name),
            harness_root=harness_root,
            project_root=project_root,
            harness_name=harness_name,
        )
    raise ValueError(
        f"unknown install entry mode '{entry.mode}' for source '{entry.source}'"
    )


def _materialize_data_surfaces(
    harness_name: str,
    root: Path,
    *,
    profile: dict[str, Any] | None = None,
    project_scope: bool = True,
) -> list[MaterializationResult]:
    """Materialize the shared memory, contexts, and learning data surfaces.

    Every target sharing *root* resolves to the SAME Apothem-owned working
    directory (``<base>/.apothem/``, where *base* is derived from the profile's
    ``workspace`` block) — seeded with an empty memory store, an empty contexts
    store, and an empty learning store so the surfaces exist as concrete
    artifacts after install. The seed is idempotent and non-destructive: an
    operator's accumulated records, fragments, and captured learning signals are
    never overwritten, so a re-install — or a second harness installing into the
    same base — preserves them and reports ``unchanged``. Because the home is
    shared, a write under one target is visible to every other target sharing
    the base.

    Seeding the learning surface captures nothing — it only creates the empty
    store. Continuous-learning capture stays default-off: it activates only
    when the operator sets ``enforcement.learning_loop`` and is gated at
    :func:`apothem.lib.learning.capture`.

    Args:
        harness_name: The harness identifier whose install pass triggered the
            materialization. Retained for the result message only — the home is
            shared, not keyed by this identifier.
        root: The install root (harness root or project root) the shared
            working directory is anchored to under project-local scope.
        profile: The install profile dict carrying the ``workspace`` block, or
            ``None`` for the non-interactive path (project-local ``.apothem``).
        project_scope: ``True`` when *root* is a project root. The home's
            ``plans`` child is created only when the home sits in that project:
            a user-scope install (*root* is a harness configuration folder) or
            the ``user-home`` workspace scope gets the data stores without a
            plans folder, because plans live only in a project.

    Returns:
        One materialization result per data surface (memory, contexts,
        learning). An OS-level failure is reported as a ``warning`` result
        rather than aborting the surrounding install pass.
    """
    from apothem.lib.contexts import ContextStore
    from apothem.lib.learning import LearningStore
    from apothem.lib.memory import MemoryStore

    home_spec = resolve_install_data_home(root, profile=profile)
    preexisting = home_spec.root.exists()
    outcome: MaterializationOutcome = "unchanged" if preexisting else "created"
    in_project = project_scope and home_spec.root.parent == root
    try:
        home = home_spec.ensure(plans=in_project)
        memory_path = MemoryStore(home).ensure_initialized()
        contexts_path = ContextStore(home).ensure_initialized()
        learning_path = LearningStore(home).ensure_initialized()
    except home_write_guard.RealHomeWriteError:
        raise
    except OSError as exc:
        return [
            _result(
                "warning",
                "data_surface",
                home_spec.root,
                f"could not create the memory, contexts and learning stores: {error_text(exc)}",
            )
        ]
    # Each result carries the resolved home so the install ledger record can
    # replay it: uninstall and rollback reverse the stores where they were
    # written, not where the profile says they would be today.
    detail = {"data_home": str(home_spec.root)}
    return [
        _result(
            outcome,
            "data_surface",
            memory_path,
            "memory store ready",
            detail=detail,
        ),
        _result(
            outcome,
            "data_surface",
            contexts_path,
            "contexts store ready",
            detail=detail,
        ),
        _result(
            outcome,
            "data_surface",
            learning_path,
            "learning store ready",
            detail=detail,
        ),
    ]


def raise_on_error(
    harness_name: str,
    results: Iterable[MaterializationResult],
    *,
    dry_run: bool = False,
) -> None:
    """Stop the install when one of *results* is an error.

    Raises:
        MaterializationError: With *results* as its run and the first error's
            message.
    """
    listed = tuple(results)
    failed = next((item for item in listed if item.outcome == "error"), None)
    if failed is not None:
        raise MaterializationError(
            f"install stopped: {failed.message}",
            MaterializationRun(harness=harness_name, dry_run=dry_run, results=listed),
        )


@backup_session()
def run_install(
    harness_name: str,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    dry_run: bool = False,
    authorize: AuthorizeFn | None = None,
    profile: dict[str, Any] | None = None,
    before_writes: Callable[[], object] | None = None,
    opening_writes: Callable[[], Iterable[MaterializationResult]] | None = None,
    closing_writes: Callable[[], Iterable[MaterializationResult]] | None = None,
) -> MaterializationRun:
    """Propagate *harness_name*'s convention surface to its install root.

    User-scope callers pass ``harness_root`` (created if absent); project-scope
    callers pass ``project_root`` (assumed to exist). The manifest's
    stale-sweep entries are removed first, then what an earlier install wrote
    at a path this release does not write (a name the harness uses for its own
    feature, a member of a manifest ``retired`` entry, or a member this release
    no longer ships; see
    :func:`~.install_driver_retire.retire_earlier_names`), then each install
    entry is applied in declaration order. Destructive replacements are reversible: existing
    targets are copied to ``~/.apothem/backups/`` before replacement or
    stale-sweep deletion.

    When *profile* is supplied, its projected managed block is folded into every
    ``sentinel_merge`` instruction anchor (alongside the template governance),
    so the shared profile reaches the harness's instruction surface.

    When *authorize* is supplied, every non-additive overwrite of an
    operator-owned target is gated through it: returning ``False`` skips that
    write and leaves the operator's file untouched. ``None`` (the default) is
    the non-interactive path — operator content is merge-preserved and backed
    up, never silently lost.

    *before_writes*, when given, is called once the plan passed validation,
    under the install lock and before the first write (not on a dry run); an
    exception from it stops the install with nothing written. An install
    moves its record to the spelling it writes under there, so an install
    that is refused changes nothing.

    *opening_writes*, when given, makes the caller's own writes, such as a
    native config, before the manifest's. They are part of the pass: an error
    they return or raise, or a later one, undoes them too. Their results follow
    the capability notes. On a dry run it is called too and must only preview.

    *closing_writes*, when given, writes the managed-block files the manifest
    does not list (Claude Code's ``CLAUDE.md``, the profile document) once
    every entry is applied. It is part of the pass: an error it returns or
    raises undoes the whole pass. Its results come last. On a dry run it is
    called too and must only preview.

    The harness's ledger is opened for writing before the first write, so an
    install that could not be recorded stops with nothing written.

    A project root that is the account home is refused before anything is
    written while a pytest test runs (see
    :func:`apothem.lib.home_write_guard.refuse_project_root_at_home`).

    Returns:
        The run with every result; for a dry run, what the install would do.

    Raises:
        MaterializationError: When validation finds an error, before anything is
            written, or when a write fails, after the writes were undone. Its
            ``run`` lists a write as made only when the undo left it in place.
        OSError: When the system refuses the ledger, before anything is written.
    """
    from apothem.harnesses._shared import install_driver

    if project_root is not None and not dry_run:
        home_write_guard.refuse_project_root_at_home(project_root, operation="install")
    rules = install_driver.load_rules(harness_name)
    profile_body = _projected_profile_body(harness_name, profile, harness_root)
    root = _root_for(harness_root, project_root)
    results = capability_projection_results(harness_name)
    errors = _validate_install_plan(
        rules,
        root=root,
        harness_root=harness_root,
        project_root=project_root,
    )
    if errors:
        run = MaterializationRun(
            harness=harness_name,
            dry_run=dry_run,
            results=(*results, *errors),
        )
        first_error = errors[0]
        raise MaterializationError(
            f"install check failed: {first_error.message}",
            run,
        )
    if dry_run:
        opened = tuple(opening_writes()) if opening_writes is not None else ()
        raise_on_error(harness_name, (*results, *opened), dry_run=True)
        preview = _dry_run_results(
            rules,
            root=root,
            harness_root=harness_root,
            project_root=project_root,
            harness_name=harness_name,
            profile_body=profile_body,
            profile=profile,
        )
        closing = tuple(closing_writes()) if closing_writes is not None else ()
        raise_on_error(harness_name, closing, dry_run=True)
        return MaterializationRun(
            harness=harness_name,
            dry_run=True,
            results=(
                *results,
                *opened,
                *preview,
                *stray_begin_install_warnings([*results, *preview], dry_run=True),
                *closing,
            ),
        )
    if harness_root is not None:
        home_write_guard.refuse_real_home_write(harness_root, operation="install into")
    ignore = make_ignore(rules.exclude, rules.per_directory_filters)
    write_root = _allowed_write_root(harness_root, project_root)
    replaced = ReplacedFiles()
    closing = ()
    user_level = UserLevelGate.build(
        rules,
        harness_name=harness_name,
        root=root,
        harness_root=harness_root,
        project_root=project_root,
    )

    # Transactional pass: serialize concurrent installs into the same
    # (harness, root) behind one advisory lock (a different root keys a different
    # lock and is not blocked), and on a mid-pass failure restore every target
    # written so far from its just-captured backup before re-raising — a partial
    # install never leaves a half-materialized tree. The lock is released on
    # success and on exception (context-manager exit).
    with (
        atomic_io.advisory_lock(_install_lock_path(harness_name, root)),
        recording_writes() as pending,  # the writes *results* does not list yet
    ):
        install_ledger.require_writable(harness_name)
        if harness_root is not None:
            not_made = ensure_directory(harness_root, operation="harness_root")
            raise_on_error(harness_name, () if not_made is None else (not_made,))
        if before_writes is not None:
            before_writes()
            pending.clear()
        try:
            if opening_writes is not None:
                results.extend(opening_writes())
                raise_on_error(harness_name, results)
                pending.clear()
            results.extend(
                sweep_stale(
                    rules.stale_sweep,
                    root,
                    harness_name=harness_name,
                    allowed_root=write_root,
                    preserve=_preserved_paths(root),
                    protect=_protected_targets(
                        rules, harness_root=harness_root, project_root=project_root
                    ),
                )
            )
            results.extend(
                retire_earlier_names(
                    rules,
                    harness_name=harness_name,
                    harness_root=harness_root,
                    project_root=project_root,
                )
            )
            pending.clear()
            for entry in rules.install:
                with entry_scope(entry, harness_root, project_root):
                    entry_results = install_driver._dispatch_install_entry(
                        entry,
                        ignore,
                        rules,
                        harness_root=harness_root,
                        project_root=project_root,
                        harness_name=harness_name,
                        authorize=authorize,
                        profile_body=profile_body,
                    )
                entry_results = replaced.noted(entry, entry_results)
                results.extend(entry_results)
                if any(item.outcome == "error" for item in entry_results):
                    raise_on_error(harness_name, results)
                pending.clear()
            if closing_writes is not None:
                closing = tuple(closing_writes())
                raise_on_error(harness_name, (*results, *closing))
                pending.clear()
            results.extend(
                _materialize_data_surfaces(
                    harness_name,
                    root,
                    profile=profile,
                    project_scope=harness_root is None,
                )
            )
        except BaseException as exc:
            undone = unlisted_added([*results, *closing], pending)
            left = _compensating_rollback(
                undone, allowed_root=write_root, user_level=user_level
            )
            with contextlib.suppress(Exception):
                install_ledger.append_record(
                    LedgerRecord.create(
                        harness=harness_name,
                        root=root,
                        kind="rollback",
                        targets=backup_ledger_targets(undone),
                    )
                )
            if isinstance(exc, MaterializationError):
                # The run then lists as written only what is still on disk.
                kept = [item for item in exc.run.results if not item.changed]
                exc.run = replace(exc.run, results=(*kept, *left))
            raise
    return MaterializationRun(
        harness=harness_name,
        dry_run=False,
        results=(
            *results,
            *kept_link_warnings(results),
            *stray_begin_install_warnings(results),
            *closing,
        ),
    )
