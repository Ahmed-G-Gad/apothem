"""Build the lifecycle functions and classes that the adapters share.

An adapter's ``install``, ``update``, ``uninstall``, ``verify`` and ``plan``
differ from another's only in the manifest key, the scope and a few settings.
The factories here take those and return the function or class, so that each
adapter's modules hold only what is its own. The work itself is in
:mod:`apothem.harnesses._shared.install_driver` and the modules next to it.
"""

from __future__ import annotations

import contextlib
import functools
import os
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from apothem.lib import home_write_guard, install_ledger
from apothem.lib.agent_turns import (
    agent_turn_limits,
    profile_turn_limits,
    unknown_agent_problems,
)
from apothem.lib.error_text import error_text
from apothem.lib.harness_registry import (
    package_key_for_public_id,
    public_id_for_package_key,
)
from apothem.lib.install_ledger import (
    OwnedEntry,
    install_spelling,
    move_install,
    recorded_root,
    uninstall_spelling,
)
from apothem.lib.profile import (
    ProfileValidationError,
    coerce_profile,
    load_profile_file,
    resolve_profile_path,
)
from apothem.lib.python_resolver import resolve_python_bin

from . import install_driver
from .install_driver import (
    MaterializationError,
    MaterializationResult,
    MaterializationRun,
)
from .install_driver_backup import refuse_bookkeeping_in_real_home
from .install_driver_blocks import stray_begin_install_warnings
from .install_driver_materialize import raise_on_error
from .install_driver_outcome import record_uninstall
from .install_driver_ownership import RelocatedFn
from .install_driver_reversal import removing_new_dirs_on_error
from .install_driver_shared import shared_scope
from .install_driver_types import _result, resolve_source
from .install_driver_written import kept_file_warnings
from .user_instructions_copy import remove_user_instructions, sync_user_instructions
from .user_setting import add_user_setting, remove_user_setting

# Lifecycle-delegate closure signatures shared by the class factories below.
_ProjectInstallFn = Callable[..., MaterializationRun]
_ProjectPlanFn = Callable[..., list[dict[str, str]]]
_ProjectUninstallFn = Callable[..., MaterializationRun]
_ProjectVerifyFn = Callable[..., bool]
_NativeInstallFn = Callable[..., MaterializationRun]
_NativeUninstallFn = Callable[[Path], MaterializationRun]
_NativeVerifyFn = Callable[[Path], bool]

# Type aliases for the wrapper closure signatures.
_UserScopeInstall = Callable[..., MaterializationRun]
_ProjectScopeInstall = Callable[..., MaterializationRun]
_UserScopeUpdate = Callable[[Path, dict[str, Any]], MaterializationRun]
_ProjectScopeUpdate = Callable[..., MaterializationRun]
_UserScopeVerify = Callable[[Path], bool]
_ProjectScopeVerify = Callable[..., bool]
_ProjectScopePlan = Callable[..., list[dict[str, str]]]
_MaterializeFn = Callable[[dict[str, Any]], str]
_RetiredFn = Callable[[dict[str, Any]], tuple[OwnedEntry, ...]]
_MaterializeAtFn = Callable[[Path, dict[str, Any]], str]
#: Maps a user-scope adapter's anchor path to its harness root.
RootOf = Callable[[Path], Path]


def anchor_parent(output_path: Path) -> Path:
    """Return the folder holding *output_path*: the default user-scope root.

    Most user-scope adapters keep their anchor at the top of their harness
    folder (``~/.claude/CLAUDE.md``). An adapter whose anchor sits deeper
    passes its own :data:`RootOf` to the factories below.
    """
    return output_path.parent


@dataclass(frozen=True)
class ExtraWrites:
    """Files that an install writes next to its native configuration.

    They are written inside the install pass, so the install record lists them,
    and an error in one undoes the pass. OpenClaw uses this.
    """

    # Gives, for the configuration's path, every file the install may write. The
    # folders it makes on the way are recorded, and an uninstall removes them.
    targets: Callable[[Path], tuple[Path, ...]]
    # Writes them, or reports what it would write when its last argument is
    # true. It returns one result per file, and any warnings. The install asks
    # for the preview before its first write and stops on an error in it.
    apply: Callable[[Path, dict[str, Any], bool], tuple[MaterializationResult, ...]]


# The returned functions become the adapter's public methods, so the texts below
# are what ``help(adapter.install)`` shows.
_UPDATE_DOC = """Write the harness's files again from the current profile.

    It does what ``install`` does.

    Args:
        output_path: The adapter's file, whose harness folder is updated.
        profile: The shared profile.
    """

_UPDATE_DOC_PROJECT = """Write the harness's files in a project again from the current profile.

    It does what ``install`` does.

    Args:
        output_path: Not used; every target is found from *project*.
        profile: The shared profile.
        project: The project folder.

    Raises:
        ValueError: Without a project.
    """


def make_update(install_fn: _UserScopeInstall) -> _UserScopeUpdate:
    """Return the ``update`` function of an adapter that installs in the home.

    Args:
        install_fn: The adapter's ``install``, which an update runs again.

    Returns:
        A function of the output path and the profile; it returns *install_fn*'s run.
    """

    def update(output_path: Path, profile: dict[str, Any]) -> MaterializationRun:
        return install_fn(output_path, profile)

    update.__doc__ = _UPDATE_DOC
    return update


