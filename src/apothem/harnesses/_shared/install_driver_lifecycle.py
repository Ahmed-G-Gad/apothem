"""Uninstall and the pure build_plan entrypoint.

The checks of an install (verify, detect, fidelity) are in
:mod:`install_driver_verify` and are re-exported here.
"""

from __future__ import annotations

import contextlib
import functools
from collections.abc import Callable
from pathlib import Path

from apothem.lib import home_write_guard
from apothem.lib import install_ledger as install_ledger
from apothem.lib.error_text import error_text
from apothem.lib.install_ledger import LedgerRecord
from apothem.lib.propagation import (
    HarnessRules,
    InstallEntry,
    resolve_target,
)

from .install_driver_backup import refuse_bookkeeping_in_real_home
from .install_driver_datahome import (
    _data_home_for,
    _remove_data_home,
)
from .install_driver_expected import expected_lookup
from .install_driver_hookfile import (
    HOOK_FILE_MODE,
    release_native_hooks,
)
from .install_driver_keys import made_dirs, one_install
from .install_driver_layout import _load_rules
from .install_driver_merge import render_content_tokens
from .install_driver_outcome import (
    last_uninstall_finished,
    left_before_a_stop,
    left_behind,
    left_unfinished,
    record_before_refusal,
    record_uninstall,
)
from .install_driver_pathsafety import (
    _allowed_write_root,
    _root_for,
)
from .install_driver_planvalidation import (
    _generated_targets_for_entry,
)
from .install_driver_removal import (
    _remove_unlisted_anchors,
    _surgical_remove_from_target,
)
from .install_driver_retention import apply_retention
from .install_driver_retire import remove_unshipped
from .install_driver_shared import UserLevelGate, locked_for_harness
from .install_driver_treeops import remove_created_dirs
from .install_driver_types import (
    MaterializationError,
    MaterializationResult,
    MaterializationRun,
    _path_text,
    backup_session,
    resolve_source,
    skills_sharing_command_target,
)
from .install_driver_verify import FidelityResult as FidelityResult
from .install_driver_verify import _profile_anchor_targets as _profile_anchor_targets
from .install_driver_verify import check_fidelity as check_fidelity
from .install_driver_verify import detect_install as detect_install
from .install_driver_verify import fidelity_is_faithful as fidelity_is_faithful
from .install_driver_verify import verify_install as verify_install
from .install_driver_written import remove_written


def _rendered_template_text(
    entry: InstallEntry,
    *,
    harness_root: Path | None,
    project_root: Path | None,
) -> str:
    """Return the rendered Apothem template text for a ``write_text`` entry.

    Reads the manifest source and substitutes ``${HARNESS_ROOT}`` /
    ``${PROJECT_ROOT}`` tokens exactly as the install pass did, so the
    surgical uninstall can recognize Apothem's on-disk contribution
    byte-for-byte. Returns ``""`` when the source is absent (nothing for the
    structured stripper to match — operator content is then preserved).
    """
    src = resolve_source(entry.source)
    if not src.is_file():
        return ""
    try:
        raw = src.read_text(encoding="utf-8")
    except OSError:  # pragma: no cover - defensive
        return ""
    return render_content_tokens(
        raw, harness_root=harness_root, project_root=project_root
    )


