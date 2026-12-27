"""Shared helpers, constants, and the ``AliasedGroup`` for the Apothem CLI.

Carries the cross-command building blocks the per-command modules consume:
the structured CLI-error type, the adapter protocol + load helpers, the
profile read/write helpers, the lifecycle-envelope builders, harness
selection, project-root resolution, and the drift/plan helpers. Extracted
verbatim from the former monolithic ``cli/__init__.py``; the patchable-helper
call sites inside selection/load helpers resolve through the ``apothem.cli``
package (``_pkg``) so the test patch seams keep landing."""

from __future__ import annotations

import inspect
import json
import re
import sys
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Any, Protocol, cast

import click
from click.shell_completion import CompletionItem
from rich.console import Console
from rich.markup import escape

import apothem.cli as _pkg

# The group plumbing lives in the light _group module (loaded by --version and
# --help); it is re-exported here so existing imports keep working.
from apothem.cli._group import _ARGV_META_KEY as _ARGV_META_KEY
from apothem.cli._group import _CONTEXT as _CONTEXT
from apothem.cli._group import _EXIT_USAGE as _EXIT_USAGE
from apothem.cli._group import AliasedGroup as AliasedGroup
from apothem.cli._group import _configure_stdio as _configure_stdio
from apothem.cli._group import _usage_failure as _usage_failure
from apothem.cli._json_formatter import emit_json
from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver import (
    FidelityResult,
    MaterializationError,
    MaterializationResult,
    MaterializationRun,
    check_fidelity,
    fidelity_is_faithful,
    write_bytes_safely,
)
from apothem.harnesses._shared.install_driver_folders import (
    FILE_IN_THE_WAY,
    blocking_file,
)
from apothem.harnesses._shared.install_driver_homelink import (
    link_leaving_home_refusal,
    link_refusal_reason_and_fix,
)
from apothem.harnesses._shared.install_driver_types import ADVISORY
from apothem.lib import home_write_guard
from apothem.lib.error_text import error_text
from apothem.lib.harness_registry import (
    SUPPORTED_HARNESS_IDS,
    HarnessRegistryEntry,
    iter_harness_entries,
    load_adapter_class,
)
from apothem.lib.next_command import command_parts, fill_commands
from apothem.lib.profile import (
    ProfileValidationError,
    current_schema_version,
    load_profile_file,
    other_problem_lines,
    resolve_profile_path,
)
from apothem.schemas import profile_minimal_path, profile_schema_path

_ADAPTER_LOAD_ERRORS = (ImportError, AttributeError, TypeError, OSError)


_EXIT_EXPECTED = 1


_EXIT_PARTIAL = 2


def _status_for_exit_code(exit_code: int) -> str:
    """Map a lifecycle exit code to its envelope status string.

    Zero is a clean ``success``; the partial-batch code is ``partial``; every
    other non-zero code is ``error``. The single source of truth for the
    exit-code-to-status projection the batch lifecycle commands share.
    """
    return (
        "success"
        if exit_code == 0
        else ("partial" if exit_code == _EXIT_PARTIAL else "error")
    )


class _CliUserError(Exception):
    """Expected operator-facing CLI failure."""

    def __init__(
        self,
        *,
        code: str,
        message: str,
        field: str,
        reason: str,
        fix: str,
        safe_value: object | None = None,
        files_written: tuple[str, ...] = (),
    ) -> None:
        """Capture the structured payload behind an operator-facing failure.

        Pre-conditions: ``code`` is the stable machine-readable identifier;
        ``message`` is the human sentence; ``field`` names the offending input;
        ``reason`` says why it was rejected; ``fix`` states the corrective
        action. ``safe_value`` carries a redacted echo of the input when one can
        be shown without leaking a secret, and ``files_written`` lists any paths
        already written before the failure, so a partial run is recoverable
        rather than silently half-applied.

        Post-conditions: ``message`` is passed to ``Exception`` so the plain
        string surfaces in a traceback; every field is also retained for
        :meth:`to_dict`.
        """
        super().__init__(message)
        self.code = code
        self.message = message
        self.field = field
        self.reason = reason
        self.fix = fix
        self.safe_value = safe_value
        self.files_written = files_written

    def to_dict(self) -> dict[str, object]:
        """Return the machine-readable error object."""
        return {
            "code": self.code,
            "message": self.message,
            "field": self.field,
            "reason": self.reason,
            "fix": self.fix,
            "safe_value": self.safe_value,
            "files_written": list(self.files_written),
        }


class _Adapter(Protocol):
    """Structural protocol for a harness adapter as the CLI consumes it.

    The lifecycle surface every registered adapter is resolved against:
    identity (:attr:`name`, :attr:`output_path`), the ``install`` / ``update``
    / ``uninstall`` mutators, and the ``is_installed`` / ``verify`` probes.
    Project-scope adapters additionally opt into the extension below via
    ``requires_project`` (see :func:`_adapter_requires_project`).
    """

    @property
    def name(self) -> str:
        """The adapter's registry key, as the operator types it on the CLI."""
        ...

    @property
    def output_path(self) -> Path:
        """Absolute path of the harness's primary configuration target."""
        ...

    def install(self, profile: dict[str, Any]) -> object:
        """Materialize *profile* into this harness's native configuration."""
        ...

    def update(self, profile: dict[str, Any]) -> object:
        """Re-materialize *profile* over an existing installation."""
        ...

    def uninstall(self) -> MaterializationRun | None:
        """Remove every artifact this adapter installed, leaving no orphans.

        The run's warnings and errors are reported by ``apothem uninstall``.
        """
        ...

    def is_installed(self) -> bool:
        """Return True when this harness carries an Apothem installation."""
        ...

    def verify(self) -> bool:
        """Return True when the installed surface still matches the profile."""
        ...

    # Optional project-scope extension (opt-in per adapter). Adapters
    # that materialize into a project root rather than a user-scope
    # configuration root declare ``requires_project = True`` and accept
    # an optional ``project: Path | None`` keyword argument on their
    # lifecycle methods. The CLI threads the operator-supplied
    # ``--project <path>`` value through ``_materialize`` and routes it
    # to the adapter only when the adapter's signature accepts it (via
    # ``_invoke_with_project`` introspection).
    requires_project: bool