def make_update_project(install_fn: _ProjectScopeInstall) -> _ProjectScopeUpdate:
    """Return the ``update`` function of an adapter that installs in a project.

    Args:
        install_fn: The adapter's ``install``, which an update runs again with the same
            ``project``. It records the folder resolved (see :func:`install_spelling`).

    Returns:
        A function of the output path, the profile and the ``project`` keyword; it
        returns *install_fn*'s run.
    """

    def update(
        output_path: Path,
        profile: dict[str, Any],
        *,
        project: Path | None = None,
    ) -> MaterializationRun:
        return install_fn(output_path, profile, project=project)

    update.__doc__ = _UPDATE_DOC_PROJECT
    return update


_VERIFY_DOC = """Tell whether every file of the install is present and valid.

    Args:
        output_path: The adapter's file, whose harness folder is checked.
    """

_VERIFY_DOC_PROJECT = """Tell whether every file of the install in a project is present and valid.

    Args:
        output_path: Not used; every target is found from *project*.
        project: The project folder.
    """

_INSTALL_DOC = """Install Apothem into the harness's folder.

    The profile goes into the instruction file's managed block, and the run
    into the install ledger.

    Args:
        output_path: The adapter's file, whose harness folder is installed into.
        profile: The shared profile.
        dry_run: True for a preview, which writes nothing.
    """

_INSTALL_DOC_PROJECT = """Install Apothem into a project.

    Args:
        output_path: Not used; every target is found from *project*.
        profile: The shared profile.
        project: The project folder.
        dry_run: True for a preview, which writes nothing.

    Raises:
        ValueError: Without a project.
    """

_INSTALL_DOC_NATIVE = """Render the harness's configuration and install Apothem's files.

    The configuration is the user's file, so their keys stay. The support
    files follow, and the run goes into the install ledger.

    Args:
        output_path: The configuration, in the folder to install into.
        profile: The shared profile.
        dry_run: True for a preview, which writes nothing.
    """

_PLAN_DOC = """Return what an install would write, without writing.

    Args:
        output_path: The adapter's file, whose harness folder is looked at.
    """

_PLAN_DOC_PROJECT = """Return what an install into a project would write, without writing.

    Args:
        output_path: Not used; every target is found from *project*.
        project: The project folder. Without it each target keeps the placeholder.
    """

_UNINSTALL_DOC = """Remove Apothem's files from the harness's folder.

    From a file of the user's only Apothem's block and keys go. Everything is
    backed up first.

    Args:
        output_path: The adapter's file, whose harness folder is cleaned.

    Returns:
        The run. A step that failed is an ``error`` result in it.
    """

_UNINSTALL_DOC_PROJECT = """Remove Apothem's files from a project.

    The project is spelled as the install record spells it. An install recorded
    under another spelling of the folder, such as a link, is first moved to the
    folder resolved, unless that one has an install of its own.

    Args:
        output_path: The adapter's file, from which the project is found when
            *project* is None.
        project: The project folder.

    Returns:
        The run. A step that failed is an ``error`` result in it.
    """

_UNINSTALL_DOC_NATIVE = """Remove Apothem's part of the configuration, then its files.

    Args:
        output_path: The configuration, in the folder to clean.

    Returns:
        The run. A step that failed is an ``error`` result in it.
    """


def make_verify_harness_root(
    harness_name: str, *, root_of: RootOf = anchor_parent
) -> _UserScopeVerify:
    """Return the ``verify`` function of an adapter that installs in the home.

    Args:
        harness_name: The adapter's folder name.
        root_of: Gives the harness folder for the adapter's file (see :data:`RootOf`).

    Returns:
        A function that is true when every manifest target is present and valid.
    """

    def verify(output_path: Path) -> bool:
        return install_driver.verify_install(
            harness_name, harness_root=root_of(output_path)
        )

    verify.__doc__ = _VERIFY_DOC
    return verify


def make_verify_project(harness_name: str) -> _ProjectScopeVerify:
    """Return a project-scope ``verify`` shim for the project-scope cluster.

    Args:
        harness_name: The harness's package name.

    Returns:
        The ``verify`` function, which returns ``False`` without a project.
    """

    def verify(output_path: Path, *, project: Path | None = None) -> bool:
        del output_path  # the manifest walk resolves targets from the project root
        if project is None:
            return False
        return install_driver.verify_install(
            harness_name, project_root=recorded_root(harness_name, project)
        )

    verify.__doc__ = _VERIFY_DOC_PROJECT
    return verify


def make_verify_native_config(harness_name: str) -> _UserScopeVerify:
    """Return a verify shim for the native-config (materializer) cluster.

    Args:
        harness_name: The harness's package name.

    Returns:
        The ``verify`` function, which also checks the rendered config file.
    """

    def verify(output_path: Path) -> bool:
        return install_driver.verify_install(
            harness_name,
            harness_root=output_path.parent,
            native_config=output_path,
        )

    verify.__doc__ = _VERIFY_DOC
    return verify


def make_user_scope_install(
    harness_name: str, *, root_of: RootOf = anchor_parent
) -> _UserScopeInstall:
    """Return the ``install`` function of an adapter without its own rendering.

    It runs the manifest install into the harness folder, writes the profile
    into the instruction file's managed block, and records the run. Claude Code
    has an ``install`` of its own, because it also writes ``CLAUDE.md`` and
    finds a Python interpreter for its hooks in between.

    Args:
        harness_name: The adapter's folder name.
        root_of: Gives the harness folder for the adapter's file (see :data:`RootOf`).

    Returns:
        The function. It returns the run it recorded; with ``dry_run`` it writes nothing
        and returns what the install would do.
    """

    def install(
        output_path: Path, profile: dict[str, Any], *, dry_run: bool = False
    ) -> MaterializationRun:
        root = root_of(output_path)
        if dry_run:
            return install_driver.run_install(
                harness_name,
                harness_root=root,
                profile=profile,
                dry_run=True,
            )
        # One lock from the first user-level write to the ledger record (a
        # no-op for a harness with no user-level entry).
        with shared_scope(harness_name):
            missing = install_driver.capture_missing_dirs(
                harness_name, harness_root=root, profile=profile
            )
            with removing_new_dirs_on_error(missing, harness_root=root):
                run = install_driver.run_install(
                    harness_name, harness_root=root, profile=profile
                )
            return install_driver.finalize_install(
                run, root=root, missing_before=missing
            )

    install.__doc__ = _INSTALL_DOC
    return install


