"""Clean-slate installer routine: bounded, backed-up, opt-in target removal.

This module is the engine-side single source of truth for the opt-in
destructive install path. It owns the safety contract end to end: a closed
removal target set, an unsafe-root guard, a timestamped backup taken before
any removal, per-target confirmation, a dry-run preview, and a non-interactive
override that must be requested explicitly.

The shell installers forward to ``apothem install --clean``; the CLI handler
calls :func:`run_clean_slate` directly. The routine never reads global process
state for its target home — the caller passes ``home`` explicitly — so it is
fully exercisable against a sandbox directory without ever touching a real
home directory.

The closed removal target set is the four paths under the resolved home:
``~/.claude``, ``~/.codex``, ``~/.agents``, and ``~/.config/apothem``. Every
other ``~/.config`` entry is preserved; the entire ``~/.config`` directory is
never a removal target.

No removal follows a link. A target that is itself a link (a symbolic link,
or a Windows junction) loses only the link, and a link inside a target is
removed, never entered. A target below a link that leads out of the home
(``~/.config`` linked to another drive, above ``~/.config/apothem``) is
refused before the backup, since removing it would delete the folder at the
far end of that link.
"""

from __future__ import annotations

import errno
import os
import shutil
import stat
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from apothem.lib import home_write_guard
from apothem.lib.error_text import error_text
from apothem.lib.links import is_link

__all__ = [
    "BackupError",
    "CleanSlateError",
    "CleanSlateResult",
    "Clock",
    "ConfirmFn",
    "EchoFn",
    "LinkLeavingHomeError",
    "RemovalError",
    "TargetDisposition",
    "UnsafeHomeError",
    "UnsafeRootError",
    "bounded_targets",
    "check_home",
    "run_clean_slate",
]

# The closed removal target set: exactly these paths under the resolved home
# directory, and nothing else. Extending the set is a code change, never a
# runtime argument.
_BOUNDED_TARGET_RELPATHS: tuple[tuple[str, ...], ...] = (
    (".claude",),
    (".codex",),
    (".agents",),
    (".config", "apothem"),
)

# The only entry removable directly under ``~/.config``; every other child of
# ``~/.config`` is preserved.
_CONFIG_DIRNAME = ".config"
_CONFIG_REMOVABLE_CHILD = "apothem"

#: A predicate that decides whether a single target should be removed.
ConfirmFn = Callable[[Path], bool]
#: A source of the current time, injected so backups are deterministic in tests.
Clock = Callable[[], datetime]
#: A sink for human-facing progress lines.
EchoFn = Callable[[str], None]


class CleanSlateError(RuntimeError):
    """Base error for the clean-slate routine."""


class UnsafeRootError(CleanSlateError):
    """Raised when a removal target resolves to an unsafe root.

    The guard refuses the home directory itself, a filesystem or drive root,
    an empty or unset path, the entire ``~/.config`` directory, and any
    ``~/.config`` child other than ``apothem``.
    """


class UnsafeHomeError(UnsafeRootError):
    """Raised when the home directory is empty, a filesystem root, or leads to one.

    Every bounded target lies under the home, so such a home would put them
    at the root. A home that is not a full path, or whose links cannot be
    followed (a link loop), is refused too.
    """


class LinkLeavingHomeError(UnsafeRootError):
    """Raised when a link between the home and a target leads out of the home.

    Removing the target would delete the folder at the far end of the link.
    :attr:`link` names that link.
    """

    def __init__(self, message: str, *, link: Path) -> None:
        """Record *message* and the *link* that leads out of the home."""
        super().__init__(message)
        self.link = link


class RemovalError(CleanSlateError):
    """Raised when a target cannot be removed once the backup is written.

    Targets before it may already be gone. :attr:`backup_dir` holds a copy of
    every present target, taken before the first removal.
    """

    def __init__(self, message: str, *, backup_dir: Path | None) -> None:
        """Record *message* and the *backup_dir* that holds the targets."""
        super().__init__(message)
        self.backup_dir = backup_dir