def _adapter_requires_project(adapter: _Adapter) -> bool:
    """Return True iff *adapter* opts into the project-scope contract.

    The opt-in is the literal boolean ``True`` on the ``requires_project``
    attribute. Truthy non-boolean values (e.g., ``MagicMock`` instances
    in unit-test fixtures, sentinel objects from incomplete adapter
    stubs) do not satisfy the opt-in — explicit ratification is required.
    """
    return getattr(adapter, "requires_project", False) is True


def _adapter_resolve_output_path(adapter: _Adapter, project: Path | None) -> Path:
    """Resolve the adapter's output path, threading *project* when supported.

    Project-scope adapters expose a ``resolve_output_path(project)``
    method whose return is the concrete on-disk target under the
    operator-supplied project root. Adapters without that method fall
    back to the static ``output_path`` property — appropriate for
    user-scope adapters whose target is determined by the harness's
    home-rooted configuration directory.
    """
    resolve_fn = getattr(adapter, "resolve_output_path", None)
    if callable(resolve_fn):
        return cast(Path, resolve_fn(project))
    return adapter.output_path


def _adapter_harness_root(adapter: object, output_path: Path) -> Path:
    """Return the user-scope harness root of *adapter* whose anchor is *output_path*.

    A user-scope adapter whose anchor sits below its harness folder (cline
    keeps it in ``~/.cline/rules/``) answers through its ``harness_root_for``
    method; every other one keeps its anchor at the top of its harness folder,
    so the root is ``output_path.parent``.
    """
    root_for = getattr(adapter, "harness_root_for", None)
    if callable(root_for):
        root = root_for(output_path)
        if isinstance(root, Path):
            return root
    return output_path.parent


def _stdin_is_interactive() -> bool:
    """Whether an interactive confirmation may be prompted (a TTY is attached).

    A dedicated seam (rather than an inline ``sys.stdin.isatty()``) so the
    blast-radius confirmation gate is exercisable under the test runner, where
    stdin is a replayed stream rather than a terminal.
    """
    return sys.stdin.isatty()


def _path_is_within(target: Path, root: Path) -> bool:
    """Return True iff *target* resolves inside *root* (lexical containment)."""
    try:
        target.resolve(strict=False).relative_to(root.resolve(strict=False))
    except ValueError:
        return False
    return True


def _partition_blast_radius(
    adapters: list[tuple[str, _Adapter]],
    project_root: Path | None,
) -> tuple[list[tuple[str, Path]], list[tuple[str, Path]]]:
    """Split adapter targets into (under-project, outside-project/home-rooted).

    Project-scope adapters materialize under the supplied ``--project`` root;
    user-scope adapters materialize under the operator's real home directory,
    i.e. outside that root. The partition is by concrete on-disk containment so
    the disclosure stays truthful even if a home target happens to fall inside
    an unusual project root.
    """
    within: list[tuple[str, Path]] = []
    outside: list[tuple[str, Path]] = []
    for harness_id, adapter in adapters:
        target = _adapter_resolve_output_path(adapter, project_root)
        if project_root is not None and _path_is_within(target, project_root):
            within.append((harness_id, target))
        else:
            outside.append((harness_id, target))
    return within, outside


def _render_blast_radius(
    con: Console,
    within: list[tuple[str, Path]],
    outside: list[tuple[str, Path]],
    project_root: Path | None,
    shared: list[tuple[str, Path]] | None = None,
) -> None:
    """Print the pre-write disclosure: targets grouped by project vs home root.

    *shared* lists the user-home folders the project-scope adapters write
    (skills and the rules and templates they cite). They are shown as their own
    group because several projects and tools use one copy of each folder.
    """
    shared = shared or []
    total = len(within) + len(outside)
    con.print(f"[bold]Apothem will write {total} configuration file(s):[/]")
    width = max((len(hid) for hid, _ in [*within, *outside, *shared]), default=0)
    if within:
        con.print(f"  [cyan]Under the project root[/] ({escape(str(project_root))}):")
        for harness_id, target in within:
            con.print(f"    {harness_id.ljust(width)}  -> {escape(str(target))}")
    if outside:
        con.print("  [yellow]Under your home directory[/] (outside --project):")
        for harness_id, target in outside:
            con.print(f"    {harness_id.ljust(width)}  -> {escape(str(target))}")
    if shared:
        con.print(
            "  [yellow]Shared folders under your home directory[/] "
            "(outside --project; one copy serves every project and tool that uses it):"
        )
        for harness_id, folder in shared:
            con.print(f"    {harness_id.ljust(width)}  -> {escape(str(folder))}")


_PLACEHOLDER_IDENTITY: dict[str, str] = {
    "name": "Example User",
    "email": "dev@example.invalid",
    "website": "https://example.invalid",
    "github": "example-user",
}


def _placeholder_identity_fields(profile: dict[str, Any]) -> list[str]:
    """Return the identity fields still set to their shipped placeholder value."""
    identity = profile.get("identity")
    if not isinstance(identity, dict):
        return []
    return [
        field
        for field, placeholder in _PLACEHOLDER_IDENTITY.items()
        if str(identity.get(field, "")).strip() == placeholder
    ]