@locked_for_harness
@backup_session()
def run_uninstall(
    harness_name: str,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    prior_results: tuple[MaterializationResult, ...] = (),
) -> list[MaterializationResult]:
    """Remove Apothem-generated targets declared for *harness_name*.

    ``write_text`` / ``sentinel_merge`` operator-owned targets are cleaned
    surgically: only Apothem's contribution is stripped (the managed block of
    a Markdown anchor; Apothem's keys / hook handlers in JSON and YAML), the
    operator's prose and keys survive, and a file left with Apothem-only
    content is deleted. The file is backed up first, never to a ``.bak``
    sibling. Directory surfaces are cleaned child by child, each only as far
    as the install record shows Apothem wrote it (see :func:`remove_written`):
    a file goes only while it has the recorded SHA-256, so one the operator
    added or changed stays, with a warning.

    The pass is ledger-driven: the latest install record for this harness+root
    is the source of truth for which single-file targets were actually written,
    so manifest drift after install cannot strand or over-remove them (a target
    added to the manifest later is untouched; a recorded target removed from the
    manifest is still cleaned). Tree/discovery surfaces are enumerated from the
    manifest's install and ``retired`` entries and the source, plus what an
    earlier release wrote for a member that no longer ships (see
    :func:`~.install_driver_retire.remove_unshipped`); a child the record
    does not list stays. A record
    written before file digests existed, or no record at all (a pre-ledger
    install), proves nothing about the files, so those children stay too (see
    :func:`remove_written` for when that leaves the uninstall unfinished). The
    shared data home (memory / contexts / learning) is backed up and removed
    only when last-referenced, at the home the latest install recorded (see
    :func:`_data_home_for`). The directories the installs since the last
    uninstall created are removed once empty. This harness's records under
    another spelling of the root's folder are this install too (see
    :func:`one_install`): what they list goes, and they end.

    A ``kind="uninstall"`` record is appended only when
    no removal errored and nothing Apothem wrote stays behind a link;
    otherwise, and when the pass raises, an ``uninstall-incomplete`` record is
    appended instead (see :func:`record_uninstall`): the install stays
    active, so verify, status, rollback and a second uninstall keep operating
    against it. A pass stopped by an error or Ctrl-C appends that record
    even when it had changed nothing (a refusal, below, does not). A
    native-config uninstall stopped at its settings-file step, before this
    pass, appends one only when the step before it changed or backed up a
    file, and one whose first step reports an error appends one in any case
    (see :func:`~.wrapper_factories.make_native_config_uninstall`); the
    install stays active either way. Either record references every backup
    the uninstall took, including those in *prior_results*: removals the
    caller made just before this pass, such as a native config stripped of
    Apothem's keys. An error in *prior_results* also makes the uninstall
    unfinished. An ordinary error that stops the pass is raised as a
    :class:`MaterializationError`, with the error as its cause, whose ``run``
    holds *prior_results*, this pass's results and what its removals kept
    (see :func:`~.install_driver_outcome.left_before_a_stop`): the CLI then
    reports what the caller's steps and this pass did before it stopped, a
    file behind a link that a step before it found included.

    A refusal of the real-home guard (see :mod:`apothem.lib.home_write_guard`)
    is raised as it is: it changed nothing in the protected folder. When the
    pass, or the caller just before it, had already removed files elsewhere,
    an ``uninstall-incomplete`` record is appended first, so their backups
    stay referenced; a refusal before any removal records nothing, and a
    failure to write that record does not replace the refusal (see
    :func:`~.install_driver_outcome.record_before_refusal`). A project root
    that is the account home is refused before the pass starts, and so is a
    backup root or ledger in a protected folder.

    Returns:
        One result per removal, then a warning for each path the uninstall kept.
        Path-escape, backup and write failures are among the results, so callers
        can report them instead of an unconditional success.

    Raises:
        MaterializationError: When an ordinary error stops the pass.
        RealHomeWriteError: When a test would change the real home.
    """
    if project_root is not None:
        home_write_guard.refuse_project_root_at_home(
            project_root, operation="uninstall"
        )
    refuse_bookkeeping_in_real_home(harness_name, operation="uninstall")
    root = _root_for(harness_root, project_root)
    root_floor = _allowed_write_root(harness_root, project_root)
    active: list[LedgerRecord] = []
    record: LedgerRecord | None = None
    results: list[MaterializationResult] = []
    # The records this pass builds, each kept before it is appended, so the
    # fallback below never contradicts one that landed (see record_uninstall).
    own: list[LedgerRecord] = []
    record_pass = functools.partial(record_uninstall, harness_name, root, own=own)
    try:
        active, same = one_install(harness_name, root)
        record = active[-1] if active else None
        _remove_installed(
            harness_name,
            record,
            active,
            results,
            harness_root=harness_root,
            project_root=project_root,
            same=same,
            already=frozenset(result.path for result in prior_results),
        )
        # The warnings are built before the record, so a failure here leaves
        # the uninstall recorded as unfinished, as the CLI then reports it.
        kept = left_behind(results, active, floor=root_floor, prior=prior_results)
        finished = not left_unfinished([*prior_results, *results])
        kept += record_pass(
            record, [*prior_results, *results], finished=finished, same=same
        )
        if finished:
            # Housekeeping after the final record: any failure here leaves
            # older backup sets for the next pass or ``backups prune``, and the
            # finished uninstall stands, as its record says.
            with contextlib.suppress(Exception):
                apply_retention(harness_name)
    except home_write_guard.RealHomeWriteError:
        # A refusal during a test: recorded only for what was already removed.
        record_before_refusal(record_pass, record, [*prior_results, *results])
        raise
    except BaseException as exc:
        results += record_pass(record, [*prior_results, *results], finished=False)
        if not isinstance(exc, Exception):
            raise
        # Hand the caller what this pass, and the caller's steps before it,
        # removed or found before it stopped, so the CLI can report the
        # uninstall as partial instead of a bare failure.
        kept_now = left_before_a_stop(results, prior=prior_results)
        done = (*prior_results, *results, *kept_now)
        run = MaterializationRun(harness_name, False, done)
        raise MaterializationError(
            f"uninstall stopped: {error_text(exc)}", run
        ) from exc
    return [*results, *kept]