def make_plan_harness_root(
    harness_name: str, *, root_of: RootOf = anchor_parent
) -> _ProjectPlanFn:
    """Return the ``plan`` function of an adapter that installs in the home.

    Args:
        harness_name: The adapter's folder name.
        root_of: Gives the harness folder for the adapter's file (see :data:`RootOf`).

    Returns:
        A function that gives the manifest's install list, without writing.
    """

    def plan(output_path: Path) -> list[dict[str, str]]:
        return install_driver.build_plan(
            harness_name, harness_root=root_of(output_path)
        )

    plan.__doc__ = _PLAN_DOC
    return plan


def make_uninstall(
    harness_name: str, *, root_of: RootOf = anchor_parent
) -> _NativeUninstallFn:
    """Return the ``uninstall`` function of an adapter that installs in the home.

    It removes the harness's manifest targets. From a file of the user's only
    Apothem's block or keys go, and each target is backed up first.

    Args:
        harness_name: The adapter's folder name.
        root_of: Gives the harness folder for the adapter's file (see :data:`RootOf`).

    Returns:
        The function. Its run holds one result per removal, then a warning for each path
        it kept.
    """

    def uninstall(output_path: Path) -> MaterializationRun:
        return MaterializationRun(
            harness=harness_name,
            dry_run=False,
            results=tuple(
                install_driver.run_uninstall(
                    harness_name, harness_root=root_of(output_path)
                )
            ),
        )

    uninstall.__doc__ = _UNINSTALL_DOC
    return uninstall


def make_user_scope_adapter(
    name: str,
    *,
    target_factory: Callable[[], Path],
    install_fn: _UserScopeInstall,
    plan_fn: _ProjectPlanFn,
    uninstall_fn: _NativeUninstallFn,
    update_fn: _UserScopeInstall,
    verify_fn: _NativeVerifyFn,
    class_name: str,
    root_of: RootOf = anchor_parent,
) -> type:
    """Return the class of an adapter that installs in the home.

    Its methods find the harness folder from ``output_path`` and call the
    functions given here. Unlike the class for a native configuration, it has a
    ``plan`` method.

    Args:
        name: The harness's public id.
        target_factory: Gives the path of the harness's file. It is called on every use
            of ``output_path``, because the home and variables such as ``CODEX_HOME``
            can change after the import, for example in a test.
        install_fn: The adapter's ``install``.
        plan_fn: Its ``plan``.
        uninstall_fn: Its ``uninstall``.
        update_fn: Its ``update``.
        verify_fn: Its ``verify``.
        class_name: The class's name, by which entry points and the discovery find it.
        root_of: Gives the harness folder for the adapter's file. The class offers it as
            ``harness_root_for``, which the command line reads (see
            ``apothem.cli._helpers._adapter_harness_root``).

    Returns:
        The class, not an instance of it.
    """
    _name = name

    class _UserScopeAdapter:
        @property
        def name(self) -> str:
            """Return the canonical kebab-case harness identifier."""
            return _name

        @property
        def output_path(self) -> Path:
            """Return the always-propagated singleton config file path.

            The adapter resolves the harness root from this anchor (see
            :meth:`harness_root_for`); ``is_installed()`` / ``verify()``
            resolve against it.
            """
            return target_factory()

        def harness_root_for(self, output_path: Path) -> Path:
            """Return the harness root for the anchor *output_path*."""
            return root_of(output_path)

        def install(self, profile: dict[str, Any]) -> MaterializationRun:
            """Materialize the harness configuration from the shared profile."""
            return install_fn(self.output_path, profile)

        def update(self, profile: dict[str, Any]) -> MaterializationRun:
            """Re-materialize the harness configuration from the updated profile."""
            return update_fn(self.output_path, profile)

        def preview(self, profile: dict[str, Any]) -> MaterializationRun:
            """Return what ``install`` would do, without writing anything."""
            return install_fn(self.output_path, profile, dry_run=True)

        def plan(self, output_path: Path | None = None) -> list[dict[str, str]]:
            """Return the manifest-driven propagation plan without writing."""
            return plan_fn(output_path or self.output_path)

        def uninstall(self) -> MaterializationRun:
            """Remove the harness configuration file if present."""
            return uninstall_fn(self.output_path)

        def is_installed(self) -> bool:
            """Return True if this harness root carries an Apothem install."""
            return install_driver.detect_install(
                package_key_for_public_id(_name),
                harness_root=root_of(self.output_path),
            )

        def verify(self) -> bool:
            """Return True if the installed configuration is valid."""
            return verify_fn(self.output_path)

    _UserScopeAdapter.__name__ = class_name
    _UserScopeAdapter.__qualname__ = class_name
    _UserScopeAdapter.__doc__ = (
        f"{class_name} — implements :class:`~apothem.harnesses.HarnessAdapter`."
    )
    return _UserScopeAdapter


#: Resolves the install-time ``${NAME}`` template tokens for one install pass.
ContentTokens = Callable[[], Mapping[str, str]]


