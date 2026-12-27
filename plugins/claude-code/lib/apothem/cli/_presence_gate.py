"""The tool-presence gate ``install``, ``quickstart`` and ``update`` share.

A run writes a harness's configuration only when the tool it configures is on
this machine (see :mod:`apothem.lib.tool_presence`), unless the operator
overrides the check. :func:`_gate_selection` splits the selected harness ids
into the ones the run writes and the ones it skips:

- ``--harness all`` skips each harness whose tool was not found and reports it;
  when none is left, the run stops with ``harness.none_present``.
- A named harness whose tool was not found stops the run with
  ``harness.tool_absent`` before anything is written.
- ``update`` gates only a harness that is not installed yet: refreshing an
  existing install never needs the tool, and an install whose tool is gone
  gets an advisory instead. An install whose only trace was a managed block
  that is gone still counts, so the update ``verify`` names can write it back.
- ``install.assume_present`` in the profile counts a harness as found.
- A harness with no tool to detect (GLM) is installed only when named with
  ``--harness`` or when the override is on; ``--harness all`` skips it with
  :data:`NO_TOOL_REASON`, and ``update --harness all`` still refreshes it when
  it is installed.

The override is ``--include-absent``, then :data:`INCLUDE_ABSENT_ENV`, then the
profile's ``install.include_absent``. Through the flag or the profile, each
harness installed without its tool is named in a ``tool_presence_override``
warning. Through the environment variable alone the run is silent, because
that is how scripts, CI jobs and the test suite declare the machine on purpose.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import apothem.cli as _pkg
from apothem.cli._helpers import _CliUserError, _invoke_with_project
from apothem.cli._missing_block_report import missing_block_paths
from apothem.lib import tool_presence
from apothem.lib.propagation import user_home
from apothem.lib.tool_presence import INCLUDE_ABSENT_ENV, ToolPresence


@dataclass(frozen=True)
class PresencePolicy:
    """Whether to install for a tool that was not found, and who said so.

    Attributes:
        include_absent: Whether to install anyway.
        source: Where that was asked for, ``flag``, ``env`` or ``profile``; None when it
            was not.
        assume_present: The harnesses the profile says are there.
    """

    include_absent: bool = False
    source: str | None = None
    assume_present: frozenset[str] = frozenset()


@dataclass
class GateOutcome:
    """The harnesses a run writes, and what it says about the others.

    Attributes:
        kept: The harnesses to write.
        skipped: One ``results`` row per harness left out.
        warnings: What there is to say: the check was switched off, a tool is new or
            gone, or the sign of it is weak.
        lines: The lines that name the skipped harnesses in plain output.
    """

    kept: list[str]
    skipped: list[dict[str, object]] = field(default_factory=list)
    warnings: list[dict[str, object]] = field(default_factory=list)
    lines: list[str] = field(default_factory=list)


def resolve_policy(
    flag: bool,
    shared_profile: Mapping[str, Any] | None,
    env: Mapping[str, str] | None = None,
) -> PresencePolicy:
    """Work out the policy from the flag, then the environment, then the profile.

    Args:
        flag: Whether ``--include-absent`` was given.
        shared_profile: The profile's settings, or None without a profile.
        env: The environment; None means the process's own.
    """
    environ = os.environ if env is None else env
    install = (shared_profile or {}).get("install")
    install_block: Mapping[str, Any] = install if isinstance(install, Mapping) else {}
    raw_assumed = install_block.get("assume_present") or []
    assumed = frozenset(
        str(item).strip().lower() for item in raw_assumed if isinstance(item, str)
    )
    if flag:
        return PresencePolicy(True, "flag", assumed)
    if tool_presence.env_include_absent(environ):
        return PresencePolicy(True, "env", assumed)
    if install_block.get("include_absent") is True:
        return PresencePolicy(True, "profile", assumed)
    return PresencePolicy(tool_presence.DEFAULT_INCLUDE_ABSENT, None, assumed)


def probe_harness(harness_id: str) -> ToolPresence:
    """Probe *harness_id* against this machine's home, environment and platform."""
    return tool_presence.probe(
        harness_id, home=user_home(), env=os.environ, platform=sys.platform
    )