def _placeholder_advisory_entry(
    profile_path: Path, fields: list[str]
) -> dict[str, object]:
    """Build the lifecycle-envelope advisory for an unpersonalized identity."""
    return {
        "harness": None,
        "outcome": "advisory",
        "operation": "placeholder_identity",
        "path": str(profile_path),
        "fields": list(fields),
        "message": (
            "The profile identity still holds starter values ("
            + ", ".join(fields)
            + "). Personalize it: edit the profile or run 'apothem profile set identity.name \"Your Name\"'."
        ),
    }


def _baseline_unavailable_entry(
    profile_path: Path, exc: ProfileValidationError
) -> dict[str, object]:
    """Build the lifecycle-envelope advisory for an unreadable drift baseline.

    ``status`` degrades drift rather than aborting when the default profile
    will not load, which is right — the installed/verified facts stay
    reportable. But the degradation needs its own channel: the ``unknown``
    drift cell is only emitted for an *installed* harness, so with nothing
    installed every cell reads ``absent`` and the broken baseline leaves no
    trace at all. This advisory carries the path, the parse failure, and the
    fix, so a degraded sweep is never mistaken for a clean one.
    """
    diagnostic = exc.diagnostic
    return {
        "harness": None,
        "outcome": "advisory",
        "operation": "drift_baseline_unavailable",
        "path": str(profile_path),
        "code": diagnostic.code,
        # `reason` stays its own field rather than being inlined: a YAML
        # syntax failure renders as a multi-line parser dump, which would
        # make the one-line terminal advisory unreadable.
        "reason": diagnostic.reason,
        "fix": diagnostic.fix,
        "message": (
            f"Drift baseline unavailable: {profile_path} could not be loaded "
            f"({diagnostic.code}). Drift reads 'unknown' for installed "
            f"harnesses; installed and verified are unaffected. "
            f"{diagnostic.fix}"
        ),
    }


def _exclusions_unavailable_entry(
    profile_path: Path, exc: Exception
) -> dict[str, object]:
    """Build the lifecycle-envelope advisory for dropped harness exclusions.

    ``verify --harness all`` loads the default profile solely to honour
    ``exclude_harnesses``. Falling back to the full registry when that load
    fails re-creates exactly the false failure the honouring exists to
    prevent: an excluded harness is swept, reports its managed targets
    missing, and verify exits non-zero blaming the harness rather than the
    unreadable profile. Silent, that verdict is unattributable.

    The caller also catches ``OSError``, which carries no diagnostic, so the
    fields degrade to the exception text rather than assuming one.
    """
    if isinstance(exc, ProfileValidationError):
        diagnostic = exc.diagnostic
        code, reason, fix = diagnostic.code, diagnostic.reason, diagnostic.fix
    else:
        code = "profile.unreadable"
        reason = error_text(exc)
        fix = "Make the profile readable so its exclusions apply."
    return {
        "harness": None,
        "outcome": "advisory",
        "operation": "exclusions_unavailable",
        "path": str(profile_path),
        "code": code,
        "reason": reason,
        "fix": fix,
        "message": (
            f"Harness exclusions unavailable: {profile_path} could not be "
            f"loaded ({code}). Every registered harness was verified, so a "
            f"harness excluded in that profile can report as missing and "
            f"fail the run. {fix}"
        ),
    }


def _invoke_with_project(
    fn: Callable[..., object], *args: object, project: Path | None
) -> object:
    """Invoke *fn* passing ``project=`` only when its signature accepts it.

    Backward-compatible bridge: existing user-scope adapters declare
    ``install(self, profile)`` / ``uninstall(self)`` and do not accept
    a ``project`` parameter. Project-scope adapters declare
    ``install(self, profile, project=None)`` and similar. Introspection
    via ``inspect.signature`` lets the CLI thread the operator-supplied
    project root to the adapters that consume it without breaking the
    older signatures.
    """
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        return fn(*args)
    if "project" in sig.parameters:
        return fn(*args, project=project)
    return fn(*args)


def _all_adapters() -> tuple[list[_Adapter], list[dict[str, str]]]:
    """Return instances of all registered harness adapters plus load failures.

    A broken adapter is returned as a failure record rather than printed
    here: the caller decides how to surface it (a JSON error row or the
    fmt-aware console), so the warning respects --quiet/--no-color and
    never leaks styled text into JSON stdout.
    """
    adapters: list[_Adapter] = []
    failures: list[dict[str, str]] = []
    for entry in iter_harness_entries():
        try:
            adapters.append(cast(_Adapter, load_adapter_class(entry)()))
        except _ADAPTER_LOAD_ERRORS as exc:
            failures.append(
                {
                    "name": entry.public_id,
                    "error": f"{type(exc).__name__}: {error_text(exc)}",
                }
            )
    return adapters, failures


def _resolve_profile_path(profile: str | None) -> Path:
    """Return the shared-profile path."""
    return resolve_profile_path(profile)


def _complete_harness(
    ctx: click.Context, param: click.Parameter, incomplete: str
) -> list[CompletionItem]:
    """Shell-completion callback for the ``--harness`` option.

    Offers every registered public harness id plus the batch token ``all``,
    filtered to those beginning with the operator's partial input. The
    candidate set is the static registry's public-id form (e.g. ``claude-code``),
    so completion never drifts from the harnesses ``install``/``verify`` accept.
    """
    candidates = [*SUPPORTED_HARNESS_IDS, "all"]
    return [
        CompletionItem(candidate)
        for candidate in candidates
        if candidate.startswith(incomplete)
    ]


def _load_profile(profile_path: Path) -> dict[str, Any]:
    """Load, validate, and normalize the shared profile YAML."""
    return load_profile_file(profile_path).to_dict()