def python_bin_tokens() -> dict[str, str]:
    """Return the ``${PYTHON_BIN}`` token: the interpreter hook commands run under.

    The resolver both locates and version-probes a real CPython, and raises
    :class:`RuntimeError` when none is found, so it is a callable the install
    invokes (see :data:`ContentTokens`) and never a value read at import.
    """
    return {"PYTHON_BIN": resolve_python_bin().as_posix()}


def call_operator(*, windows: bool) -> str:
    """Return what a PowerShell command line needs before a quoted program path.

    PowerShell reads a line that starts with a quoted string as an expression, so
    ``"C:/py/python.exe" "script.py"`` is a parse error and ``& "C:/py/python.exe"
    "script.py"`` runs the program. ``sh`` reads that call operator as a syntax
    error, so the prefix is added only for a Windows host: the Grok Build desktop
    app runs hook commands through PowerShell there
    (https://docs.grok.com/build/agents-window/hooks, retrieved 2026-12-21).
    """
    return "& " if windows else ""


def _on_windows() -> bool:
    """Return True on Windows; the platform seam the tests monkeypatch."""
    return os.name == "nt"


def python_call_tokens() -> dict[str, str]:
    """Return ``${PYTHON_BIN}`` and the ``${CALL_OP}`` that precedes it on this host.

    For a harness whose hook file holds a single command string that its Windows
    build hands to PowerShell (Grok Build). The two tokens are rendered once per
    install, so the file is written in its final form for the host that wrote it,
    as the interpreter path is.
    """
    return {**python_bin_tokens(), "CALL_OP": call_operator(windows=_on_windows())}


@contextmanager
def _rendering_tokens(resolve: ContentTokens | None) -> Iterator[None]:
    """Render the tokens *resolve* returns into every template inside the block.

    The tokens are resolved on entry, before anything is written, so a failure
    to resolve one leaves the project untouched. With no *resolve* the block
    adds nothing, and the install renders exactly the placeholders the root
    paths supply.
    """
    if resolve is None:
        yield
        return
    with install_driver.content_tokens(**resolve()):
        yield


def make_project_scope_install(
    harness_name: str,
    *,
    error_message: str,
    content_tokens: ContentTokens | None = None,
    agents_operation: str | None = None,
) -> _ProjectScopeInstall:
    """Return the ``install`` function of an adapter that installs in a project.

    *error_message* is the adapter's distinct ``--project`` rejection message.

    *content_tokens*, when given, is called once per install (the preview
    included) before anything is written, and the ``${NAME}`` tokens it
    returns, such as ``${PYTHON_BIN}`` from :func:`python_bin_tokens`, are
    rendered into every template the install writes. The adapter's ``update``
    is built on this install, so it renders the same tokens. Left ``None``,
    the install is unchanged.

    *agents_operation*, for a harness whose agent files have a turn limit, is the
    manifest operation that writes them. The install then renders the profile's
    ``agents.max_turns`` limits and reports an entry that names no shipped agent.

    Args:
        harness_name: The adapter's folder name.
        error_message: The text of the error for a call without a project.
        content_tokens: Called once per install or preview, before anything is written.
            The ``${NAME}`` tokens it returns, such as ``${PYTHON_BIN}`` from
            :func:`python_bin_tokens`, are filled in every template. The adapter's
            ``update`` runs this install, so it fills them too.
        agents_operation: For a harness whose agent files have a turn limit, the
            manifest operation that writes them. The install then writes the profile's
            ``agents.max_turns`` limits and reports an entry that names no agent of
            Apothem's.

    Returns:
        The function, which raises ``ValueError`` without a project.
    """

    def install(
        output_path: Path,
        profile: dict[str, Any],
        *,
        project: Path | None = None,
        dry_run: bool = False,
    ) -> MaterializationRun:
        del output_path  # resolved per-entry from manifest + project root
        if project is None:
            raise ValueError(error_message)
        if agents_operation is None:
            return write(profile, project=project, dry_run=dry_run)
        limits = profile_turn_limits(
            coerce_profile(profile).for_harness(public_id_for_package_key(harness_name))
        )
        with agent_turn_limits(limits):
            run = write(profile, project=project, dry_run=dry_run)
        agents_dir = resolve_source("agents")
        return run.extend(
            [
                _result("warning", agents_operation, agents_dir, message)
                for message in unknown_agent_problems(agents_dir, limits)
            ]
        )

    def write(
        profile: dict[str, Any], *, project: Path, dry_run: bool
    ) -> MaterializationRun:
        # A Python caller passes the folder as typed (a link, ``~``); the CLI
        # passes it resolved. A preview reads the install record under the
        # spelling it has; an install writes and records the folder resolved,
        # so no record stays under a link that may later be removed. An
        # install recorded another way moves to that spelling once the plan
        # passed validation, so a refused install leaves the ledger as it was.
        with _rendering_tokens(content_tokens):
            if dry_run:
                preview = install_driver.run_install(
                    harness_name,
                    project_root=recorded_root(harness_name, project),
                    profile=profile,
                    dry_run=True,
                )
                return preview.extend(
                    [
                        *add_user_setting(harness_name, dry_run=True),
                        *sync_user_instructions(
                            harness_name, profile, project=project, dry_run=True
                        ),
                    ]
                )
            project, moving = install_spelling(harness_name, project)
            move = (
                None
                if moving is None
                else functools.partial(move_install, harness_name, moving, project)
            )
            # One lock from the first user-level write to the ledger record (a
            # no-op for a harness with no user-level entry).
            with shared_scope(harness_name):
                missing = install_driver.capture_missing_dirs(
                    harness_name, project_root=project, profile=profile
                )
                with removing_new_dirs_on_error(missing, project_root=project):
                    run = install_driver.run_install(
                        harness_name,
                        project_root=project,
                        profile=profile,
                        before_writes=move,
                    )
                run = install_driver.finalize_install(
                    run, root=project, missing_before=missing
                )
            # After the record and its lock: each has a record of its own.
            return run.extend(
                [
                    *add_user_setting(harness_name),
                    *sync_user_instructions(harness_name, profile, project=project),
                ]
            )

    install.__doc__ = _INSTALL_DOC_PROJECT
    return install


