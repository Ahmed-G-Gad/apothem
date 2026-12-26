"""Factories for the thin per-adapter wrapper shims.

Every harness adapter's ``update.py`` / ``verify.py`` (and the project-scope
adapters' ``install.py`` / ``plan()`` plus the native-config adapters'
``install.py``) repeats byte-identical boilerplate that differs only by the
harness's manifest key, scope, and a handful of per-adapter deltas. This
module carries those wrapper shapes once as closure factories so each adapter
holds only its harness-specific identity; the heavy materialization logic
already lives in :mod:`apothem.harnesses._shared.install_driver` and its
sibling modules and is untouched here.

Behavior is identical to the hand-written shims these factories replace: the
returned closures call the same driver entry points with the same arguments
in the same order, so no rendered install output changes.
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
    """Files a native-config install writes beside its config (open_claw).

    ``targets`` returns, for the native config path, every file the install may
    write, so the directories it creates on the way are recorded and an
    uninstall removes them again. ``apply`` writes them (or, with ``dry_run``,
    reports what it would write) and returns one result per file plus any
    warnings. The install calls it with ``dry_run`` before its first write and
    stops on an error. The writes run inside the install pass, so the install
    record lists them and an error one of them returns undoes the pass.
    """

    targets: Callable[[Path], tuple[Path, ...]]
    apply: Callable[[Path, dict[str, Any], bool], tuple[MaterializationResult, ...]]


_UPDATE_DOC = """Re-materialize the harness configuration from the updated profile.

    Functionally equivalent to install; kept as a separate entry point
    so future update semantics (diff, backup-before-overwrite, etc.)
    can be added without changing the install contract."""

_UPDATE_DOC_PROJECT = (
    _UPDATE_DOC
    + " Threads the\n    operator-supplied ``project`` root through to the install entry."
)


def make_update(install_fn: _UserScopeInstall) -> _UserScopeUpdate:
    """Return a user-scope ``update`` shim delegating to *install_fn*.

    The returned closure has the identical contract and behavior as the
    hand-written user-scope ``update`` it replaces: ``return install(...)``.

    Returns:
        A function of the output path and the profile; it returns *install_fn*'s run.
    """

    def update(output_path: Path, profile: dict[str, Any]) -> MaterializationRun:
        return install_fn(output_path, profile)

    update.__doc__ = _UPDATE_DOC
    return update


def make_update_project(install_fn: _ProjectScopeInstall) -> _ProjectScopeUpdate:
    """Return a project-scope ``update`` shim delegating to *install_fn*.

    The returned closure threads the operator-supplied ``project`` keyword
    through to *install_fn*, matching the hand-written project-scope shim;
    the install records the folder resolved (see :func:`install_spelling`).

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


_VERIFY_DOC = """Return True when every manifest install-list target is present and valid.

    Delegates to the shared manifest-walk verifier: every install entry's
    resolved target must exist per its mode and parse if it is a JSON/YAML
    config. The harness root is ``output_path.parent``."""

_VERIFY_DOC_PROJECT = """Return True when every manifest install-list target is present and valid.

    Project-scope: the manifest walk resolves targets from the project root, so
    ``output_path`` (already resolved by the adapter wrapper) is unused here."""

# Docstrings for the install / plan / uninstall closures below. These are
# assigned onto the returned closure rather than written inline, matching
# ``_UPDATE_DOC`` / ``_VERIFY_DOC`` above: the closure becomes the adapter's
# public lifecycle method, so its ``__doc__`` is what an operator sees on
# ``help(adapter.install)`` — the enclosing factory's docstring is not reachable
# from there.
_INSTALL_DOC = """Materialize the profile into the harness's native configuration.

    Runs the manifest install against the harness root (``output_path.parent``),
    threading the profile into the instruction anchor's managed block, then
    records the run in the install ledger."""

_INSTALL_DOC_PROJECT = """Materialize the profile into the project's configuration.

    Project-scope: every target resolves from the operator-supplied ``project``
    root, so ``output_path`` is unused. Raises ``ValueError`` when ``project``
    is absent — a project-scope adapter has no user-scope fallback root."""

_INSTALL_DOC_NATIVE = """Render and write the harness's native config, then install support files.

    Materializes the native configuration from the profile, applies it as an
    operator-owned write, installs the manifest support subtree, and finalizes
    the run."""

_PLAN_DOC = """Return the install list without writing anything.

    Materializes the manifest against the harness root (``output_path.parent``)
    so a caller can preview every pending change before it lands."""

_PLAN_DOC_PROJECT = """Return the install list without writing anything.

    Project-scope: targets resolve from the ``project`` root, so ``output_path``
    is unused."""

