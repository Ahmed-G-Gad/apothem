"""Where an install's shared data stores live, as recorded on its ledger record.

Uninstall, rollback and the last-harness guard read the data home an install
recorded, so they reverse the stores where the install actually wrote them.
"""

from __future__ import annotations

import os
from collections.abc import Collection
from pathlib import Path

from apothem.lib import home_write_guard, install_ledger
from apothem.lib.data_home import DataHome, DataHomeError, resolve_shared_data_home
from apothem.lib.harness_registry import SUPPORTED_PACKAGE_KEYS, get_harness_entry
from apothem.lib.next_command import inline_command

from .install_driver_backup import backup_existing
from .install_driver_pathsafety import (
    _is_link,
    _normalized,
    _remove_tree_keeping_links,
    _validate_target_path,
    _walk_without_links,
    _within_allowed_root,
    kept_links_detail,
)
from .install_driver_types import KEPT_REASON, MaterializationResult, _result


def _same_path(left: Path, right: Path) -> bool:
    """Return True when *left* and *right* name the same location."""
    return os.path.normcase(str(_normalized(left))) == os.path.normcase(
        str(_normalized(right))
    )


def _same_home(left: Path, right: Path) -> bool:
    """Return True when the data homes *left* and *right* are one folder.

    As :func:`_same_path`, except that two existing folders the file system
    tells apart are two homes: in a case-sensitive folder ``Proj/.apothem``
    and ``proj/.apothem`` are two. Any doubt keeps them one, which keeps a
    store rather than removing it.
    """
    if not _same_path(left, right):
        return False
    try:
        return left.samefile(right)
    except OSError:
        return True


def _same_root(recorded: str, root: Path) -> bool:
    """Return True when the recorded root *recorded* is the install root *root*.

    The same text, or the same text once both are resolved (a link recorded
    beside the folder it leads to). Case is never folded: in a case-sensitive
    folder ``Proj`` and ``proj`` resolve to two texts, and a folder that no
    longer exists keeps its case as typed, so any doubt counts the other root,
    which keeps a store rather than removing it.
    """
    if recorded == str(root):
        return True
    try:
        return str(Path(recorded).resolve()) == str(root.resolve())
    except (OSError, RuntimeError):
        return False


def _data_home_for(record: install_ledger.LedgerRecord | None, *, root: Path) -> Path:
    """Return the shared working directory the install recorded under *root*.

    An install pass writes its data stores under the home its profile resolved
    (see :func:`apothem.lib.data_home.resolve_install_data_home`) and records that
    home on its ledger record. Uninstall and rollback reverse the stores there,
    so the removal always targets what the install wrote.

    The recorded home is trusted only when it is ``<base>/<name>``, with *base*
    the install root or the user home and *name* a single path component. A
    ledger entry that names anything else falls through to the default. A record
    with no home (written before the field existed) and an absent record resolve
    to the default ``<root>/.apothem``, the location every install used before
    the field was recorded.
    """
    recorded = record.data_home if record is not None else None
    if recorded:
        home = Path(recorded)
        base = home.parent
        if _same_path(base, root) or _same_path(base, Path.home()):
            try:
                return resolve_shared_data_home(
                    base=base, directory_name=home.name
                ).root
            except DataHomeError:
                pass
    return resolve_shared_data_home(base=root).root


def _store_boundary(home: Path, *, allowed_root: Path) -> Path:
    """Return the write boundary the data stores under *home* are removed within.

    The install write root guards the default home, which sits inside it. A
    user-home store sits outside a project-scope write root by design, so the
    boundary widens to the base the home sits beneath. That base is already
    pinned to the install root or the user home by :func:`_data_home_for`.
    """
    if _within_allowed_root(_normalized(home), _normalized(allowed_root)):
        return allowed_root
    return home.parent


