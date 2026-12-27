"""What the shared user-level folders mean for the CLI's output.

The project-scope adapters ``github-copilot``, ``grok-build``, ``muse-code``,
``windsurf``, ``zed``, ``codebuddy``, ``kiro`` and ``trae`` write Apothem's
skills, and the rules and templates they cite, to folders in the user home.
``codex`` writes the same folders. Several installs, in several projects, can
hold one folder, so the install ledger is the reference counter and this module
reads it to say, in the operator's words:

* where an install writes outside ``--project`` (:func:`user_level_write_advisory`,
  :func:`shared_folders`);
* which installs use a shared folder now, and which one is its owner of record
  (:func:`ledger_holders`);
* what an uninstall keeps because another install still uses it, and what it
  removes (:func:`preview_uninstall`, :func:`uninstall_advisories`);
* why ``verify`` failed for a user-level folder (:func:`verify_hint`).

Everything here reads the ledger and the filesystem and writes nothing. A ledger
that cannot be read never turns into a claim that a folder is unused: the
callers keep the folder and say so.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_keys import same_folder
from apothem.harnesses._shared.install_driver_planvalidation import (
    user_level_entry_ok,
)
from apothem.harnesses._shared.install_driver_shared import SKILL_MODES, path_key
from apothem.harnesses._shared.install_driver_skillguard import (
    UNLISTED,
    UNPROVEN,
    SkillGuard,
    unproven_advice,
)
from apothem.lib import install_ledger
from apothem.lib.harness_builtin_names import reserved_names
from apothem.lib.harness_registry import (
    SHARED_ROOTS,
    SUPPORTED_PACKAGE_KEYS,
    get_harness_entry,
    public_id_for_package_key,
)
from apothem.lib.next_command import inline_command
from apothem.lib.propagation import resolve_target, user_home

_SHOWN = 3  # Installs named in one message before "and N more".
_LEDGER_ERRORS = (install_ledger.LedgerError, OSError, ValueError)


def _tilde(path: Path) -> str:
    """Return *path* as ``~/...`` when it is under the home, else as written.

    Messages name ``~`` rather than the operator's home so a copied report holds
    no username.
    """
    try:
        relative = path.relative_to(user_home())
    except ValueError:
        return str(path)
    return f"~/{relative.as_posix()}/"


def _names(labels: Sequence[str]) -> str:
    """Return *labels* joined for a message, with a count past :data:`_SHOWN`."""
    shown = ", ".join(labels[:_SHOWN])
    extra = len(labels) - _SHOWN
    return f"{shown} and {extra} more" if extra > 0 else shown


def user_level_dirs(harness_id: str) -> tuple[Path, ...]:
    """List the folders in the user's home that a harness's install writes.

    They come from the ``${USER_HOME}`` entries of the harness's manifest.

    Args:
        harness_id: The harness, as the user types it.

    Returns:
        The folders, each once, in the manifest's order; empty without such an entry.
    """
    try:
        rules = install_driver.load_rules(get_harness_entry(harness_id).package_key)
    except (RuntimeError, KeyError):
        return ()
    found: dict[str, Path] = {}
    memo: dict[str, str] = {}  # each folder resolved once
    for entry in rules.install:
        if entry.user_level:
            folder = resolve_target(entry.target, harness_root=None, project_root=None)
            found.setdefault(path_key(folder, memo), folder)
    return tuple(found.values())


def existing_user_level_dirs(harness_id: str) -> list[str]:
    """Return the user-home folders *harness_id* writes that exist, as ``~/...``."""
    return [_tilde(folder) for folder in user_level_dirs(harness_id) if folder.is_dir()]


def is_project_scope(adapter: object) -> bool:
    """Return True for an adapter whose install root is the ``--project`` folder."""
    return callable(getattr(adapter, "resolve_output_path", None))


# The ledger as holders see it


@dataclass(frozen=True)
class _Install:
    """One install that is still in place, as the ledger has it.

    Attributes:
        harness: The harness, as the user types it.
        root: The folder it is installed in.
        since: When it was recorded.
        pairs: The key of each target, with the key of its folder.
        live: Whether *root* still exists.
    """

    harness: str
    root: str
    since: str
    pairs: frozenset[tuple[str, str]]  # (target key, key of its folder)
    live: bool

    @cached_property
    def targets(self) -> frozenset[str]:
        """Return the keys of the targets this install lists."""
        return frozenset(key for key, _ in self.pairs)

    @cached_property
    def parents(self) -> frozenset[str]:
        """Return the keys of the folders that hold those targets."""
        return frozenset(parent for _, parent in self.pairs)

    @property
    def label(self) -> str:
        """Return ``<harness id> (<root>)``."""
        return f"{self.harness} ({self.root})"

    def lists(self, key: str) -> bool:
        """Return True when this install lists *key*, or a direct child of it."""
        return key in self.targets or key in self.parents


@dataclass(frozen=True)
class LedgerView:
    """Every install that is still in place, for all harnesses, oldest first."""

    #: The installs.
    installs: tuple[_Install, ...]
    #: The folders resolved while the view was read (see :func:`path_key`),
    #: reused by its lookups; it lives as long as this view.
    memo: dict[str, str] = field(default_factory=dict, compare=False, repr=False)

    @classmethod
    def load(cls) -> LedgerView | None:
        """Read the ledgers; ``None`` when one cannot be read."""
        found: list[_Install] = []
        memo: dict[str, str] = {}  # one pass: each holding folder is resolved once
        try:
            for package_key in SUPPORTED_PACKAGE_KEYS:
                roots = dict.fromkeys(
                    record.root for record in install_ledger.read_records(package_key)
                )
                for root in roots:
                    record = install_ledger.current_install_record(
                        package_key, root=root
                    )
                    if record is None:
                        continue
                    pairs = frozenset(
                        (path_key(t.path, memo), path_key(Path(t.path).parent, memo))
                        for t in record.targets
                    )
                    found.append(
                        _Install(
                            harness=public_id_for_package_key(package_key),
                            root=root,
                            since=record.timestamp,
                            pairs=pairs,
                            live=Path(root).is_dir(),
                        )
                    )
        except _LEDGER_ERRORS:
            return None
        return cls(tuple(sorted(found, key=lambda install: install.since)), memo)

    def users_of(
        self, location: Path, *, exclude: _Install | None = None
    ) -> list[_Install]:
        """List the installs that wrote a path or something directly inside it.

        Args:
            location: The file or folder.
            exclude: An install to leave out.

        Returns:
            The installs, oldest first.
        """
        key = path_key(location, self.memo)
        return [i for i in self.installs if i is not exclude and i.lists(key)]

    def find(self, harness: str, root: Path) -> _Install | None:
        """Return the install of a harness at one folder.

        The folder must match letter for letter, as for the uninstall itself: a
        file system can hold ``Proj`` and ``proj`` as two installs. The same
        install under another spelling is left to :meth:`others`, so the preview
        says what the uninstall does.

        Args:
            harness: The harness, as the user types it.
            root: The folder it is installed in.

        Returns:
            The install, or None.
        """
        for install in self.installs:
            if install.harness == harness and install.root == str(root):
                return install
        return None

    def others(self, own: _Install) -> list[_Install]:
        """Return the installs other than *own*, oldest first.

        A record of *own*'s harness under another spelling of its folder is
        left out: the uninstall ends it with *own* (see
        :func:`~apothem.harnesses._shared.install_driver_keys.same_folder_roots`).
        """
        return [
            install
            for install in self.installs
            if install is not own
            and not (
                install.harness == own.harness and same_folder(install.root, own.root)
            )
        ]


def ledger_holders() -> Callable[[Path], Sequence[str]] | None:
    """Return a function mapping a folder to the installs that use it, or ``None``.

    The function gives the public ids of the installs whose current ledger
    record lists the folder or a child of it, oldest first, one per harness. An
    install whose project folder no longer exists is left out, as an uninstall
    leaves it out. ``None`` when a ledger cannot be read; the advisories then say
    only what the registry knows.
    """
    view = LedgerView.load()
    if view is None:
        return None
    ledger = view

    def holders(location: Path) -> Sequence[str]:
        return list(
            dict.fromkeys(i.harness for i in ledger.users_of(location) if i.live)
        )

    return holders


# Disclosure at install, update and dry run


def shared_folders(
    adapters: Sequence[tuple[str, object]],
) -> list[tuple[str, Path]]:
    """Return ``(harness id, folder)`` for the user-home folders project-scope *adapters* write.

    A project-scope install writes these outside ``--project``; the blast-radius
    preview lists them apart from the project files and the home-rooted adapters.
    """
    return [
        (harness_id, folder)
        for harness_id, adapter in adapters
        if is_project_scope(adapter)
        for folder in user_level_dirs(harness_id)
    ]


def user_level_write_advisory(harness_id: str) -> dict[str, object] | None:
    """Say which folders outside the project an install writes.

    The note comes with every install, update and dry run, so the user learns of
    the writes to the home folder. It never stops anything.

    Args:
        harness_id: The harness, as the user types it.

    Returns:
        The ``user_level_write`` row, or None for a harness that writes no such folder.
    """
    folders = user_level_dirs(harness_id)
    if not folders:
        return None
    tools = any(
        path_key(folder) == path_key(_registry_path(root.path))
        for folder in folders
        for root in SHARED_ROOTS
        if root.kind == "load" and root.path.startswith("~/")
    )
    shown = ", ".join(_tilde(folder) for folder in folders)
    audience = (
        "every project and by the other tools that load them"
        if tools
        else ("every project that installs it")
    )
    name = get_harness_entry(harness_id).display_name
    return {
        "harness": harness_id,
        "outcome": "advisory",
        "operation": "user_level_write",
        "paths": [str(folder) for folder in folders],
        "message": (
            f"{name} also writes outside --project: {shown} (shared by {audience}). "
            "A write failure there stops this install before the project changes. "
            "An uninstall keeps them while another Apothem install uses them."
        ),
    }


def _registry_path(path: str) -> Path:
    """Return the home path of a registry ``~/...`` *path*."""
    return user_home() / path[2:].rstrip("/")


# Uninstall


@dataclass(frozen=True)
class FolderUse:
    """How other installs use a folder that an uninstall would let go of.

    Attributes:
        folder: The folder in the user's home.
        total: How many entries of it the uninstalled harness wrote.
        kept: How many of them another install also lists, and so keeps.
        holders: The other installs that use the folder.
        stale: Those whose own folder is gone; they keep nothing.
    """

    folder: Path
    total: int
    kept: int
    holders: tuple[str, ...]
    stale: tuple[str, ...]


@dataclass(frozen=True)
class UninstallPreview:
    """What an uninstall keeps and removes in the user's home.

    Attributes:
        uses: One entry per folder the install wrote.
        unreadable: Whether a ledger could not be read, so that everything is kept.
    """

    uses: tuple[FolderUse, ...]
    unreadable: bool = False


def preview_uninstall(harness_id: str, root: Path) -> UninstallPreview | None:
    """Work out what an uninstall would keep in the user's home.

    It follows the uninstall's own rule: a recorded target goes, unless another
    install that is still in place lists it.

    Args:
        harness_id: The harness, as the user types it.
        root: The folder it is installed in.

    Returns:
        The preview, or None when the uninstall removes nothing there: the harness
        writes no such folder, or it has no install record.
    """
    folders = user_level_dirs(harness_id)
    if not folders:
        return None
    view = LedgerView.load()
    if view is None:
        return UninstallPreview(
            tuple(FolderUse(folder, 0, 0, (), ()) for folder in folders), True
        )
    own = view.find(harness_id, root)
    if own is None:
        return None
    others = view.others(own)
    live_keys = frozenset().union(*(o.targets for o in others if o.live))
    uses: list[FolderUse] = []
    for folder in folders:
        key = path_key(folder, view.memo)
        recorded = [t for t, parent in own.pairs if parent == key]
        if not recorded:
            continue
        kept = sum(1 for target in recorded if target in live_keys)
        under = [o for o in others if key in o.parents]
        uses.append(
            FolderUse(
                folder=folder,
                total=len(recorded),
                kept=kept,
                holders=tuple(o.label for o in under if o.live),
                stale=tuple(o.label for o in under if not o.live),
            )
        )
    return UninstallPreview(tuple(uses))


def uninstall_advisories(
    harness_id: str, preview: UninstallPreview | None
) -> list[dict[str, object]]:
    """Say what a finished uninstall kept and removed in the user's home.

    Each folder gets one row. ``retained`` names the installs that still use it,
    all of it or ``kept`` of its ``total`` entries. ``released`` says that no
    other install did, so it was removed. An install whose project folder is
    gone does not count, and the row says so. Like the install's notes, the rows
    have the outcome ``advisory`` and the operation ``shared_root``.

    Args:
        harness_id: The harness, as the user types it.
        preview: What :func:`preview_uninstall` returned.
    """
    if preview is None:
        return []
    advisories: list[dict[str, object]] = []
    for use in preview.uses:
        shown = _tilde(use.folder)
        if preview.unreadable:
            role = "retained"
            message = (
                f"{shown} was kept: the install ledger could not be read, so "
                "another Apothem install may still use it. Run apothem doctor, "
                "then remove the folder by hand if nothing uses it."
            )
        elif use.kept == 0:
            role = "released"
            message = f"{shown} was removed: no other Apothem install uses it."
        elif use.kept == use.total:
            role = "retained"
            message = (
                f"{shown} was kept: still used by {_names(use.holders)}. It is "
                "removed when the last Apothem install that uses it is uninstalled."
            )
        else:
            role = "retained"
            message = (
                f"{shown}: kept {use.kept} of {use.total} entries that "
                f"{_names(use.holders)} still use, and removed the rest."
            )
        if use.stale:
            message += (
                f" Ignored because its project folder no longer exists: "
                f"{_names(use.stale)}."
            )
        advisories.append(
            {
                "harness": harness_id,
                "outcome": "advisory",
                "operation": "shared_root",
                "role": role,
                "path": str(use.folder),
                "holders": list(use.holders),
                "stale": list(use.stale),
                "kept": use.kept,
                "total": use.total,
                "message": message,
            }
        )
    return advisories


# Verify


def verify_hint(
    harness_id: str,
    project_root: Path | None = None,
    harness_root: Path | None = None,
    *,
    project: Path | None = None,
    profile: Path | None = None,
    installed: bool = True,
) -> dict[str, object] | None:
    """Say why ``verify`` failed for the folders in the user's home.

    It looks for three causes the user can act on. A folder may be missing or
    hold no ``SKILL.md``, which ``apothem install`` repairs. A skill folder that
    no install record lists belongs to someone else until it is renamed or
    moved. One that only installs without a folder of their own list cannot be
    proven to be Apothem's.

    The last two come from the same check ``verify`` runs
    (:func:`user_level_entry_ok` with :class:`SkillGuard`), so a folder that
    already holds what this release writes is never named. That check needs the
    install's folder, and runs for a manifest entry only when none of its
    folders is missing.

    Args:
        harness_id: The harness, as the user types it.
        project_root: The install's folder, for a harness installed per project.
        harness_root: The install's folder, for a harness installed per user.
        project: The project to name in the commands.
        profile: The profile file to name in the commands, when ``--profile`` gave one.
        installed: Whether the harness is installed. If not, no command is suggested,
            because running it would install a tool the user did not ask for.

    Returns:
        The lists ``missing``, ``unlisted`` and ``unproven`` with a ``message``, or None
        when no cause applies.
    """
    try:
        package_key = get_harness_entry(harness_id).package_key
        rules = install_driver.load_rules(package_key)
    except (RuntimeError, KeyError):
        return None
    root = harness_root if harness_root is not None else project_root
    guard = SkillGuard.load()
    memo: dict[str, str] = {}  # each folder resolved once
    missing: dict[str, Path] = {}
    for entry in rules.install:
        if not entry.user_level:
            continue
        skill = entry.mode in SKILL_MODES
        reserved = reserved_names(package_key, entry)
        for folder in install_driver.generated_targets_for_entry(
            entry, harness_root=None, project_root=None, exclude=rules.exclude
        ):
            if folder.name in reserved:
                continue
            if not (folder / "SKILL.md" if skill else folder).exists():
                missing[path_key(folder, memo)] = folder
        if root is not None and skill:
            user_level_entry_ok(
                entry,
                rules,
                root=root,
                harness_root=harness_root,
                project_root=None if harness_root is not None else project_root,
                harness_name=package_key,
                guard=guard,
            )
    found: dict[str, dict[str, Path]] = {UNLISTED: {}, UNPROVEN: {}}
    for conflict in guard.conflicts if guard.readable else ():
        folder = Path(conflict.path)
        verdict = guard.verdict(folder)
        if verdict is not None:
            found[verdict][path_key(folder, memo)] = folder
    unlisted, unproven = found[UNLISTED], found[UNPROVEN]
    if not missing and not unlisted and not unproven:
        return None
    install, update = (
        inline_command(action, harness=harness_id, project=project, profile=profile)
        for action in ("install", "update")
    )
    parts: list[str] = []
    if missing:
        parts.append(
            f"{len(missing)} expected folder(s) are missing under "
            f"{_parents(missing.values())}; "
            + (
                f"run {install} to restore them"
                if installed
                else f"{harness_id} is not installed"
            )
        )
    if unlisted:
        parts.append(
            f"{len(unlisted)} skill folder(s) under {_parents(unlisted.values())} "
            "are not listed by any Apothem install and may belong to another "
            f"tool; rename or move them, then run {update}"
        )
    if unproven:
        parts.append(_unproven_message(unproven.values(), update))
    return {
        "missing": [str(p) for p in missing.values()],
        "unlisted": [str(p) for p in unlisted.values()],
        "unproven": [str(p) for p in unproven.values()],
        "message": "; ".join(parts),
    }


def _unproven_message(folders: Iterable[Path], command: str) -> str:
    """Return the hint for unproven skill folders, naming every one.

    The cause and the fix are the install warning's (:func:`unproven_advice`).
    *command* is the update to run.
    """
    shown = list(folders)
    where = _parents(shown)
    return (
        f"Apothem cannot prove it wrote {len(shown)} skill folder(s) under {where} "
        f"({', '.join(folder.name for folder in shown)}). For each one, "
        + unproven_advice(where, command)
    )


def _parents(folders: Iterable[Path]) -> str:
    """Return the distinct parent folders of *folders* as ``~/...`` text."""
    return ", ".join(dict.fromkeys(_tilde(folder.parent) for folder in folders))