def _refuse_profile_outside_home(profile_path: Path) -> None:
    """Raise when a link leads a profile write at *profile_path* out of the home.

    The rule the harness installs apply to their folders (see
    :func:`~apothem.harnesses._shared.install_driver_homelink.link_leaving_home_refusal`):
    a path spelled inside the home, such as the default
    ``~/.config/apothem/profile.yaml``, is refused when a link on it leads out
    of the home; a link that stays inside the home (a dotfiles folder) is
    followed. A path spelled outside the home, passed with ``--profile``, is
    the operator naming that place and is written as before. A profile file
    that is itself a link out of the home (a dotfiles file on another drive)
    is refused the same way. Every profile write is checked: creating the
    starter profile, ``profile set`` and ``profile init --force`` over an
    existing one, and opening it in the editor. While a pytest test runs, a
    profile in the account's real home is refused first (see
    :mod:`apothem.lib.home_write_guard`).

    Raises:
        _CliUserError: When a link leads *profile_path* out of the home.
        RealHomeWriteError: While a pytest test runs, for a profile in the
            account's real home.
    """
    home_write_guard.refuse_real_home_write(profile_path, operation="write the profile")
    refusal = link_leaving_home_refusal(profile_path, operation="profile_write")
    if refusal is None:
        return
    link = refusal.detail.get("symlink", str(profile_path))
    leads_to = refusal.detail.get("leads_to")
    where = f" to {leads_to}" if leads_to and leads_to != link else ""
    if link == str(profile_path):
        reason = f"{refusal.message}: {profile_path} is a link{where}, outside "
        reason += "your home directory"
        fix = (
            "Pass --profile PATH with the path the link leads to, or make the "
            "link lead to a file inside your home directory."
        )
    else:
        reason = f"{refusal.message}: {link} is a link{where}, so it leads "
        reason += f"{profile_path} outside your home directory"
        fix = (
            "Make the link lead to a folder inside your home directory, or "
            "pass --profile PATH with the profile's own path outside your home "
            "directory."
        )
    if not profile_path.exists():
        fix = (
            "Make the link lead to a folder inside your home directory, or "
            "create the profile outside your home directory with "
            "`apothem profile init --profile PATH` and pass the same "
            "--profile PATH to each command."
        )
    raise _CliUserError(
        code="profile.write_failed",
        message=(
            "Apothem could not write the profile."
            if profile_path.exists()
            else "Apothem could not create the starter profile."
        ),
        field="profile",
        reason=reason,
        fix=fix,
    )


def _write_profile_text_safely(
    profile_path: Path,
    text: str,
    *,
    operation: str,
) -> MaterializationResult:
    """Write a profile document through the shared atomic write boundary.

    A write at a path spelled inside the home that a link leads out of it, the
    default path or a ``--profile`` path, is refused first (see
    :func:`_refuse_profile_outside_home`), so ``install``, ``quickstart``,
    ``profile init``, ``profile set`` and ``profile edit`` all stop the same
    way.
    """
    _refuse_profile_outside_home(profile_path)
    result = write_bytes_safely(
        profile_path,
        text.encode("utf-8"),
        install_root=profile_path.parent,
        harness_name="profile",
        operation=operation,
    )
    if result.outcome == "error":
        reason, fix = link_refusal_reason_and_fix(result) or (
            result.message,
            "Check that you can write to the profile's folder, or pass --profile PATH.",
        )
        raise _CliUserError(
            code="profile.write_failed",
            message="Apothem could not write the profile.",
            field="profile",
            reason=reason,
            fix=fix,
        )
    return result


def _profile_error(exc: ProfileValidationError) -> dict[str, object]:
    """Return the stable CLI error object for profile validation failures."""
    return exc.diagnostic.to_dict()


#: Matches a plain decimal integer or decimal number (no exponent, no sign
#: other than a leading minus), the only numeric forms ``profile set`` reads
#: under a key the schema types as a number.
_NUMBER_LITERAL = re.compile(r"-?\d+(?:\.\d+)?")


def _schema_types_at(dotted_key: str) -> frozenset[str]:
    """Return the JSON types the profile schema allows at *dotted_key*.

    Walks the schema along the key, following ``$ref`` into ``$defs`` and an
    object's ``additionalProperties`` for a key it does not list (a map entry
    such as ``agents.return_contract_tokens.<name>``). An unknown key gives an
    empty set.
    """
    schema = json.loads(profile_schema_path().read_text(encoding="utf-8"))
    defs: dict[str, Any] = schema.get("$defs", {})

    def resolve(node: dict[str, Any]) -> dict[str, Any]:
        while isinstance(node.get("$ref"), str):
            node = defs.get(node["$ref"].rsplit("/", 1)[-1], {})
        return node

    node: dict[str, Any] = schema
    for part in dotted_key.split("."):
        node = resolve(node)
        properties = node.get("properties", {})
        if part in properties:
            node = properties[part]
        elif isinstance(node.get("additionalProperties"), dict):
            node = node["additionalProperties"]
        else:
            return frozenset()
    kind = resolve(node).get("type")
    if isinstance(kind, str):
        return frozenset({kind})
    return frozenset(kind) if isinstance(kind, list) else frozenset()


def _parse_set_value(raw: str, key: str = "") -> object:
    """Parse a ``profile set`` VALUE without YAML scalar-coercion footguns.

    Explicit structured input (a value whose first non-space char is ``[`` or
    ``{``) is parsed as YAML so list/map nodes can be set. Explicit booleans
    (``true``/``false``, case-insensitive) coerce to bool for the enforcement
    flags. Every other scalar is preserved as a literal string — no
    Norway-problem coercion of ``no``/``yes``/``on``/``off``, no date or number
    coercion (``2024-01-01``, ``1.0`` stay strings). Schema validation, not
    guesswork, decides whether the literal is acceptable.

    The exception is a *key* the schema types as a number or allows null:
    there a plain number becomes an int or float, and ``null`` (or ``~``)
    becomes ``None`` where null is allowed, so
    ``orchestration.limits.compact_at_percent 80``, ``review.round_cap 4`` and
    ``orchestration.max_parallel_agents null`` work as written. A key typed as
    a string, such as a ``routing.tiers.<tier>`` model id, keeps a
    numeric-looking value such as ``4`` or ``1.5`` a string.
    """
    import yaml

    stripped = raw.strip()
    if stripped[:1] in {"[", "{"}:
        try:
            return yaml.safe_load(raw)
        except yaml.YAMLError:
            return raw
    if stripped.lower() in {"true", "false"}:
        return stripped.lower() == "true"
    types = _schema_types_at(key) if key else frozenset()
    if "null" in types and stripped.lower() in {"null", "~"}:
        return None
    if types & {"integer", "number"} and _NUMBER_LITERAL.fullmatch(stripped):
        return float(stripped) if "." in stripped else int(stripped)
    return raw


