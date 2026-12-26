"""What an install left on disk: whether it is there, whole and faithful to a profile.

Three read-only questions about one root. :func:`verify_install` asks whether
everything the install wrote is present and valid, :func:`detect_install`
whether Apothem installed there at all, and :func:`check_fidelity` whether the
files that carry the profile still carry the one given. The writes are in
:mod:`install_driver_materialize`, the removals in
:mod:`install_driver_lifecycle`.
"""

from __future__ import annotations

import functools
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from apothem.lib import install_ledger
from apothem.lib.harness_materializer import (
    APOTHEM_BLOCK_END,
    defuse_sentinels,
    extract_managed_block,
)
from apothem.lib.propagation import (
    resolve_target,
)
from apothem.lib.user_instructions import HEADING

from .install_driver_blockfiles import (
    BOLT_ON_ANCHORS,
    blockless_files,
    current_block_files,
    manifest_block_files,
    without_repeats,
)
from .install_driver_blocks import (
    install_may_be_open,
    stray_begin_at,
    stray_begin_files,
    whole_blocks_at,
)
from .install_driver_evidence import (
    _entry_proves_install,
    _native_config_parses,
    _unfinished_here,
    listed_in_record,
)
from .install_driver_hookfile import (
    HOOK_FILE_MODE,
    registration_present,
)
from .install_driver_layout import ANNOUNCEMENT_HEADING, _load_rules
from .install_driver_pathsafety import (
    _root_for,
    _stale_path_proves_install,
)
from .install_driver_planvalidation import (
    _projected_profile_body,
    user_level_entry_ok,
)
from .install_driver_types import (
    _path_text,
)


def verify_install(
    harness_name: str,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    native_config: Path | None = None,
) -> bool:
    """Return True when every manifest install-list target is present + valid.

    Walks the harness's manifest install list and resolves each target against
    the supplied root: ``write_text``/``sentinel_merge`` targets must be
    non-empty regular files, ``replace_tree`` targets must be directories, and
    every other mode (tree merges, cohort conversions) must exist. JSON/YAML
    config targets are additionally parsed — a corrupt config reads as
    not-installed. *native_config* (the adapter's dynamically-rendered config
    file, which is not a manifest entry) is checked the same way when supplied.
    A user-level entry passes when its folders are in place whichever harness
    wrote them (see :func:`user_level_entry_ok`). A file that must hold
    Apothem's managed block fails while it holds none, one the install record
    lists outside the manifest included (see :func:`blockless_files`); the
    next update writes the block back. A file this install keeps a
    managed block in fails it while it holds a BEGIN marker that starts no
    whole block, two or more whole blocks, or a marker pair no rule can place
    (see :func:`stray_begin_files`): install and update keep such a marker, or
    leave such a file as it is, so only the operator can clear it. Returns
    False on the first unsatisfied target.

    Returns:
        ``False`` when anything the install wrote is missing, empty, unreadable or
        waiting for a fix by hand.
    """
    rules = _load_rules(harness_name)
    if native_config is not None:
        if not native_config.is_file() or native_config.stat().st_size <= 0:
            return False
        if not _native_config_parses(native_config):
            return False
    for entry in rules.install:
        target = resolve_target(
            entry.target, harness_root=harness_root, project_root=project_root
        )
        if entry.mode in {"write_text", "sentinel_merge", HOOK_FILE_MODE}:
            if not target.is_file() or target.stat().st_size <= 0:
                return False
            if not _native_config_parses(target) or not registration_present(
                entry, target, project_scope=harness_root is None
            ):
                return False
        elif entry.user_level:
            if not user_level_entry_ok(
                entry,
                rules,
                root=_root_for(harness_root, project_root),
                harness_root=harness_root,
                project_root=project_root,
                harness_name=harness_name,
            ):
                return False
        elif entry.mode == "replace_tree":
            if not target.is_dir():
                return False
        elif not target.exists():
            return False
    if blockless_files(
        harness_name, harness_root=harness_root, project_root=project_root
    ):
        return False
    return not stray_begin_files(
        harness_name, harness_root=harness_root, project_root=project_root
    )