def make_project_scope_plan(harness_name: str) -> _ProjectScopePlan:
    """Return a project-scope ``plan`` shim for the rules-only cluster.

    Args:
        harness_name: The harness's package name.

    Returns:
        The ``plan`` function; without a project its targets keep the placeholder.
    """

    def plan(output_path: Path, *, project: Path | None = None) -> list[dict[str, str]]:
        del output_path  # resolved per-entry from manifest + project root
        if project is not None:
            project = recorded_root(harness_name, project)
        return install_driver.build_plan(harness_name, project_root=project)

    plan.__doc__ = _PLAN_DOC_PROJECT
    return plan


def make_project_scope_uninstall(
    harness_name: str, *, relative_target: Path
) -> _ProjectUninstallFn:
    """Return the ``uninstall`` function of an adapter that installs in a project.

    The root is then spelled as the install record spells it, after an install
    recorded under another spelling of the folder is moved to the folder
    resolved (see :func:`uninstall_spelling`).

    Args:
        harness_name: The adapter's folder name.
        relative_target: The adapter's file, below the project. A direct call without
            ``project`` finds the root by going up from ``output_path`` as many levels
            as this path has parts, so it stays right when the path changes.

    Returns:
        The function. Its run holds one result per removal, then a warning for each path
        it kept.
    """
    _depth = len(relative_target.parts) - 1

    def uninstall(
        output_path: Path, *, project: Path | None = None
    ) -> MaterializationRun:
        # Spelled as the install record spells it. An install recorded under
        # another spelling of the folder, such as a link, moves to the folder
        # resolved first, as an install moves it, so an uninstall that does
        # not finish is recorded where the next run finds it once the link
        # is removed.
        project_root, moving = uninstall_spelling(
            harness_name,
            project if project is not None else output_path.parents[_depth],
        )
        home_write_guard.refuse_project_root_at_home(
            project_root, operation="uninstall"
        )
        if moving is not None:
            move_install(harness_name, moving, project_root)
        return MaterializationRun(
            harness=harness_name,
            dry_run=False,
            results=(
                *install_driver.run_uninstall(harness_name, project_root=project_root),
                *remove_user_setting(harness_name),
                *remove_user_instructions(harness_name),
            ),
        )

    uninstall.__doc__ = _UNINSTALL_DOC_PROJECT
    return uninstall


def _native_allowed_root(output_path: Path) -> Path:
    """Return the allowed-write boundary for a native config at *output_path*.

    The same boundary :func:`install_driver.run_install` uses for the harness
    root ``output_path.parent``: its parent (the home directory for a
    user-scope harness). Backups are keyed relative to this boundary and
    :func:`install_driver.restore_backup` rebuilds paths from it, so the native
    config's backup must use it too — keying it relative to the harness root
    instead restored the operator's config one directory too high.
    """
    return install_driver._allowed_write_root(output_path.parent, None)


def _retired_at_uninstall(retired_fn: _RetiredFn | None) -> tuple[OwnedEntry, ...]:
    """Return the retired entries an uninstall checks, from the shared profile.

    Uninstall carries no profile, so the values an earlier release wrote are
    rendered from the shared profile at its default path: the profile an
    update without ``--profile`` migrates with. When that profile is absent or
    invalid they are rendered from an empty profile, so only an entry that does
    not depend on profile values (the opencode legacy rules glob) is checked;
    a profile-derived entry (the hermes MCP map) renders as nothing and the
    operator's file keeps it.
    """
    if retired_fn is None:
        return ()
    try:
        profile = load_profile_file(resolve_profile_path(None)).to_dict()
    except ProfileValidationError:
        profile = {}
    return retired_fn(profile)


def _record_stopped_prepass(
    harness_name: str, root: Path, done: tuple[MaterializationResult, ...]
) -> MaterializationRun | None:
    """Record an unfinished uninstall when the pre-pass *done* changed a file.

    Called while the native-config step raises (a refusal of the real-home
    guard, any other error, or a stop such as Ctrl-C), in every run, not only
    while pytest runs, so the backups the pre-pass took stay referenced.
    Returns the run so far, for the caller to raise as a stopped uninstall:
    *done*, a warning that names the ledger when appending the record fails,
    and the files a removal in *done* kept. Returns ``None`` when *done*
    changed nothing and took no backup: no record is due, and the ledger stays
    as it was. A stop in the shared pass, by contrast, is recorded even then
    (see :func:`install_driver.run_uninstall`).

    Only an :class:`OSError` or a
    :class:`~apothem.lib.install_ledger.LedgerError` that escapes writing the
    record is dropped, with no warning, so the caller's error still
    propagates: a refusal of the record (the guard's error is an
    :class:`OSError`), or a failure to read the install record or the
    ledger. Any other error raised there (a ``TypeError``, say, or Ctrl-C)
    is not caught: it propagates in place of the caller's error, which
    Python chains to it as its context, and the caller raises no stopped
    uninstall, so no run reaches the CLI.
    """
    if not any(result.changed or result.backup_path is not None for result in done):
        return None
    unrecorded: list[MaterializationResult] = []
    with contextlib.suppress(OSError, install_ledger.LedgerError):
        unrecorded = record_uninstall(
            harness_name,
            root,
            install_ledger.current_install_record(harness_name, root=root),
            list(done),
            finished=False,
            own=[],
        )
    results = [*done, *unrecorded]
    return MaterializationRun(
        harness_name, False, (*results, *kept_file_warnings(results))
    )


