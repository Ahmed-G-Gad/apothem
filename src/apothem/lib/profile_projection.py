"""Shared profile→harness projection seam.

The single place that turns a per-harness-resolved canonical profile into the
two surfaces a harness adapter materializes:

- a Markdown *managed-block body* (identity / preferences / rules / seriousness
  / opted-in behaviors / orchestration / work settings changed from their
  defaults / the user's standing instructions) folded into an instruction anchor via the sentinel merge
  primitives, and
- a *native-config fragment* (MCP server inventory + preferences) for the
  adapters that render their own config file and own a file MCP surface.

Every adapter install path routes through :func:`project` so the shared profile
genuinely reaches harness output — the fix for the core-thesis gap where the
profile was validated and then discarded.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

from apothem.lib.harness_instruction_files import INSTRUCTION_FILES
from apothem.lib.harness_materializer import (
    MarkdownProfileFields,
    extract_markdown_fields,
)
from apothem.lib.harness_model_controls import control_lines
from apothem.lib.harness_registry import get_harness_entry
from apothem.lib.profile import ROUTING_TIERS, setting_changes
from apothem.lib.user_instructions import (
    InstructionsConfig,
    for_harness,
    instruction_lines,
    pointer_lines,
    version_line,
)

# Human-readable label per enforcement flag, mirroring the schema descriptions.
# Default-off flags emit no prose, so a clean install renders no behaviors block.
_ENFORCEMENT_LABELS: dict[str, str] = {
    "sprints": "Sprint apparatus for non-trivial multi-step work",
    "agent_teams": "Parallel agent-team dispatch for parallelizable work",
    "multitasking": "Parallel multi-task execution",
    "continuous_execution": "Continuous multi-step advancement across natural boundaries",
    "learning_loop": (
        "Continuous-learning capture and pattern promotion. Before starting, read"
        " `learning/lessons/main.md` in the workspace folder when it exists; an agent"
        " reads `learning/lessons/<its-name>.md`, so name that file in its brief"
    ),
}

#: The ``orchestration.limits`` key of each usage window with a point of its own.
_USAGE_WINDOWS: dict[str, str] = {
    "pause_at_five_hour_percent": "five-hour",
    "pause_at_seven_day_percent": "weekly",
    "pause_at_spend_percent": "spend",
}

_MANAGED_BLOCK_NOTE = (
    "Managed by Apothem from the shared profile. Edits inside the sentinels are "
    "overwritten on the next `apothem install`; change the shared profile instead."
)


@dataclass(frozen=True)
class ProjectedSurfaces:
    """The surfaces a harness adapter materializes from the shared profile.

    The MCP inventory is *materialized* into native config only by the adapters
    that render their own config file (opencode, qwen_code, hermes), via the
    ``mcp_servers_for`` / ``render_mcp_*`` helpers. For every other adapter it
    appears as an instruction-context reference in the managed block.

    Attributes:
        managed_block_body: The Markdown folded into an instruction anchor: identity,
            preferences, rules, opted-in behaviors, a list of the MCP servers and the
            user's standing instructions.
        standing_instructions: The end of that body: the section with the user's own
            text, or empty.
    """

    managed_block_body: str
    standing_instructions: str = ""


def project(
    profile_for_harness: dict[str, Any], harness_id: str, root: Path | None = None
) -> ProjectedSurfaces:
    """Project a per-harness-resolved profile into the managed-block surface.

    Args:
        profile_for_harness: The output of ``CanonicalProfile.for_harness(...)``: a
            merged dict of identity, preferences, rules, seriousness, enforcement and
            mcp_servers.
        harness_id: The public adapter id. On a harness where Apothem registers no
            session-start hook, the body asks the assistant to state the setup itself
            (:func:`has_session_start_hook`).
        root: The folder an install in the home writes in; by default, the one in use.

    Returns:
        The surfaces, holding the body of the managed block without its markers.
    """
    fields = extract_markdown_fields(profile_for_harness)
    mcp_names = sorted((profile_for_harness.get("mcp_servers") or {}).keys())
    body = _render_managed_block_body(
        fields,
        mcp_names,
        session_hook=has_session_start_hook(harness_id),
        controls=control_lines(harness_id),
    )
    standing = _standing_instructions(fields.instructions, harness_id, body, root)
    return ProjectedSurfaces(
        "\n".join([body, "", *standing]) if standing else body,
        "\n".join(standing),
    )


def _standing_instructions(
    config: InstructionsConfig, harness_id: str, body: str, root: Path | None
) -> list[str]:
    """Return the section with the user's own instructions, after *body*.

    It comes last, so a long text hides none of the short settings before it.
    A file inside a project gets the line that says where the user's file is, or
    nothing when no section is for the harness. A home file that no section is for
    gets only the version, so its copy counts as current.
    """
    entry = INSTRUCTION_FILES.get(harness_id)
    if entry is None or not config.text:
        return []
    wanted = for_harness(config, harness_id)
    if entry.carrier != "anchor":
        return pointer_lines(config) if wanted else []
    if not wanted:
        return [version_line(config)]
    if entry.misplaced(root) is not None:
        return pointer_lines(config)
    limit, measure = entry.room(root), entry.measure(root)
    if limit is not None:
        limit = max(limit - measure(body), 0)
    return instruction_lines(
        config,
        harness_id,
        get_harness_entry(harness_id).display_name,
        limit=limit,
        measure=measure,
    )


def has_session_start_hook(harness_id: str) -> bool:
    """Return True where the install registers Apothem's session-start hook.

    Those are the harnesses whose registry entry marks hooks as native. An id
    the registry does not know counts as having none.

    Args:
        harness_id: The harness's public id.

    Returns:
        True only where hooks are registered natively.

    Example:
        >>> has_session_start_hook("claude-code"), has_session_start_hook("zed")
        (True, False)
    """
    try:
        entry = get_harness_entry(harness_id)
    except (KeyError, ValueError):
        return False
    return entry.capability_status.get("hooks") == "native"


def _render_managed_block_body(
    fields: MarkdownProfileFields,
    mcp_names: list[str],
    *,
    session_hook: bool,
    controls: Sequence[str],
) -> str:
    """Render the managed-block Markdown, omitting fields with no value."""
    lines: list[str] = [
        "# Apothem Shared Profile",
        "",
        _MANAGED_BLOCK_NOTE,
        "",
        "## Operator",
        "",
        f"- **Name:** {fields.name}" if fields.name else "- **Name:** (unset)",
    ]
    if fields.role:
        lines.append(f"- **Role:** {fields.role}")
    if fields.email:
        lines.append(f"- **Email:** {fields.email}")
    if fields.website:
        lines.append(f"- **Website:** {fields.website}")
    if fields.github:
        lines.append(f"- **GitHub:** @{fields.github}")
    lines += ["", "## Preferences", ""]
    if fields.language:
        lines.append(f"- **Primary language:** {fields.language}")
    lines += [
        f"- **Response style:** {fields.style}, unless the user picked a style in"
        " this tool or asks for another",
        f"- **Governance seriousness:** {fields.seriousness}",
    ]
    if fields.rules:
        lines += ["", "## Custom Rules", ""]
        lines += [f"- {rule}" for rule in fields.rules]
    opted_in = [
        label
        for key, label in _ENFORCEMENT_LABELS.items()
        if fields.enforcement.get(key)
    ]
    if opted_in:
        lines += ["", "## Opted-in Behaviors", ""]
        lines += [f"- {label}" for label in opted_in]
    if fields.orchestration:
        lines += ["", "## Orchestration", ""]
        lines += orchestration_lines(
            fields.orchestration, session_hook=session_hook, controls=controls
        )
    changed = setting_lines(fields.settings, fields.orchestration)
    if changed:
        lines += ["", "## Settings", ""]
        lines += changed
    if mcp_names:
        lines += [
            "",
            "## MCP Servers",
            "",
            "Configured MCP servers (materialized into the harnesses with a native"
            " MCP config surface; named here as reference for the rest):",
        ]
        lines += [f"- {name}" for name in mcp_names]
    return "\n".join(lines)


def _on_off(value: object) -> str:
    return "on" if value else "off"


def _percent(value: object, what: str) -> str:
    off = isinstance(value, bool) or not isinstance(value, int)
    return f"{what} off" if off else f"{what} at {value}%"


def _routing_text(orchestration: Mapping[str, Any]) -> str:
    """Say how the ``model-routing`` rule is set, and which model each tier names.

    With the blender off the rule does not apply, so an unset tier says nothing.
    """
    routing = orchestration.get("routing") or {}
    tiers = routing.get("tiers") or {}
    models = {tier: tiers.get(tier) for tier in ROUTING_TIERS}
    models["peak"] = models["peak"] or models["deep"]
    named = ", ".join(f"{tier} = {model}" for tier, model in models.items() if model)
    unset = ", ".join(tier for tier, model in models.items() if not model)
    parts = [f"{routing.get('strategy')}, {routing.get('escalation')}", named]
    if unset and orchestration.get("blender"):
        parts.append(
            f"no model set for {unset} (pass a family this tool offers for such work"
            " when it costs less than the model in use, else pass none)"
        )
    return "; ".join(part for part in parts if part)


def orchestration_lines(
    orchestration: Mapping[str, Any],
    *,
    session_hook: bool = True,
    controls: Sequence[str] = (),
) -> list[str]:
    """Render the orchestration settings as the managed block's bullet lines.

    The lines carry the values the rules read (``model-routing``,
    ``agent-orchestration``, ``context-management-protocol``), so the agent
    never has to guess them.

    Args:
        orchestration: ``OrchestrationConfig.to_dict()``.
        session_hook: The harness runs Apothem's session-start hook, which shows the
            setup. Without it no hook can, so while ``notify_setup`` is on one line asks
            the assistant to state it.
        controls: The harness's lines from
            :func:`~apothem.lib.harness_model_controls.control_lines`, shown while the
            blender is on.

    Returns:
        Markdown bullet lines, without newlines.
    """
    limits = orchestration.get("limits") or {}
    cap = orchestration.get("max_parallel_agents")
    depth = orchestration.get("max_agent_depth")
    nesting = (
        [f"- **Agent depth:** at most {depth} (1 = only the main thread starts agents)"]
        if isinstance(depth, int)
        else []
    )
    traces = (
        ["- **Traces:** kept local and also exported over OpenTelemetry (OTLP)"]
        if orchestration.get("trace_exporter") == "otlp"
        else []
    )
    refine = (
        [
            "- **Before acting on a request:** restate the goal, the deliverable and"
            " what done looks like, keep every requirement, fit it to the model and"
            " effort in use, following the vendor's current prompting guide, and show"
            " the restated goal when its meaning changed"
        ]
        if orchestration.get("refine_prompts")
        else []
    )
    notice = (
        [
            "- **First reply of a session:** tell the user this setup in one line,"
            " once, with the command below that changes it"
        ]
        if orchestration.get("notify_setup") and not session_hook
        else []
    )
    return [
        f"- **Orchestrator:** {_on_off(orchestration.get('orchestrator'))}"
        " (hand broad searches, independent reviews and separable work to subagents;"
        " do small work directly)",
        f"- **Blender:** {_on_off(orchestration.get('blender'))}"
        " (pick a model tier and effort per task)",
        "- **Parallel agents:** "
        + (f"at most {cap}" if isinstance(cap, int) else "as many as the task needs"),
        *nesting,
        f"- **Routing:** {_routing_text(orchestration)}",
        *(controls if orchestration.get("blender") else ()),
        f"- **Interactive planning:** {_on_off(orchestration.get('interactive_planning'))};"
        f" **prompt refinement:** {_on_off(orchestration.get('refine_prompts'))};"
        f" **skill building:** {_on_off(orchestration.get('auto_skill_building'))}",
        "- **Limits:** "
        + "; ".join(
            (
                _percent(limits.get("save_state_at_percent"), "save state"),
                _percent(limits.get("compact_at_percent"), "suggest compacting"),
                _percent(limits.get("pause_at_usage_percent"), "pause on usage"),
                *(
                    _percent(limits[key], f"pause on {window} usage")
                    for key, window in _USAGE_WINDOWS.items()
                    if limits.get(key) is not None
                ),
            )
        )
        + " (the tool's own automatic compaction stays in charge; save state before it)",
        *refine,
        *traces,
        *notice,
        "- Change a value with `apothem profile set orchestration.<key> <value>`.",
    ]


def _setting_value(value: object) -> str:
    """Return one setting's value as the managed block writes it."""
    if value is None:
        return "none"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, list | tuple):
        return ", ".join(str(item) for item in value)
    return str(value)