def _other_harness_shares_home(
    *, current_harness: str, shared_home: Path, current_root: Path | None = None
) -> bool:
    """Report whether another installed harness still shares *shared_home*.

    The shared data home is collapsed across harnesses, so removing it on the
    first uninstall would destroy data the remaining harnesses depend on. This
    consults the install ledger across every package key and returns ``True``
    when any other install is still in place at a root whose data home is
    *shared_home*. Only the install being removed (*current_harness* at
    *current_root*) is left out: the same harness installed at another root
    (a second project sharing the user-home store) still counts. That root is
    matched by its text, resolved or not, never with the case folded (see
    :func:`_same_root`), so a case-only sibling (``Proj`` beside ``proj`` in
    a case-sensitive folder) counts too.

    A harness is "still installed at a root" when its most recent ledger
    record of any kind for that root is an ``install``. The records are grouped
    by install root before the latest is taken. Grouping by home instead would
    let an ``uninstall`` marker (which carries no home) go unmatched, leaving the
    guard stuck on "retain". The home of each latest install record comes from
    :func:`_data_home_for`, so two roots that share a user-home store are both
    counted. The install being removed is excluded explicitly because its own
    ``uninstall`` record is appended only AFTER this guard runs (see
    :func:`run_uninstall`); with no *current_root*, every root of
    *current_harness* is left out.

    The check is fail-safe: any error reading the ledger raises out to the
    caller, which treats it as "cannot prove last-harness" and retains the
    shared home rather than risk a destructive removal on an uncertain count.
    """
    for package_key in SUPPORTED_PACKAGE_KEYS:
        if package_key == current_harness and current_root is None:
            continue
        # An install is in place at a root while the ledger's replay keeps it
        # active: a rollback of a later install, or an uninstall that did not
        # finish, leaves the earlier one active, and its home still in use.
        roots = {record.root for record in install_ledger.read_records(package_key)}
        for raw_root in sorted(roots):
            if package_key == current_harness and (
                current_root is None or _same_root(raw_root, current_root)
            ):
                continue
            current = install_ledger.current_install_record(package_key, root=raw_root)
            if current is None:
                continue
            if _same_home(_data_home_for(current, root=Path(raw_root)), shared_home):
                return True
    return False


def _holder(
    *, current_harness: str, shared_home: Path, current_root: Path
) -> tuple[str, str, bool] | None:
    """Return an install, other than the one being removed, that uses *shared_home*.

    The result is ``(package key, install root, whether that root is gone)``.
    An install whose folder still exists is returned first, so a gone one is
    returned only when every holder's folder is gone. ``None`` when none is
    found.
    """
    gone: list[tuple[str, str, bool]] = []
    for package_key in SUPPORTED_PACKAGE_KEYS:
        roots = {record.root for record in install_ledger.read_records(package_key)}
        for raw_root in sorted(roots):
            if package_key == current_harness and _same_root(raw_root, current_root):
                continue
            current = install_ledger.current_install_record(package_key, root=raw_root)
            if current is None or not _same_home(
                _data_home_for(current, root=Path(raw_root)), shared_home
            ):
                continue
            if Path(raw_root).exists():
                return (package_key, raw_root, False)
            gone.append((package_key, raw_root, True))
    # A project install's steps are plain commands; a user-scope one's folder
    # may have come from a setting the steps cannot repeat, so it goes last.
    gone.sort(key=lambda holder: get_harness_entry(holder[0]).scope != "project")
    return gone[0] if gone else None


def _release_steps(home: Path, package_key: str, root: str) -> str:
    """Say why the stores in *home* stayed and give the command that releases them.

    The install at *root* keeps them, and *root* no longer exists. Its record is
    enough for an uninstall. A project install gets the exact command, or the
    folder in words when the quotes cannot carry it (see :func:`command_parts`). A
    user-scope install's folder may have come from a setting (``CODEX_HOME``,
    ``XDG_CONFIG_HOME``) the command cannot repeat. The text names it first: without
    it the same command would uninstall from the default folder.
    """
    entry = get_harness_entry(package_key)
    stores = "its memory, contexts and learning folders"
    project = Path(root) if entry.scope == "project" else None
    command = inline_command("uninstall", harness=entry.public_id, project=project)
    setting = (
        ""
        if project is not None
        else "set CODEX_HOME, XDG_CONFIG_HOME or the like as it was for that install "
        "(leave them unset if they were), then "
    )
    return (
        f"{home} was kept: {entry.public_id} installed at {root} still uses "
        f"{stores}, and that folder no longer exists. To release them, {setting}run "
        f"{command}. Or remove {stores} by hand"
    )


def holds_no_entry(data: bytes) -> bool:
    """Return True for a store file with no entry in it, as an install creates it."""
    return data.strip() in {b"", b"[]"}