def _set_nested(data: dict[str, Any], dotted_key: str, value: object) -> dict[str, Any]:
    """Assign *value* at the dotted path *dotted_key* within *data*.

    Walks the addressed path, creating intermediate maps only along it, and
    sets the leaf. A single key with no dot keeps whole-node behavior. Sibling
    keys and unaddressed structure are preserved. Mutates and returns *data*.
    """
    parts = dotted_key.split(".")
    node = data
    for part in parts[:-1]:
        existing = node.get(part)
        if not isinstance(existing, dict):
            existing = {}
            node[part] = existing
        node = existing
    node[parts[-1]] = value
    return data


def _format_error_plain(
    error: dict[str, object],
    *,
    profile_path: Path | None = None,
    batch_files: list[str] | None = None,
) -> str:
    """Format an expected error with the diagnostic fields operators need.

    *batch_files* is what the whole run left written. The files of the
    harnesses that finished before the error are counted, not listed: the
    lines printed above the error name those harnesses.
    """
    files = error.get("files_written", [])
    if isinstance(files, list) and files:
        files_written = ", ".join(str(item) for item in files)
    else:
        files_written = "none"
    lines = [str(error.get("message", "Apothem command failed."))]
    if profile_path is not None:
        lines.append(f"Profile: {profile_path}")
    lines.extend(
        [
            f"Field: {error.get('field', 'command')}",
            f"Reason: {error.get('reason', 'unknown failure')}",
            f"Fix: {error.get('fix', 'Review the command input and retry.')}",
            f"Files written: {files_written}.",
        ]
    )
    safe_value = error.get("safe_value")
    if safe_value is not None:
        lines.insert(-1, f"Offending value (redacted): {safe_value!r}")
    problems = error.get("errors")
    if isinstance(problems, list):
        for line in other_problem_lines(
            [item for item in problems[1:] if isinstance(item, dict)]
        ):
            lines.insert(-1, line)
    earlier = len(batch_files or []) - (len(files) if isinstance(files, list) else 0)
    if earlier > 0:
        lines.append(
            f"Files the harnesses above wrote before this error: {earlier} "
            "(they stay installed)."
        )
    return "\n".join(lines)


def _error_envelope(
    *,
    command: str | None,
    harness: str | None = None,
    profile_path: Path | None = None,
    project_root: Path | None = None,
    error: dict[str, object],
    files_written: list[str] | None = None,
    results: list[dict[str, object]] | None = None,
    warnings: list[dict[str, object]] | None = None,
    status: str = "error",
) -> dict[str, object]:
    """Build the stable machine-readable lifecycle envelope."""
    return {
        "status": status,
        "command": command,
        "harness": harness,
        "profile_path": str(profile_path) if profile_path is not None else None,
        "project": str(project_root) if project_root is not None else None,
        "files_written": files_written or [],
        "results": results or [],
        "warnings": warnings or [],
        "error": error,
    }


def _emit_expected_error(
    *,
    command: str,
    fmt: str,
    error: dict[str, object],
    harness: str | None = None,
    profile_path: Path | None = None,
    project_root: Path | None = None,
    files_written: list[str] | None = None,
    results: list[dict[str, object]] | None = None,
    warnings: list[dict[str, object]] | None = None,
    exit_code: int = _EXIT_EXPECTED,
) -> None:
    """Emit an expected failure as JSON or a Click-formatted plain error."""
    status = "partial" if exit_code == _EXIT_PARTIAL else "error"
    if fmt == "json":
        emit_json(
            _error_envelope(
                command=command,
                harness=harness,
                profile_path=profile_path,
                project_root=project_root,
                error=error,
                files_written=files_written,
                results=results,
                warnings=warnings,
                status=status,
            )
        )
        sys.exit(exit_code)
    message = _format_error_plain(
        error, profile_path=profile_path, batch_files=files_written
    )
    if exit_code == _EXIT_EXPECTED:
        raise click.ClickException(message)
    # click.ClickException hard-codes exit 1; emit the same `Error:` prefix
    # by hand and preserve a non-default (partial) exit code in plain mode,
    # for parity with the JSON branch above — a partial outcome exits 2 in
    # both formats, never 2 under --json and 1 in plain.
    click.echo(f"Error: {message}", err=True)
    sys.exit(exit_code)


def _confirmation_required_error(command: str) -> _CliUserError:
    """The structured refusal for a destructive command that cannot prompt.

    Destructive commands (uninstall, rollback) require per-target
    confirmation. JSON mode must never mix prompt text into the single
    JSON document, and a non-interactive run has no terminal to answer a
    prompt — in both cases the command refuses up front instead of dying
    mid-run on a bare Abort, mirroring the clean-slate contract.
    """
    return _CliUserError(
        code=f"{command}.confirmation_required",
        message="Confirmation is required and no prompt is possible.",
        field="yes",
        reason="This run cannot ask for confirmation (JSON output mode "
        "or no interactive terminal attached).",
        fix="Pass --yes to confirm non-interactively, or re-run "
        "interactively in plain mode.",
    )