def detect_install(
    harness_name: str,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
) -> bool:
    """Return True when this root carries positive evidence of an Apothem install.

    This is the ``is_installed()`` predicate. It answers "did Apothem install
    here?" — deliberately NOT "does this harness exist on the machine?". Keying
    presence off an adapter's ``output_path`` conflates the two whenever that
    anchor is a vendor-owned file the harness creates for itself (Claude Code
    writes ``~/.claude/settings.json`` for its own plugin registrations), which
    reported ``installed=True`` on a machine Apothem had never touched. Paired
    with a correctly-failing :func:`verify_install`, that rendered as ``drift``
    — inviting a remediating uninstall against the operator's own settings file.

    The walk is existential: ANY unambiguous Apothem artifact under this root
    means installed. That keeps a genuinely half-removed tree reporting
    ``installed=True`` + ``verified=False`` — real drift — while an untouched
    harness home reports absent. See
    :func:`install_driver_evidence._entry_proves_install` for what counts as
    evidence and why the weaker signals are excluded. A stale-sweep path of an
    earlier layout that still holds Apothem's files counts too (see
    :func:`_stale_path_proves_install`). So does an uninstall that did not
    finish (see :func:`install_driver_evidence._unfinished_here`), so a second
    run can complete it.

    Args:
        harness_name: The harness's package name.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.

    Returns:
        Whether any evidence was found.
    """
    rules = _load_rules(harness_name)
    root = _root_for(harness_root, project_root)
    install_open = functools.partial(install_may_be_open, harness_name, root)
    listed = functools.partial(listed_in_record, harness_name, root)
    if any(
        _entry_proves_install(
            entry,
            harness_root=harness_root,
            project_root=project_root,
            install_open=install_open,
            listed=listed,
        )
        for entry in rules.install
    ) or any(_stale_path_proves_install(root / legacy) for legacy in rules.stale_sweep):
        return True
    return _unfinished_here(harness_name, root)


@dataclass(frozen=True)
class FidelityResult:
    """The drift verdict for one profile-derived anchor on disk."""

    target: str
    status: Literal["faithful", "drifted", "missing"]


def profile_anchor_targets(
    harness_name: str,
    *,
    harness_root: Path | None,
    project_root: Path | None,
) -> list[Path]:
    """Return the on-disk anchors that carry the projected profile managed block.

    Every ``sentinel_merge`` manifest target (anchor adapters fold the projected
    body into these), plus the bolt-on profile anchors written outside the
    manifest (claude_code's ``CLAUDE.md``, the single-file-config adapters'
    ``apothem/rules/00-apothem-profile.md``): the ones the current install must
    have written (see :func:`~.install_driver_blockfiles.current_block_files`),
    so a deleted bolt-on, or one the last run did not write, reads as missing.
    Without a record (an install from before the ledger) a bolt-on counts only
    when present, and
    ``CLAUDE.md`` only for claude_code: at a project root it is the project's
    own file, which no other tool's install writes. An adapter that projects
    no profile content (GLM) has no anchors.

    Args:
        harness_name: The harness's package key.
        harness_root: The home-scope install's root, or ``None``.
        project_root: The project-scope install's root, or ``None``.

    Returns:
        The files, each once; none for an adapter that projects no block.
    """
    root = _root_for(harness_root, project_root)
    targets = manifest_block_files(
        harness_name, harness_root=harness_root, project_root=project_root
    )
    try:
        record = install_ledger.current_install_record(harness_name, root=root)
    except install_ledger.LedgerError:
        record = None
    if record is not None:
        return without_repeats([*targets, *current_block_files(harness_name, root)])
    for relative in BOLT_ON_ANCHORS:
        if relative == "CLAUDE.md" and harness_name != "claude_code":
            continue
        bolt_on = root / relative
        if bolt_on.is_file():
            targets.append(bolt_on)
    return targets


