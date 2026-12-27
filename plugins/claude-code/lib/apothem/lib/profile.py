"""Canonical shared-profile model, normalization, and diagnostics.

This module is the one place a raw profile mapping becomes the normalized
``CanonicalProfile`` that every CLI command and harness materializer consumes:
load a mapping, migrate it forward through the ``schema_version`` chain,
validate it against the packaged JSON schema, coerce and normalize it, and
project a per-harness view with ``for_harness()``.

Two concerns are first-class. Validation failures surface as structured
``ProfileDiagnostic`` records — a code, the offending field, a reason, and a
fix — so a malformed profile yields an actionable message rather than an opaque
jsonschema error or a stack trace. And redaction is a defense boundary, not a
formatting nicety: secret-shaped keys and token-shaped strings are replaced
with ``<redacted>`` before any diagnostic echoes a value, so no raw secret
reaches plain or JSON output. Normalization is deterministic — sorted keys,
stabilized mappings — so ``to_dict()`` round-trips byte-stably.
"""

from __future__ import annotations

import copy
import dataclasses
import functools
import itertools
import json
import os
import re
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final, cast

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import ValidationError

from apothem.lib.claude_agent_mcp import normalize_grants
from apothem.lib.error_text import error_text
from apothem.lib.harness_registry import SUPPORTED_HARNESS_IDS, current_harness_id
from apothem.lib.user_instructions import (
    DEFAULT_FILE,
    InstructionsConfig,
    InstructionsFileError,
    locate,
    read_text,
)
from apothem.schemas import profile_schema_path

DEFAULT_PROFILE_PATH = Path("~/.config/apothem/profile.yaml")
#: Neither a role nor a language is assumed: unset, no surface names one.
DEFAULT_ROLE: Final[str | None] = None
DEFAULT_LANGUAGE: Final[str | None] = None
DEFAULT_STYLE = "concise"
DEFAULT_SERIOUSNESS = "PERSONAL_USE"
DEFAULT_WORKSPACE_DIRECTORY_NAME = ".apothem"
DEFAULT_WORKSPACE_SCOPE = "project-local"

SERIOUSNESS_LEVELS = (
    "EXPLORING",
    "PERSONAL_USE",
    "SHARED",
    "PUBLIC_LAUNCH",
)

# Remedy for a missing profile. Channel-neutral on purpose: the CLI runs as
# `apothem`, `npx @ahmed-g-gad/apothem`, or `python -m apothem`, so the fix
# names the subcommand rather than one program name that may not be on PATH.
PROFILE_NOT_FOUND_FIX = (
    "Create one with the 'profile init' subcommand of the command you ran, or "
    "pass an existing profile with --profile PATH."
)

# Highest profile-schema version this engine understands. A profile stamped
# higher is rejected with an upgrade-the-engine diagnostic before schema
# validation runs.
_CURRENT_SCHEMA_VERSION: Final[int] = 1

# Most extra validation problems a plain-text diagnostic lists after the first;
# the JSON ``errors`` array always carries all of them.
PLAIN_PROBLEM_LIMIT: Final[int] = 10

# Version a profile without ``schema_version`` is read as. Versioning began at
# 1 and every scaffold now stamps the version, so a version-less profile is a
# v1 profile: pinned as a literal, never "whatever the engine supports", so a
# future v1->v2 migration still runs on it.
_UNVERSIONED_PROFILE_VERSION: Final[int] = 1

# MCP transports the schema and model both recognize; streamable-http is the
# modern replacement for sse. The schema↔code cross-check test pins these equal.
MCP_TRANSPORTS = ("stdio", "http", "sse", "streamable-http")

# The transport-conditional required field each server shape must carry. stdio
# servers launch a command; http-family servers carry a url. Mirrors the
# schema's if/then required-key blocks.
MCP_REQUIRED_FIELD_BY_TRANSPORT = {
    "stdio": "command",
    "http": "url",
    "sse": "url",
    "streamable-http": "url",
}

_SENSITIVE_KEY_PARTS = (
    "token",
    "secret",
    "password",
    "credential",
    "api_key",
    "apikey",
    "private_key",
    "authorization",
    "auth",
    "header",
)

_TOKEN_PATTERNS = (
    re.compile(r"(?i)\b(?:bearer\s+)?sk-[A-Za-z0-9_-]{12,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b"),
    re.compile(r"\b[A-Za-z0-9_-]{32,}\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}\b"),
)


@dataclass(frozen=True)
class IdentityProfile:
    """Operator identity fields carried by the shared profile.

    Attributes:
        name: The user's name, as answers and documents write it.
        role: What the user does.
        email: The address for contact lines and authorship.
        website: The user's website.
        github: The user's GitHub account.
    """

    name: str
    role: str | None = DEFAULT_ROLE
    email: str | None = None
    website: str | None = None
    github: str | None = None

    def to_dict(self) -> dict[str, str]:
        """Serialize to a dict, omitting any unset optional field
        (``role`` / ``email`` / ``website`` / ``github``).

        Returns:
            ``name``, plus each optional field that is set.
        """
        payload = {"name": self.name}
        if self.role:
            payload["role"] = self.role
        if self.email:
            payload["email"] = self.email
        if self.website:
            payload["website"] = self.website
        if self.github:
            payload["github"] = self.github
        return payload


@dataclass(frozen=True)
class PreferenceProfile:
    """Workflow and interaction defaults shared across harnesses.

    Attributes:
        language: The main programming language, in lower case. ``None`` writes none.
        style: The style of the assistant's answers.
        formatter: The code formatter to use.
        test_framework: The test framework to use.
    """

    language: str | None = DEFAULT_LANGUAGE
    style: str = DEFAULT_STYLE
    formatter: str | None = None
    test_framework: str | None = None

    def to_dict(self) -> dict[str, str]:
        """Serialize to a dict, omitting any unset optional field
        (``language`` / ``formatter`` / ``test_framework``).

        Returns:
            ``style``, plus each optional field that is set.
        """
        payload = {"language": self.language} if self.language else {}
        payload["style"] = self.style
        if self.formatter:
            payload["formatter"] = self.formatter
        if self.test_framework:
            payload["test_framework"] = self.test_framework
        return payload


@dataclass(frozen=True)
class EnforcementFlags:
    """Opt-in toggles for shipped behaviors that ship default-off.

    Every flag defaults ``False``. Each behavior's machinery stays preserved and
    invokable; setting a flag ``True`` opts the operator into that behavior
    explicitly, never the reverse. Preferences carried as toggles live here;
    effort and model selection are absent-by-default frontmatter resolved per
    request.

    Attributes:
        sprints: Run work of several steps in sprints.
        agent_teams: Send work that splits well to a team of parallel agents.
        multitasking: Run several tasks at once.
        continuous_execution: Go on to the next step without stopping at each natural
            boundary.
        learning_loop: Capture patterns from sessions and offer them as lessons.
    """

    sprints: bool = False
    agent_teams: bool = False
    multitasking: bool = False
    continuous_execution: bool = False
    learning_loop: bool = False

    def to_dict(self) -> dict[str, bool]:
        """Serialize all five opt-in flags to a bool dict (none omitted)."""
        return {
            "sprints": self.sprints,
            "agent_teams": self.agent_teams,
            "multitasking": self.multitasking,
            "continuous_execution": self.continuous_execution,
            "learning_loop": self.learning_loop,
        }


@dataclass(frozen=True)
class InstallPolicy:
    """How ``apothem install`` treats a harness whose tool was not found.

    Both settings are lifecycle selectors like ``exclude_harnesses``, never
    projected into a harness.

    Attributes:
        include_absent: Install every selected harness, whether or not its tool was
            found.
        assume_present: Harness ids counted as found in every case (a tool installed
            where the probes do not look).
    """

    include_absent: bool = False
    assume_present: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        """Serialize both keys, ``assume_present`` as a list."""
        return {
            "include_absent": self.include_absent,
            "assume_present": list(self.assume_present),
        }


#: Routing strategies: classify the task, read the execution signal, or both.
ROUTING_STRATEGIES: Final[tuple[str, ...]] = ("task-class", "execution", "composite")
#: Escalation orders: raise effort before a tier, or a tier before effort.
ROUTING_ESCALATIONS: Final[tuple[str, ...]] = ("effort-first", "tier-first")
#: The generic model tiers, cheapest first. No vendor model name lives here.
ROUTING_TIERS: Final[tuple[str, ...]] = ("fast", "balanced", "deep", "peak")
#: Default relative cost per tier, used only to compare a run against a
#: single-tier baseline (``apothem routing evaluate``).
DEFAULT_RELATIVE_COST: Final[Mapping[str, float]] = {
    "fast": 1,
    "balanced": 5,
    "deep": 25,
    "peak": 50,
}
DEFAULT_ROUTING_STRATEGY: Final[str] = "composite"
DEFAULT_ROUTING_ESCALATION: Final[str] = "effort-first"
DEFAULT_SAVE_STATE_AT_PERCENT: Final[int] = 50
DEFAULT_COMPACT_AT_PERCENT: Final[int] = 75
DEFAULT_PAUSE_AT_USAGE_PERCENT: Final[int] = 90
#: Where run traces go: ``none`` keeps them in local JSON Lines only; ``otlp``
#: also exports them over OpenTelemetry.
TRACE_EXPORTERS: Final[tuple[str, ...]] = ("none", "otlp")
DEFAULT_TRACE_EXPORTER: Final[str] = "none"
#: Default and floor of each whole-number orchestration limit the rules cite by
#: name (``orchestration.retry_cap``); the schema states the same pairs.
ORCHESTRATION_COUNTS: Final[Mapping[str, tuple[int, int]]] = {
    "parallel_threshold": (3, 2),
    "retry_cap": (1, 0),
    "team_failure_threshold": (2, 1),
    "failure_escalation": (3, 1),
    "fix_attempts": (2, 1),
}
#: Failures of one tool in a row that bring up the escalation advice.
DEFAULT_FAILURE_STREAK: Final[int] = 3