class BackupError(CleanSlateError):
    """Raised when the pre-removal backup cannot be written.

    When this is raised no target has been removed: the backup precedes every
    removal, and a backup failure aborts the run.
    """


@dataclass(frozen=True)
class TargetDisposition:
    """The outcome for a single removal target.

    Attributes:
        path: The resolved target path.
        present: Whether the target existed on disk when the run began.
        removed: Whether the target was removed during this run.
        skipped_reason: Why a present target was not removed, when applicable
            (for example, ``"declined"`` when per-target confirmation was
            answered in the negative).
    """

    path: Path
    present: bool
    removed: bool = False
    skipped_reason: str | None = None


@dataclass(frozen=True)
class CleanSlateResult:
    """The aggregate outcome of a clean-slate run.

    Attributes:
        dry_run: Whether the run was a preview that changed nothing on disk.
        backup_dir: The timestamped backup directory, or ``None`` when no
            present target required backing up (or in a dry run).
        dispositions: The per-target outcome, one entry per bounded target.
    """

    dry_run: bool
    backup_dir: Path | None
    dispositions: tuple[TargetDisposition, ...]

    @property
    def removed(self) -> tuple[Path, ...]:
        """The targets removed during this run."""
        return tuple(d.path for d in self.dispositions if d.removed)

    @property
    def present_targets(self) -> tuple[Path, ...]:
        """The targets that existed on disk when the run began."""
        return tuple(d.path for d in self.dispositions if d.present)


def bounded_targets(home: Path) -> list[Path]:
    """Return the closed removal target set under ``home``.

    Args:
        home: The resolved home directory the targets are relative to.

    Returns:
        Exactly four paths — ``~/.claude``, ``~/.codex``, ``~/.agents``, and
        ``~/.config/apothem`` — in that order, and nothing else.
    """
    return [home.joinpath(*parts) for parts in _BOUNDED_TARGET_RELPATHS]


def _unsafe_reason(target: Path, home: Path) -> str | None:
    """Return a refusal reason for an unsafe target, or ``None`` when safe."""
    if not str(target).strip():
        return "refuses empty or unset path"
    resolved = target.expanduser()
    # Reject any parent-directory traversal before the equality checks below:
    # those checks compare the unresolved path, so a ".."-bearing target (e.g.
    # ~/x/.. resolving to the home directory, or ~/.claude/../.. climbing above
    # it) would otherwise slip past them and be removed. Rejecting ".." outright
    # — rather than canonicalizing with resolve() — also preserves the
    # deliberate do-not-follow-symlinks contract this routine upholds.
    if ".." in resolved.parts:
        return f"refuses parent-directory traversal: {resolved}"
    if resolved == Path(resolved.anchor) or resolved.parent == resolved:
        return f"refuses filesystem root: {resolved}"
    if resolved == home:
        return f"refuses home directory itself: {resolved}"
    config_dir = home / _CONFIG_DIRNAME
    if resolved == config_dir:
        return f"refuses entire {config_dir} (would remove unrelated applications)"
    if resolved.parent == config_dir and resolved.name != _CONFIG_REMOVABLE_CHILD:
        return f"refuses non-apothem ~/.config entry: {resolved}"
    return None


def _is_root(path: Path) -> bool:
    """Return True when *path* is a filesystem root, as spelled."""
    return path == Path(path.anchor) or path.parent == path


def _home_refusal(home: Path) -> str | None:
    """Return a refusal reason when *home* is, or leads to, a filesystem root.

    The home is checked as spelled and with its links followed: a home that
    is a link or a junction to a drive root would put every bounded target
    at that root. A home whose links cannot be followed (a link loop) is
    refused too, since what it names cannot be known, and so is a relative
    home, which names a folder only from where the command runs.
    """
    if not home.is_absolute():
        return f"refuses home directory that is not a full path: {home}"
    if _is_root(home):
        return f"refuses filesystem root as home: {home}"
    try:
        resolved = _followed(home)
    except (OSError, RuntimeError):
        return f"refuses home directory whose links cannot be followed: {home}"
    if _is_root(resolved):
        return f"refuses filesystem root as home: {home} leads to {resolved}"
    return None