def make_native_config_uninstall(
    harness_name: str,
    materialize_fn: _MaterializeFn,
    *,
    apothem_keys: frozenset[str] = frozenset(),
    retired_fn: _RetiredFn | None = None,
    relocated_fn: RelocatedFn | None = None,
    materialize_at: _MaterializeAtFn | None = None,
    before_fn: Callable[[Path], tuple[MaterializationResult, ...]] | None = None,
) -> _NativeUninstallFn:
    """Return the ``uninstall`` function of an adapter with a native configuration.

    The rendered configuration is no manifest entry, so Apothem's part is taken
    out of it here. The ledger says which entries those are; for an install from
    before it did, they are found by comparing with what the adapter renders
    from an empty profile. The shared driver then removes the support files.

    The steps of *before_fn* come first and decide how the uninstall ends:

    (1) When it reports an ``error``, which the user has to clear by hand, the
    uninstall is recorded as unfinished with the backups it took, and its
    results are returned at once, before the configuration or the support files
    change. A warning names the ledger when that record cannot be written. The
    next uninstall, after the fix, does the whole job.

    (2) Otherwise its results join the uninstall's, and their paths are not
    handled again. A ``blocked`` warning, for a file of Apothem's behind a link,
    leaves the uninstall unfinished like any other.

    (3) When the configuration step stops after it changed files elsewhere, the
    uninstall is first recorded as unfinished with their backups, whether a
    refusal of the real-home guard, another error or Ctrl-C stopped it. When it
    changed nothing and took no backup, nothing is recorded, so the ledger stays
    as it was; a stop in the shared pass is recorded even then.

    (4) An ordinary error is raised as a :class:`MaterializationError` that
    carries its results, caused by that error, as in the shared driver. The
    command line then reports what was removed or found together with the error.
    A refusal and Ctrl-C are raised as they are.

    (5) An exception inside *before_fn* itself records nothing. The files it
    changed keep their backups, but no record names them.

    A backup root or ledger in a protected folder is refused before any of this.

    Args:
        harness_name: The adapter's folder name.
        materialize_fn: Renders the configuration from a profile.
        apothem_keys: Top-level keys to remove whole from an install recorded before
            owned entries were. Every current adapter leaves it empty.
        retired_fn: Gives the entries an earlier release wrote that this one does not
            render. They are removed under the rule of an update: only while they hold
            the exact value (see :func:`_retired_at_uninstall` for the profile they are
            rendered from).
        relocated_fn: Tells where the harness may have moved the entries that the record
            says Apothem owns.
        materialize_at: Renders the configuration from its path as well, for one that
            names its own folder. It replaces *materialize_fn*.
        before_fn: Removes files next to the configuration, such as OpenClaw's rules
            files in its workspaces.

    Returns:
        The function. Its run holds what *before_fn* did, then the configuration's
        result, then those of the support files.
    """

    @install_driver.backup_session()
    def uninstall(output_path: Path) -> MaterializationRun:
        refuse_bookkeeping_in_real_home(harness_name, operation="uninstall")
        before = before_fn(output_path) if before_fn is not None else ()
        if any(result.outcome == "error" for result in before):
            # Something the operator has to clear by hand: stop before the
            # native config or the support tree changes. What before_fn did
            # change (an earlier workspace's rules file) was backed up, so the
            # unfinished uninstall is recorded with those backups: retention
            # keeps them, and the next run continues from the same install.
            root = output_path.parent
            unrecorded: list[MaterializationResult] = []
            try:
                unrecorded = record_uninstall(
                    harness_name,
                    root,
                    install_ledger.current_install_record(harness_name, root=root),
                    list(before),
                    finished=False,
                    own=[],
                )
            except home_write_guard.RealHomeWriteError:
                raise  # a refusal during a test, not a ledger problem
            except (OSError, install_ledger.LedgerError):
                unrecorded = []
            return MaterializationRun(
                harness=harness_name, dry_run=False, results=(*before, *unrecorded)
            )
        try:
            native = install_driver.surgically_remove_materialized_config(
                output_path,
                materialize_at(output_path, {})
                if materialize_at is not None
                else materialize_fn({}),
                install_root=output_path.parent,
                harness_name=harness_name,
                allowed_root=_native_allowed_root(output_path),
                apothem_keys=apothem_keys,
                retired=_retired_at_uninstall(retired_fn),
                relocated=relocated_fn,
            )
        except BaseException as exc:
            stopped = _record_stopped_prepass(harness_name, output_path.parent, before)
            if not isinstance(exc, Exception) or isinstance(
                exc, home_write_guard.RealHomeWriteError
            ):
                raise
            if stopped is None:
                # before_fn changed nothing, so no record is due; its results
                # (Apothem's file behind a link, say, or none) still go out.
                stopped = MaterializationRun(harness_name, False, before)
            # Hand the CLI what before_fn removed or found, so it reports it
            # with the error, as run_uninstall does for its own pass. Every
            # ordinary error goes out this way, so the same error reads the
            # same whether or not before_fn found something.
            raise MaterializationError(
                f"uninstall stopped: {error_text(exc)}", stopped
            ) from exc
        prior = (*before, *((native,) if native is not None else ()))
        removed = install_driver.run_uninstall(
            harness_name, harness_root=output_path.parent, prior_results=prior
        )
        return MaterializationRun(
            harness=harness_name, dry_run=False, results=(*prior, *removed)
        )

    uninstall.__doc__ = _UNINSTALL_DOC_NATIVE
    return uninstall