#: The probe the gate calls, through the ``apothem.cli`` package so a test can
#: stand in for it.
_probe_harness = probe_harness


def _display_name(harness_id: str) -> str:
    try:
        return _pkg.get_harness_entry(harness_id).display_name
    except KeyError:
        return harness_id


def not_found_message(presence: ToolPresence) -> str:
    """Return ``<Display> not found (looked for ...)`` for an absent harness."""
    return (
        f"{_display_name(presence.harness_id)} not found "
        f"(looked for {presence.looked_for_text()})"
    )


def absent_error(presence: ToolPresence) -> _CliUserError:
    """Describe a harness the user named whose tool was not found.

    Args:
        presence: What the search for the tool found.
    """
    display = _display_name(presence.harness_id)
    return _CliUserError(
        code="harness.tool_absent",
        message=f"Apothem did not find {display} on this machine.",
        field="harness",
        reason=not_found_message(presence) + ".",
        fix=(
            f"Install {display}, or pass --include-absent (or set "
            f"{INCLUDE_ABSENT_ENV}=1, or add it to install.assume_present in "
            "the profile)."
        ),
    )


def none_present_error(absent: list[ToolPresence]) -> _CliUserError:
    """Describe a run in which none of the selected tools was found.

    Args:
        absent: What the search found for each of them.
    """
    listed = "; ".join(
        f"{item.harness_id} ("
        f"{'no tool to detect' if item.signal == 'not-applicable' else item.looked_for_text()})"
        for item in absent
    )
    return _CliUserError(
        code="harness.none_present",
        message="Apothem found none of the selected tools on this machine.",
        field="harness",
        reason=f"no selected harness's tool was found: {listed}.",
        fix=(
            "Install one of the tools, or pass --include-absent (or set "
            f"{INCLUDE_ABSENT_ENV}=1) to install their configuration anyway."
        ),
    )


#: The skip reason for a harness with no tool to detect (GLM) in a batch run.
NO_TOOL_REASON = "no tool to detect; name it with --harness to install"


def _advisory(harness_id: str, operation: str, message: str) -> dict[str, object]:
    """Return a ``results`` row that only tells the user something."""
    return {
        "harness": harness_id,
        "outcome": "advisory",
        "operation": operation,
        "path": None,
        "message": message,
    }


def _is_installed(harness_id: str, project_root: Path | None) -> bool | None:
    """Return whether *harness_id* carries an Apothem install.

    So does one that reads as not installed while a file its install record
    lists lost Apothem's block: ``verify`` names the update that repairs it.

    ``None`` means the check cannot run here (a project-scope harness with no
    project root, or an adapter that failed to load or answer); the caller
    then leaves the harness to the checks that follow.
    """
    try:
        entry = _pkg.get_harness_entry(harness_id)
    except KeyError:
        return None
    if entry.scope == "project" and project_root is None:
        return None
    try:
        adapter = _pkg._load_adapter_for_entry(entry)
        return bool(
            _invoke_with_project(adapter.is_installed, project=project_root)
        ) or bool(missing_block_paths(entry, adapter, project_root, installed=False))
    except Exception:
        return None


def _present_notes(
    presence: ToolPresence, harness_id: str, verb: str, is_batch: bool
) -> list[dict[str, object]]:
    """Return what to tell the user about a harness whose tool was found."""
    if verb == "update" and is_batch:
        message = f"newly detected ({presence.detail}); this update installs it."
    elif presence.fallback_only and not is_batch:
        message = f"detected by {presence.detail} only."
    else:
        return []
    return [
        _advisory(harness_id, "tool_presence", f"{_display_name(harness_id)} {message}")
    ]