#: Windows ERROR_CANT_RESOLVE_FILENAME: a link loop.
_WINDOWS_LINK_LOOP = 1921


def _followed(home: Path) -> Path:
    """Return *home* with its links followed; raise only when a link loops.

    Strict, because the default resolve returns a link loop without raising
    on Windows and on Python 3.13 and later. A home that does not exist yet,
    a link to a folder that does not, or a home the strict resolve cannot
    read for another reason (access denied, a volume that cannot report the
    final path) is followed the default way instead.

    Raises:
        OSError: A link loops (``ELOOP``, or Windows error 1921).
        RuntimeError: A link loops (Python 3.10 to 3.12 on POSIX).
    """
    try:
        return home.resolve(strict=True)
    except OSError as exc:
        if exc.errno == errno.ELOOP or getattr(exc, "winerror", None) == (
            _WINDOWS_LINK_LOOP
        ):
            raise
    return home.resolve(strict=False)


def check_home(home: Path) -> Path:
    """Return *home* with ``~`` expanded; raise when it is unsafe to clean under.

    Args:
        home: The home folder to clean under, as given. Nothing in it is touched here.

    Returns:
        The expanded home folder.

    Raises:
        UnsafeHomeError: The home is empty, not a full path, a filesystem
            root, leads to one, or has a link that loops.
    """
    if not str(home).strip():
        raise UnsafeHomeError("refuses empty or unset home directory")
    expanded = home.expanduser()
    refusal = _home_refusal(expanded)
    if refusal is not None:
        raise UnsafeHomeError(refusal)
    return expanded


def _is_within(path: Path, folder: Path) -> bool:
    """Return True when *path* is *folder* or below it, ignoring case on Windows."""
    path_key = os.path.normcase(str(path))
    folder_key = os.path.normcase(str(folder))
    return path_key == folder_key or path_key.startswith(
        folder_key.rstrip(os.sep) + os.sep
    )


def _link_leading_out(target: Path, home: Path) -> Path | None:
    """Return a link between *home* and *target* that leads out of the home.

    Only the folders strictly between the two are read: *target* itself
    being a link is safe, since only the link is removed. A link that stays
    inside the home (a dotfiles folder) is followed as before.
    """
    try:
        relative = target.relative_to(home)
    except ValueError:
        return None
    resolved_home = home.resolve()
    folder = home
    for part in relative.parts[:-1]:
        folder = folder / part
        if not is_link(folder):
            continue
        try:
            leads_to = folder.resolve()
        except (OSError, RuntimeError):
            return folder
        if not _is_within(leads_to, resolved_home):
            return folder
    return None


def _utcnow() -> datetime:
    """Return the current UTC time."""
    return datetime.now(timezone.utc)


def _timestamp(clock: Clock) -> str:
    """Render an ISO-8601 basic-format UTC timestamp for backup directories."""
    return clock().strftime("%Y%m%dT%H%M%SZ")


def _exists(path: Path) -> bool:
    """Return whether a path exists, counting broken symlinks as present."""
    return path.exists() or path.is_symlink()


def _backup_targets(
    present: Sequence[Path],
    backup_root: Path,
    home: Path,
    clock: Clock,
) -> Path:
    """Copy every present target into a fresh timestamped backup directory.

    Args:
        present: The targets that exist on disk and must be backed up.
        backup_root: The directory the timestamped backup is created under.
        home: The resolved home directory, used to preserve relative layout.
        clock: The time source for the timestamp.

    Returns:
        The created backup directory.

    Raises:
        BackupError: When any part of the backup cannot be written. No target
            is removed when this is raised.
    """
    backup_dir = backup_root / f"clean-slate-{_timestamp(clock)}"
    # Outside the ``try``: a refusal is not a failed backup.
    home_write_guard.refuse_real_home_write(
        backup_dir, operation="write the clean-slate backup into"
    )
    try:
        backup_dir.mkdir(parents=True, exist_ok=True)
        for src in present:
            try:
                rel: Path = src.relative_to(home)
            except ValueError:
                rel = Path(src.name)
            dest = backup_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            if src.is_dir() and not src.is_symlink():
                shutil.copytree(src, dest, symlinks=True, dirs_exist_ok=True)
            else:
                shutil.copy2(src, dest, follow_symlinks=False)
    except OSError as exc:
        raise BackupError(
            f"backup write failed under {backup_dir}: {error_text(exc)}"
        ) from exc
    return backup_dir