def _has_entries(path: Path) -> bool:
    """Return True for a store file with an entry in it, or one that cannot be read."""
    try:
        return not holds_no_entry(path.read_bytes())
    except OSError:
        return True


def stores_with_entries(home: Path) -> tuple[Path, ...]:
    """List the data stores that hold something the user put there.

    Any file with an entry counts (see :func:`holds_no_entry`), at any depth. So
    does a file or folder that cannot be read, because doubt keeps a store.
    Links are not followed.

    Args:
        home: The data home.

    Returns:
        Some of the memory, contexts and learning folders, in that order; empty when
        none holds an entry.
    """
    spec = DataHome.from_root(home)
    found: list[Path] = []
    for store in (spec.memory, spec.contexts, spec.learning):
        if _is_link(store) or not store.is_dir():
            continue
        walk = _walk_without_links(store)
        if walk.unreadable or any(_has_entries(path) for path in walk.files):
            found.append(store)
    return tuple(found)


def own_files_gone(
    record: install_ledger.LedgerRecord, root: Path, *, removed: Collection[str] = ()
) -> bool:
    """Tell whether nothing the install wrote under *root* is there any more.

    The user deleted that folder, or emptied it. A data store in its place, or in
    the home, may then be the user's alone, so an uninstall keeps one with entries.

    Args:
        record: The install.
        root: The folder it was installed in.
        removed: Paths the caller has just removed or reported, which count as there.

    Returns:
        True when no file of the record under *root* is left.
    """
    base = _normalized(root)
    own = [
        target.path
        for target in record.targets
        if _within_allowed_root(_normalized(Path(target.path)), base)
    ]
    return not any(path in removed or os.path.lexists(path) for path in own)


def stores_in_home(package_key: str, root: Path) -> bool:
    """Tell whether the install at *root* keeps its data stores in the home.

    Args:
        package_key: The harness's package key.
        root: The project folder it is installed in, as recorded.

    Returns:
        True for the home, False for the project folder.

    Raises:
        LedgerError: The ledger is damaged.
        OSError: The ledger cannot be opened.
    """
    record = install_ledger.current_install_record(package_key, root=root)
    return not _same_path(_data_home_for(record, root=root).parent, root)


def kept_stores_warning(home: Path, kept: Collection[Path]) -> MaterializationResult:
    """Warn that a rollback or an uninstall kept some of the user's data.

    Args:
        home: The data home.
        kept: The stores that were kept.

    Returns:
        The warning, which names each store and says how to delete them.
    """
    names = ", ".join(store.name for store in kept)
    return _result(
        "warning",
        "remove_data_home",
        home,
        f"kept your entries in {home} ({names}); the next install there uses "
        "them. Delete them if you do not want them.",
        detail={KEPT_REASON: "store-entries"},
    )