def _gate_selection(
    ids: list[str],
    verb: str,
    is_batch: bool,
    policy: PresencePolicy,
    project_root: Path | None,
    *,
    dry_run: bool = False,
) -> GateOutcome:
    """Split *ids* into the harnesses a run writes and the ones it skips.

    Raises:
        _CliUserError: ``harness.tool_absent`` for a named harness whose tool
            was not found; ``harness.none_present`` for a batch that found none.
    """
    if policy.include_absent and policy.source == "env":
        return GateOutcome(kept=list(ids))
    table = tool_presence.presence_table()
    outcome = GateOutcome(kept=[])
    overridden: list[str] = []
    absent: list[ToolPresence] = []
    for harness_id in ids:
        if harness_id not in table or harness_id in policy.assume_present:
            outcome.kept.append(harness_id)
            continue
        presence = _pkg._probe_harness(harness_id)
        if presence.signal == "not-applicable":
            if _keep_undetectable(harness_id, verb, is_batch, policy, project_root):
                outcome.kept.append(harness_id)
                continue
            absent.append(presence)
            _record_skip(outcome, harness_id, NO_TOOL_REASON, dry_run=dry_run)
            continue
        if verb == "update":
            installed = _is_installed(harness_id, project_root)
            # A batch counts a harness it cannot check as not installed, so a
            # project-scope harness with no --project is gated, not refused.
            if installed or (installed is None and not is_batch):
                outcome.kept.append(harness_id)
                if installed and not presence.present:
                    outcome.warnings.append(
                        _advisory(
                            harness_id,
                            "tool_presence",
                            f"{not_found_message(presence)}; the install is "
                            "refreshed, and 'apothem uninstall --harness "
                            f"{harness_id}' removes it if the tool is gone.",
                        )
                    )
                continue
        if presence.present:
            outcome.kept.append(harness_id)
            outcome.warnings.extend(
                _present_notes(presence, harness_id, verb, is_batch)
            )
            continue
        if policy.include_absent:
            outcome.kept.append(harness_id)
            overridden.append(harness_id)
            continue
        if not is_batch:
            raise absent_error(presence)
        absent.append(presence)
        _record_skip(outcome, harness_id, not_found_message(presence), dry_run=dry_run)
    if overridden:
        source = (
            "--include-absent"
            if policy.source == "flag"
            else ("install.include_absent in the profile")
        )
        outcome.warnings.append(
            {
                "harness": None,
                "harnesses": overridden,
                "outcome": "warning",
                "operation": "tool_presence_override",
                "path": None,
                "message": (
                    f"{source} installs these harnesses although their tool was "
                    f"not found: {', '.join(overridden)}."
                ),
            }
        )
    if is_batch and not outcome.kept and absent:
        raise none_present_error(absent)
    return outcome


def _keep_undetectable(
    harness_id: str,
    verb: str,
    is_batch: bool,
    policy: PresencePolicy,
    project_root: Path | None,
) -> bool:
    """Return whether a harness with no tool to detect stays in the run.

    Such a harness (GLM, a model-backend projection) is installed only when
    named with --harness or when the override is on; a batch leaves it out,
    except that ``update`` still refreshes one that is already installed.
    """
    if not is_batch or policy.include_absent:
        return True
    return verb == "update" and bool(_is_installed(harness_id, project_root))


def _record_skip(
    outcome: GateOutcome, harness_id: str, reason: str, *, dry_run: bool
) -> None:
    """Add the ``results`` row and the plain line for one skipped harness."""
    outcome.skipped.append(
        {
            "harness": harness_id,
            "outcome": "skipped",
            "operation": "tool_presence",
            "path": None,
            "message": f"{'would skip' if dry_run else 'skipped'}: {reason}",
        }
    )
    verb_word = "Would skip" if dry_run else "Skipped"
    outcome.lines.append(f"- {verb_word} {harness_id}: {reason}")


def is_detected(presence: ToolPresence) -> bool:
    """Return whether *presence* found the tool (a harness with none never is)."""
    return presence.present and presence.signal != "not-applicable"


def _detected_ids(ids: list[str]) -> list[str]:
    """Return the ids in *ids* whose tool :func:`probe_harness` finds."""
    table = tool_presence.presence_table()
    return [
        harness_id
        for harness_id in ids
        if harness_id in table and is_detected(_pkg._probe_harness(harness_id))
    ]