def block_carries(harness_name: str, block: str, expected: str) -> bool:
    """Say whether an Apothem block holds *expected* with nothing added after it.

    What may follow is what the install itself puts there: the section that names
    the support files, or the template of a harness whose profile comes first.
    Line endings do not count.

    Args:
        harness_name: The harness's package key.
        block: The block, with its markers.
        expected: The text the profile gives.

    Returns:
        False also for text a user added or a profile no longer has.
    """
    text = block.replace("\r\n", "\n").replace("\r", "\n")
    _, found, rest = text.partition(expected)
    rest = rest.strip().removesuffix(APOTHEM_BLOCK_END).strip()
    if not rest or rest.startswith(ANNOUNCEMENT_HEADING):
        return bool(found)
    entries = _load_rules(harness_name).install
    first = any(entry.profile_position == "first" for entry in entries)
    return first and HEADING not in rest


def check_fidelity(
    harness_name: str,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    profile: dict[str, Any],
) -> list[FidelityResult]:
    """Classify each profile-derived anchor as faithful / drifted / missing.

    Re-projects *profile* through the same seam ``run_install`` uses and requires
    the freshly-projected managed-block body to appear verbatim inside the
    on-disk anchor's managed block, with nothing added after it. An anchor whose
    projected content was edited on disk (see :func:`block_carries`) reads as
    ``drifted``, and so does one that also holds a BEGIN marker that starts no
    whole block, or a second whole block (an update leaves that file as it
    is, so the tool would load a stale copy beside the block checked here);
    an absent anchor or one with no managed block reads as ``missing``; an
    exact carry reads as ``faithful``. Line endings do not count:
    an anchor saved with CRLF or CR endings carries the body as well as one with
    LF endings, and an update that leaves the block as it is keeps those
    endings. This is what makes the CLI
    ``verify`` answer "is the profile faithfully installed?" rather than merely
    "does a file exist". A private copy of the user's standing instructions in
    the home comes last.

    Returns:
        One result per anchor, in manifest order.
    """
    # The anchor carries the body with any embedded sentinel neutralized (see
    # ``defuse_sentinels``), so compare against that same form.
    expected = defuse_sentinels(
        (_projected_profile_body(harness_name, profile, harness_root) or "").strip()
    )
    results: list[FidelityResult] = []
    for target in profile_anchor_targets(
        harness_name, harness_root=harness_root, project_root=project_root
    ):
        if not target.is_file():
            results.append(FidelityResult(_path_text(target), "missing"))
            continue
        try:
            text = target.read_bytes().decode("utf-8", errors="replace")
        except OSError:
            results.append(FidelityResult(_path_text(target), "missing"))
            continue
        block = extract_managed_block(text)
        if block is None:
            results.append(FidelityResult(_path_text(target), "missing"))
        elif (
            expected
            and block_carries(harness_name, block, expected)
            and not stray_begin_at(target)
            and len(whole_blocks_at(target)) < 2
        ):
            results.append(FidelityResult(_path_text(target), "faithful"))
        else:
            results.append(FidelityResult(_path_text(target), "drifted"))
    # Imported here: that module writes through this package's own steps.
    from .user_instructions_copy import check_user_instructions

    return [*results, *check_user_instructions(harness_name, profile)]


def fidelity_is_faithful(results: list[FidelityResult]) -> bool:
    """Reduce per-anchor fidelity results to a single bool (all faithful).

    No results means the adapter projects no profile content (GLM, a model
    backend): there is nothing to drift, so it is faithful. A projecting
    adapter whose anchor is gone yields a ``missing`` result, not an empty
    list (see :func:`profile_anchor_targets`).
    """
    return all(result.status == "faithful" for result in results)
