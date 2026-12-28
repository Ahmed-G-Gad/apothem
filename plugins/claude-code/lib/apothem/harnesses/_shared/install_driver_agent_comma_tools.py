"""Native subagent renderers for harnesses that take comma-string tool fields.

CodeBuddy and Trae read an agent file much like the source one: Markdown, YAML
frontmatter between ``---`` lines, the body as the system prompt, ``name`` and
``description`` required, and ``tools`` and ``disallowedTools`` as comma-separated
strings (not YAML lists). What differs is the tool vocabulary each accepts and
the one extra key CodeBuddy documents:

- CodeBuddy (``<project>/.codebuddy/agents/<name>.md``) documents ``name``,
  ``description``, ``tools``, ``disallowedTools`` and ``maxTurns`` among its
  keys, so the source turn limit carries over natively
  (https://www.codebuddy.ai/docs/cli/sub-agents, retrieved 2026-10-27). Its
  tool names are those of the Settings page's "Tools Available to CodeBuddy Code"
  table (https://www.codebuddy.ai/docs/cli/settings, retrieved 2026-10-28) and of
  the tools reference, which adds Agent, Artifact and PowerShell and says that
  agent tool lists use its names
  (https://www.codebuddy.cn/docs/cli/tools-reference, retrieved 2026-12-27). On
  Windows without Git Bash that page turns ``Bash`` off and leaves ``PowerShell`` as
  the only shell, so an agent that may use one may use both, and one denied
  ``Bash`` is denied both.
- Trae (``<project>/.trae/agents/<name>.md``) documents ``name``,
  ``description``, ``model``, ``tools``, ``disallowedTools`` and ``mcpServers``,
  with a ``disallowedTools`` that wins over ``tools``, and no turn limit
  (https://docs.trae.ai/ide/subagents, retrieved 2026-10-27). Its tool
  vocabulary is Bash, Edit, Glob, Grep, Read, Skill, TodoWrite, WebFetch,
  WebSearch, Write and LSP.

Both renderers write a fresh frontmatter from the source rather than copying it:
``version``, ``updated`` and ``portability`` are Apothem metadata neither vendor
lists, and a source ``maxTurns`` rationale comment has no place in a vendor
file. The body is copied unchanged. No ``model`` key is written, so each agent
runs on the model the harness selects. The profile's ``agent_mcp_servers`` key
is not applied here (a follow-up); a source tool name outside the vocabulary,
an ``mcp__`` entry included, is left out.

A tool the source denies stays denied: the harness has a native deny list, so no
read-only claim is rewritten. A denial with a pattern, such as ``Bash(rm *)``,
has no form in either list, so it denies the whole tool. A grant is never
widened: a granted tool with a pattern, such as ``Bash(git status)``, is left
out instead of being widened to the whole tool. When the source grants tools but
none is in the vocabulary, the file carries an empty ``tools`` string instead of
omitting the key, because an omitted ``tools`` inherits every tool.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from apothem.lib.agent_turns import turn_limit
from apothem.lib.frontmatter import field_value

from .install_driver_agent_kimi_devin import _denied_names
from .install_driver_converters import (
    _agent_body,
    _agent_description,
    _agent_scalar_list,
    _agent_tool_names,
    _yaml_scalar,
)

#: CodeBuddy tool names as its Settings page and its tools reference spell them. A
#: source name outside this set (Monitor, TodoWrite) is left out.
_CODEBUDDY_TOOLS: Final[tuple[str, ...]] = (
    "Read",
    "Grep",
    "Glob",
    "Bash",
    "Edit",
    "Write",
    "WebFetch",
    "WebSearch",
    "Agent",
    "Artifact",
    "AskUserQuestion",
    "ExitPlanMode",
    "LSP",
    "MultiEdit",
    "NotebookEdit",
    "PowerShell",
    "Skill",
    "SlashCommand",
    "Task",
    "TaskCreate",
    "TaskGet",
    "TaskList",
    "TaskOutput",
    "TaskStop",
    "TaskUpdate",
)

#: Trae subagent tool names as its Subagents page spells them (a different
#: vocabulary from the hook matcher names, where Bash is RunCommand). A source
#: name outside this set (MultiEdit, NotebookEdit, PowerShell, Monitor, Agent,
#: Artifact, TaskCreate, TaskUpdate) is left out.
_TRAE_TOOLS: Final[tuple[str, ...]] = (
    "Bash",
    "Edit",
    "Glob",
    "Grep",
    "Read",
    "Skill",
    "TodoWrite",
    "WebFetch",
    "WebSearch",
    "Write",
    "LSP",
)


def _vocabulary_map(names: tuple[str, ...]) -> dict[str, str]:
    """Return the lookup key (lower case) to native spelling of *names*."""
    return {name.lower(): name for name in names}


_CODEBUDDY_TOOL_MAP: Final[dict[str, str]] = _vocabulary_map(_CODEBUDDY_TOOLS)
_TRAE_TOOL_MAP: Final[dict[str, str]] = _vocabulary_map(_TRAE_TOOLS)


def _with_powershell(names: list[str]) -> list[str]:
    """Return *names* with ``PowerShell`` right after ``Bash``, once."""
    if "Bash" not in names or "PowerShell" in names:
        return names
    at = names.index("Bash") + 1
    return [*names[:at], "PowerShell", *names[at:]]


def _tool_lines(
    source_path: Path, vocabulary: dict[str, str], *, shells: bool = False
) -> str:
    """Return the ``tools`` and ``disallowedTools`` lines for one agent.

    Each is a double-quoted comma-separated string in the source order, holding
    only names in *vocabulary*. A granted name must match the vocabulary exactly,
    so a patterned grant (``Bash(git status)``) is left out, while a patterned
    denial (``Bash(rm *)``) denies the whole tool. A field with nothing left is
    omitted, except a grant that had names but lost them all, which stays as an
    empty string so the agent is not handed every tool.

    With *shells*, ``PowerShell`` follows ``Bash`` in both fields: the harness's
    second shell gets the same answer as the first.
    """
    lines = ""
    granted = _agent_tool_names(source_path, "tools", vocabulary)
    if shells:
        granted = _with_powershell(granted)
    if granted:
        lines += f"tools: {_yaml_scalar(', '.join(granted))}\n"
    elif _agent_scalar_list(source_path, "tools"):
        lines += 'tools: ""\n'
    denied = _denied_names(source_path, vocabulary)
    if shells:
        denied = _with_powershell(denied)
    if denied:
        lines += f"disallowedTools: {_yaml_scalar(', '.join(denied))}\n"
    return lines


def _head(source_path: Path) -> str:
    """Return the opening ``---``, ``name`` and ``description`` lines."""
    name = (field_value(source_path, "name") or source_path.stem).strip().lower()
    description = _agent_description(source_path)
    return (
        f"---\nname: {_yaml_scalar(name)}\ndescription: {_yaml_scalar(description)}\n"
    )


def codebuddy_agent_text(source_path: Path) -> str:
    """Render a source agent as a CodeBuddy subagent definition.

    Emits ``name``, ``description``, ``tools``, ``disallowedTools`` and
    ``maxTurns``. The turn limit is the profile's ``agents.max_turns`` entry for the
    agent, else the source's own whole number, else left out.

    Args:
        source_path: The agent definition under ``agents/``.

    Returns:
        The definition file's text: frontmatter, a blank line, then the agent's body.
    """
    frontmatter = _head(source_path) + _tool_lines(
        source_path, _CODEBUDDY_TOOL_MAP, shells=True
    )
    max_turns = turn_limit(source_path)
    if max_turns is not None:
        frontmatter += f"maxTurns: {max_turns}\n"
    body = _agent_body(source_path).strip()
    return f"{frontmatter}---\n\n{body}\n"


def trae_agent_text(source_path: Path) -> str:
    """Render a source agent as a Trae subagent definition.

    Emits ``name``, ``description``, ``tools`` and ``disallowedTools``; Trae
    documents no turn limit, so ``maxTurns`` is left out.

    Args:
        source_path: The agent definition under ``agents/``.

    Returns:
        The definition file's text: frontmatter, a blank line, then the agent's body.
    """
    frontmatter = _head(source_path) + _tool_lines(source_path, _TRAE_TOOL_MAP)
    body = _agent_body(source_path).strip()
    return f"{frontmatter}---\n\n{body}\n"