#: Top-level profile blocks of work settings: the limits and counts that
#: rules, commands, skills and agents cite by name, such as
#: ``review.round_cap``. Their keys, defaults and checks live in the schema
#: only; :func:`setting_defaults` reads them from there.
SETTING_BLOCKS: Final[tuple[str, ...]] = (
    "agents",
    "audit",
    "context",
    "decision",
    "diagram",
    "document",
    "eval",
    "files",
    "i18n",
    "issue",
    "memory",
    "optimize",
    "plan",
    "release",
    "research",
    "review",
    "ui",
    "visuals",
)


@dataclass(frozen=True)
class RoutingConfig:
    """How work is matched to a model tier and an effort level.

    Attributes:
        strategy: What picks the tier, one of :data:`ROUTING_STRATEGIES`.
        escalation: What is raised first when the work fails, one of
            :data:`ROUTING_ESCALATIONS`.
        tiers: Each generic tier with the harness's own model name, or ``None`` to name
            none (the ``model-routing`` rule says what runs then).
        relative_cost: The cost of one token on each tier relative to the others. It is
            read only when a run is compared against a single-tier baseline.
        failure_streak: How many failures of one tool in a row bring up the escalation
            advice; ``None`` turns the advice off.
    """

    strategy: str = DEFAULT_ROUTING_STRATEGY
    escalation: str = DEFAULT_ROUTING_ESCALATION
    tiers: Mapping[str, str | None] = dataclasses.field(
        default_factory=lambda: dict.fromkeys(ROUTING_TIERS)
    )
    relative_cost: Mapping[str, float] = dataclasses.field(
        default_factory=lambda: dict(DEFAULT_RELATIVE_COST)
    )
    failure_streak: int | None = DEFAULT_FAILURE_STREAK

    def to_dict(self) -> dict[str, Any]:
        """Serialize with every tier present, in cheapest-first order."""
        return {
            "strategy": self.strategy,
            "escalation": self.escalation,
            "tiers": {tier: self.tiers.get(tier) for tier in ROUTING_TIERS},
            "relative_cost": {
                tier: self.relative_cost.get(tier, DEFAULT_RELATIVE_COST[tier])
                for tier in ROUTING_TIERS
            },
            "failure_streak": self.failure_streak,
        }


@dataclass(frozen=True)
class LimitsConfig:
    """Context and usage points, in percent; ``None`` turns that point off.

    The first two points are shares of the context window. The others are shares
    of the harness's usage allowance, in a harness that reports it.

    Attributes:
        save_state_at_percent: Where the agent writes its working state to files.
        compact_at_percent: Where it compacts the conversation. This is above
            ``save_state_at_percent``.
        pause_at_usage_percent: Where it stops and asks, for every usage window that has
            no point of its own.
        pause_at_five_hour_percent: The point for the five-hour window. ``None`` uses
            ``pause_at_usage_percent``, and ``False`` never pauses on this window.
        pause_at_seven_day_percent: The same for the weekly window.
        pause_at_spend_percent: The same for the spend window.
    """

    save_state_at_percent: int | None = DEFAULT_SAVE_STATE_AT_PERCENT
    compact_at_percent: int | None = DEFAULT_COMPACT_AT_PERCENT
    pause_at_usage_percent: int | None = DEFAULT_PAUSE_AT_USAGE_PERCENT
    pause_at_five_hour_percent: int | None = None
    pause_at_seven_day_percent: int | None = None
    pause_at_spend_percent: int | None = None

    def to_dict(self) -> dict[str, int | None]:
        """Serialize every point (``None`` kept, never omitted)."""
        return {
            "save_state_at_percent": self.save_state_at_percent,
            "compact_at_percent": self.compact_at_percent,
            "pause_at_usage_percent": self.pause_at_usage_percent,
            "pause_at_five_hour_percent": self.pause_at_five_hour_percent,
            "pause_at_seven_day_percent": self.pause_at_seven_day_percent,
            "pause_at_spend_percent": self.pause_at_spend_percent,
        }


@dataclass(frozen=True)
class OrchestrationConfig:
    """How the agent runs work: delegation, model routing and limits.

    Unlike :class:`EnforcementFlags`, some behaviors here are on by default.
    Every value is a profile setting the operator can change with ``apothem
    profile set orchestration.<key> <value>``.

    Attributes:
        orchestrator: Keep the main thread lean by handing searches, reviews and
            parallel work to subagents.
        blender: Pick a model tier and effort per task.
        max_parallel_agents: The most subagents running at once; ``None`` is as many as
            the task needs.
        max_agent_depth: How many levels deep agents may start further agents. 1 means
            only the main thread starts agents, and ``None`` is the harness's own limit.
        interactive_planning: Interview the user before writing a large plan.
        auto_skill_building: Save a task that passed and was tested again as a reusable
            skill.
        refine_prompts: Restate each request for its intent before acting on it.
        routing: How a task is matched to a model tier and an effort level.
        limits: The context and usage points.
        notify_setup: Show the active setup once at session start.
        parallel_threshold: The fewest independent units of work that run as a parallel
            team.
        retry_cap: Retries for a failed agent result or tool call before the work moves
            on or escalates.
        team_failure_threshold: Failed agents in one team, after retries, at which its
            result is reported as degraded.
        failure_escalation: Failures in one session, of any kind, after which the agent
            stops and asks.
        fix_attempts: Failed attempts at the same fix before the agent gets a review.
        trace_exporter: Where run traces go: ``none`` keeps them in the workspace,
            ``otlp`` also exports them over OpenTelemetry.
    """

    orchestrator: bool = True
    blender: bool = True
    max_parallel_agents: int | None = None
    max_agent_depth: int | None = None
    interactive_planning: bool = True
    auto_skill_building: bool = False
    refine_prompts: bool = True
    routing: RoutingConfig = dataclasses.field(default_factory=RoutingConfig)
    limits: LimitsConfig = dataclasses.field(default_factory=LimitsConfig)
    notify_setup: bool = True
    parallel_threshold: int = ORCHESTRATION_COUNTS["parallel_threshold"][0]
    retry_cap: int = ORCHESTRATION_COUNTS["retry_cap"][0]
    team_failure_threshold: int = ORCHESTRATION_COUNTS["team_failure_threshold"][0]
    failure_escalation: int = ORCHESTRATION_COUNTS["failure_escalation"][0]
    fix_attempts: int = ORCHESTRATION_COUNTS["fix_attempts"][0]
    trace_exporter: str = DEFAULT_TRACE_EXPORTER

    def to_dict(self) -> dict[str, Any]:
        """Serialize every key, with ``None`` values kept."""
        return {
            "orchestrator": self.orchestrator,
            "blender": self.blender,
            "max_parallel_agents": self.max_parallel_agents,
            "max_agent_depth": self.max_agent_depth,
            "interactive_planning": self.interactive_planning,
            "auto_skill_building": self.auto_skill_building,
            "refine_prompts": self.refine_prompts,
            "routing": self.routing.to_dict(),
            "limits": self.limits.to_dict(),
            "notify_setup": self.notify_setup,
            "parallel_threshold": self.parallel_threshold,
            "retry_cap": self.retry_cap,
            "team_failure_threshold": self.team_failure_threshold,
            "failure_escalation": self.failure_escalation,
            "fix_attempts": self.fix_attempts,
            "trace_exporter": self.trace_exporter,
        }


@dataclass(frozen=True)
class WorkspaceConfig:
    """Where an install keeps its shared data stores.

    Plans stay in ``<project-root>/.apothem/`` whatever these say.
    ``data_home.py`` consumes these fields to resolve the shared data home; they
    define the layout contract for callers that relocate the working directory.

    Attributes:
        directory_name: The name of the single working directory.
        scope: Where that directory is. ``project-local`` puts it under the install
            root: the project root for a project install, the harness configuration
            folder for a user-scope install. ``user-home`` puts it in the user's home.
    """

    directory_name: str = ".apothem"
    scope: str = "project-local"  # "project-local" | "user-home"

    def to_dict(self) -> dict[str, str]:
        """Serialize the workspace config to a string dict (none omitted)."""
        return {"directory_name": self.directory_name, "scope": self.scope}


@functools.cache
def _schema_defs() -> Mapping[str, Any]:
    """Return the profile schema's ``$defs``, read once per process."""
    schema = json.loads(profile_schema_path().read_text(encoding="utf-8"))
    defs: Mapping[str, Any] = schema["$defs"]
    return defs


def _schema_default(node: Mapping[str, Any]) -> object:
    """Return the value a schema node defaults to.

    An object with listed properties defaults to each property's own default
    (its ``default: {}`` stands for "every key at its default"); any other
    node defaults to its ``default``.
    """
    properties = node.get("properties")
    if node.get("type") == "object" and isinstance(properties, Mapping):
        return {key: _schema_default(child) for key, child in properties.items()}
    return copy.deepcopy(node.get("default"))