def _lifecycle_envelope(
    *,
    status: str,
    command: str,
    action: str,
    harness: str | None,
    profile_path: Path | None,
    project_root: Path | None,
    files_written: list[str],
    results: list[dict[str, object]],
    warnings: list[dict[str, object]],
    output_path: Path | None = None,
    materialization: MaterializationRun | None = None,
) -> dict[str, object]:
    """Build a stable success or dry-run envelope."""
    payload: dict[str, object] = {
        "status": status,
        "command": command,
        "action": action,
        "harness": harness,
        "profile_path": str(profile_path) if profile_path is not None else None,
        "project": str(project_root) if project_root is not None else None,
        "files_written": files_written,
        "results": results,
        "warnings": warnings,
        "error": None,
    }
    if output_path is not None:
        payload["output_path"] = str(output_path)
    if materialization is not None:
        payload["materialization"] = materialization.to_dict()
    return payload


def _result_dicts(
    harness: str, materialization: MaterializationRun | None
) -> list[dict[str, object]]:
    """Return materialization result dictionaries tagged by public harness id."""
    if materialization is None:
        return []
    return [
        {"harness": harness, **result.to_dict()} for result in materialization.results
    ]


def detail_paths(result: MaterializationResult, key: str) -> list[str]:
    """Return the paths *result*'s ``detail`` joins under *key*.

    Only ``\\n`` separates them, as a file name may hold other line breaks.
    """
    return [path for path in result.detail.get(key, "").split("\n") if path]


def kept_paths(warning: MaterializationResult) -> list[str]:
    """Return what an uninstall or rollback *warning* kept.

    The paths its ``detail`` names (``kept_files``: the files kept in a
    folder), or its own path when it names none (a file, or a folder that
    holds nothing), so every kept path is listed and counted.
    """
    return detail_paths(warning, "kept_files") or [warning.path]


def kept_listing(message: str, paths: list[str], own: str | None) -> str:
    """Return *message* with *paths* under it, one indented path per line.

    A warning about one kept path already names it (*own*), so it is not
    listed again; with *own* ``None`` every path is listed.
    """
    if own is not None and paths == [own]:
        return message
    return "\n".join([message, *(f"    {path}" for path in paths)])


def _warning_dicts(
    harness: str, materialization: MaterializationRun | None
) -> list[dict[str, object]]:
    """Return warning result dictionaries tagged by public harness id.

    A warning the adapter marks with :data:`ADVISORY` keeps its message but
    carries ``outcome: "advisory"``, as the install advisories do.
    """
    if materialization is None:
        return []
    entries: list[dict[str, object]] = []
    for warning in materialization.warnings:
        entry: dict[str, object] = {"harness": harness, **warning.to_dict()}
        if warning.detail.get(ADVISORY):
            entry["outcome"] = "advisory"
        entries.append(entry)
    return entries


def _adapter_failure_result(
    harness_id: str,
    operation: str,
    output_path: Path | None,
    exc: Exception,
) -> dict[str, object]:
    """Return a per-harness error result for an adapter that raised mid-batch.

    Adapter lifecycle code is the untrusted edge: one adapter raising must degrade
    that harness to a recorded error and let the batch continue, mirroring the
    install/_materialize error model rather than aborting with a bare traceback.
    """
    return {
        "harness": harness_id,
        "outcome": "error",
        "operation": operation,
        "path": str(output_path) if output_path is not None else None,
        "message": f"{type(exc).__name__}: {error_text(exc)}",
    }


def _load_adapter_for_entry(entry: HarnessRegistryEntry) -> _Adapter:
    """Load an adapter for a registry entry with structured CLI errors."""
    try:
        return cast(_Adapter, load_adapter_class(entry)())
    except _ADAPTER_LOAD_ERRORS as exc:
        raise _CliUserError(
            code="harness.load_failed",
            message="Apothem could not load a harness adapter.",
            field="harness",
            reason=f"{entry.public_id}: {error_text(exc)}",
            fix="Reinstall Apothem, then run the command again.",
        ) from exc


def _unknown_harness_error(harness: str) -> _CliUserError:
    """Return a structured unknown-harness error."""
    available = ", ".join(SUPPORTED_HARNESS_IDS)
    return _CliUserError(
        code="harness.unknown",
        message="Unknown harness.",
        field="harness",
        reason=f"{harness!r} is not a supported harness.",
        fix=f"Use one of: {available}, or 'all' where the command accepts it.",
    )


def _selected_harness_ids(
    harness: str, *, shared_profile: dict[str, Any] | None, apply_excludes: bool
) -> list[str]:
    """Resolve one harness or the deterministic registry-wide selection."""
    requested = harness.strip().lower()
    if requested == "all":
        selected = list(SUPPORTED_HARNESS_IDS)
        if apply_excludes and shared_profile is not None:
            excluded = set(shared_profile.get("exclude_harnesses", []))
            selected = [item for item in selected if item not in excluded]
        if not selected:
            raise _CliUserError(
                code="harness.none_selected",
                message="No harness is selected.",
                field="harness",
                reason="the profile's exclude_harnesses lists every harness.",
                fix="Remove an entry from exclude_harnesses, or name one harness with "
                "--harness.",
            )
        return selected
    try:
        return [_pkg.get_harness_entry(harness).public_id]
    except KeyError as exc:
        raise _unknown_harness_error(harness) from exc


def _require_project_for_selection(
    harness_ids: list[str], project_root: Path | None
) -> None:
    """Reject selected project-scope harnesses when no project root exists."""
    project_scoped = [
        harness_id
        for harness_id in harness_ids
        if _pkg.get_harness_entry(harness_id).scope == "project"
    ]
    if project_scoped and project_root is None:
        joined = ", ".join(project_scoped)
        raise _CliUserError(
            code="project.required",
            message="A project folder is needed.",
            field="project",
            reason=f"project-scope harnesses require --project: {joined}.",
            fix="Pass --project PATH, or name a harness that installs into your "
            "home directory.",
        )


