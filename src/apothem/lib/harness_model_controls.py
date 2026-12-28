"""What each harness calls its model, effort and planning controls.

The ``model-routing`` rule names tiers and steps, never a tool's switches. This
table names the switches, so the managed profile block can tell the assistant
which ones the harness it runs in has, and the model-routing page can list them
for every harness. ``tests/unit/test_harness_model_controls.py`` holds that page
to this table.

Each value is one a vendor documentation page states: the page in ``page``, or
the sources in the harness's ``STANDARD-CONVENTION-PIN.md`` where ``page`` is
None. ``None`` in any other field means the pages read do not say, not that the
control is missing. "The model in use" is the model of the conversation that
starts the subagent.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Final

__all__ = ["MODEL_CONTROLS", "ModelControls", "control_lines"]


@dataclass(frozen=True)
class ModelControls:
    """One harness's controls, as Markdown text fit for a table cell.

    Attributes:
        effort: How the user sets the reasoning effort.
        planning: How the user turns the tool's planning on.
        choice: An automatic model choice, or a mode that pairs a model that plans with
            one that carries the plan out.
        subagent: Which model, and where documented which effort, a subagent runs on,
            first match first; "the call" is the one that starts it.
        read: The day the pages were read, as an ISO date.
        page: The vendor page the entries come from. None when the adapter's standard
            pin lists the sources.
    """

    effort: str | None
    planning: str | None
    choice: str | None
    subagent: str | None
    read: str
    page: str | None = None


#: The controls of every registered harness, keyed by public adapter id.
MODEL_CONTROLS: Final[Mapping[str, ModelControls]] = MappingProxyType(
    {
        "antigravity": ModelControls(
            effort="`/effort`, `--effort`; a thinking level in the model menu",
            planning="`/plan`",
            choice="Orchestrator in `/model`: one model plans, a faster one"
            " carries it out",
            subagent="the agent file's `model`: `inherit` (default), `flash_lite`,"
            " `flash` or `pro`",
            read="2026-12-27",
            page="https://antigravity.google/docs/build-plugins",
        ),
        "claude-code": ModelControls(
            effort="`/effort`, `--effort`, `effortLevel`; `effort` in an agent file",
            planning="Plan mode, `/plan`",
            choice="`opusplan`: a stronger model in plan mode, a cheaper one after it",
            subagent="the call's `model`, else the agent file's, else"
            " `CLAUDE_CODE_SUBAGENT_MODEL` (not for the built-in Explore and Plan),"
            " else the model in use; `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` puts that variable"
            " first; effort: the call's `effort`, else the agent file's,"
            " else `CLAUDE_CODE_SUBAGENT_EFFORT`; `/tasks` shows both",
            read="2026-12-26",
            page="https://code.claude.com/docs/en/model-config",
        ),
        "cline": ModelControls(
            effort="`--thinking`",
            planning="Plan mode, switched with Tab; `/deep-planning`",
            choice="a model of its own for Plan and for Act, in the settings",
            subagent=None,
            read="2026-12-26",
            page="https://docs.cline.bot/core-workflows/plan-and-act",
        ),
        "codebuddy": ModelControls(
            effort="`/model` with the left and right arrows, `reasoningEffort`"
            " in the settings; `effort` in an agent file",
            planning="Plan mode, switched with Shift+Tab; `--permission-mode plan`",
            choice="the names `lite` and `reasoning`, each mapped to a model"
            " with `/model:lite` and `/model:reasoning`",
            subagent="`CODEBUDDY_CODE_SUBAGENT_MODEL`, else the call's `model`,"
            " else `subagents.agents.<name>.model` (`/agents`), else the"
            " agent's own, which is `lite` for Explore, else the model"
            " in use; effort: the agent file's, else the one in use",
            read="2026-12-26",
            page="https://www.codebuddy.cn/docs/cli/sub-agents",
        ),
        "codex": ModelControls(
            effort="`/model`; `model_reasoning_effort`, also in an agent file",
            planning="Plan mode, `/plan`, with `plan_mode_reasoning_effort`",
            choice=None,
            subagent="the agent file's `model` and `model_reasoning_effort`,"
            " else the call's, else `agents.default_subagent_model` and"
            " `agents.default_subagent_reasoning_effort`, else the model"
            " and effort in use",
            read="2026-12-26",
            page="https://learn.chatgpt.com/docs/config-file/config-reference",
        ),
        "deepseek-harness": ModelControls(
            effort="Effort in the model menu, `llm-deepseek.reasoningEffort`",
            planning="`/plan`",
            choice=None,
            subagent="the call's `provider` and `model`, with `reasoning_effort`,"
            " where the tool's `modelSelection` is on, else its `agentOptions`,"
            " else the model in use",
            read="2026-12-28",
            page="https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/"
            "a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/providers.md",
        ),
        "gemini-cli": ModelControls(
            effort="a thinking level or budget in a model's `thinkingConfig`",
            planning="Plan Mode, `/plan`",
            choice="Auto in `/model`, which the vendor recommends",
            subagent="the agent file's `model` or `agents.overrides`, which"
            " `/model` does not override, else the model in use",
            read="2026-12-26",
            page="https://geminicli.com/docs/core/subagents/",
        ),
        "github-copilot": ModelControls(
            effort="`/model`, `--effort`; `reasoningEffort` in an agent file"
            " (`reasoning-effort` in VS Code)",
            planning="Plan mode, `/plan`",
            choice="Auto, with the tiers Efficiency, Balance and Intelligence,"
            " or Copilot Fusion where the picker shows it",
            subagent="model and effort: the call's, else the `/subagents`"
            " setting, else the agent file's, else those in use; under"
            " Auto, the model in use",
            read="2026-12-26",
            page="https://docs.github.com/en/copilot/reference/"
            "copilot-cli-reference/cli-command-reference",
        ),
        "glm": ModelControls(
            effort="that of the coding agent; in Claude Code, `/effort`, where"
            " Z.ai's default is `max`",
            planning="that of the coding agent",
            choice=None,
            subagent="that of the coding agent, whose role names map to models in"
            " `ANTHROPIC_DEFAULT_*_MODEL`",
            read="2026-12-26",
            page="https://docs.z.ai/devpack/latest-model",
        ),
        "grok-build": ModelControls(
            effort="`/effort`, `default_reasoning_effort`; `[effort=…]` after the"
            " model id in an agent file (desktop)",
            planning="Plan mode, `/plan`",
            choice="Auto, with the modes Cost, Balance and Intelligence (desktop)",
            subagent="the agent file's `model` (default `inherit`); the desktop's"
            " Explore agent uses a faster model",
            read="2026-12-26",
            page="https://docs.grok.com/build/settings/reference",
        ),
        "hermes": ModelControls(
            effort="`/reasoning`, `agent.reasoning_effort`",
            planning="`/plan`",
            choice=None,
            subagent="`delegation.model`, one for every subagent, else the model"
            " in use; the call takes none",
            read="2026-12-26",
            page="https://hermesagent.com/docs/user-guide/configuration",
        ),
        "kimi-code": ModelControls(
            effort="`effort` under `[thinking]` in `config.toml`",
            planning="`/plan`, which only the user can start; a built-in `plan` agent",
            choice=None,
            subagent="a model from `[secondary_model.models]`, each with its own"
            " hint and `effort`, else the model in use",
            read="2026-12-26",
            page="https://moonshotai.github.io/kimi-code/en/configuration/"
            "config-files.md",
        ),
        "kiro": ModelControls(
            effort="`/effort`, `--effort`; Effort and Thinking in `/model`",
            planning="Plan mode, and specs",
            choice="Auto in the model menu",
            subagent="the agent file's `model`, else the default model",
            read="2026-12-26",
            page="https://kiro.dev/docs/models/effort/",
        ),
        "muse-code": ModelControls(
            effort="`/effort`, `--reasoning-effort`; `effort` in an agent definition",
            planning="`/plan`",
            choice=None,
            subagent="the agent definition's `model`, an exact id, and its"
            " `effort`, else those in use",
            read="2026-12-26",
            page="https://dev.meta.ai/docs/muse-code/configuration.md",
        ),
        "open-claw": ModelControls(
            effort="`/think`",
            planning=None,
            choice=None,
            subagent="the call's `model` and `thinking`, else the agent's"
            " `subagents` block, else `agents.defaults.subagents`, else"
            " the model in use",
            read="2026-12-26",
            page="https://docs.openclaw.ai/tools/thinking",
        ),
        "opencode": ModelControls(
            effort="a variant after the model id, such as `#high`",
            planning="a built-in Plan agent",
            choice=None,
            subagent="the agent's `model`, else the model in use",
            read="2026-12-26",
            page="https://opencode.ai/docs/agents/",
        ),
        "qwen-code": ModelControls(
            effort="`/effort`, `model.reasoningEffort`",
            planning="Plan Mode, `/plan`",
            choice=None,
            subagent="the agent file's `model` (`inherit`, `fast` or a model"
            " id), else the grade the call names from"
            " `agents.modelGrades`, else the model in use;"
            " `agents.builtin.exploreModel` for Explore",
            read="2026-12-26",
            page="https://github.com/QwenLM/qwen-code/blob/main/docs/users/"
            "configuration/settings.md",
        ),
        "trae": ModelControls(
            effort="the reasoning effort of a custom model in the model menu, and in"
            " TRAE CN also that of a built-in one",
            planning="Plan mode, `/plan`, and Spec mode, `/spec`",
            choice="Auto Mode in the model menu",
            subagent="the agent file's `model`, one of Trae's built-in models, else"
            " the model in use",
            read="2026-12-27",
            page="https://docs.trae.ai/ide/slash-commands",
        ),
        "windsurf": ModelControls(
            effort="a thinking level in the model picker, or Alt+T",
            planning="Plan mode",
            choice="Adaptive, `/model adaptive`: a router picks the model (off by"
            " default for enterprises); Fusion, `/fusion`: a lead model plans, a"
            " cheaper one carries it out",
            subagent="the model in use for `subagent_general`; for the others"
            " the agent file's `model`, else `agent.subagent_model`,"
            " else a routed model; the call takes a profile, not a model",
            read="2026-12-27",
            page="https://docs.devin.ai/cli/subagents.md",
        ),
        "zed": ModelControls(
            effort="the thinking effort menu; `effort` in `agent.subagent_model`",
            planning=None,
            choice=None,
            subagent="the requested model, else `agent.subagent_model`, else the model"
            " in use",
            read="2026-12-26",
            page="https://zed.dev/docs/ai/agent-settings.md",
        ),
    }
)


def control_lines(harness_id: str) -> list[str]:
    """Return the managed block's lines on *harness_id*'s controls.

    Args:
        harness_id: The public adapter id.

    Returns:
        One Markdown bullet per control the vendor documents; empty for a
        harness with none on record.
    """
    controls = MODEL_CONTROLS.get(harness_id)
    if controls is None:
        return []
    return [
        f"- **{label}:** {value}"
        for label, value in (
            ("Effort control", controls.effort),
            ("Planning mode", controls.planning),
            ("Automatic or paired models", controls.choice),
            ("Subagent model and effort", controls.subagent),
        )
        if value is not None
    ]