def setting_defaults() -> dict[str, dict[str, Any]]:
    """Return every work-setting block with each key at its schema default.

    Returns:
        A new nested dict on each call, block name -> key -> default.

    Example:
        >>> setting_defaults()["review"]["round_cap"]
        3
    """
    defs = _schema_defs()
    return {
        block: cast("dict[str, Any]", _schema_default(defs[block]))
        for block in SETTING_BLOCKS
    }


@functools.cache
def _setting_validator(block: str, key: str) -> Draft202012Validator:
    """Return a validator for one work setting's value, built once."""
    return Draft202012Validator(_schema_defs()[block]["properties"][key])


def coerce_settings(profile: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """Normalize the work-setting blocks of *profile* onto their defaults.

    A value is kept when it passes its schema entry; a mapping value is first
    laid over its default, so a profile that sets one entry keeps the others.
    A value that fails, which only an unvalidated profile can hold, falls back
    to its default.

    Args:
        profile: A raw profile, validated or not.

    Returns:
        Every block of :data:`SETTING_BLOCKS` with every key present.
    """
    settings = setting_defaults()
    for block, values in settings.items():
        raw = _mapping(profile.get(block))
        for key, default in values.items():
            if key not in raw:
                continue
            candidate = raw[key]
            if isinstance(default, dict) and isinstance(candidate, Mapping):
                candidate = {**default, **candidate}
            if _setting_validator(block, key).is_valid(candidate):
                values[key] = copy.deepcopy(candidate)
    return settings


def setting_changes(
    settings: Mapping[str, Mapping[str, Any]],
    orchestration: Mapping[str, Any] | None = None,
) -> list[tuple[str, Any]]:
    """Return ``(dotted key, value)`` for each work setting off its default.

    A mapping setting is compared entry by entry, so one changed entry shows as
    ``agents.return_contract_tokens.audit`` rather than the whole map. With
    *orchestration* (``OrchestrationConfig.to_dict()``), the whole-number
    orchestration limits in :data:`ORCHESTRATION_COUNTS` are compared too; the
    rest of that block has its own lines in the managed block.

    Args:
        settings: The blocks to compare; an absent block or key counts as its default.
        orchestration: The orchestration block, or None to leave it out.

    Returns:
        The changes, orchestration first and then block by block; empty when all are at
        their defaults.

    Example:
        >>> setting_changes({"review": {"round_cap": 5}})
        [('review.round_cap', 5)]
    """
    changes: list[tuple[str, Any]] = []
    if orchestration is not None:
        for key, (default, _floor) in ORCHESTRATION_COUNTS.items():
            value = orchestration.get(key, default)
            if value != default:
                changes.append((f"orchestration.{key}", value))
    defaults = setting_defaults()
    for block in SETTING_BLOCKS:
        values = settings.get(block) or {}
        for key, default in defaults[block].items():
            value = values.get(key, default)
            if isinstance(default, dict) and isinstance(value, Mapping):
                for entry in sorted(set(default) | set(value)):
                    if value.get(entry) != default.get(entry):
                        changes.append((f"{block}.{key}.{entry}", value.get(entry)))
            elif value != default:
                changes.append((f"{block}.{key}", value))
    return changes


@dataclass(frozen=True)
class McpServer:
    """One MCP server entry from the shared profile's portability inventory.

    The shape mirrors the schema's ``mcpServer`` ``$def`` and its
    transport-conditional required keys.

    Secret VALUES in ``env`` or ``headers`` SHOULD be written as
    environment-variable references (``${VAR}`` — e.g. ``${GITHUB_TOKEN}``).
    Such a reference passes through to native config verbatim, except in the
    OpenCode config, which substitutes only ``{env:VAR}``: its renderer writes
    each ``${VAR}`` in that form, and leaves out an ``env`` entry such as ``FOO:
    ${FOO}``, which the server inherits. Apothem never resolves a reference at
    render time, so no raw secret literal is materialized into a committable
    scope.

    Attributes:
        transport: How the harness reaches the server: ``stdio``, ``http``,
            ``streamable-http`` or ``sse``. ``sse`` is accepted but deprecated; prefer
            ``streamable-http`` (see ``MCP_TRANSPORTS``).
        command: The program to start, for ``stdio``.
        args: Its arguments.
        url: The server's address, for the other transports.
        env: The environment variables the started program gets.
        headers: The HTTP request headers a remote server gets, which carry Bearer or
            API-key authentication.
    """

    transport: str
    command: str | None = None
    args: tuple[str, ...] = ()
    url: str | None = None
    env: Mapping[str, str] | None = None
    headers: Mapping[str, str] | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a dict, omitting unset optional fields and emitting
        ``env`` / ``headers`` with their keys sorted for deterministic output.

        Returns:
            ``transport``, plus each field that is set.
        """
        payload: dict[str, Any] = {"transport": self.transport}
        if self.command:
            payload["command"] = self.command
        if self.args:
            payload["args"] = list(self.args)
        if self.url:
            payload["url"] = self.url
        if self.env:
            payload["env"] = {key: self.env[key] for key in sorted(self.env)}
        if self.headers:
            payload["headers"] = {
                key: self.headers[key] for key in sorted(self.headers)
            }
        return payload


@dataclass(frozen=True)
class CanonicalProfile:
    """Normalized shared profile consumed by CLI and harness materializers.

    The aggregate root this module produces from a validated mapping. Callers
    read its fields directly and rely on two behaviors: :meth:`to_dict` emits a
    deterministic nested dict — MCP-server keys sorted, harness overrides
    stabilized — so serialization round-trips byte-stably, and
    :meth:`for_harness` returns the per-harness projection by deep-merging the
    named harness's override onto the base profile.

    Attributes:
        identity: Operator identity (name, email, handles).
        preferences: Language and response-style preferences.
        rules: Ordered behavioral-rule identifiers.
        seriousness: Governance seriousness level.
        enforcement: Per-discipline enforcement flags.
        mcp_servers: MCP-server inventory keyed by name, or ``None``.
        agent_mcp_servers: Per agent name, the MCP servers that agent may call
            (the Claude Code CLI install renders each as ``mcp__<server>__*``
            in the agent's ``tools`` list, and the Gemini CLI install as
            ``mcp_<server>_*``); empty by default, so no agent is granted an
            MCP tool.
        harnesses: Per-harness override mappings, or ``None``.
        exclude_harnesses: Harness ids to skip when installing all.
        install: Whether install writes a harness whose tool was not found.
        workspace: Workspace and plans configuration.
        orchestration: Delegation, model routing and limit settings.
        instructions: The user's standing instructions and which harness gets
            which section (:mod:`apothem.lib.user_instructions`).
        settings: The work-setting blocks (:data:`SETTING_BLOCKS`), each key
            at its value or schema default; serialized as top-level keys.
    """

    identity: IdentityProfile
    preferences: PreferenceProfile
    rules: tuple[str, ...] = ()
    seriousness: str = DEFAULT_SERIOUSNESS
    enforcement: EnforcementFlags = EnforcementFlags()
    orchestration: OrchestrationConfig = OrchestrationConfig()
    mcp_servers: Mapping[str, McpServer] | None = None
    agent_mcp_servers: Mapping[str, tuple[str, ...]] | None = None
    harnesses: Mapping[str, Mapping[str, Any]] | None = None
    exclude_harnesses: tuple[str, ...] = ()
    install: InstallPolicy = InstallPolicy()
    workspace: WorkspaceConfig = WorkspaceConfig()
    instructions: InstructionsConfig = dataclasses.field(
        default_factory=InstructionsConfig
    )
    settings: Mapping[str, Mapping[str, Any]] = dataclasses.field(
        default_factory=setting_defaults
    )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the full profile to a nested dict, sorting MCP server
        keys and stabilizing harness-override mappings for deterministic
        output.

        Returns:
            A new dict that shares no mutable value with the profile's settings.
        """
        payload: dict[str, Any] = {
            "identity": self.identity.to_dict(),
            "preferences": self.preferences.to_dict(),
            "rules": list(self.rules),
            "seriousness": self.seriousness,
            "enforcement": self.enforcement.to_dict(),
            "orchestration": self.orchestration.to_dict(),
            "mcp_servers": {
                name: (self.mcp_servers or {})[name].to_dict()
                for name in sorted(self.mcp_servers or {})
            },
            "agent_mcp_servers": {
                agent: list(servers)
                for agent, servers in sorted((self.agent_mcp_servers or {}).items())
            },
            "harnesses": {
                harness: _stable_mapping(override)
                for harness, override in (self.harnesses or {}).items()
            },
            "exclude_harnesses": list(self.exclude_harnesses),
            "install": self.install.to_dict(),
            "workspace": self.workspace.to_dict(),
            "instructions": self.instructions.to_dict(),
        }
        for block in SETTING_BLOCKS:
            payload[block] = copy.deepcopy(dict(self.settings.get(block) or {}))
        return payload

    def for_harness(self, harness_id: str) -> dict[str, Any]:
        """Return this profile with the named harness override applied.

        Args:
            harness_id: A supported harness id, in any spelling
                :func:`normalize_harness_id` accepts.

        Returns:
            The profile as a dict, without the ``harnesses``, ``exclude_harnesses``,
            ``install`` and ``workspace`` blocks.

        Raises:
            ValueError: *harness_id* is not a supported harness.
        """
        canonical_id = normalize_harness_id(harness_id)
        if canonical_id not in SUPPORTED_HARNESS_IDS:
            raise ValueError(f"Unsupported harness id: {harness_id}")
        base = self.to_dict()
        overrides = dict((self.harnesses or {}).get(canonical_id, {}))
        merged = _deep_merge(base, overrides)
        merged.pop("harnesses", None)
        merged.pop("exclude_harnesses", None)
        # install selects which harnesses a run writes; it is not projected.
        merged.pop("install", None)
        # workspace is project-global filesystem layout, not a per-harness
        # surface — strip it from the per-harness projection.
        merged.pop("workspace", None)
        return _stable_mapping(merged)


@dataclass(frozen=True)
class ProfileDiagnostic:
    """Actionable profile validation error suitable for plain or JSON output.

    Attributes:
        code: A stable name for the kind of error, such as ``profile.required``.
        message: What is wrong, in one sentence.
        profile_path: The profile file.
        field: The setting at fault, as a dotted path.
        reason: The validator's own words.
        fix: What to change.
        safe_value: The offending input, redacted. It is never a suggested replacement.
        problems: Every schema error found in one pass (this diagnostic is the first of
            them), so an operator can fix them all in one edit instead of one per run.
    """

    code: str
    message: str
    profile_path: str
    field: str
    reason: str
    fix: str
    safe_value: Any | None = None
    problems: tuple[ProfileDiagnostic, ...] = ()

    def problem_dict(self) -> dict[str, Any]:
        """Serialize the per-problem fields used in the ``errors`` array."""
        return {
            "code": self.code,
            "field": self.field,
            "reason": self.reason,
            "fix": self.fix,
            "safe_value": self.safe_value,
        }

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a dict, appending an empty ``files_written`` list so
        the payload matches the CLI lifecycle-envelope shape. A schema failure
        also carries ``errors``: every problem found, the first one included.

        Returns:
            The JSON payload of the failure.
        """
        payload: dict[str, Any] = {
            "code": self.code,
            "message": self.message,
            "profile_path": self.profile_path,
            "field": self.field,
            "reason": self.reason,
            "fix": self.fix,
            "safe_value": self.safe_value,
            "files_written": [],
        }
        if self.problems:
            payload["errors"] = [problem.problem_dict() for problem in self.problems]
        return payload

    def format_plain(self) -> str:
        """Render the diagnostic as a human-readable plain-text block.

        Returns:
            Several lines without a final newline; the last says that no file was
            written.
        """
        lines = [
            self.message,
            f"Profile: {self.profile_path}",
            f"Field: {self.field}",
            f"Reason: {self.reason}",
            f"Fix: {self.fix}",
        ]
        if self.safe_value is not None:
            lines.append(f"Offending value (redacted): {self.safe_value!r}")
        lines.extend(
            other_problem_lines(
                [problem.problem_dict() for problem in self.problems[1:]]
            )
        )
        lines.append("Files written: none.")
        return "\n".join(lines)


def other_problem_lines(others: list[dict[str, Any]]) -> list[str]:
    """Return the plain-text lines listing validation problems after the first.

    Lists up to :data:`PLAIN_PROBLEM_LIMIT` of them; the JSON ``errors`` array
    always carries the full set.

    Args:
        others: The problems after the first, as :meth:`ProfileDiagnostic.problem_dict`
            returns them.

    Returns:
        A heading and one line per problem; empty when there are none.
    """
    if not others:
        return []
    lines = [f"Other problems ({len(others)}):"]
    for problem in others[:PLAIN_PROBLEM_LIMIT]:
        lines.append(f"  - {problem.get('field')}: {problem.get('reason')}")
    hidden = len(others) - PLAIN_PROBLEM_LIMIT
    if hidden > 0:
        lines.append(f"  - ... and {hidden} more; run with --json for the full list.")
    return lines


class ProfileValidationError(ValueError):
    """Raised when a profile cannot be parsed, validated, or normalized."""

    def __init__(self, diagnostic: ProfileDiagnostic) -> None:
        """Raise from a structured diagnostic, keeping both renderings usable.

        Its plain-text rendering becomes the exception message, so an uncaught
        error still prints the operator-facing block. The object itself stays in
        :attr:`diagnostic`, so a JSON-mode caller emits the machine-readable
        form and does not parse that text.

        Args:
            diagnostic: The full failure record.
        """
        super().__init__(diagnostic.format_plain())
        self.diagnostic = diagnostic


def resolve_profile_path(profile: str | Path | None) -> Path:
    """Return an absolute shared-profile path without dereferencing symlinks.

    Args:
        profile: The path the user gave, with ``~`` allowed, or None for
            :data:`DEFAULT_PROFILE_PATH`.

    Returns:
        The absolute path; the file need not exist.
    """
    selected = Path(profile) if profile is not None else DEFAULT_PROFILE_PATH
    # os.path.abspath normalizes to an absolute path WITHOUT resolving symlinks;
    # Path.resolve would dereference them and break the no-symlink contract above.
    return Path(os.path.abspath(selected.expanduser()))  # noqa: PTH100


def load_profile_file(
    profile_path: Path, *, instructions: bool = True
) -> CanonicalProfile:
    """Read, validate, and normalize a profile YAML file.

    Args:
        profile_path: The YAML file to read; ``~`` is expanded.
        instructions: Read the file with the user's standing instructions too. A
            caller that is about to write that file passes ``False``.

    Returns:
        The validated profile with every default filled in.

    Raises:
        ProfileValidationError: The file is missing, unreadable or not UTF-8, is not
            valid YAML, or fails validation. The error's diagnostic names the field and
            the fix.
    """
    resolved = resolve_profile_path(profile_path)
    if not resolved.exists():
        raise ProfileValidationError(
            ProfileDiagnostic(
                code="profile.not_found",
                message="No profile was found.",
                profile_path=str(resolved),
                field="profile",
                reason="profile file does not exist",
                fix=PROFILE_NOT_FOUND_FIX,
            )
        )

    try:
        raw_text = resolved.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise ProfileValidationError(
            ProfileDiagnostic(
                code="profile.read_failed",
                message="The profile cannot be read.",
                profile_path=str(resolved),
                field="profile",
                reason=f"profile is not valid UTF-8 ({exc.reason} at byte {exc.start})",
                fix="Save the profile as UTF-8 text.",
            )
        ) from exc
    except OSError as exc:
        raise ProfileValidationError(
            ProfileDiagnostic(
                code="profile.read_failed",
                message="The profile cannot be read.",
                profile_path=str(resolved),
                field="profile",
                reason=error_text(exc),
                fix="Check the profile path and file permissions.",
            )
        ) from exc

    try:
        raw_profile = yaml.safe_load(raw_text)
    except yaml.YAMLError as exc:
        raise ProfileValidationError(
            ProfileDiagnostic(
                code="profile.yaml_invalid",
                message="The profile is not valid.",
                profile_path=str(resolved),
                field="profile",
                reason=_one_line(str(exc)),
                fix="Fix the YAML syntax before running the command again.",
            )
        ) from exc
    except RecursionError as exc:
        # The YAML composer recurses once per nesting level, so a deeply
        # nested document exhausts the stack before it is a YAMLError.
        raise ProfileValidationError(
            ProfileDiagnostic(
                code="profile.yaml_invalid",
                message="The profile is not valid.",
                profile_path=str(resolved),
                field="profile",
                reason="YAML nesting is too deep to parse",
                fix="Fix the YAML syntax before running the command again.",
            )
        ) from exc

    shape_problem = _document_shape_problem(raw_profile)
    if shape_problem is not None:
        raise ProfileValidationError(
            ProfileDiagnostic(
                code="profile.yaml_invalid",
                message="The profile is not valid.",
                profile_path=str(resolved),
                field="profile",
                reason=shape_problem,
                fix=(
                    "Simplify the YAML: remove self-referencing aliases and "
                    "deep nesting."
                ),
            )
        )

    if raw_profile is None:
        raw_profile = {}
    if not isinstance(raw_profile, Mapping):
        raise ProfileValidationError(
            ProfileDiagnostic(
                code="profile.type_invalid",
                message="The profile is not valid.",
                profile_path=str(resolved),
                field="profile",
                reason="profile document must be a mapping",
                fix="Use YAML key/value fields such as identity.name.",
                safe_value=redact_value(raw_profile),
            )
        )

    profile = validate_profile(raw_profile, profile_path=resolved)
    if not instructions:
        return profile
    return dataclasses.replace(
        profile, instructions=_read_instructions(profile.instructions, resolved)
    )


def _read_instructions(
    config: InstructionsConfig, profile_path: Path
) -> InstructionsConfig:
    """Return *config* with the text of the file it names.

    No file at the default place means the user has no standing instructions.
    A file the profile names must be there.
    """
    file = config.file
    if file is None:
        return config
    default = os.path.realpath(resolve_profile_path(None))
    config = dataclasses.replace(
        config, another_profile=os.path.realpath(profile_path) != default
    )
    path = Path(file)
    try:
        path = locate(file, profile_path)
        if file == DEFAULT_FILE and not os.path.lexists(path):
            return dataclasses.replace(config, path=str(path))
        text = read_text(path)
    except InstructionsFileError as exc:
        raise ProfileValidationError(
            ProfileDiagnostic(
                code="profile.instructions_unreadable",
                message="The user's standing instructions cannot be read.",
                profile_path=str(path),
                field="instructions.file",
                reason=exc.reason,
                fix=f"{exc.fix} To go without it, run: "
                "apothem profile set instructions.file null",
            )
        ) from exc
    problems = _managed_block_marker_problems({"instructions": text}, path)
    if problems:
        raise ProfileValidationError(
            dataclasses.replace(
                problems[0],
                message="The user's standing instructions cannot be used.",
                field="instructions.file",
                fix=f"Take that marker line out of {path}: keep your own text there,"
                " not a file Apothem wrote.",
            )
        )
    return dataclasses.replace(config, text=text, path=str(path))


def current_schema_version() -> int:
    """Return the highest profile-schema version this engine reads and writes."""
    return _CURRENT_SCHEMA_VERSION


# Ordered profile-schema migration chain. Each entry maps a source version N to
# a callable that returns the profile upgraded to version N+1. The chain is a
# no-op while only v1 exists; a future v1->v2 migration registers as
# ``_MIGRATIONS[1] = _migrate_v1_to_v2`` and slots in without touching the
# driver loop in ``migrate_profile``.
_MIGRATIONS: dict[int, Callable[[Mapping[str, Any]], Mapping[str, Any]]] = {
    # 1: _migrate_v1_to_v2,  # registered when schema_version 2 ships.
}


def migrate_profile(
    profile: Mapping[str, Any], *, profile_path: str | Path = "<memory>"
) -> Mapping[str, Any]:
    """Forward-migrate *profile* to the current schema version.

    A version-less profile is read as ``_UNVERSIONED_PROFILE_VERSION`` (1) and
    migrated forward like any other v1 profile. A profile
    stamped with a version greater than this engine supports is rejected with an
    upgrade-the-engine diagnostic before any schema validation runs, so a
    newer-version profile surfaces an actionable message rather than an opaque
    ``additionalProperties`` error. A non-integer or otherwise malformed
    ``schema_version`` is left for the jsonschema validator to reject. The v1
    migration chain is a no-op: the mapping is returned unchanged.

    Args:
        profile: The raw profile.
        profile_path: The file named in the diagnostic.

    Returns:
        The profile in the current schema version.

    Raises:
        ProfileValidationError: The profile declares a newer version than this engine
            supports.
    """
    declared = profile.get("schema_version", _UNVERSIONED_PROFILE_VERSION)
    # bool is an int subclass; treat a non-int (including bool) version as
    # malformed and let the schema validator emit the precise diagnostic.
    if isinstance(declared, int) and not isinstance(declared, bool):
        if declared > _CURRENT_SCHEMA_VERSION:
            raise ProfileValidationError(
                ProfileDiagnostic(
                    code="profile.version_unsupported",
                    message="The profile is not valid.",
                    profile_path=str(profile_path),
                    field="schema_version",
                    reason=(
                        f"profile declares schema_version {declared} but this "
                        f"Apothem supports up to {_CURRENT_SCHEMA_VERSION}"
                    ),
                    fix=(
                        "Upgrade Apothem to a version that supports this "
                        "profile (the profile was written by a newer Apothem)."
                    ),
                )
            )
        # A declared version below the first supported one has no migration
        # entry point; fall through so the schema's minimum-1 constraint
        # produces the standard diagnostic, mirroring how a non-int version
        # is deferred to the validator above.
        if declared >= 1:
            version = declared
            while version < _CURRENT_SCHEMA_VERSION:
                profile = _MIGRATIONS[version](profile)
                version += 1
    return profile


# Bounds on a parsed profile document. A real profile nests about five levels
# and holds at most a few hundred values. The bounds sit far above that and
# below the point where recursive validation and redaction would exhaust the
# stack, or where YAML aliases (which share one object per anchor) would expand
# into an exponential walk.
_MAX_DOCUMENT_DEPTH: Final[int] = 64
_MAX_DOCUMENT_VALUES: Final[int] = 100_000


def _document_shape_problem(document: object) -> str | None:
    """Return why a parsed YAML document cannot be validated safely, or None.

    Walks the document iteratively (so the check itself cannot overflow the
    stack) and reports, in plain words, a value that contains itself (an alias
    cycle such as ``&a [*a]``), nesting deeper than ``_MAX_DOCUMENT_DEPTH``, or
    more than ``_MAX_DOCUMENT_VALUES`` values once aliases are followed.
    """
    stack: list[tuple[object, int, frozenset[int]]] = [(document, 0, frozenset())]
    visited = 0
    while stack:
        value, depth, ancestors = stack.pop()
        visited += 1
        if visited > _MAX_DOCUMENT_VALUES:
            return (
                f"profile expands to more than {_MAX_DOCUMENT_VALUES} values "
                "once YAML aliases are followed"
            )
        if isinstance(value, Mapping):
            children: list[object] = list(value.values())
        elif isinstance(value, list):
            children = list(value)
        else:
            continue
        if id(value) in ancestors:
            return "YAML aliases form a cycle: a value contains itself"
        if depth >= _MAX_DOCUMENT_DEPTH:
            return f"profile nests deeper than {_MAX_DOCUMENT_DEPTH} levels"
        inner = ancestors | {id(value)}
        stack.extend((child, depth + 1, inner) for child in children)
    return None


def _current_harness_names(profile: Mapping[str, Any]) -> Mapping[str, Any]:
    """Return *profile* with each earlier harness name read as its current id.

    A ``harnesses`` key or an ``exclude_harnesses`` item that names a harness
    by a name an earlier release used (see
    :func:`apothem.lib.harness_registry.earlier_harness_ids`) is read as that
    harness's public id. When the profile also holds the current id, its value
    is kept and the earlier key's value is dropped; an excluded harness listed
    under both names is listed once. Anything else, including a value of the
    wrong type, is left for the schema to judge.
    """
    harnesses = profile.get("harnesses")
    excluded = profile.get("exclude_harnesses")
    renamed_harnesses = isinstance(harnesses, Mapping) and any(
        isinstance(key, str) and current_harness_id(key) for key in harnesses
    )
    renamed_excluded = isinstance(excluded, list) and any(
        isinstance(item, str) and current_harness_id(item) for item in excluded
    )
    if not renamed_harnesses and not renamed_excluded:
        return profile
    result = dict(profile)
    if renamed_harnesses and isinstance(harnesses, Mapping):
        current: dict[Any, Any] = {}
        earlier: dict[str, Any] = {}
        for key, value in harnesses.items():
            target = current_harness_id(key) if isinstance(key, str) else None
            if target is None:
                current[key] = value
            else:
                earlier.setdefault(target, value)
        for target, value in earlier.items():
            current.setdefault(target, value)
        result["harnesses"] = current
    if renamed_excluded and isinstance(excluded, list):
        items: list[object] = []
        mapped: set[str] = set()
        for item in excluded:
            target = current_harness_id(item) if isinstance(item, str) else None
            if target is None:
                # The same id as an earlier name already gave: listed once.
                if item not in mapped:
                    items.append(item)
            elif target not in items:
                items.append(target)
                mapped.add(target)
        result["exclude_harnesses"] = items
    return result


def _current_assume_present(profile: Mapping[str, Any]) -> Mapping[str, Any]:
    """Return *profile* with ``install.assume_present`` read by current ids.

    An item naming a harness by an earlier release's name is read as that
    harness's public id, listed once; anything else is left for the schema.
    """
    install = profile.get("install")
    items = install.get("assume_present") if isinstance(install, Mapping) else None
    if not isinstance(items, list) or not any(
        isinstance(item, str) and current_harness_id(item) for item in items
    ):
        return profile
    renamed: list[object] = []
    for item in items:
        target = current_harness_id(item) if isinstance(item, str) else None
        value = target if target is not None else item
        if value not in renamed:
            renamed.append(value)
    result = dict(profile)
    result["install"] = {
        **cast("Mapping[str, Any]", install),
        "assume_present": renamed,
    }
    return result


def validate_profile(
    profile: Mapping[str, Any], *, profile_path: str | Path = "<memory>"
) -> CanonicalProfile:
    """Validate *profile* against the packaged schema, then normalize it.

    Beyond the schema, no key or string value may carry a managed-block
    marker (see :func:`_managed_block_marker_problems`). Every problem from
    both checks is reported in one pass.

    Args:
        profile: The raw profile, of any supported schema version.
        profile_path: The file named in the diagnostics.

    Returns:
        The normalized profile with every default filled in.

    Raises:
        ProfileValidationError: The profile has at least one problem. The error's
            diagnostic is the first one and carries them all.

    Example:
        >>> raw = {"schema_version": 1, "identity": {"name": "Ada"}}
        >>> validate_profile(raw).identity.name
        'Ada'
    """
    profile = migrate_profile(profile, profile_path=profile_path)
    profile = _current_harness_names(profile)
    profile = _current_assume_present(profile)
    schema = yaml.safe_load(profile_schema_path().read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    # Type-stable sort key: an error path mixes str mapping keys with int
    # array indices, and comparing those directly raises TypeError.
    errors = sorted(
        validator.iter_errors(profile),
        key=lambda err: [(isinstance(p, int), str(p)) for p in err.absolute_path],
    )
    problems = (
        *(_diagnostic_from_validation_error(error, profile_path) for error in errors),
        *_managed_block_marker_problems(profile, profile_path),
        *([] if errors else _orchestration_limit_problems(profile, profile_path)),
        *([] if errors else _setting_order_problems(profile, profile_path)),
    )
    if problems:
        raise ProfileValidationError(
            dataclasses.replace(problems[0], problems=problems)
        )
    return coerce_profile(profile)


#: Error code for profile text that carries a managed-block marker.
_MANAGED_BLOCK_MARKER_CODE: Final[str] = "profile.managed_block_marker"


def _profile_strings(
    document: object,
) -> Iterator[tuple[tuple[object, ...], str]]:
    """Yield ``(field_path, text)`` for every string key and value.

    A key is reported at the path it names, so a marker in an MCP server name
    or an ``env`` variable name is located the same way as one in a value.
    """
    pending: list[tuple[tuple[object, ...], object]] = [((), document)]
    while pending:
        path, value = pending.pop()
        if isinstance(value, str):
            yield path, value
            continue
        if isinstance(value, Mapping):
            children = [((*path, key), item) for key, item in value.items()]
            for child_path, _ in children:
                if isinstance(child_path[-1], str):
                    yield child_path, child_path[-1]
        elif isinstance(value, list):
            children = [((*path, index), item) for index, item in enumerate(value)]
        else:
            continue
        pending.extend(reversed(children))


def _managed_block_marker_problems(
    profile: Mapping[str, Any], profile_path: str | Path
) -> list[ProfileDiagnostic]:
    """Return one diagnostic per profile field that carries a managed-block marker.

    The markers delimit the block Apothem owns inside operator-owned
    instruction files (AGENTS.md, GEMINI.md, rule files). Profile text reaches
    that block verbatim, so a marker in it would end the block early or open
    a second one. The materializer neutralizes any marker that still gets
    through; rejecting it here tells the operator at load time instead. The
    diagnostic names the field path and the marker, never the value, which
    may be a credential.
    """
    # Imported here, not at module load: harness_materializer imports this
    # module, and the marker strings are its frozen contract.
    from apothem.lib.harness_materializer import (
        APOTHEM_BLOCK_BEGIN,
        APOTHEM_BLOCK_END,
    )

    found: dict[tuple[object, ...], list[str]] = {}
    for path, text in _profile_strings(profile):
        for marker in (APOTHEM_BLOCK_BEGIN, APOTHEM_BLOCK_END):
            if marker not in text:
                continue
            markers = found.setdefault(path, [])
            if marker not in markers:
                markers.append(marker)
    return [
        ProfileDiagnostic(
            code=_MANAGED_BLOCK_MARKER_CODE,
            message="The profile is not valid.",
            profile_path=str(profile_path),
            field=_format_field_path(path),
            reason=(
                f"contains {' and '.join(markers)}, which Apothem reserves to "
                "delimit the block it manages in instruction files"
            ),
            fix="Remove the marker from this field; Apothem writes it itself.",
        )
        for path, markers in found.items()
    ]


def _orchestration_limit_problems(
    profile: Mapping[str, Any], profile_path: str | Path
) -> list[ProfileDiagnostic]:
    """Return a diagnostic when the save-state point is not below the compact point.

    The schema checks each limit on its own; the order between the two context
    points spans two fields, so it is checked here, for the shared block and
    for each harness override as it applies on top of the shared block.
    """
    base = _mapping(_mapping(profile.get("orchestration")).get("limits"))
    scopes: list[tuple[str, Mapping[str, Any]]] = [("orchestration.limits", base)]
    for harness_id, override in _mapping(profile.get("harnesses")).items():
        limits = _mapping(
            _mapping(_mapping(override).get("orchestration")).get("limits")
        )
        if limits:
            scopes.append(
                (
                    f"harnesses.{harness_id}.orchestration.limits",
                    {**base, **limits},
                )
            )
    problems: list[ProfileDiagnostic] = []
    for field_path, limits in scopes:
        save = limits.get("save_state_at_percent", DEFAULT_SAVE_STATE_AT_PERCENT)
        compact = limits.get("compact_at_percent", DEFAULT_COMPACT_AT_PERCENT)
        if isinstance(save, int) and isinstance(compact, int) and save >= compact:
            problems.append(
                ProfileDiagnostic(
                    code="profile.limits_order",
                    message="The profile is not valid.",
                    profile_path=str(profile_path),
                    field=field_path,
                    reason=(
                        f"save_state_at_percent ({save}) must be below "
                        f"compact_at_percent ({compact})"
                    ),
                    fix=(
                        "Lower save_state_at_percent or raise compact_at_percent, "
                        "or set one of them to null to turn it off."
                    ),
                )
            )
    return problems


#: How each part of an ordered work setting must relate to the next part.
_ORDER_CHECKS: Final[Mapping[str, Callable[[int, int], bool]]] = {
    "below": lambda first, second: first < second,
    "at or below": lambda first, second: first <= second,
    "above": lambda first, second: first > second,
}

#: Work settings whose parts must keep an order, as (block, key, parts in
#: order, relation of each part to the next, error code, fix).
_ORDERED_SETTINGS: Final[
    tuple[tuple[str, str, tuple[str, ...], str, str, str], ...]
] = (
    (
        "files",
        "size_tiers",
        ("small", "medium", "large"),
        "below",
        "profile.size_tiers_order",
        "Give each band a higher line count than the band before it.",
    ),
    (
        "files",
        "prose_tokens",
        ("chunk", "split"),
        "at or below",
        "profile.prose_tokens_order",
        "Set chunk at or below split.",
    ),
    (
        "context",
        "unknown_window_tokens",
        ("save_state", "compact"),
        "below",
        "profile.unknown_window_tokens_order",
        "Set save_state below compact.",
    ),
    (
        "memory",
        "topic_file_lines",
        ("min", "max"),
        "at or below",
        "profile.topic_file_lines_order",
        "Set min at or below max.",
    ),
    (
        "research",
        "readiness_bands",
        ("ready", "fix_top_risks", "revise"),
        "above",
        "profile.readiness_bands_order",
        "Give each band a lower score than the band before it.",
    ),
    (
        "research",
        "source_tiers",
        ("medium", "large"),
        "below",
        "profile.source_tiers_order",
        "Set medium below large.",
    ),
    (
        "plan",
        "phase_tiers",
        ("medium", "large"),
        "below",
        "profile.phase_tiers_order",
        "Set medium below large.",
    ),
    (
        "plan",
        "spec_tiers",
        ("medium", "large"),
        "below",
        "profile.spec_tiers_order",
        "Set medium below large.",
    ),
    (
        "plan",
        "group_phases",
        ("min", "max"),
        "at or below",
        "profile.group_phases_order",
        "Set min at or below max.",
    ),
)


def _setting_order_problems(
    profile: Mapping[str, Any], profile_path: str | Path
) -> list[ProfileDiagnostic]:
    """Return a diagnostic for each work setting whose parts are out of order.

    The schema checks each number on its own; the order between the parts of
    one setting, and the readiness weights' total of 100, span several fields,
    so they are checked here on the value as it applies (set parts laid over
    the defaults).
    """
    settings = coerce_settings(profile)
    problems: list[ProfileDiagnostic] = []
    for block, key, parts, relation, code, fix in _ORDERED_SETTINGS:
        value = settings[block][key]
        holds = _ORDER_CHECKS[relation]
        if not all(holds(value[a], value[b]) for a, b in itertools.pairwise(parts)):
            shown = ", ".join(f"{part} {value[part]}" for part in parts)
            problems.append(
                ProfileDiagnostic(
                    code=code,
                    message="The profile is not valid.",
                    profile_path=str(profile_path),
                    field=f"{block}.{key}",
                    reason=f"each part must be {relation} the next ({shown})",
                    fix=fix,
                )
            )
    weights = settings["research"]["readiness_weights"]
    total = sum(weights.values())
    if total != 100:
        problems.append(
            ProfileDiagnostic(
                code="profile.readiness_weights_total",
                message="The profile is not valid.",
                profile_path=str(profile_path),
                field="research.readiness_weights",
                reason=f"the weights add up to {total}, not 100",
                fix="Change the weights so they add up to 100.",
            )
        )
    return problems


def _optional_int(value: object, default: int | None) -> int | None:
    """Return *value* as an int, ``None`` when explicitly null, else *default*.

    A key that is absent keeps *default*; a key set to null turns the setting
    off. Booleans are not ints here.
    """
    if value is None:
        return None
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    return default


def _flag_with_default(mapping: Mapping[str, Any], key: str, default: bool) -> bool:
    """Return the bool at *key*, or *default* when the key is absent or null."""
    value = mapping.get(key)
    return default if value is None else bool(value)


def coerce_orchestration(value: object) -> OrchestrationConfig:
    """Normalize a raw ``orchestration`` mapping onto its defaults.

    Args:
        value: The raw block; anything but a mapping counts as an empty one.

    Returns:
        The block with every key present.
    """
    raw = _mapping(value)
    routing = _mapping(raw.get("routing"))
    tiers = _mapping(routing.get("tiers"))
    cost = _mapping(routing.get("relative_cost"))
    limits = _mapping(raw.get("limits"))
    defaults = LimitsConfig()

    def limit(key: str, default: int | None) -> int | None:
        return _optional_int(limits[key], default) if key in limits else default

    def window_limit(key: str) -> int | None:
        return False if limits.get(key) is False else limit(key, None)

    max_agents = raw.get("max_parallel_agents")
    return OrchestrationConfig(
        orchestrator=_flag_with_default(raw, "orchestrator", True),
        blender=_flag_with_default(raw, "blender", True),
        max_parallel_agents=_optional_int(max_agents, None),
        max_agent_depth=_optional_int(raw.get("max_agent_depth"), None),
        interactive_planning=_flag_with_default(raw, "interactive_planning", True),
        auto_skill_building=_flag_with_default(raw, "auto_skill_building", False),
        refine_prompts=_flag_with_default(raw, "refine_prompts", True),
        routing=RoutingConfig(
            strategy=_normalize_scalar(routing.get("strategy"))
            or DEFAULT_ROUTING_STRATEGY,
            escalation=_normalize_scalar(routing.get("escalation"))
            or DEFAULT_ROUTING_ESCALATION,
            tiers={tier: _optional_scalar(tiers.get(tier)) for tier in ROUTING_TIERS},
            relative_cost={
                tier: _positive_number(cost.get(tier), DEFAULT_RELATIVE_COST[tier])
                for tier in ROUTING_TIERS
            },
            failure_streak=(
                _optional_int(routing["failure_streak"], DEFAULT_FAILURE_STREAK)
                if "failure_streak" in routing
                else DEFAULT_FAILURE_STREAK
            ),
        ),
        limits=LimitsConfig(
            save_state_at_percent=limit(
                "save_state_at_percent", defaults.save_state_at_percent
            ),
            compact_at_percent=limit("compact_at_percent", defaults.compact_at_percent),
            pause_at_usage_percent=limit(
                "pause_at_usage_percent", defaults.pause_at_usage_percent
            ),
            pause_at_five_hour_percent=window_limit("pause_at_five_hour_percent"),
            pause_at_seven_day_percent=window_limit("pause_at_seven_day_percent"),
            pause_at_spend_percent=window_limit("pause_at_spend_percent"),
        ),
        notify_setup=_flag_with_default(raw, "notify_setup", True),
        trace_exporter=(
            exporter
            if (exporter := _normalize_scalar(raw.get("trace_exporter")))
            in TRACE_EXPORTERS
            else DEFAULT_TRACE_EXPORTER
        ),
        **{
            key: _int_at_least(raw.get(key), floor, default)
            for key, (default, floor) in ORCHESTRATION_COUNTS.items()
        },
    )


def _int_at_least(value: object, floor: int, default: int) -> int:
    """Return *value* when it is an int of at least *floor*, else *default*."""
    if isinstance(value, int) and not isinstance(value, bool) and value >= floor:
        return value
    return default


def _positive_number(value: object, default: float) -> float:
    """Return *value* when it is a positive int or float, else *default*."""
    if isinstance(value, int | float) and not isinstance(value, bool) and value > 0:
        return value
    return default


def coerce_profile(profile: Mapping[str, Any]) -> CanonicalProfile:
    """Apply profile defaults and deterministic normalization.

    Args:
        profile: A validated profile, or a raw one: a value of the wrong type falls back
            to its default and nothing is reported.

    Returns:
        The normalized profile.
    """
    identity = _mapping(profile.get("identity"))
    preferences = _mapping(profile.get("preferences"))
    enforcement = _mapping(profile.get("enforcement"))
    workspace = _mapping(profile.get("workspace"))
    harnesses = _mapping(profile.get("harnesses"))
    install = _mapping(profile.get("install"))
    instructions = _mapping(profile.get("instructions"))

    normalized_harnesses: dict[str, Mapping[str, Any]] = {}
    for harness_id in sorted(harnesses, key=_harness_sort_key):
        value = harnesses[harness_id]
        if isinstance(value, Mapping):
            normalized_harnesses[normalize_harness_id(harness_id)] = _stable_mapping(
                value
            )

    return CanonicalProfile(
        identity=IdentityProfile(
            name=_normalize_scalar(identity.get("name", "")),
            role=_optional_scalar(identity.get("role")),
            email=_optional_scalar(identity.get("email")),
            website=_optional_scalar(identity.get("website")),
            github=_optional_scalar(identity.get("github")),
        ),
        preferences=PreferenceProfile(
            language=normalize_language(preferences.get("language")),
            style=_normalize_scalar(preferences.get("style", DEFAULT_STYLE))
            or DEFAULT_STYLE,
            formatter=_optional_scalar(preferences.get("formatter")),
            test_framework=_optional_scalar(preferences.get("test_framework")),
        ),
        rules=tuple(_normalize_rules(profile.get("rules"))),
        seriousness=_normalize_scalar(profile.get("seriousness", DEFAULT_SERIOUSNESS))
        or DEFAULT_SERIOUSNESS,
        enforcement=EnforcementFlags(
            sprints=_normalize_flag(enforcement.get("sprints")),
            agent_teams=_normalize_flag(enforcement.get("agent_teams")),
            multitasking=_normalize_flag(enforcement.get("multitasking")),
            continuous_execution=_normalize_flag(
                enforcement.get("continuous_execution")
            ),
            learning_loop=_normalize_flag(enforcement.get("learning_loop")),
        ),
        orchestration=coerce_orchestration(profile.get("orchestration")),
        mcp_servers=_normalize_mcp_servers(profile.get("mcp_servers")),
        agent_mcp_servers=_normalize_agent_mcp_servers(
            profile.get("agent_mcp_servers")
        ),
        harnesses=normalized_harnesses,
        exclude_harnesses=tuple(
            sorted(
                (
                    normalize_harness_id(item)
                    for item in _sequence(profile.get("exclude_harnesses"))
                ),
                key=_harness_sort_key,
            )
        ),
        install=InstallPolicy(
            include_absent=_normalize_flag(install.get("include_absent")),
            assume_present=tuple(
                sorted(
                    {
                        normalize_harness_id(item)
                        for item in _sequence(install.get("assume_present"))
                    },
                    key=_harness_sort_key,
                )
            ),
        ),
        workspace=WorkspaceConfig(
            directory_name=_normalize_scalar(workspace.get("directory_name"))
            or DEFAULT_WORKSPACE_DIRECTORY_NAME,
            scope=_normalize_scalar(workspace.get("scope")) or DEFAULT_WORKSPACE_SCOPE,
        ),
        instructions=InstructionsConfig(
            file=_optional_scalar(instructions.get("file", DEFAULT_FILE)),
            only_for={
                str(title): tuple(normalize_harness_id(item) for item in _sequence(ids))
                for title, ids in _mapping(instructions.get("only_for")).items()
            },
            text=str(instructions.get("text") or ""),
            path=str(instructions.get("path") or ""),
            another_profile=instructions.get("another_profile") is True,
        ),
        settings=coerce_settings(profile),
    )


def normalize_harness_id(value: object) -> str:
    """Return the canonical spelling for an already supported harness id."""
    return _normalize_scalar(value).lower()


def normalize_language(value: object) -> str | None:
    """Return the language preference in lower case, or None when it is empty."""
    return _normalize_scalar(value).lower() or DEFAULT_LANGUAGE


def token_shaped(text: str) -> bool:
    """Return True when *text* holds a string shaped like an access token."""
    return any(pattern.search(text) for pattern in _TOKEN_PATTERNS)


def redact_value(value: object, *, field_path: tuple[object, ...] = ()) -> object:
    """Return *value* with secret-like keys and token-shaped strings redacted.

    A value collapses to ``"<redacted>"`` on either of two independent triggers:
    its path ends in a sensitive key part (``_SENSITIVE_KEY_PARTS`` — token,
    secret, password, credential, ...), or, for a string, it matches a known
    token shape (``_TOKEN_PATTERNS``). Mappings and lists are walked
    recursively, so a nested secret is caught by its path even when the value
    itself is not token-shaped. This is a defense boundary, not a formatting
    nicety: it gates every value a ``ProfileDiagnostic`` echoes, so no raw
    secret reaches plain or JSON output.

    Args:
        value: A value from the profile, of any type.
        field_path: The keys and indexes that lead to *value*. The default is the
            profile's top level. Each level of the walk appends its own key or index.

    Returns:
        A redacted copy of a mapping or list; any other value as it is or
        ``"<redacted>"``.

    Example:
        >>> redact_value({"api_token": "abc", "port": 80})
        {'api_token': '<redacted>', 'port': 80}
    """
    if _path_is_sensitive(field_path):
        return "<redacted>"
    if isinstance(value, str):
        if any(pattern.search(value) for pattern in _TOKEN_PATTERNS):
            return "<redacted>"
        return value
    if isinstance(value, Mapping):
        redacted: dict[str, Any] = {}
        for key, item in value.items():
            redacted[str(key)] = redact_value(item, field_path=(*field_path, key))
        return redacted
    if isinstance(value, list):
        return [
            redact_value(item, field_path=(*field_path, index))
            for index, item in enumerate(value)
        ]
    return value


def _diagnostic_from_validation_error(
    error: ValidationError, profile_path: str | Path
) -> ProfileDiagnostic:
    """Return the diagnostic for one schema *error*, with its value redacted."""
    field = _format_field_path(error.absolute_path)
    return ProfileDiagnostic(
        code=_error_code(error.validator),
        message="The profile is not valid.",
        profile_path=str(profile_path),
        field=field,
        reason=error.message,
        fix=_suggest_fix(error),
        safe_value=_offending_value(error),
    )


def _offending_value(error: ValidationError) -> object:
    """Return the redacted input that failed, narrowed to what actually failed.

    An ``additionalProperties`` failure is reported against the whole parent
    mapping; echoing that would print the entire profile for one misspelled
    key. Only the unexpected keys (with their redacted values) are returned.
    """
    path = tuple(error.absolute_path)
    instance = error.instance
    if error.validator == "additionalProperties" and isinstance(instance, Mapping):
        schema = error.schema if isinstance(error.schema, Mapping) else {}
        allowed = set(schema.get("properties", {}))
        patterns = list(schema.get("patternProperties", {}))
        extras = [
            key
            for key in instance
            if key not in allowed
            and not any(re.search(pattern, str(key)) for pattern in patterns)
        ]
        if extras:
            return {
                str(key): redact_value(instance[key], field_path=(*path, key))
                for key in extras
            }
    return redact_value(instance, field_path=path)


def _error_code(validator_name: object) -> str:
    """Return the diagnostic code for the schema keyword that failed."""
    if not isinstance(validator_name, str):
        return "profile.validation_failed"
    return {
        "additionalProperties": "profile.unknown_field",
        "enum": "profile.invalid_choice",
        "format": "profile.invalid_format",
        "minLength": "profile.empty_value",
        "required": "profile.required",
        "type": "profile.invalid_type",
        "uniqueItems": "profile.duplicate_value",
    }.get(validator_name, "profile.validation_failed")


def _suggest_fix(error: ValidationError) -> str:
    """Return one sentence that says how to correct the field *error* is about."""
    if error.validator == "required":
        return "Add the missing required field."
    if error.validator == "additionalProperties":
        return "Remove the unsupported field or correct its spelling."
    if error.validator == "enum":
        validator_value = error.validator_value
        if not isinstance(validator_value, Iterable) or isinstance(
            validator_value, str | bytes
        ):
            return "Use one of the allowed values."
        choices = ", ".join(repr(choice) for choice in validator_value)
        return f"Use one of: {choices}."
    if error.validator == "format":
        return "Use a value that matches the required format."
    if error.validator == "minLength":
        return "Use a non-empty value."
    if error.validator == "type":
        return "Use a value with the expected type."
    if error.validator == "uniqueItems":
        return "Remove duplicate values."
    return "Fix the profile field and run the command again."


def _format_field_path(path: Iterable[object]) -> str:
    parts = [str(part) for part in path]
    return ".".join(parts) if parts else "profile"


def _mapping(value: object) -> Mapping[str, Any]:
    if isinstance(value, Mapping):
        return value
    return {}


def _sequence(value: object) -> list[object]:
    if isinstance(value, list):
        return list(value)
    if value is None:
        return []
    return [value]


def _normalize_scalar(value: object) -> str:
    if value is None:
        return ""
    return _normalize_newlines(str(value)).strip()


def _optional_scalar(value: object) -> str | None:
    normalized = _normalize_scalar(value)
    return normalized or None


def _normalize_flag(value: object) -> bool:
    """Coerce an opt-in enforcement flag to bool; absent reads as default-off."""
    return bool(value)


def _normalize_newlines(value: str) -> str:
    return value.replace("\r\n", "\n").replace("\r", "\n")


def _normalize_rules(value: object) -> list[str]:
    """Return *value* as a list of rule texts, without blank ones."""
    normalized: list[str] = []
    for item in _sequence(value):
        rule = _normalize_scalar(item)
        if rule:
            normalized.append(rule)
    return normalized


def _normalize_mcp_servers(value: object) -> dict[str, McpServer]:
    """Normalize the profile MCP inventory into name-keyed McpServer values.

    Servers are emitted in sorted name order for deterministic output. Each
    server's transport is lower-cased; stdio ``args`` and ``env`` values are
    coerced to strings. Non-mapping entries are skipped (the schema rejects
    them before this runs on a validated profile).
    """
    servers: dict[str, McpServer] = {}
    mapping = _mapping(value)
    for name in sorted(mapping):
        spec = mapping[name]
        if not isinstance(spec, Mapping):
            continue
        env_raw = _mapping(spec.get("env"))
        env = {str(key): _normalize_scalar(item) for key, item in env_raw.items()}
        headers_raw = _mapping(spec.get("headers"))
        headers = {
            str(key): _normalize_scalar(item) for key, item in headers_raw.items()
        }
        servers[_normalize_scalar(name)] = McpServer(
            transport=_normalize_scalar(spec.get("transport")).lower(),
            command=_optional_scalar(spec.get("command")),
            args=tuple(str(item) for item in _sequence(spec.get("args"))),
            url=_optional_scalar(spec.get("url")),
            env=env or None,
            headers=headers or None,
        )
    return servers


def _normalize_agent_mcp_servers(value: object) -> dict[str, tuple[str, ...]]:
    """Normalize ``agent_mcp_servers`` into sorted, de-duplicated server tuples.

    A malformed agent or server name is dropped here rather than raised (the
    schema rejects it before this runs on a validated profile), so a mapping
    that skipped validation can never carry a name that widens a grant.
    """
    grants: dict[str, tuple[str, ...]] = {}
    mapping = _mapping(value)
    for agent in sorted(mapping, key=str):
        try:
            grants.update(normalize_grants({agent: mapping[agent]}))
        except ValueError:
            continue
    return grants


def _union_lists(base: list[Any], override: list[Any]) -> list[Any]:
    """Return base ++ override with order preserved and duplicates removed."""
    merged = list(base)
    for item in override:
        if item not in merged:
            merged.append(item)
    return merged


def _deep_merge(base: Mapping[str, Any], override: Mapping[str, Any]) -> dict[str, Any]:
    """Merge *override* onto *base* with the ratified per-harness semantics.

    Mappings merge recursively; list-valued overrides (e.g. ``rules``) UNION
    additively (base first, then new, deduplicated) — the ratified "refine"
    semantics, not silent replace. The MCP inventory unions by server name with
    each named server replaced wholesale, so an overridden server carries only
    its own transport's keys (no stale-field pollution). Other scalars override.
    """
    merged = dict(base)
    for key, value in override.items():
        existing = merged.get(key)
        if (
            key == "mcp_servers"
            and isinstance(existing, Mapping)
            and isinstance(value, Mapping)
        ):
            merged[key] = {**existing, **value}
        elif isinstance(existing, Mapping) and isinstance(value, Mapping):
            merged[key] = _deep_merge(existing, value)
        elif isinstance(existing, list) and isinstance(value, list):
            merged[key] = _union_lists(existing, value)
        else:
            merged[key] = value
    return merged


def _stable_mapping(value: Mapping[str, Any]) -> dict[str, Any]:
    """Return *value* with its keys sorted, at every level, so output is repeatable."""
    stable: dict[str, Any] = {}
    for key in sorted(value):
        item = value[key]
        if isinstance(item, Mapping):
            stable[str(key)] = _stable_mapping(item)
        elif isinstance(item, list):
            stable[str(key)] = [
                _stable_mapping(child) if isinstance(child, Mapping) else child
                for child in item
            ]
        else:
            stable[str(key)] = item
    return stable


def _harness_sort_key(value: object) -> tuple[int, str]:
    harness_id = normalize_harness_id(value)
    try:
        return (SUPPORTED_HARNESS_IDS.index(harness_id), harness_id)
    except ValueError:
        return (len(SUPPORTED_HARNESS_IDS), harness_id)


def _path_is_sensitive(path: tuple[object, ...]) -> bool:
    joined = ".".join(str(part).lower() for part in path)
    return any(part in joined for part in _SENSITIVE_KEY_PARTS)


def _one_line(value: str) -> str:
    return " ".join(value.split())


__all__ = [
    "DEFAULT_LANGUAGE",
    "DEFAULT_PROFILE_PATH",
    "DEFAULT_ROLE",
    "DEFAULT_SERIOUSNESS",
    "DEFAULT_STYLE",
    "DEFAULT_WORKSPACE_DIRECTORY_NAME",
    "DEFAULT_WORKSPACE_SCOPE",
    "MCP_REQUIRED_FIELD_BY_TRANSPORT",
    "MCP_TRANSPORTS",
    "ORCHESTRATION_COUNTS",
    "ROUTING_ESCALATIONS",
    "ROUTING_STRATEGIES",
    "ROUTING_TIERS",
    "SERIOUSNESS_LEVELS",
    "SETTING_BLOCKS",
    "SUPPORTED_HARNESS_IDS",
    "TRACE_EXPORTERS",
    "CanonicalProfile",
    "EnforcementFlags",
    "IdentityProfile",
    "LimitsConfig",
    "McpServer",
    "OrchestrationConfig",
    "PreferenceProfile",
    "ProfileDiagnostic",
    "ProfileValidationError",
    "RoutingConfig",
    "WorkspaceConfig",
    "coerce_orchestration",
    "coerce_profile",
    "coerce_settings",
    "load_profile_file",
    "migrate_profile",
    "normalize_harness_id",
    "normalize_language",
    "redact_value",
    "resolve_profile_path",
    "setting_changes",
    "setting_defaults",
    "validate_profile",
]