def _select_and_load_adapters(
    harness: str,
    project_root: Path | None,
    *,
    shared_profile: dict[str, Any] | None,
    apply_excludes: bool,
) -> list[tuple[str, _Adapter]]:
    """Resolve the harness selection and load each selected adapter.

    Runs the shared selection preamble the lifecycle commands share: resolve
    the selected public harness ids (honoring ``all`` batch excludes only when
    *apply_excludes* is set), reject a project-scope selection lacking a
    project root, then load each adapter as a ``(harness_id, adapter)`` pair.
    Every step routes through the ``apothem.cli`` package (``_pkg``) so the
    test patch seams keep landing, and raises the same :class:`_CliUserError`
    the inline preambles did — callers keep their own try/except wiring.
    """
    selected = _pkg._selected_harness_ids(
        harness, shared_profile=shared_profile, apply_excludes=apply_excludes
    )
    _pkg._require_project_for_selection(selected, project_root)
    return [
        (harness_id, _pkg._load_adapter_for_entry(_pkg.get_harness_entry(harness_id)))
        for harness_id in selected
    ]


def _profile_scaffold_text() -> str:
    """Return a schema-valid minimal profile scaffold stamped with its version.

    The scaffold opens with a ``yaml-language-server`` modeline naming the
    profile schema's ``$id``, so an editor validates the file as it is edited.

    Every scaffold writer (``profile init``, ``profile edit`` on a missing
    file, ``quickstart``, and a first ``install``) goes through here, so each
    new profile records the schema version it was written for and a later
    migration can tell it apart from a newer one.
    """
    import yaml

    data = yaml.safe_load(profile_minimal_path().read_text(encoding="utf-8"))
    if isinstance(data, dict) and "schema_version" not in data:
        data = {"schema_version": current_schema_version(), **data}
    # The first-line modeline points YAML language servers (editors) at the
    # schema's $id, which the documentation site serves.
    schema_id = json.loads(profile_schema_path().read_text(encoding="utf-8"))["$id"]
    return f"# yaml-language-server: $schema={schema_id}\n" + yaml.safe_dump(
        data, sort_keys=False
    )


def _resolve_project_root(project: str | None) -> Path | None:
    """Resolve operator-supplied ``--project`` value to an absolute path."""
    if project is None:
        return None
    project_root = Path(project).expanduser().resolve(strict=False)
    if not project_root.exists():
        raise _CliUserError(
            code="project.not_found",
            message="The project folder does not exist.",
            field="project",
            reason=f"project root does not exist: {project_root}",
            fix="Create the folder, or pass an existing --project PATH.",
        )
    if not project_root.is_dir():
        raise _CliUserError(
            code="project.invalid_type",
            message="The project path is not a folder.",
            field="project",
            reason=f"project root is not a directory: {project_root}",
            fix="Pass a folder as --project PATH.",
        )
    return project_root


_project_option = click.option(
    "--project",
    default=None,
    metavar="PATH",
    help=(
        "Project folder. Harnesses that install into a project, such as "
        "grok-build, need it."
    ),
)

# Shared `--harness` decorator for the lifecycle commands whose option is
# byte-identical (install, uninstall, update, rollback, verify, and their
# continuous-form aliases): required, name-or-'all', shell-completed. The
# `diff` and `quickstart` variants differ (distinct help, and quickstart's
# `default="all"`) and declare their own `--harness` inline, so this is the
# single source of truth only for the identical form.
_harness_option = click.option(
    "--harness",
    required=True,
    metavar="NAME",
    help="Harness name, or 'all' for every supported harness.",
    shell_complete=_complete_harness,
)

# Shared `--include-absent` decorator for the commands that create an install
# (install, quickstart, update, and the continuous-form aliases). Without it a
# harness whose tool is not found is skipped (--harness all) or refused (a
# named harness); see apothem.cli._presence_gate.
_include_absent_option = click.option(
    "--include-absent",
    "include_absent",
    is_flag=True,
    help=(
        "Install a harness even when its tool is not found on this machine "
        "(also APOTHEM_INCLUDE_ABSENT=1 or install.include_absent in the "
        "profile)."
    ),
)

# Shared `--profile` decorator for every command that resolves the shared
# profile (install, update, diff, verify, status, profile show/init/set/edit,
# and the continuous-form aliases): an optional path to the shared profile
# YAML, defaulting to the host's standard location when omitted. The single
# source of truth so the flag surface stays uniform across the lifecycle.
_profile_option = click.option(
    "--profile",
    default=None,
    metavar="PATH",
    help="Shared profile file (default: ~/.config/apothem/profile.yaml).",
)


def _run_step(
    purpose: str,
    action: str,
    *,
    harness: str | None = None,
    project: Path | None = None,
    profile: Path | None = None,
) -> str:
    """Return the ending of a printed line that gives the command to run next.

    The command stands last, after a colon and with no quotes around it, so a
    quoted folder ends where the line does. Each path is quoted for the shell
    (:func:`~apothem.lib.shell_quote.shell_quoted`); one those quotes cannot
    carry is named after the command in words, and the colon is left out.

    Args:
        purpose: What the command is for (``to repair it``).
        action: The Apothem command (``update``).
        harness: The harness to name; None for a command that takes none.
        project: The project folder; None for a user-scope harness.
        profile: The profile file; None when the default one applies.

    Returns:
        The text, starting with ``; ``. It is plain text: escape it before
        printing it as Rich markup.

    Example:
        >>> _run_step("to repair it", "update", harness="codex")
        '; to repair it, run: apothem update --harness codex'
    """
    command, words = command_parts(
        action, harness=harness, project=project, profile=profile
    )
    if words:
        return f"; {purpose}, run {command} with {words}"
    return f"; {purpose}, run: {command}"