def setting_lines(
    settings: Mapping[str, Mapping[str, Any]], orchestration: Mapping[str, Any]
) -> list[str]:
    """Render the work settings that differ from their defaults.

    The rules, commands, skills and agents cite each setting by name with its
    default (``the `review.round_cap` setting (default 3)``), so only a changed
    value needs a line; a profile left at the defaults renders no section.

    Args:
        settings: The profile's work-setting blocks.
        orchestration: The profile's orchestration block.

    Returns:
        A lead line, one bullet per change and a closing bullet with the command, or an
        empty list.
    """
    changes = setting_changes(settings, orchestration)
    if not changes:
        return []
    return [
        "Settings changed from the default each rule states; every other"
        " setting keeps its default:",
        *(f"- `{key}`: {_setting_value(value)}" for key, value in changes),
        "- Change a value with `apothem profile set <key> <value>`.",
    ]


def mcp_servers_for(profile_for_harness: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Return the profile's MCP inventory keyed by name (canonical shape).

    The canonical per-server dict carries ``transport`` plus the
    transport-relevant keys (``command``/``args``/``env`` for stdio, ``url`` for
    http-family). Per-harness materializers translate this into their vendor MCP
    shape via the ``render_mcp_*`` helpers below.

    Args:
        profile_for_harness: A profile :meth:`CanonicalProfile.for_harness` returned.

    Returns:
        A copy per server, so a renderer can change it; empty when the profile declares
        none.
    """
    servers = profile_for_harness.get("mcp_servers") or {}
    return {name: dict(spec) for name, spec in servers.items()}


def render_mcp_standard(
    servers: dict[str, dict[str, Any]],
    *,
    variant: str = "standard",
) -> dict[str, dict[str, Any]]:
    """Render MCP servers in the ``mcpServers`` shape (qwen-code, hermes).

    stdio → ``command``/``args``/``env``. The http-family shape depends on
    *variant*:

    - ``"standard"`` (default) — emits the spec-standard ``type``
      discriminator plus ``url`` for every http-family transport. ``http`` and
      ``streamable-http`` both render ``type: "http"`` (the current MCP shape);
      a back-compat ``sse`` server renders ``type: "sse"`` but is never the
      default a new server should use — prefer ``streamable-http``.
    - ``"gemini"`` (e.g. qwen-code / gemini-family ``settings.json``) — keeps the
      harness-specific keys: ``streamable-http`` → ``httpUrl`` (the streamable
      endpoint key that surface expects), ``http``/``sse`` → ``url``. No ``type``
      discriminator, matching that surface's native reader.
    - ``"hermes"`` — ``url`` for every http-family transport, plus
      ``transport: "sse"`` for an ``sse`` server. Hermes reads that key and no
      ``type``; without it, Hermes takes a ``url`` as Streamable HTTP
      (https://hermesagent.com/docs/reference/mcp-config-reference).

    ``env`` and ``headers`` (remote auth) pass through verbatim; a ``${VAR}``
    reference in a value is emitted as-is and never resolved here, so no raw
    secret literal is materialized into the native config.

    Args:
        servers: The inventory :func:`mcp_servers_for` returns.
        variant: ``"standard"``, ``"gemini"`` or ``"hermes"``.

    Returns:
        Server name -> native entry, in the order given.

    Example:
        >>> render_mcp_standard({"docs": {"transport": "http", "url": "https://x.test"}})
        {'docs': {'type': 'http', 'url': 'https://x.test'}}
    """
    rendered: dict[str, dict[str, Any]] = {}
    for name, spec in servers.items():
        transport = spec.get("transport", "stdio")
        entry: dict[str, Any] = {}
        if transport == "stdio":
            if spec.get("command"):
                entry["command"] = spec["command"]
            if spec.get("args"):
                entry["args"] = spec["args"]
            if spec.get("env"):
                entry["env"] = spec["env"]
        elif variant == "gemini":
            # Gemini-family native reader: streamable endpoints use httpUrl; the
            # rest use url. No spec ``type`` discriminator on this surface.
            if transport == "streamable-http":
                entry["httpUrl"] = spec.get("url", "")
            else:
                entry["url"] = spec.get("url", "")
            if spec.get("headers"):
                entry["headers"] = spec["headers"]
        elif variant == "hermes":
            entry["url"] = spec.get("url", "")
            if transport == "sse":
                entry["transport"] = "sse"
            if spec.get("headers"):
                entry["headers"] = spec["headers"]
        else:
            # Spec-standard remote shape: a ``type`` discriminator + ``url``.
            # streamable-http is the modern default and renders type "http";
            # bare sse is back-compat only and never a rendered default.
            entry["type"] = "sse" if transport == "sse" else "http"
            entry["url"] = spec.get("url", "")
            if spec.get("headers"):
                entry["headers"] = spec["headers"]
        rendered[name] = entry
    return rendered


def render_mcp_opencode(
    servers: dict[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Render MCP servers in opencode's ``mcp`` shape.

    stdio → ``{type: local, command: [cmd, *args], environment, enabled}``;
    http-family → ``{type: remote, url, headers, enabled}``. A bare ``sse``
    server is accepted for back-compat and maps to the same ``remote`` shape,
    but ``streamable-http`` is the preferred remote transport.

    ``environment`` and ``headers`` (remote auth) are copied from the profile
    and never resolved here, so no raw secret literal is materialized into the
    native config. OpenCode substitutes only ``{env:NAME}`` (and
    ``{file:path}``) in its config text, in both release lines
    (https://opencode.ai/docs/config/, Variables; v2.2.5
    ``packages/core/src/config/variable.ts``), and copies a ``${NAME}`` to the
    server as literal text. So each ``${NAME}`` in an ``environment`` or
    ``headers`` value, or in the ``url``, is written as ``{env:NAME}``;
    OpenCode reads an unset variable as an empty string. ``command``
    arguments are copied as written: a reference there would resolve from
    OpenCode's own environment when the config loads, not from the server's
    when a shell the server runs expands it. Another ``$`` form, such as
    ``${NAME:-default}``, ``$${NAME}`` or ``$NAME``, is copied unchanged, and
    OpenCode does not expand it either.

    An ``environment`` entry whose whole value is a reference to its own name
    (``FOO: ${FOO}``) is left out, and so is an ``environment`` that loses
    every entry that way. OpenCode starts a local server with its own
    environment and lays ``environment`` over it, in both release lines
    (v1.19.5 ``packages/opencode/src/mcp/index.ts:340-357``; v2.2.6
    ``packages/core/src/mcp/stdio.ts:101-113`` and
    ``packages/util/src/cross-spawn-spawner.ts:168-177``), so a host-run
    server still receives the ``FOO`` OpenCode runs with. Written as
    ``{env:FOO}``, the value would be pasted into the config text unescaped
    (v1.19.5 ``packages/opencode/src/config/variable.ts:36-38``): a typical
    Windows path such as ``C:\\Users\\...`` can stop OpenCode 1 from reading
    the file, and one made only of valid JSON escapes, such as
    ``D:\\tools\\node``, parses in both lines but reaches the server altered
    (v2.2.6 ``packages/core/src/config/variable.ts:26-38`` escapes only when
    the raw text fails to parse).

    Leaving the entry out differs from writing it in the narrow cases the
    OpenCode harness page lists, in the same order:

    - an unset ``FOO`` stays unset rather than becoming ``""``;
    - a name OpenCode 1 itself sets after the config loads,
      ``AWS_BEARER_TOKEN_BEDROCK``, ``AICORE_SERVICE_KEY`` or
      ``OPENCODE_CONSOLE_TOKEN``, reaches the server with its spawn-time value
      rather than its config-load value (v1.19.5
      ``packages/opencode/src/provider/provider.ts:360,623``,
      ``packages/opencode/src/config/config.ts:505``), and so does
      ``AICORE_SERVICE_KEY`` on OpenCode 2, which copies it from the SAP AI
      Core provider's ``serviceKey`` setting (v2.2.6
      ``packages/core/src/plugin/provider/sap-ai-core.ts:11-17``);
    - on OpenCode 1, a name an ``opencode auth login <url>`` org login fills,
      which ``{env:}`` reads before ``process.env`` but which is never put in
      OpenCode's environment, reaches the server with OpenCode's environment
      value when both set it, and not at all when only the login does
      (v1.19.5 ``packages/opencode/src/config/config.ts:373,412`` and
      ``packages/opencode/src/config/variable.ts:36-38``);
    - on OpenCode 2, a server an SDK embedder runs in a workspace sandbox gets
      the sandbox's environment, not the host's (v2.2.6
      ``packages/core/src/mcp/stdio.ts:27-35``);
    - on Windows, when OpenCode's environment holds the name in another case
      than the key (``Github_Token`` for ``GITHUB_TOKEN``), the server sees it
      in that case, where the entry passed it as declared, which a
      case-sensitive reader such as a Git Bash shell needs;
    - a value that itself holds ``{file:path}`` text is passed as it is rather
      than replaced by that file (v1.19.5
      ``packages/opencode/src/config/variable.ts:36-41``; v2.2.6
      ``packages/core/src/config/variable.ts:33``), and the ``BUN_BE_BUN=1``
      OpenCode sets for an ``opencode`` command stays rather than the entry's
      value (v1.19.5 ``packages/opencode/src/mcp/index.ts:354``; v2.2.6
      ``packages/core/src/mcp/client.ts:334-337``).

    Args:
        servers: Server name -> the profile's entry, as ``McpServer.to_dict()`` gives
            it.

    Returns:
        Server name -> native entry, in the order given.
    """
    rendered: dict[str, dict[str, Any]] = {}
    for name, spec in servers.items():
        if spec.get("transport", "stdio") == "stdio":
            command = [spec["command"]] if spec.get("command") else []
            command += list(spec.get("args", []))
            entry: dict[str, Any] = {
                "type": "local",
                "command": command,
                "enabled": True,
            }
            environment = _env_references(_without_pass_through(spec.get("env") or {}))
            if environment:
                entry["environment"] = environment
        else:
            url = _ENV_REFERENCE.sub(r"{env:\1}", spec.get("url", ""))
            entry = {"type": "remote", "url": url, "enabled": True}
            if spec.get("headers"):
                entry["headers"] = _env_references(spec["headers"])
        rendered[name] = entry
    return rendered


#: A ``${NAME}`` reference, the form the profile documents for secret values.
#: One preceded by another ``$`` (``$${NAME}``) is left alone: rewriting it
#: would leave a ``$`` before the value OpenCode substitutes.
_ENV_REFERENCE: Final[re.Pattern[str]] = re.compile(
    r"(?<!\$)\$\{([A-Za-z_][A-Za-z0-9_]*)\}"
)


def _without_pass_through(values: dict[str, Any]) -> dict[str, Any]:
    """Return *values* without each entry whose whole value is ``${<its key>}``.

    Only a reference :data:`_ENV_REFERENCE` rewrites counts, so an entry such
    as ``A-B: ${A-B}``, which OpenCode would receive as literal text, is kept.
    """
    kept: dict[str, Any] = {}
    for key, value in values.items():
        match = _ENV_REFERENCE.fullmatch(value) if isinstance(value, str) else None
        if match is None or match.group(1) != key:
            kept[key] = value
    return kept


def _env_references(values: dict[str, Any]) -> dict[str, Any]:
    """Return *values* with each ``${NAME}`` in a string value written ``{env:NAME}``.

    Mapping keys are kept as they are; only string values are rewritten.
    """
    return {
        key: _ENV_REFERENCE.sub(r"{env:\1}", value) if isinstance(value, str) else value
        for key, value in values.items()
    }


__all__ = [
    "ProjectedSurfaces",
    "has_session_start_hook",
    "mcp_servers_for",
    "orchestration_lines",
    "project",
    "render_mcp_opencode",
    "render_mcp_standard",
    "setting_lines",
]