def _remove_retired(
    rules: HarnessRules,
    remove: Callable[[Path], MaterializationResult | None],
    handled: set[str],
    results: list[MaterializationResult],
    *,
    roots: tuple[Path | None, Path | None],
) -> None:
    """Remove what the retired entries name, adding to *results* and *handled*.

    A retired entry is no longer installed, but an earlier release wrote it and
    an install since then may not have run: the record decides what of it goes,
    as for the install entries.
    """
    harness_root, project_root = roots
    for entry in rules.retired:
        for target in _generated_targets_for_entry(
            entry,
            harness_root=harness_root,
            project_root=project_root,
            exclude=rules.exclude,
        ):
            if _path_text(target) in handled:
                continue
            removal = remove(target)
            if removal is not None:
                results.append(removal)
            handled.add(_path_text(target))


def _remove_installed(
    harness_name: str,
    record: LedgerRecord | None,
    active: list[LedgerRecord],
    results: list[MaterializationResult],
    *,
    harness_root: Path | None,
    project_root: Path | None,
    same: tuple[str, ...] = (),
    already: frozenset[str] = frozenset(),
) -> None:
    """Remove what *record* shows this install wrote, appending to *results*.

    *results* is the caller's list, so the removals made before an exception
    are still recorded. A path in *already* (one the caller removed or
    reported before this pass) is not handled again.
    """
    rules = _load_rules(harness_name)
    root = _root_for(harness_root, project_root)
    allowed_root = _allowed_write_root(harness_root, project_root)
    # Ledger-driven: the latest install record is the source of truth for what
    # this harness+root actually wrote. ``recorded_paths`` is None when no record
    # exists (legacy / pre-ledger install) — fall back to removing every manifest
    # target. With a record, a single-file manifest target is removed only if it
    # was recorded, so an entry added to the manifest after install is not touched.
    recorded_targets = (
        {target.path: target for target in record.targets} if record is not None else {}
    )
    recorded_paths: set[str] | None = (
        set(recorded_targets) if record is not None else None
    )
    handled: set[str] = set(already)
    remove = functools.partial(
        remove_written,
        recorded=recorded_targets if record is not None else None,
        installs_ended=record is None and last_uninstall_finished(harness_name, root),
        install_root=root,
        harness_name=harness_name,
        expected=expected_lookup(
            rules,
            harness_name=harness_name,
            harness_root=harness_root,
            project_root=project_root,
            strict=record is None,
        ),
    )
    gate = UserLevelGate.build(
        rules,
        harness_name=harness_name,
        root=root,
        harness_root=harness_root,
        project_root=project_root,
        same_install=same,
    )
    if record is not None:
        blocked = gate.ledger_blocked(target.path for target in record.targets)
        if blocked is not None:
            results.append(blocked)
            return

    for entry in rules.install:
        if entry.user_level:
            # Record-driven and shared: a target another install still lists is
            # kept; the rest is removed within the home (see UserLevelGate).
            gate.release(entry, record, remove, results=results)
            continue
        if entry.mode in {"write_text", "sentinel_merge", HOOK_FILE_MODE}:
            target = resolve_target(
                entry.target,
                harness_root=harness_root,
                project_root=project_root,
            )
            if recorded_paths is not None and _path_text(target) not in recorded_paths:
                continue
            if entry.mode == HOOK_FILE_MODE:
                removed = release_native_hooks(
                    entry,
                    harness_root=harness_root,
                    project_root=project_root,
                    harness_name=harness_name,
                )
                if removed is not None:
                    results.append(removed)
                handled.add(_path_text(target))
                continue
            template_text = _rendered_template_text(
                entry, harness_root=harness_root, project_root=project_root
            )
            removal = _surgical_remove_from_target(
                target,
                template_text,
                mode=entry.mode,
                install_root=root,
                harness_name=harness_name,
                allowed_root=allowed_root,
                recorded=recorded_targets.get(_path_text(target)),
                earlier_digests=entry.earlier_digests,
                project_scope=harness_root is None,
            )
            if removal is not None:
                results.append(removal)
            handled.add(_path_text(target))
            continue
        # Tree/discovery surfaces are reversed child-by-child against the Apothem
        # source enumeration so operator-authored siblings survive — a path list
        # cannot express that, so these stay manifest+source-driven. A name the
        # install filters out of this folder (statuslines/__init__.py) was never
        # Apothem's to write, so a file of that name is the user's and stays.
        filtered = set(
            rules.per_directory_filters.get(Path(entry.source.rstrip("/")).name, [])
        )
        if entry.mode == "command_skills":
            # A command that shares its name with a skill is left out of the
            # install (the skill is the sole writer), so it is not this entry's.
            filtered |= skills_sharing_command_target(entry, rules)
        # A name the harness uses for its own feature stays in the walk: the
        # install leaves it out, but an earlier release wrote it, and the
        # record decides what of it goes.
        for target in _generated_targets_for_entry(
            entry,
            harness_root=harness_root,
            project_root=project_root,
            exclude=rules.exclude,
        ):
            if target.name in filtered:
                continue
            removal = remove(target, allowed_root=allowed_root)
            if removal is not None:
                results.append(removal)
            handled.add(_path_text(target))

    _remove_retired(
        rules,
        functools.partial(remove, allowed_root=allowed_root),
        handled,
        results,
        roots=(harness_root, project_root),
    )
    # What an earlier release wrote for a member that no longer ships.
    results += remove_unshipped(
        [entry for entry in (*rules.install, *rules.retired) if not entry.user_level],
        functools.partial(remove, allowed_root=allowed_root),
        recorded_paths,
        handled,
        roots=(harness_root, project_root),
    )

    results.extend(
        _remove_unlisted_anchors(
            record,
            handled,
            root=root,
            harness_name=harness_name,
            allowed_root=allowed_root,
        )
    )

    # Back up and remove the shared data home (memory / contexts / learning) only
    # when this is the last harness referencing it; plans/ is always retained.
    # The home is the one the latest install recorded, so the stores are reversed
    # where they were written.
    data_home_removal = _remove_data_home(
        harness_name,
        root=root,
        home=_data_home_for(record, root=root),
        allowed_root=allowed_root,
    )
    if data_home_removal is not None:
        results.append(data_home_removal)

    # Remove the directories the installs since the last uninstall created,
    # now that their contents are gone — only the empty ones, deepest first, so
    # a directory still holding operator content or another harness's data
    # stays. The user-level folders an install that has let go of them created
    # go the same way: tidy leaves them here when the boundary is the home.
    created = {Path(path) for install in active for path in install.created_dirs}
    made = made_dirs(
        gate.bases.values(),
        {install.install_id for install in active},
        boundary=allowed_root,
    )
    results.extend(
        remove_created_dirs(
            created | made, allowed_root=allowed_root, inherited=made - created
        )
    )
    results.extend(gate.tidy(created))


def build_plan(
    harness_name: str,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
) -> list[dict[str, str]]:
    """Return *harness_name*'s propagation plan without writing anything.

    Each entry carries ``source`` (resolved on-disk path), ``target``
    (resolved against the supplied root), and ``mode``. When the relevant
    root is ``None`` the corresponding placeholder stays literal in the
    target string so the operator sees the unresolved template form instead
    of a misleading absolute path.

    Returns:
        One mapping per manifest entry, in the order they are applied.
    """
    rules = _load_rules(harness_name)
    return [
        {
            "source": str(resolve_source(entry.source)),
            "target": str(
                resolve_target(
                    entry.target,
                    harness_root=harness_root,
                    project_root=project_root,
                )
            ),
            "mode": entry.mode,
        }
        for entry in rules.install
    ]