def _entries_without_links(top: Path) -> list[Path]:
    """Return every entry below *top*, deepest first, never entering a link.

    A link (a symbolic link or a junction) is listed itself, so it is removed
    as a link; what it leads to is never listed.
    """
    found: list[Path] = []
    pending = [top]
    while pending:
        folder = pending.pop()
        try:
            children = list(folder.iterdir())
        except OSError:
            continue
        for child in children:
            found.append(child)
            if not is_link(child) and child.is_dir():
                pending.append(child)
    return sorted(found, key=lambda item: len(item.parts), reverse=True)


def _remove_tree(path: Path) -> None:
    """Remove a directory tree, clearing read-only bits on a first failure.

    The retry clears the read-only attribute that Windows sets on some files
    (for example, files under a ``.git`` object store) and which otherwise
    blocks removal. It removes a link inside the tree as a link and never
    enters it.
    """
    try:
        shutil.rmtree(path)
    except OSError:
        for child in _entries_without_links(path):
            try:
                if is_link(child):
                    child.unlink(missing_ok=True)
                    continue
                child.chmod(stat.S_IWRITE)
                if child.is_dir():
                    child.rmdir()
                else:
                    child.unlink(missing_ok=True)
            except OSError:
                continue
        # Owner read and search stay set, or the second pass cannot list the
        # folder on Linux and macOS.
        path.chmod(stat.S_IRWXU)
        shutil.rmtree(path)


def _remove_path(path: Path) -> None:
    """Remove a single target, whether a link, directory, or file.

    A link, a Windows junction included, is removed as a link: what it leads
    to is left in place. While a pytest test runs, a target in the account's
    real home is refused (see :mod:`apothem.lib.home_write_guard`).
    """
    home_write_guard.refuse_real_home_write(path, operation="remove", tree=True)
    if is_link(path):
        path.unlink(missing_ok=True)
    elif path.is_dir():
        _remove_tree(path)
    else:
        path.unlink(missing_ok=True)


def _default_confirm(path: Path) -> bool:
    """Prompt interactively for confirmation to remove a single target."""
    try:
        reply = input(f"Remove {path}? [y/N] ").strip().lower()
    except EOFError:
        return False
    return reply in {"y", "yes"}