def _remove_data_home(
    harness_name: str,
    *,
    root: Path,
    allowed_root: Path,
    home: Path | None = None,
    keep: Collection[Path] = (),
) -> MaterializationResult | None:
    """Back up and remove the shared data home only when it is last-referenced.

    *home* is the shared Apothem working directory the install under *root*
    wrote its data stores into, as :func:`_data_home_for` resolves it from the
    install record. When omitted it is the default ``<root>/.apothem/``. The
    directory is shared across every harness that resolves to the same home,
    holding the user's memory records, context fragments, and learning
    signals (see :func:`apothem.lib.data_home.resolve_shared_data_home`).
    Because it is SHARED, removing it on the first harness uninstall would
    destroy data the other still-installed harnesses depend on. The removal is
    therefore conditional:

    * If another installed harness still shares this home, the home is RETAINED
      and an informational ``unchanged`` result is returned.
    * If this is the last harness referencing the home, only the data stores
      (``memory/``, ``contexts/``, ``learning/``) are backed up and removed.
      ``plans/`` is NEVER auto-removed — it is user planning state, not
      Apothem-materialized config — and the working directory itself is left
      in place so any user ``plans/`` survives. Each removed child is copied
      into the Apothem backup root first, so the data stays recoverable.
      A store listed in *keep* is left as it is: a rollback passes the ones with
      entries of the user's (see :func:`stores_with_entries`), and so does an
      uninstall whose own files are gone (see :func:`own_files_gone`).

    Returns ``None`` when no data store exists (nothing to remove) or the home
    path falls outside the write boundary (see :func:`_store_boundary`).

    While a pytest test runs, stores in the account's real home (in a
    protected folder, or in a data home right in the home under any name)
    are refused with :class:`~apothem.lib.home_write_guard.RealHomeWriteError`
    just before their backup and removal, so a pass that keeps a shared home
    raises nothing.
    """
    if home is None:
        home = _data_home_for(None, root=root)
    if not home.exists():
        return None
    boundary = _store_boundary(home, allowed_root=allowed_root)
    if not _removable(home, boundary):
        return None

    if _retained(harness_name, root=root, home=home):
        try:
            holder = _holder(
                current_harness=harness_name, shared_home=home, current_root=root
            )
        except Exception:  # pragma: no cover - defensive: the read never raises
            holder = None
        if holder is not None and holder[2]:
            # The install that keeps the store cannot be uninstalled where it
            # was, so say why the store stayed and what removes it.
            return _result(
                "warning",
                "remove_data_home",
                home,
                _release_steps(home, holder[0], holder[1]),
            )
        return _result(
            "unchanged",
            "remove_data_home",
            home,
            "shared data home retained — another harness is still installed"
            + (f" ({holder[0]} installed at {holder[1]})" if holder else ""),
        )

    backups: list[Path] = []
    kept: list[Path] = []
    present = _refuse_store_removal(home, keep)
    if not present:
        return None
    for child in present:
        backup = backup_existing(
            child,
            install_root=root,
            harness_name=harness_name,
            allowed_root=boundary,
        )
        if backup is not None:
            backups.append(backup)
        kept.extend(_remove_tree_keeping_links(child))
    return _result(
        "updated",
        "remove_data_home",
        home,
        "removed shared data stores (memory, contexts, learning)"
        + (f", except {', '.join(path.name for path in keep)}" if keep else "")
        + "; plans retained",
        backup_path=backups[0] if backups else None,
        detail=kept_links_detail(kept),
    )


def _removable(home: Path, boundary: Path) -> bool:
    """Return True when *home* is inside *boundary* and reached through no link."""
    return (
        _validate_target_path(
            home, allowed_root=boundary, operation="remove_data_home", mutating=False
        )
        is None
    )


def _retained(harness_name: str, *, root: Path, home: Path) -> bool:
    """Return True when another installed harness still shares *home*.

    An uncertain ledger read keeps the home, the safe default that never
    risks shared-data loss.
    """
    try:
        return _other_harness_shares_home(
            current_harness=harness_name, shared_home=home, current_root=root
        )
    except Exception:  # pragma: no cover - defensive: the read never raises
        return True


def _refuse_store_removal(home: Path, keep: Collection[Path]) -> list[Path]:
    """Return the stores to remove from *home*, refusing them in the real home.

    Those are the ones present and not in *keep*. ``plans/`` is never among them: user planning state is never removed.
    """
    spec = DataHome.from_root(home)
    stores = (spec.memory, spec.contexts, spec.learning)
    present = [child for child in stores if child not in keep and child.exists()]
    if present:
        home_write_guard.refuse_real_home_write(
            *present, operation="apply 'remove_data_home' to", tree=True
        )
        home_write_guard.refuse_data_home_in_home(
            home, operation="apply 'remove_data_home' to"
        )
    return present


def refuse_data_home_removal(
    harness_name: str,
    *,
    root: Path,
    allowed_root: Path,
    home: Path,
    keep: Collection[Path] = (),
) -> None:
    """Raise what :func:`_remove_data_home` would raise, without changing anything.

    A rollback removes the stores last. It calls this first, so that the guard
    of the real home refuses before anything has changed. A home that is absent,
    out of bounds or in use by another harness raises nothing, since it would
    not be removed either.

    Args:
        harness_name: The harness being rolled back.
        root: The folder it is installed in.
        allowed_root: The folder no write may leave.
        home: The data home.
        keep: Stores that stay, and so raise nothing.

    Raises:
        RealHomeWriteError: A test would remove a store of the real home.
    """
    if not home.exists():
        return
    if _removable(home, _store_boundary(home, allowed_root=allowed_root)) and not (
        _retained(harness_name, root=root, home=home)
    ):
        _refuse_store_removal(home, keep)