def _with_commands(
    run: MaterializationRun,
    harness: str,
    project: Path | None,
    profile: Path | None = None,
) -> MaterializationRun:
    """Return *run* with the commands its messages name made whole.

    The install driver writes ``apothem update --harness <name>``; the CLI
    knows the harness, the folder of a project-scope one (*project*) and the
    file ``--profile`` gave (see
    :func:`~apothem.lib.next_command.fill_commands`).
    """
    return replace(
        run,
        results=tuple(
            replace(
                result,
                message=fill_commands(
                    result.message, harness=harness, project=project, profile=profile
                ),
            )
            for result in run.results
        ),
    )


def _harness_roots(
    entry: HarnessRegistryEntry,
    adapter: _Adapter,
    project_root: Path | None,
) -> tuple[Path | None, Path | None]:
    """Resolve the (harness_root, project_root) pair the install driver consumes.

    The shared ``install_driver`` seams (``run_install`` / ``check_fidelity``)
    take a user-scope ``harness_root`` (the home-rooted configuration directory)
    XOR a project-scope ``project_root``. Project-scope adapters thread the
    operator-supplied ``--project`` value; user-scope adapters resolve their
    home root from the adapter's static ``output_path`` (see
    :func:`_adapter_harness_root`).
    """
    if entry.scope == "project":
        return None, project_root
    output_path = _adapter_resolve_output_path(adapter, project_root)
    return _adapter_harness_root(adapter, output_path), None


def _drift_state(
    entry: HarnessRegistryEntry,
    adapter: _Adapter,
    installed: bool,
    project_root: Path | None,
    shared_profile: dict[str, Any],
) -> str:
    """Classify a harness's profile-fidelity drift for the ``status`` command.

    ``absent`` when the adapter reports no install; otherwise the profile
    fidelity verdict — ``in-sync`` when every projected anchor carries the
    freshly-projected profile body verbatim, else ``drift``. The check is
    read-only: it re-projects the profile in memory and compares against the
    on-disk anchors, mutating nothing.
    """
    if not installed:
        return "absent"
    results = _fidelity(entry, adapter, project_root, shared_profile)
    return "in-sync" if fidelity_is_faithful(results) else "drift"


def _fidelity(
    entry: HarnessRegistryEntry,
    adapter: _Adapter,
    project_root: Path | None,
    shared_profile: dict[str, Any],
) -> list[FidelityResult]:
    """Compare each file that carries the profile with *shared_profile*."""
    harness_root, scoped_project = _harness_roots(entry, adapter, project_root)
    return check_fidelity(
        entry.package_key,
        harness_root=harness_root,
        project_root=scoped_project,
        profile=shared_profile,
    )


def _dry_run_plan(
    entry: HarnessRegistryEntry,
    adapter: _Adapter,
    project_root: Path | None,
    shared_profile: dict[str, Any],
) -> MaterializationRun:
    """Return the no-write dry-run plan for one harness, diffs included.

    Uses the adapter's ``preview`` (its install with ``dry_run=True``), so the
    plan lists every path the install writes — the native config, instruction
    anchor, profile document and data stores as well as the manifest entries —
    with the unified diff each operator-owned target's ``.detail`` carries. An
    adapter without ``preview`` falls back to the manifest-only
    ``install_driver.run_install(dry_run=True, profile=…)`` seam.
    """
    preview = getattr(adapter, "preview", None)
    if callable(preview):
        run = _invoke_with_project(preview, shared_profile, project=project_root)
        if isinstance(run, MaterializationRun):
            return run
    harness_root, scoped_project = _harness_roots(entry, adapter, project_root)
    return install_driver.run_install(
        entry.package_key,
        harness_root=harness_root,
        project_root=scoped_project,
        dry_run=True,
        profile=shared_profile,
    )


def _materialization_error(
    exc: MaterializationError, *, files_written: list[str]
) -> dict[str, object]:
    """Convert a materialization exception to the CLI diagnostic contract.

    A result that carries its own structured ``code`` / ``fix`` in ``detail``
    (for example ``config.unparseable`` for an operator config the install
    refuses to rewrite) surfaces those instead of the generic pair; a link
    refusal names the link (see ``link_refusal_reason_and_fix``). The reason
    always names the file.
    """
    first = exc.run.errors[0] if exc.run.errors else None
    detail = first.detail if first is not None else {}
    named = link_refusal_reason_and_fix(first) if first is not None else None
    reason, fix = named or (
        first.message if first is not None else error_text(exc),
        detail.get(
            "fix",
            "Check that the path above exists and that you can write to it, "
            "then run the command again.",
        ),
    )
    if first is not None and first.path not in reason:
        reason = f"{first.path}: {reason}"
    return _CliUserError(
        code=detail.get("code", "materialization.failed"),
        message="Apothem could not write the configuration.",
        field=first.operation if first is not None else "materialization",
        reason=reason,
        fix=fix,
        files_written=tuple(files_written),
    ).to_dict()


def _refused_by_system(exc: OSError, *, writing: bool = True) -> dict[str, object]:
    """Convert an error the system raised to the CLI diagnostic contract.

    A file that stands where Apothem needs a folder (``~/.apothem`` left as a
    file, say) is named, so the user sees which path to move. A command that
    only looks passes *writing* as False.
    """
    named = isinstance(exc.filename, str) and isinstance(exc, FILE_IN_THE_WAY)
    blocker = blocking_file(Path(exc.filename)) if named else None
    do = "write" if writing else "read"
    return _CliUserError(
        code="materialization.failed",
        message=f"Apothem could not {do} the configuration.",
        field="materialization",
        reason=error_text(exc) if blocker is None else f"{blocker} is not a folder.",
        fix="Check that the path above exists and that you can "
        f"{'write to' if writing else 'read'} it, then run the command again."
        if blocker is None
        else f"Move {blocker} to another place, then run the command again.",
    ).to_dict()