def run_clean_slate(
    home: Path,
    *,
    dry_run: bool = False,
    assume_yes: bool = False,
    interactive: bool = True,
    confirm: ConfirmFn | None = None,
    targets: Sequence[Path] | None = None,
    backup_root: Path | None = None,
    clock: Clock | None = None,
    echo: EchoFn | None = None,
) -> CleanSlateResult:
    """Run the opt-in clean-slate removal with the full safety contract.

    The ordering is fixed: guard, then (for a real run) back up every present
    target, then confirm and remove each target individually. A dry run reports
    the disposition of every target and changes nothing on disk.

    Args:
        home: The resolved home directory the bounded target set is relative
            to. Passed explicitly so the routine is sandbox-testable.
        dry_run: When true, preview the disposition of every target and change
            nothing on disk.
        assume_yes: When true, bypass per-target confirmation (the
            non-interactive opt-in).
        interactive: Whether the caller is attached to an interactive terminal.
            When false and ``assume_yes`` is not set, the run refuses rather
            than auto-confirming.
        confirm: A per-target confirmation predicate. Defaults to an
            interactive prompt.
        targets: An explicit target list, defaulting to :func:`bounded_targets`.
            Provided for tests; production callers use the default.
        backup_root: The directory backups are written under. Defaults to
            ``~/.apothem/backups``, which lies outside the bounded target set.
        clock: The time source for the backup timestamp.
        echo: A sink for human-facing progress lines.

    Returns:
        A :class:`CleanSlateResult` describing the disposition of every target.

    Raises:
        UnsafeRootError: When the home directory or any target is unsafe.
        UnsafeHomeError: When the home directory is empty, not a full path,
            a filesystem root, leads to one, or has links that cannot be
            followed (an :class:`UnsafeRootError`).
        LinkLeavingHomeError: When a target is below a link that leads out
            of the home (an :class:`UnsafeRootError`).
        CleanSlateError: When the run is non-interactive without ``assume_yes``.
        BackupError: When the pre-removal backup cannot be written.
        RemovalError: When a target cannot be removed after the backup.
        RealHomeWriteError: While a pytest test runs, for a backup folder or
            a target in the account's real home (see
            :mod:`apothem.lib.home_write_guard`); it is raised as it is, not
            as a :class:`RemovalError`.
    """
    emit: EchoFn = echo if echo is not None else (lambda _message: None)
    tick: Clock = clock if clock is not None else _utcnow

    home_resolved = check_home(home)

    target_list = (
        [t.expanduser() for t in targets]
        if targets is not None
        else bounded_targets(home_resolved)
    )

    # Unsafe-root guard over every target — refuse before any backup or removal.
    for target in target_list:
        reason = _unsafe_reason(target, home_resolved)
        if reason is not None:
            raise UnsafeRootError(reason)
        link = _link_leading_out(target, home_resolved)
        if link is not None:
            raise LinkLeavingHomeError(
                f"refuses {target}: {link} is a link that leads outside the "
                "home directory, so removing it would delete the folder there",
                link=link,
            )

    if dry_run:
        emit("Clean-slate dry-run — no files will be changed.")
        dispositions = tuple(
            TargetDisposition(path=target, present=_exists(target))
            for target in target_list
        )
        for disposition in dispositions:
            verb = "remove" if disposition.present else "absent"
            emit(f"  {verb}: {disposition.path}")
        return CleanSlateResult(
            dry_run=True, backup_dir=None, dispositions=dispositions
        )

    if not interactive and not assume_yes:
        raise CleanSlateError(
            "refusing destructive clean-slate in a non-interactive context "
            "without an explicit confirmation flag",
        )

    present = [target for target in target_list if _exists(target)]

    backup_dir: Path | None = None
    if present:
        root = (
            backup_root
            if backup_root is not None
            else home_resolved / ".apothem" / "backups"
        )
        backup_dir = _backup_targets(present, root, home_resolved, tick)
        emit(f"Backed up {len(present)} target(s) to {backup_dir}")

    confirm_fn: ConfirmFn = confirm if confirm is not None else _default_confirm
    dispositions_built: list[TargetDisposition] = []
    for target in target_list:
        if not _exists(target):
            dispositions_built.append(TargetDisposition(path=target, present=False))
            continue
        if not assume_yes and not confirm_fn(target):
            dispositions_built.append(
                TargetDisposition(
                    path=target,
                    present=True,
                    removed=False,
                    skipped_reason="declined",
                )
            )
            emit(f"  skipped (declined): {target}")
            continue
        try:
            _remove_path(target)
        except home_write_guard.RealHomeWriteError:
            raise  # a refusal is not a removal that stopped partway
        except OSError as exc:
            raise RemovalError(
                f"could not remove {target}: {error_text(exc)}", backup_dir=backup_dir
            ) from exc
        dispositions_built.append(
            TargetDisposition(path=target, present=True, removed=True)
        )
        emit(f"  removed: {target}")

    return CleanSlateResult(
        dry_run=False,
        backup_dir=backup_dir,
        dispositions=tuple(dispositions_built),
    )