def make_native_config_install(
    harness_name: str,
    materialize_fn: _MaterializeFn,
    *,
    harness_id: str,
    render_tokens: bool = False,
    support_profile: bool = False,
    retired_fn: _RetiredFn | None = None,
    relocated_fn: RelocatedFn | None = None,
    materialize_at: _MaterializeAtFn | None = None,
    extra_writes: ExtraWrites | None = None,
) -> _UserScopeInstall:
    """Return the ``install`` function of an adapter with a native configuration.

    It renders the configuration, checks the profile document, and makes one
    install pass that writes the configuration first and the profile document
    last. Everything it replaces is backed up into one set (see
    :func:`~install_driver.backup_session`). A profile document or extra file
    that Apothem may not write, because it is a link or not UTF-8 text, stops
    the install before anything is written. One whose write fails later undoes
    the whole pass, with the folders it created.

    Args:
        harness_name: The adapter's folder name.
        materialize_fn: Renders the configuration from a profile.
        harness_id: The harness's public id.
        render_tokens: Whether to fill install-time tokens in the rendered text (see
            :func:`install_driver.render_content_tokens`).
        support_profile: Whether the install of the support files gets the profile.
        retired_fn: Gives, for a profile, the entries an earlier release wrote that this
            one does not, so that an update removes them.
        relocated_fn: Tells where the harness may have moved the entries Apothem owns,
            so that an update takes them out there before it writes them in place.
        materialize_at: Renders the configuration from its path as well, for one that
            depends on what the user's file holds or on its folder. It replaces
            *materialize_fn* for the install; elsewhere that one still shows which part
            is Apothem's.
        extra_writes: Files written next to the configuration (see
            :class:`ExtraWrites`).

    Returns:
        The function. It holds the user-level lock, except for a preview, which writes
        nothing and gives the result for the configuration with its diff, the support
        files, the profile document and the data stores. The run has the configuration's
        result first and those of *extra_writes* last.
    """

    @install_driver.backup_session()
    def install(
        output_path: Path, profile: dict[str, Any], *, dry_run: bool = False
    ) -> MaterializationRun:
        missing = install_driver.capture_missing_dirs(
            harness_name,
            harness_root=output_path.parent,
            profile=profile,
            extra=(
                output_path,
                output_path.parent / install_driver.PROFILE_DOCUMENT_RELATIVE,
                *(extra_writes.targets(output_path) if extra_writes else ()),
            ),
        )
        content = (
            materialize_at(output_path, profile)
            if materialize_at is not None
            else materialize_fn(profile)
        )
        if render_tokens:
            content = install_driver.render_content_tokens(
                content, harness_root=output_path.parent
            )

        def native_config() -> tuple[MaterializationResult, ...]:
            return (
                install_driver.apply_operator_owned_content(
                    output_path,
                    content,
                    install_root=output_path.parent,
                    harness_name=harness_name,
                    allowed_root=_native_allowed_root(output_path),
                    retired=retired_fn(profile) if retired_fn is not None else (),
                    relocated=relocated_fn,
                    dry_run=dry_run,
                ),
            )

        def profile_document(preview: bool) -> MaterializationResult:
            return install_driver.project_profile_document(
                output_path.parent,
                harness_id=harness_id,
                harness_name=harness_name,
                profile=profile,
                dry_run=preview,
            )

        def closing_writes() -> tuple[MaterializationResult, ...]:
            written = profile_document(dry_run)
            return (
                written,
                # The support run already lists the notes for its own files.
                *stray_begin_install_warnings([written], dry_run=dry_run),
                *(
                    extra_writes.apply(output_path, profile, dry_run)
                    if extra_writes
                    else ()
                ),
            )

        raise_on_error(harness_name, [profile_document(True)], dry_run=dry_run)
        if extra_writes is not None:
            previewed = extra_writes.apply(output_path, profile, True)
            refused = [item for item in previewed if item.outcome == "error"]
            raise_on_error(harness_name, refused, dry_run=dry_run)
        with removing_new_dirs_on_error(
            () if dry_run else missing, harness_root=output_path.parent
        ):
            run = install_driver.run_install(
                harness_name,
                harness_root=output_path.parent,
                profile=profile if support_profile else None,
                dry_run=dry_run,
                opening_writes=native_config,
                closing_writes=closing_writes,
            )
        if dry_run:
            return run
        return install_driver.finalize_install(
            run, root=output_path.parent, missing_before=missing
        )

    def locked_install(
        output_path: Path, profile: dict[str, Any], *, dry_run: bool = False
    ) -> MaterializationRun:
        if dry_run:
            return install(output_path, profile, dry_run=True)
        with shared_scope(harness_name):
            return install(output_path, profile)

    locked_install.__doc__ = _INSTALL_DOC_NATIVE
    return locked_install