_UNINSTALL_DOC = """Remove this harness's manifest targets, leaving no orphans.

    The shared driver strips only Apothem's managed block and keys, backing each
    target up under the Apothem backup root first, so operator-authored content
    in a shared file survives. Returns the run; a step that reports an error
    is an ``error`` result in it, so the uninstall is not reported as done."""

_UNINSTALL_DOC_PROJECT = """Remove this harness's manifest targets from the project root.

    The project root is the one the CLI supplied, or else the one derived from
    the adapter's declared relative target. It is spelled as the install
    record spells it, and an install recorded under another spelling of the
    folder, such as a link, is first moved to the folder resolved, unless the
    folder has an install of its own still in place. Returns the run; a step
    that reports an error is an ``error`` result in it."""

_UNINSTALL_DOC_NATIVE = """Remove the rendered native config and the manifest support subtree.

    The materializer-rendered config is not a manifest entry, so Apothem's
    structural contribution is identified by re-rendering from an empty profile
    and removed surgically before the shared driver cleans the support tree.
    Returns the run; a step that reports an error is an ``error`` result in it."""


def make_verify_harness_root(
    harness_name: str, *, root_of: RootOf = anchor_parent
) -> _UserScopeVerify:
    """Return a user-scope ``verify`` shim for the harness-root cluster.

    *root_of* maps the anchor path to the harness root (see :data:`RootOf`).

    Returns:
        The ``verify`` function, ``True`` when every manifest target is present and
        valid.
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
    """Return a user-scope ``install`` shim for the raw-propagation cluster.

    Builds the byte-identical ``finalize_install(run_install(...))`` install
    body the raw-propagation user-scope adapters (antigravity, codex) each
    hand-rolled: run the manifest install against the harness root resolved as
    ``output_path.parent``, threading the shared *profile* into the instruction
    anchor's managed block, then finalize (ledger-record) the run. Behavior is
    identical to the hand-written body — same driver calls, same argument order.

    The claude-code adapter is intentionally *not* on this shim: it interleaves
    a hand-rolled managed-block anchor write and a hook-interpreter resolution
    between ``run_install`` and ``finalize_install``, so it keeps a bespoke
    install body.

    *root_of* maps the anchor path to the harness root (see :data:`RootOf`).

    Returns:
        The ``install`` function. It returns the run it recorded in the ledger; with
        ``dry_run`` it writes nothing and returns what the install would do.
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
    """Return a user-scope ``plan`` shim for the harness-root cluster.

    Builds the byte-identical ``build_plan`` body the user-scope adapters
    (antigravity, claude_code, codex) each hand-rolled: materialize the
    manifest install list against the harness root resolved as
    ``output_path.parent`` (or *root_of* the anchor) without writing anything.

    Returns:
        The ``plan`` function; it returns the manifest's install list as mappings.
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
    """Return a user-scope ``uninstall`` shim for the harness-root cluster.

    Builds the byte-identical ``run_uninstall`` delegation the user-scope
    adapters (antigravity, claude_code, codex) each hand-rolled: surgically
    remove *harness_name*'s manifest targets under the harness root resolved as
    ``output_path.parent`` — the shared driver strips only Apothem's managed
    block / keys and backs each target up under the Apothem backup root.
    *root_of* maps the anchor path to the harness root (see :data:`RootOf`).

    Returns:
        The ``uninstall`` function. Its run holds one result per removal, then a
        warning for each path it kept.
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
    """Return a user-scope ``<Name>Adapter`` class exposing ``plan()``.

    Builds the byte-identical user-scope adapter class the raw-propagation
    cohort (antigravity, claude_code, codex) each hand-rolled. The class owns
    one ``output_path`` anchor, resolves the harness root as
    ``output_path.parent`` for its lifecycle methods, and additionally exposes a
    ``plan()`` method (the raw-propagation cohort's divergence from the
    native-config cohort, which has no ``plan``). Per-adapter deltas captured as
    parameters:

    - *name*: the canonical kebab-case identifier the ``name`` property returns.
    - *target_factory*: a zero-arg callable returning the absolute config-file
      anchor path; called lazily on every ``output_path`` access so a per-access
      ``Path.home()`` / ``$CODEX_HOME`` evaluation is preserved (eager
      evaluation at import would bind the operator's real home before test
      HOME-isolation could redirect it).
    - *class_name*: the ``__name__`` / ``__qualname__`` the returned class
      carries so entry-point and discovery resolution find ``<Name>Adapter``.
    - *root_of*: maps the anchor to the harness root (``output_path.parent``
      by default). The class exposes it as ``harness_root_for``, which the CLI
      reads (see ``apothem.cli._helpers._adapter_harness_root``).

    Behavior is identical to the hand-written classes: same ``name``, same
    ``output_path``, same method delegation and argument order, including the
    ``plan(output_path or self.output_path)`` fallback.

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
    """Return a project-scope ``install`` shim for the rules-only cluster.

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

    Returns:
        The ``install`` function, which raises ``ValueError`` without a project.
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
    """Return a project-scope ``uninstall`` shim for the rules-only cluster.

    Builds the ``run_uninstall`` delegation the project-scope adapters
    (codebuddy, gemini_cli, github_copilot, glm, grok_build, kiro, trae,
    windsurf, zed) each hand-rolled. The project root passes through when the CLI supplied
    it; on a direct module call without ``project`` the root is derived from the
    adapter's declared *relative_target* — the same sentinel path the adapter's
    ``resolve_output_path`` joins onto the project root — by ascending exactly as
    many parents as the target has path components. This replaces the
    hand-rolled ``output_path.parents[N]`` fallback whose ``N`` was a magic index
    that had to be kept in lockstep with *relative_target* by hand: a target of
    depth ``d`` (``d`` path components) means ``output_path`` is ``d`` levels
    below the project root, so the project root is ``output_path.parents[d - 1]``.
    Deriving ``d`` from *relative_target* keeps the correct root under any
    manifest-depth change, where a hardcoded index would silently derive the
    wrong root. Either root is then spelled as the install record spells it,
    after an install recorded under another spelling of the folder is moved
    to the folder resolved (see :func:`uninstall_spelling`).

    Returns:
        The ``uninstall`` function. Its run holds one result per removal, then a
        warning for each path it kept.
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
    """Return a native-config (materializer) ``uninstall`` shim.

    Builds the byte-identical ``surgically_remove_materialized_config`` +
    ``run_uninstall`` body the native-config adapters (hermes, open_claw,
    opencode, qwen_code) each hand-rolled. The materializer-rendered native
    config is not a manifest entry, so it is cleaned surgically here: the
    adapter's *materialize_fn* rendered from an empty profile identifies
    Apothem's structural contribution for an install recorded before
    ownership tracking (newer installs remove exactly the entries the ledger
    records), *apothem_keys* names top-level namespaces stripped wholesale
    from such an older install (empty — the driver default — for every
    current adapter) — and the manifest support subtree is then cleaned by
    the shared driver. *retired_fn* returns the entries an earlier release
    wrote that the current materializer no longer renders (hermes, opencode):
    an install from an earlier release that never updated has them removed
    under the same exact-value rule an update applies (see
    :func:`_retired_at_uninstall` for the profile they are rendered from).
    *relocated_fn* returns where the harness may have moved the entries the
    install record says Apothem owns (opencode); they are removed too.
    *materialize_at* renders that contribution from the config path as well, for
    a config that names its own folder (hermes); it replaces *materialize_fn*.
    *before_fn* removes files written beside the native config (open_claw's
    workspace rules files) first. When it reports an ``error`` (something the
    operator has to clear by hand), the uninstall records itself unfinished,
    with the backups *before_fn* took, and returns those results at once (with
    a warning that names the ledger when it cannot take that record), before
    it touches the native config or the support tree, so the next
    uninstall, after the fix, does the whole job. Otherwise its results join
    the uninstall's: their paths are not handled again, and a ``blocked``
    warning (Apothem's file behind a link) leaves the uninstall unfinished
    like any other. When the native-config step stops after *before_fn*
    changed files elsewhere, whatever stopped it (a refusal of the real-home
    guard, any other error, or Ctrl-C), the uninstall is recorded unfinished
    with their backups first, in every run, not only while pytest runs (the
    shared driver does the same for an error later on). When *before_fn*
    changed nothing and took no backup, nothing is recorded, also when it found
    Apothem's file behind a link, so the ledger stays as it was; a stop in the
    shared pass is recorded even then. Either way an ordinary error is raised
    as a :class:`MaterializationError` that carries *before_fn*'s results, with
    the error as its cause, as the shared driver raises one: the CLI reports
    what *before_fn* removed (a partial uninstall, exit 2) or found (Apothem's
    file behind a link, say) with the error, and the same error reads the same
    with or without such results. A refusal and Ctrl-C are always raised as
    they are. An exception inside *before_fn* itself records nothing: the files
    it changed before it keep their backups, but no record names them. A backup
    root or ledger in a protected folder is refused before *before_fn* runs.

    Returns:
        The ``uninstall`` function. Its run holds what *before_fn* did, then the
        native config's result, then those of the support files.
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
            raise MaterializationError(f"uninstall stopped: {exc}", stopped) from exc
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
    """Return a native-config (materializer) ``install`` shim.

    The pipeline is identical for every native-config adapter: materialize the
    native config, project capability warnings, apply the operator-owned write,
    raise on a write error, run the support install, drop its copies of the
    capability warnings, project the profile document, and finalize. Per-adapter deltas:

    - *render_tokens*: when True, the materialized content is passed through
      :func:`install_driver.render_content_tokens` against the harness root
      (qwen_code only).
    - *support_profile*: when True, the support ``run_install`` receives the
      ``profile`` keyword (qwen_code only).
    - *retired_fn*: returns, for a profile, the entries an earlier release of
      this adapter wrote that it no longer writes, so an update over such an
      install removes them (hermes, opencode).
    - *relocated_fn*: returns where the harness may have moved the entries
      Apothem owns, so an update strips them there before writing them in
      place (opencode).
    - *materialize_at*: when given, renders the native config from the config
      path as well as the profile, so the content can depend on what the
      operator's file already holds (open_claw, qwen_code) or on the folder it
      is in (hermes). It replaces
      *materialize_fn* for the install; *materialize_fn* still names Apothem's
      structural contribution elsewhere.
    - *extra_writes*: files written beside the native config (open_claw's
      workspace rules files); see :class:`ExtraWrites`.

    With ``dry_run=True`` the closure writes nothing and returns the
    prospective run: the native config (with its diff), the support tree, the
    profile document and the data stores, each classified against disk.
    The whole install runs in one :func:`~install_driver.backup_session`, so
    the native config, support tree and profile document back up into one set.
    A profile document or an extra file Apothem may not write (a link, a file that
    is not UTF-8 text) stops the install before anything is written; a write of
    one that fails later undoes the whole pass, the folders it created included.

    Returns:
        The ``install`` function, which holds the user-level lock except on a dry
        run. Its run holds the native config's result before those of the support
        files, and those of *extra_writes* last.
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
        capability_warnings = install_driver.capability_projection_results(harness_name)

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
            native_result = install_driver.apply_operator_owned_content(
                output_path,
                content,
                install_root=output_path.parent,
                harness_name=harness_name,
                allowed_root=_native_allowed_root(output_path),
                retired=retired_fn(profile) if retired_fn is not None else (),
                relocated=relocated_fn,
                dry_run=dry_run,
            )
            if native_result.outcome == "error":
                raise MaterializationError(
                    f"install stopped: {native_result.message}",
                    MaterializationRun(
                        harness=harness_name,
                        dry_run=dry_run,
                        results=(*capability_warnings, native_result),
                    ),
                )
            support_run = install_driver.run_install(
                harness_name,
                harness_root=output_path.parent,
                profile=profile if support_profile else None,
                dry_run=dry_run,
                prior_results=(native_result,),
                closing_writes=closing_writes,
            )
        support_results = tuple(
            result
            for result in support_run.results
            if result.operation != "capability_projection"
        )
        run = MaterializationRun(
            harness=harness_name,
            dry_run=dry_run,
            results=(
                *capability_warnings,
                native_result,
                *support_results,
            ),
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
    """Return a project-scope ``<Name>Adapter`` class.

    Builds the byte-identical project-scope adapter class every
    project-scope harness shares (codebuddy, gemini_cli, github_copilot,
    glm, grok_build, kimi_code, kiro, trae, windsurf, zed). The class
    opts into the ``requires_project`` contract, resolves its on-disk target
    under the operator-supplied ``--project`` root, and delegates every
    lifecycle method to the per-adapter sibling functions passed in.
    Per-adapter deltas captured as parameters:

    - *name*: the canonical kebab-case identifier the ``name`` property returns.
    - *error_label*: the package-name token the ``resolve_output_path``
      ``ValueError`` message uses (underscore form, e.g. ``github_copilot``),
      which is distinct from *name* for the hyphen-vs-underscore harnesses.
    - *relative_target*: the sentinel relative path ``output_path`` returns
      and the concrete target ``resolve_output_path`` joins onto the project
      root.
    - *class_name*: the ``__name__`` / ``__qualname__`` the returned class
      carries so entry-point and discovery resolution find ``<Name>Adapter``.

    Behavior is identical to the hand-written classes: same ``name``, same
    resolved output paths, same ``requires_project`` flag, same method
    delegation and argument order.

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
    """Return a native-config (materializer) ``<Name>Adapter`` class.

    Builds the byte-identical user-scope adapter class the native-config
    cohort (hermes, open_claw, opencode, qwen_code) each hand-rolled. The
    class owns one absolute ``output_path`` anchor and delegates every
    lifecycle method to the per-adapter sibling functions passed in.
    Per-adapter deltas captured as parameters:

    - *name*: the canonical kebab-case identifier the ``name`` property returns.
    - *target_factory*: a zero-arg callable returning the absolute target
      configuration path; called lazily on every ``output_path`` access so the
      hand-rolled property's per-access ``Path.home()`` evaluation is preserved
      (eager evaluation at import would bind the operator's real home directory
      before test HOME-isolation could redirect it).
    - *class_name*: the ``__name__`` / ``__qualname__`` the returned class
      carries so entry-point and discovery resolution find ``<Name>Adapter``.

    Behavior is identical to the hand-written classes: same ``name``, same
    ``output_path``, same method delegation and argument order.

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