def make_project_scope_adapter(
    name: str,
    *,
    error_label: str,
    relative_target: Path,
    install_fn: _ProjectInstallFn,
    plan_fn: _ProjectPlanFn,
    uninstall_fn: _ProjectUninstallFn,
    update_fn: _ProjectInstallFn,
    verify_fn: _ProjectVerifyFn,
    class_name: str,
) -> type:
    """Return the class of an adapter that installs in a project.

    It has ``requires_project`` set, finds its file below the ``--project``
    folder, and its methods call the functions given here.

    Args:
        name: The harness's public id.
        error_label: The adapter's folder name, for the error of
            ``resolve_output_path``, such as ``github_copilot``.
        relative_target: The adapter's file, below the project. ``output_path`` gives it
            as it is.
        install_fn: The adapter's ``install``.
        plan_fn: Its ``plan``.
        uninstall_fn: Its ``uninstall``.
        update_fn: Its ``update``.
        verify_fn: Its ``verify``.
        class_name: The class's name, by which entry points and the discovery find it.

    Returns:
        The class, not an instance of it.
    """
    _relative = relative_target
    _error = error_label
    _name = name

    class _ProjectScopeAdapter:
        #: Opt-in to the project-scope adapter contract.
        requires_project: bool = True

        @property
        def name(self) -> str:
            """Return the canonical kebab-case harness identifier."""
            return _name

        @property
        def output_path(self) -> Path:
            """Return a display-only sentinel relative path."""
            return _relative

        def resolve_output_path(self, project: Path | None) -> Path:
            """Return the concrete on-disk target under the project root."""
            if project is None:
                raise ValueError(
                    f"{_error} adapter requires --project <path> to resolve output_path"
                )
            return project / _relative

        def install(
            self, profile: dict[str, Any], *, project: Path | None = None
        ) -> MaterializationRun:
            """Materialize the harness configuration into the project root."""
            output_path = self.resolve_output_path(project)
            return install_fn(output_path, profile, project=project)

        def update(
            self, profile: dict[str, Any], *, project: Path | None = None
        ) -> MaterializationRun:
            """Re-materialize the harness configuration into the project root."""
            output_path = self.resolve_output_path(project)
            return update_fn(output_path, profile, project=project)

        def preview(
            self, profile: dict[str, Any], *, project: Path | None = None
        ) -> MaterializationRun:
            """Return what ``install`` would do, without writing anything."""
            output_path = self.resolve_output_path(project)
            return install_fn(output_path, profile, project=project, dry_run=True)

        def plan(
            self,
            output_path: Path | None = None,
            *,
            project: Path | None = None,
        ) -> list[dict[str, str]]:
            """Return the manifest-driven propagation plan without writing."""
            resolved = output_path or (
                self.resolve_output_path(project) if project is not None else _relative
            )
            return plan_fn(resolved, project=project)

        def uninstall(self, *, project: Path | None = None) -> MaterializationRun:
            """Remove the harness configuration file if present."""
            output_path = self.resolve_output_path(project)
            return uninstall_fn(output_path, project=project)

        def is_installed(self, *, project: Path | None = None) -> bool:
            """Return True if this project root carries an Apothem install."""
            if project is None:
                return False
            key = package_key_for_public_id(_name)
            return install_driver.detect_install(
                key, project_root=recorded_root(key, project)
            )

        def verify(self, *, project: Path | None = None) -> bool:
            """Return True if the installed configuration is valid."""
            if project is None:
                return False
            return verify_fn(self.resolve_output_path(project), project=project)

    _ProjectScopeAdapter.__name__ = class_name
    _ProjectScopeAdapter.__qualname__ = class_name
    _ProjectScopeAdapter.__doc__ = (
        f"{class_name} — implements :class:`~apothem.harnesses.HarnessAdapter`.\n\n"
        "    Project-scope adapter: opts into the ``requires_project`` contract\n"
        "    declared at :func:`apothem.cli._adapter_requires_project`. The CLI\n"
        "    threads the operator-supplied ``--project <path>`` value through\n"
        "    ``_invoke_with_project`` for every lifecycle method."
    )
    return _ProjectScopeAdapter


def make_native_config_adapter(
    name: str,
    *,
    target_factory: Callable[[], Path],
    install_fn: _NativeInstallFn,
    uninstall_fn: _NativeUninstallFn,
    update_fn: _NativeInstallFn,
    verify_fn: _NativeVerifyFn,
    class_name: str,
) -> type:
    """Return the class of an adapter with a native configuration.

    Its methods call the functions given here.

    Args:
        name: The harness's public id.
        target_factory: Gives the configuration's path. It is called on every use of
            ``output_path``, because the home can change after the import, for example
            in a test.
        install_fn: The adapter's ``install``.
        uninstall_fn: Its ``uninstall``.
        update_fn: Its ``update``.
        verify_fn: Its ``verify``.
        class_name: The class's name, by which entry points and the discovery find it.

    Returns:
        The class, not an instance of it.
    """
    _name = name

    class _NativeConfigAdapter:
        @property
        def name(self) -> str:
            """Return the canonical kebab-case harness identifier."""
            return _name

        @property
        def output_path(self) -> Path:
            """Return the target configuration file path."""
            return target_factory()

        def install(self, profile: dict[str, Any]) -> MaterializationRun:
            """Materialize the harness configuration from the shared profile."""
            return install_fn(self.output_path, profile)

        def update(self, profile: dict[str, Any]) -> MaterializationRun:
            """Re-materialize the harness configuration from the updated profile."""
            return update_fn(self.output_path, profile)

        def preview(self, profile: dict[str, Any]) -> MaterializationRun:
            """Return what ``install`` would do, without writing anything."""
            return install_fn(self.output_path, profile, dry_run=True)

        def uninstall(self) -> MaterializationRun:
            """Remove the harness configuration file if present."""
            return uninstall_fn(self.output_path)

        def is_installed(self) -> bool:
            """Return True if this harness root carries an Apothem install."""
            return install_driver.detect_install(
                package_key_for_public_id(_name),
                harness_root=self.output_path.parent,
            )

        def verify(self) -> bool:
            """Return True if the installed configuration is valid."""
            return verify_fn(self.output_path)

    _NativeConfigAdapter.__name__ = class_name
    _NativeConfigAdapter.__qualname__ = class_name
    _NativeConfigAdapter.__doc__ = (
        f"{class_name} implements :class:`~apothem.harnesses.HarnessAdapter`."
    )
    return _NativeConfigAdapter
