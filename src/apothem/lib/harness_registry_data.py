"""Declarative harness-registry data table (split from harness_registry.py).

This module carries ONLY the static, declarative ``HARNESS_REGISTRY`` data table
and the dataclass + capability-matrix builders it is constructed from. The
resolution / discovery LOGIC and every public re-export live in the sibling
``harness_registry`` module, which imports this data and is the authoritative
runtime surface. Consumers import from ``apothem.lib.harness_registry`` as
before; this module is an internal data partition.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Literal

CapabilityStatus = Literal[
    "native",
    "converted",
    "support-tree",
    "profile-projected",
    "unsupported",
    "not-applicable",
    "discovery-pending",
]

HarnessScope = Literal["user", "project"]

#: Where an adapter stands. ``active`` is the default. ``legacy`` keeps the
#: adapter installable and maintained for the users the vendor still serves,
#: while new users are pointed at its ``successor``.
HarnessLifecycle = Literal["active", "legacy"]

REQUIRED_CAPABILITIES: tuple[str, ...] = (
    "commands",
    "skills",
    "hooks",
    "agents",
    "rules",
    "templates",
    "statuslines",
    "output_styles",
    "mcp_servers",
    "sub_agent_dispatch",
    "tool_surface_restrictions",
    "system_prompt_templates",
    "agent_memory",
)

SUPPORTED_HARNESS_COUNT = 20


@dataclass(frozen=True)
class HarnessRegistryEntry:
    """One supported harness and the files that must agree with it."""

    #: The name a user types, in kebab-case.
    public_id: str
    #: The adapter's package under ``apothem.harnesses``.
    package_key: str
    #: The name a user reads.
    display_name: str
    #: The adapter class, as ``module:ClassName``. ``pyproject.toml`` repeats
    #: it.
    entry_point: str
    #: Where an install writes: the user's home or one project.
    scope: HarnessScope
    #: The format of the harness's main configuration file.
    output_format: str
    #: What an install writes, with ``~/`` for the user home and ``<project>/``
    #: for the project root.
    target_paths: tuple[str, ...]
    #: The harness's page on the documentation site, from the repository root.
    docs_path: str
    #: The page that compares the harness alone with the harness set up by
    #: Apothem.
    comparison_docs_path: str
    #: The adapter's capability matrix file.
    capabilities_path: str
    #: The adapter's record of the vendor pages it follows.
    standard_pin_path: str
    #: The test files that cover the adapter.
    fixture_tests: tuple[str, ...]
    #: The key ``pyproject.toml`` lists the adapter's data files under.
    package_data_key: str | None = None
    #: The adapter's own templates, from the package root.
    template_sources: tuple[str, ...] = ()
    #: How each of :data:`REQUIRED_CAPABILITIES` reaches the harness.
    capability_status: Mapping[str, CapabilityStatus] = field(default_factory=dict)
    #: Why a capability does not, by capability.
    unsupported_rationale: Mapping[str, str] = field(default_factory=dict)
    #: Where the adapter stands (see :data:`HarnessLifecycle`).
    lifecycle: HarnessLifecycle = "active"
    #: For a legacy adapter: one plain sentence on the vendor's status, dated,
    #: with the sources recorded in the adapter's standard pin.
    lifecycle_note: str = ""
    #: For a legacy adapter: the public id of the adapter new users should pick.
    successor: str | None = None

    @property
    def adapter_module(self) -> str:
        """Return the importable module path for the adapter class."""
        return self.entry_point.split(":", 1)[0]

    @property
    def adapter_class_name(self) -> str:
        """Return the adapter class name declared by the entry point."""
        return self.entry_point.split(":", 1)[1]


@dataclass(frozen=True)
class SharedRoot:
    """An install target that more than one registered adapter writes or loads.

    Each shared root has one registered owner: the adapter the vendor-documented
    path belongs to.

    Attributes:
        path: The target, in the notation of the registry's ``target_paths`` (``~/`` for
            the user home, ``<project>/`` for the project root).
        owner: The registry id of the owner.
        readers: The registered harnesses that only load ``path``. Their vendor docs
            load it by default; an opt-in load is not listed.
        evidence: The vendor pages that say so.
        retrieved: The day those pages were read, as an ISO date.
        reader_conditions: The condition under which a reader loads ``path``, for a
            reader that does not load it unconditionally. The install advisories repeat
            that condition.
        co_installers: The other registered adapters that write the same bytes to
            ``path`` (a user-level folder several installs share). The install ledger
            counts the installs that hold it, and an uninstall removes it only when no
            install still lists it, so the owner of record is whichever install holds
            it.
        kind: ``"load"`` for a path a tool loads (skills, agents, instruction files), or
            ``"support"`` for a folder of reference files that only Apothem's own skills
            and anchors cite, which has no readers.
    """

    path: str
    owner: str
    readers: tuple[str, ...]
    evidence: tuple[str, ...]
    retrieved: str
    reader_conditions: Mapping[str, str] = field(default_factory=dict)
    co_installers: tuple[str, ...] = ()
    kind: str = "load"


def _matrix(**values: CapabilityStatus) -> Mapping[str, CapabilityStatus]:
    """Return *values* as an entry's capability matrix, which must cover every axis.

    Raises:
        ValueError: An axis of :data:`REQUIRED_CAPABILITIES` is missing or unknown.
    """
    # Exact-coverage gate: every one of REQUIRED_CAPABILITIES must be assigned a
    # status AND no unknown axis may leak in, so a registry entry's matrix is
    # provably complete. (`_unsupported` below relaxes this to subset-valid,
    # since only exempt-status cells carry a rationale.)
    missing = sorted(set(REQUIRED_CAPABILITIES).difference(values))
    extra = sorted(set(values).difference(REQUIRED_CAPABILITIES))
    if missing or extra:
        raise ValueError(
            "capability matrix mismatch: "
            f"missing={missing or 'none'} extra={extra or 'none'}"
        )
    return dict(values)


def _unsupported(**values: str) -> Mapping[str, str]:
    """Return *values* as an entry's rationales, one text per unsupported capability.

    Raises:
        ValueError: A key is not an axis of :data:`REQUIRED_CAPABILITIES`.
    """
    # Mirror `_matrix`'s extra-key guard: every rationale key MUST name a real
    # capability axis. A rationale is subset-valid (only exempt-status cells —
    # unsupported / not-applicable / discovery-pending — need one, not all 13),
    # so no missing-key check applies; but a typo'd or renamed axis key would
    # silently attach a rationale to no cell and leave the intended cell
    # unbacked, which is exactly the drift `_matrix` rejects at construction.
    extra = sorted(set(values).difference(REQUIRED_CAPABILITIES))
    if extra:
        raise ValueError(
            f"unsupported rationale names unknown capability axes: {extra}"
        )
    return dict(values)


HARNESS_REGISTRY: tuple[HarnessRegistryEntry, ...] = (
    HarnessRegistryEntry(
        public_id="antigravity",
        package_key="antigravity",
        display_name="Antigravity",
        entry_point="apothem.harnesses.antigravity:AntigravityAdapter",
        scope="user",
        output_format="markdown",
        target_paths=(
            "~/.gemini/GEMINI.md",
            "~/.gemini/config/plugins/apothem/",
        ),
        docs_path="site/content/docs/harnesses/antigravity.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-antigravity.mdx",
        capabilities_path="src/apothem/harnesses/antigravity/capabilities.yml",
        standard_pin_path=(
            "src/apothem/harnesses/antigravity/STANDARD-CONVENTION-PIN.md"
        ),
        fixture_tests=("tests/unit/test_antigravity_adapter.py",),
        package_data_key="apothem.harnesses.antigravity",
        template_sources=(
            "harnesses/antigravity/templates/GEMINI.md",
            "harnesses/antigravity/templates/plugin.json",
            "harnesses/antigravity/templates/plugin-readme.md",
            "harnesses/antigravity/templates/logo.svg",
        ),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="support-tree",
            agents="converted",
            rules="converted",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="discovery-pending",
        ),
        unsupported_rationale=_unsupported(
            mcp_servers="MCP lives in an operator-owned config surface (file / CLI / service state); the adapter names it but authors no entries.",
            statuslines="The Antigravity CLI has a statusLine setting; Apothem does not write it.",
            output_styles="No current Antigravity CLI output-style surface is pinned.",
            agent_memory="The Antigravity docs name no memory store; /learn saves user-approved lessons as rules or skills (antigravity.google/docs/commands/learn, retrieved 2026-11-28), and whether that counts is undecided.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="claude-code",
        package_key="claude_code",
        display_name="Claude Code",
        entry_point="apothem.harnesses.claude_code:ClaudeCodeAdapter",
        scope="user",
        output_format="json",
        # The default folder; CLAUDE_CONFIG_DIR moves it (lib/claude_config_dir.py).
        target_paths=(
            "~/.claude/settings.json",
            "~/.claude/CLAUDE.md",
            "~/.claude/rules/",
            "~/.claude/.apothem/plugins/claude-code/apothem/",
            "~/.claude/.apothem/support/{templates,hooks,conformity,schemas,statuslines}/",
        ),
        docs_path="site/content/docs/harnesses/claude-code.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-claude-code.mdx",
        capabilities_path="src/apothem/harnesses/claude_code/capabilities.yml",
        standard_pin_path=(
            "src/apothem/harnesses/claude_code/STANDARD-CONVENTION-PIN.md"
        ),
        fixture_tests=("tests/unit/test_claude_code_adapter.py",),
        package_data_key="apothem.harnesses.claude_code",
        template_sources=("harnesses/claude_code/templates/settings.json",),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="native",
            agents="native",
            rules="native",
            templates="support-tree",
            statuslines="native",
            output_styles="native",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="not-applicable",
            agent_memory="not-applicable",
        ),
        unsupported_rationale=_unsupported(
            mcp_servers="MCP lives in an operator-owned config surface (file / CLI / service state); the adapter names it but authors no entries.",
            system_prompt_templates=(
                "The adapter ships no system-prompt template. "
                "CLAUDE.md stays operator-owned: the adapter writes only its "
                "sentinel-delimited Apothem block into it and keeps the prose "
                "outside the sentinels."
            ),
        ),
    ),
    HarnessRegistryEntry(
        public_id="cline",
        package_key="cline",
        display_name="Cline",
        entry_point="apothem.harnesses.cline:ClineAdapter",
        scope="user",
        output_format="markdown",
        target_paths=(
            "~/.cline/rules/apothem-rules.md",
            "~/.agents/skills/",
            "~/.config/apothem/{rules,templates,agents}/",
        ),
        docs_path="site/content/docs/harnesses/cline.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-cline.mdx",
        capabilities_path="src/apothem/harnesses/cline/capabilities.yml",
        standard_pin_path="src/apothem/harnesses/cline/STANDARD-CONVENTION-PIN.md",
        fixture_tests=("tests/unit/test_cline_adapter.py",),
        package_data_key="apothem.harnesses.cline",
        template_sources=("harnesses/cline/templates/apothem-rules.md",),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="unsupported",
            agents="support-tree",
            rules="native",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="unsupported",
        ),
        unsupported_rationale=_unsupported(
            mcp_servers="MCP lives in an operator-owned config surface (file / CLI / service state); the adapter names it but authors no entries.",
            hooks="Cline runs hooks from plugins and from script files in its hooks folders, which differ between the CLI and the extensions; the Cline adapter writes neither.",
            statuslines="No Cline statusline file surface is pinned.",
            output_styles="No Cline output-style file surface is pinned.",
            agent_memory="No Cline adapter-owned agent-memory surface is documented.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="codex",
        package_key="codex",
        display_name="Codex",
        entry_point="apothem.harnesses.codex:CodexAdapter",
        scope="user",
        output_format="markdown",
        target_paths=(
            "~/.codex/AGENTS.md",
            "~/.codex/hooks.json",
            "~/.codex/hooks/",
            "~/.codex/agents/*.toml",
            "~/.agents/skills/",
            "~/.config/apothem/{rules,templates}/",
        ),
        docs_path="site/content/docs/harnesses/codex.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-codex.mdx",
        capabilities_path="src/apothem/harnesses/codex/capabilities.yml",
        standard_pin_path="src/apothem/harnesses/codex/STANDARD-CONVENTION-PIN.md",
        fixture_tests=("tests/unit/test_codex_adapter.py",),
        package_data_key="apothem.harnesses.codex",
        template_sources=(
            "harnesses/codex/templates/AGENTS.md",
            "harnesses/codex/templates/hooks.json",
        ),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="native",
            agents="converted",
            rules="support-tree",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="not-applicable",
        ),
        unsupported_rationale=_unsupported(
            mcp_servers="MCP lives in an operator-owned config surface (file / CLI / service state); the adapter names it but authors no entries.",
            statuslines="No Codex statusline file surface is pinned.",
            output_styles="No Codex output-style file surface is pinned.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="deepseek-harness",
        package_key="deepseek_harness",
        display_name="DeepSeek Harness",
        entry_point="apothem.harnesses.deepseek_harness:DeepSeekHarnessAdapter",
        scope="user",
        output_format="markdown",
        target_paths=(
            "~/.dsh/AGENTS.md",
            "~/.dsh/.apothem/support/{agents,hooks}/",
            "~/.agents/skills/",
            "~/.config/apothem/{rules,templates}/",
        ),
        docs_path="site/content/docs/harnesses/deepseek-harness.mdx",
        comparison_docs_path=(
            "site/content/docs/comparison/vs-raw-deepseek-harness.mdx"
        ),
        capabilities_path="src/apothem/harnesses/deepseek_harness/capabilities.yml",
        standard_pin_path=(
            "src/apothem/harnesses/deepseek_harness/STANDARD-CONVENTION-PIN.md"
        ),
        fixture_tests=("tests/unit/test_deepseek_harness_adapter.py",),
        package_data_key="apothem.harnesses.deepseek_harness",
        template_sources=("harnesses/deepseek_harness/templates/AGENTS.md",),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="support-tree",
            agents="support-tree",
            rules="support-tree",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="not-applicable",
        ),
        unsupported_rationale=_unsupported(
            mcp_servers="MCP lives in an operator-owned config surface (file / CLI / service state); the adapter names it but authors no entries.",
            statuslines="No DeepSeek Harness statusline file surface is pinned.",
            output_styles="No DeepSeek Harness output-style file surface is pinned.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="gemini-cli",
        package_key="gemini_cli",
        display_name="Gemini CLI",
        entry_point="apothem.harnesses.gemini_cli:GeminiCliAdapter",
        scope="project",
        output_format="markdown",
        target_paths=(
            "<project>/GEMINI.md",
            "<project>/.gemini/{commands,skills,agents}/",
            "<project>/.gemini/.apothem/support/",
        ),
        docs_path="site/content/docs/harnesses/gemini-cli.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-gemini-cli.mdx",
        capabilities_path="src/apothem/harnesses/gemini_cli/capabilities.yml",
        standard_pin_path=(
            "src/apothem/harnesses/gemini_cli/STANDARD-CONVENTION-PIN.md"
        ),
        fixture_tests=("tests/unit/test_gemini_cli_adapter.py",),
        package_data_key="apothem.harnesses.gemini_cli",
        template_sources=("harnesses/gemini_cli/templates/GEMINI.md",),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="support-tree",
            agents="converted",
            rules="support-tree",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="native",
        ),
        unsupported_rationale=_unsupported(
            mcp_servers="MCP lives in an operator-owned config surface (file / CLI / service state); the adapter names it but authors no entries.",
            statuslines="No Gemini CLI statusline file surface is pinned.",
            output_styles="No Gemini CLI output-style file surface is pinned.",
        ),
        lifecycle="legacy",
        lifecycle_note=(
            "Maintenance only. Google stopped serving Gemini CLI to free, Google AI"
            " Pro and Google AI Ultra accounts on 2026-06-18 and moved them to"
            " Antigravity CLI; Gemini Code Assist Standard or Enterprise and paid"
            " API keys keep it (status read 2026-11-28)."
        ),
        successor="antigravity",
    ),
    HarnessRegistryEntry(
        public_id="github-copilot",
        package_key="github_copilot",
        display_name="GitHub Copilot",
        entry_point="apothem.harnesses.github_copilot:GitHubCopilotAdapter",
        scope="project",
        output_format="markdown",
        target_paths=(
            "<project>/.github/copilot-instructions.md",
            "<project>/.github/agents/",
            "<project>/.github/hooks/apothem.json",
            "<project>/.apothem/support/github-copilot/hooks/",
            "~/.agents/skills/",
            "~/.config/apothem/{rules,templates}/",
        ),
        docs_path="site/content/docs/harnesses/github-copilot.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-github-copilot.mdx",
        capabilities_path="src/apothem/harnesses/github_copilot/capabilities.yml",
        standard_pin_path=(
            "src/apothem/harnesses/github_copilot/STANDARD-CONVENTION-PIN.md"
        ),
        fixture_tests=("tests/unit/test_github_copilot_adapter.py",),
        package_data_key="apothem.harnesses.github_copilot",
        template_sources=(
            "harnesses/github_copilot/templates/copilot-instructions.md",
            "harnesses/github_copilot/templates/apothem-hooks.json",
        ),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="native",
            agents="converted",
            rules="native",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="unsupported",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="unsupported",
        ),
        unsupported_rationale=_unsupported(
            statuslines="No Copilot statusline file surface is pinned.",
            output_styles="No Copilot output-style file surface is pinned.",
            mcp_servers="Copilot MCP is configured in repository settings, the IDE, the Copilot CLI, or a custom agent profile; the adapter authors none of them.",
            agent_memory="Copilot user memory is IDE/service state, not a file target.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="grok-build",
        package_key="grok_build",
        display_name="Grok Build",
        entry_point="apothem.harnesses.grok_build:GrokBuildAdapter",
        scope="project",
        output_format="mdc",
        target_paths=(
            "<project>/.cursor/rules/apothem-rules.mdc",
            "<project>/.cursor/agents/",
            "<project>/.grok/agents/",
            "<project>/.cursor/hooks.json",
            "<project>/.apothem/support/grok-build/hooks/",
            "~/.agents/skills/",
            "~/.config/apothem/{rules,templates}/",
        ),
        docs_path="site/content/docs/harnesses/grok-build.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-grok-build.mdx",
        capabilities_path="src/apothem/harnesses/grok_build/capabilities.yml",
        standard_pin_path="src/apothem/harnesses/grok_build/STANDARD-CONVENTION-PIN.md",
        fixture_tests=("tests/unit/test_grok_build_adapter.py",),
        package_data_key="apothem.harnesses.grok_build",
        template_sources=(
            "harnesses/grok_build/templates/apothem-rules.mdc",
            "harnesses/grok_build/templates/apothem-hooks.json",
        ),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="native",
            agents="converted",
            rules="native",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="unsupported",
        ),
        unsupported_rationale=_unsupported(
            mcp_servers="MCP lives in an operator-owned config surface (file / CLI / service state); the adapter names it but authors no entries.",
            statuslines="No Grok Build statusline file surface is pinned.",
            output_styles="No Grok Build output-style file surface is pinned.",
            agent_memory="No Grok Build durable memory file surface is adapter-owned.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="hermes",
        package_key="hermes",
        display_name="Hermes",
        entry_point="apothem.harnesses.hermes:HermesAdapter",
        scope="user",
        output_format="yaml",
        # The Hermes home without HERMES_HOME: ~/.hermes, and on Windows
        # %LOCALAPPDATA%\hermes, spelled from the home (lib/hermes_home.py).
        target_paths=(
            "~/.hermes/config.yaml",
            "~/.hermes/.apothem/support/",
            "~/AppData/Local/hermes/config.yaml",
            "~/AppData/Local/hermes/.apothem/support/",
        ),
        docs_path="site/content/docs/harnesses/hermes.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-hermes.mdx",
        capabilities_path="src/apothem/harnesses/hermes/capabilities.yml",
        standard_pin_path="src/apothem/harnesses/hermes/STANDARD-CONVENTION-PIN.md",
        fixture_tests=("tests/unit/test_hermes_adapter.py",),
        package_data_key="apothem.harnesses.hermes",
        capability_status=_matrix(
            commands="converted",
            skills="support-tree",
            hooks="support-tree",
            agents="support-tree",
            rules="support-tree",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="native",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="not-applicable",
        ),
        unsupported_rationale=_unsupported(
            statuslines="No Hermes statusline file surface is pinned.",
            output_styles="No Hermes output-style file surface is pinned.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="kimi-code",
        package_key="kimi_code",
        display_name="Kimi Code",
        entry_point="apothem.harnesses.kimi_code:KimiCodeAdapter",
        scope="project",
        output_format="markdown",
        target_paths=(
            "<project>/AGENTS.md",
            "<project>/.kimi-code/skills/",
            "<project>/.kimi-code/agents/",
            "<project>/.kimi-code/.apothem/support/",
        ),
        docs_path="site/content/docs/harnesses/kimi-code.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-kimi-code.mdx",
        capabilities_path="src/apothem/harnesses/kimi_code/capabilities.yml",
        standard_pin_path=(
            "src/apothem/harnesses/kimi_code/STANDARD-CONVENTION-PIN.md"
        ),
        fixture_tests=("tests/unit/test_kimi_code_adapter.py",),
        package_data_key="apothem.harnesses.kimi_code",
        template_sources=("harnesses/kimi_code/templates/AGENTS.md",),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="support-tree",
            agents="converted",
            rules="support-tree",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="native",
            tool_surface_restrictions="discovery-pending",
            system_prompt_templates="native",
            agent_memory="native",
        ),
        unsupported_rationale=_unsupported(
            statuslines="No Kimi Code statusline file surface is pinned.",
            output_styles="No Kimi Code output-style file surface is pinned.",
            mcp_servers="`.kimi-code/mcp.json` is the recognized operator-owned "
            "MCP surface; Apothem names it but defers authoring entries.",
            tool_surface_restrictions="Kimi Code documents "
            "default_permission_mode and [[permission.rules]] in "
            "~/.kimi-code/config.toml; Apothem has not yet decided how to project "
            "the universal-deny floor into them.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="muse-code",
        package_key="muse_code",
        display_name="Muse Code",
        entry_point="apothem.harnesses.muse_code:MuseCodeAdapter",
        scope="project",
        output_format="markdown",
        target_paths=(
            "<project>/.agents/AGENTS.md",
            "~/.agents/skills/",
            "~/.config/apothem/{rules,templates}/",
        ),
        docs_path="site/content/docs/harnesses/muse-code.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-muse-code.mdx",
        capabilities_path="src/apothem/harnesses/muse_code/capabilities.yml",
        standard_pin_path=(
            "src/apothem/harnesses/muse_code/STANDARD-CONVENTION-PIN.md"
        ),
        fixture_tests=("tests/unit/test_muse_code_adapter.py",),
        package_data_key="apothem.harnesses.muse_code",
        template_sources=("harnesses/muse_code/templates/AGENTS.md",),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="unsupported",
            agents="unsupported",
            rules="native",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="unsupported",
            tool_surface_restrictions="discovery-pending",
            system_prompt_templates="native",
            agent_memory="unsupported",
        ),
        unsupported_rationale=_unsupported(
            hooks="Muse Code documents .muse/hooks.json and a hooks settings "
            "key but no schema for either, so the adapter writes no hooks.",
            agents="A Muse Code agent file keeps its tool limits only with "
            "Muse Code's own tool names, which its docs do not list; the "
            "adapter writes no agents.",
            statuslines="No Muse Code statusline file surface is pinned.",
            output_styles="No Muse Code output-style file surface is pinned.",
            mcp_servers="`mcpServers` in the user settings.json (older form "
            "`mcp_servers`, never both) and a trusted project's .mcp.json are "
            "the recognized operator-owned MCP surfaces; Apothem names them "
            "but defers authoring entries.",
            sub_agent_dispatch="Apothem writes no Muse Code agents, so it "
            "dispatches none through Muse Code.",
            tool_surface_restrictions="Muse Code documents permission profiles "
            "and prefix rules but no rule file Apothem could write; the "
            "always-denied commands are not written into them yet.",
            agent_memory="Muse Code memory files are the user's own; the "
            "adapter writes none.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="open-claw",
        package_key="open_claw",
        display_name="Open-Claw",
        entry_point="apothem.harnesses.open_claw:OpenClawAdapter",
        scope="user",
        output_format="json",
        target_paths=("~/.openclaw/openclaw.json", "~/.openclaw/.apothem/support/"),
        docs_path="site/content/docs/harnesses/open-claw.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-open-claw.mdx",
        capabilities_path="src/apothem/harnesses/open_claw/capabilities.yml",
        standard_pin_path=(
            "src/apothem/harnesses/open_claw/STANDARD-CONVENTION-PIN.md"
        ),
        fixture_tests=("tests/unit/test_open_claw_adapter.py",),
        package_data_key="apothem.harnesses.open_claw",
        capability_status=_matrix(
            commands="converted",
            skills="support-tree",
            hooks="support-tree",
            agents="support-tree",
            rules="support-tree",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="unsupported",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="not-applicable",
        ),
        unsupported_rationale=_unsupported(
            statuslines="No Open-Claw statusline file surface is pinned.",
            output_styles="No Open-Claw output-style file surface is pinned.",
            mcp_servers=(
                "Open-Claw MCP lives in the mcp.servers config block managed "
                "via the openclaw mcp CLI; the adapter authors no entries."
            ),
            agent_memory="Open-Claw support material is config-referenced, not memory.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="opencode",
        package_key="opencode",
        display_name="OpenCode",
        entry_point="apothem.harnesses.opencode:OpenCodeAdapter",
        scope="user",
        output_format="json",
        target_paths=(
            "~/.config/opencode/opencode.json",
            "~/.config/opencode/{commands,skills,agents}/",
            "~/.config/opencode/.apothem/support/",
        ),
        docs_path="site/content/docs/harnesses/opencode.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-opencode.mdx",
        capabilities_path="src/apothem/harnesses/opencode/capabilities.yml",
        standard_pin_path="src/apothem/harnesses/opencode/STANDARD-CONVENTION-PIN.md",
        fixture_tests=("tests/unit/test_opencode_adapter.py",),
        package_data_key="apothem.harnesses.opencode",
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="support-tree",
            agents="converted",
            rules="support-tree",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="native",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="not-applicable",
        ),
        unsupported_rationale=_unsupported(
            statuslines="No OpenCode statusline file surface is pinned.",
            output_styles="No OpenCode output-style file surface is pinned.",
            agent_memory="OpenCode support material is config-referenced, not memory.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="qwen-code",
        package_key="qwen_code",
        display_name="Qwen Code",
        entry_point="apothem.harnesses.qwen_code:QwenCodeAdapter",
        scope="user",
        output_format="json",
        target_paths=(
            "~/.qwen/settings.json",
            "~/.qwen/QWEN.md",
            "~/.qwen/{commands,skills,agents}/",
            "~/.qwen/.apothem/support/",
        ),
        docs_path="site/content/docs/harnesses/qwen-code.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-qwen-code.mdx",
        capabilities_path="src/apothem/harnesses/qwen_code/capabilities.yml",
        standard_pin_path=(
            "src/apothem/harnesses/qwen_code/STANDARD-CONVENTION-PIN.md"
        ),
        fixture_tests=("tests/unit/test_qwen_code_adapter.py",),
        package_data_key="apothem.harnesses.qwen_code",
        template_sources=("harnesses/qwen_code/templates/QWEN.md",),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="native",
            agents="converted",
            rules="support-tree",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="native",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="not-applicable",
        ),
        unsupported_rationale=_unsupported(
            statuslines="Qwen Code has a statusLine setting; Apothem does not write it.",
            output_styles="Qwen Code reads ~/.qwen/output-styles/; Apothem does not write it.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="windsurf",
        package_key="windsurf",
        display_name="Windsurf",
        entry_point="apothem.harnesses.windsurf:WindsurfAdapter",
        scope="project",
        output_format="markdown",
        target_paths=(
            "<project>/.devin/rules/apothem-rules.md",
            "<project>/.devin/agents/",
            "<project>/.devin/config.local.json",
            "<project>/.apothem/support/windsurf/hooks/",
            "~/.agents/skills/",
            "~/.config/apothem/{rules,templates}/",
        ),
        docs_path="site/content/docs/harnesses/windsurf.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-windsurf.mdx",
        capabilities_path="src/apothem/harnesses/windsurf/capabilities.yml",
        standard_pin_path="src/apothem/harnesses/windsurf/STANDARD-CONVENTION-PIN.md",
        fixture_tests=("tests/unit/test_windsurf_adapter.py",),
        package_data_key="apothem.harnesses.windsurf",
        template_sources=(
            "harnesses/windsurf/templates/apothem-rules.md",
            "harnesses/windsurf/templates/config-local.json",
        ),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="native",
            agents="converted",
            rules="native",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="unsupported",
        ),
        unsupported_rationale=_unsupported(
            mcp_servers="MCP lives in an operator-owned config surface (file / CLI / service state); the adapter names it but authors no entries.",
            statuslines="No Windsurf statusline file surface is pinned.",
            output_styles="No Windsurf output-style file surface is pinned.",
            agent_memory="Windsurf memories are machine-local and not adapter-owned.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="codebuddy",
        package_key="codebuddy",
        display_name="CodeBuddy",
        entry_point="apothem.harnesses.codebuddy:CodeBuddyAdapter",
        scope="project",
        output_format="markdown",
        target_paths=(
            "<project>/.codebuddy/rules/apothem-rules.md",
            "<project>/.codebuddy/agents/",
            "<project>/.codebuddy/settings.local.json",
            "<project>/.apothem/support/hooks/",
            "~/.codebuddy/skills/",
            "~/.config/apothem/{rules,templates}/",
        ),
        docs_path="site/content/docs/harnesses/codebuddy.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-codebuddy.mdx",
        capabilities_path="src/apothem/harnesses/codebuddy/capabilities.yml",
        standard_pin_path=(
            "src/apothem/harnesses/codebuddy/STANDARD-CONVENTION-PIN.md"
        ),
        fixture_tests=("tests/unit/test_codebuddy_adapter.py",),
        package_data_key="apothem.harnesses.codebuddy",
        template_sources=(
            "harnesses/codebuddy/templates/apothem-rules.md",
            "harnesses/codebuddy/templates/settings-local.json",
        ),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="native",
            agents="converted",
            rules="native",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="not-applicable",
        ),
        unsupported_rationale=_unsupported(
            mcp_servers="MCP lives in an operator-owned config surface (file / CLI / service state); the adapter names it but authors no entries.",
            statuslines="No CodeBuddy statusline file surface is pinned.",
            output_styles="No CodeBuddy output-style file surface is pinned.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="kiro",
        package_key="kiro",
        display_name="Kiro",
        entry_point="apothem.harnesses.kiro:KiroAdapter",
        scope="project",
        output_format="markdown",
        target_paths=(
            "<project>/.kiro/steering/apothem-rules.md",
            "<project>/.kiro/agents/",
            "<project>/.kiro/hooks/apothem.json",
            "<project>/.apothem/support/kiro/hooks/",
            "~/.kiro/skills/",
            "~/.config/apothem/{rules,templates}/",
        ),
        docs_path="site/content/docs/harnesses/kiro.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-kiro.mdx",
        capabilities_path="src/apothem/harnesses/kiro/capabilities.yml",
        standard_pin_path="src/apothem/harnesses/kiro/STANDARD-CONVENTION-PIN.md",
        fixture_tests=("tests/unit/test_kiro_adapter.py",),
        package_data_key="apothem.harnesses.kiro",
        template_sources=(
            "harnesses/kiro/templates/apothem-rules.md",
            "harnesses/kiro/templates/apothem-hooks.json",
        ),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="native",
            agents="converted",
            rules="native",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="not-applicable",
        ),
        unsupported_rationale=_unsupported(
            mcp_servers="MCP lives in an operator-owned config surface (file / CLI / service state); the adapter names it but authors no entries.",
            statuslines="No Kiro statusline file surface is pinned.",
            output_styles="No Kiro output-style file surface is pinned.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="trae",
        package_key="trae",
        display_name="Trae",
        entry_point="apothem.harnesses.trae:TraeAdapter",
        scope="project",
        output_format="markdown",
        target_paths=(
            "<project>/.trae/rules/apothem-rules.md",
            "<project>/.trae/agents/",
            "~/.trae/skills/",
            "~/.config/apothem/{rules,templates}/",
        ),
        docs_path="site/content/docs/harnesses/trae.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-trae.mdx",
        capabilities_path="src/apothem/harnesses/trae/capabilities.yml",
        standard_pin_path="src/apothem/harnesses/trae/STANDARD-CONVENTION-PIN.md",
        fixture_tests=("tests/unit/test_trae_adapter.py",),
        package_data_key="apothem.harnesses.trae",
        template_sources=("harnesses/trae/templates/apothem-rules.md",),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="unsupported",
            agents="converted",
            rules="native",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="unsupported",
        ),
        unsupported_rationale=_unsupported(
            mcp_servers="MCP lives in an operator-owned config surface (file / CLI / service state); the adapter names it but authors no entries.",
            hooks="The Trae adapter does not author a Trae hook cohort; it delivers the rules file and the skills.",
            statuslines="No Trae statusline file surface is pinned.",
            output_styles="No Trae output-style file surface is pinned.",
            agent_memory="No Trae adapter-owned agent-memory surface is documented.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="zed",
        package_key="zed",
        display_name="Zed",
        entry_point="apothem.harnesses.zed:ZedAdapter",
        scope="project",
        output_format="markdown",
        target_paths=(
            "<project>/.rules",
            "~/.agents/skills/",
            "~/.config/apothem/{rules,templates}/",
        ),
        docs_path="site/content/docs/harnesses/zed.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-zed.mdx",
        capabilities_path="src/apothem/harnesses/zed/capabilities.yml",
        standard_pin_path="src/apothem/harnesses/zed/STANDARD-CONVENTION-PIN.md",
        fixture_tests=("tests/unit/test_zed_adapter.py",),
        package_data_key="apothem.harnesses.zed",
        template_sources=("harnesses/zed/templates/apothem-rules.md",),
        capability_status=_matrix(
            commands="converted",
            skills="native",
            hooks="unsupported",
            agents="unsupported",
            rules="native",
            templates="support-tree",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="discovery-pending",
            sub_agent_dispatch="native",
            tool_surface_restrictions="not-applicable",
            system_prompt_templates="native",
            agent_memory="unsupported",
        ),
        unsupported_rationale=_unsupported(
            mcp_servers="MCP lives in an operator-owned config surface (file / CLI / service state); the adapter names it but authors no entries.",
            hooks="The Zed adapter does not author a Zed hook cohort; it delivers the rules file and the skills.",
            agents="Zed documents no file for a subagent, so Apothem installs none; Zed starts subagents with its own spawn_agent tool.",
            statuslines="No Zed statusline file surface is pinned.",
            output_styles="No Zed output-style file surface is pinned.",
            agent_memory="Zed agent memory is session-local and not adapter-owned.",
        ),
    ),
    HarnessRegistryEntry(
        public_id="glm",
        package_key="glm",
        display_name="GLM (Z.ai)",
        entry_point="apothem.harnesses.glm:GlmAdapter",
        scope="project",
        output_format="toml",
        target_paths=("<project>/.apothem/providers/glm.toml",),
        docs_path="site/content/docs/harnesses/glm.mdx",
        comparison_docs_path="site/content/docs/comparison/vs-raw-glm.mdx",
        capabilities_path="src/apothem/harnesses/glm/capabilities.yml",
        standard_pin_path="src/apothem/harnesses/glm/STANDARD-CONVENTION-PIN.md",
        fixture_tests=("tests/unit/test_glm_adapter.py",),
        package_data_key="apothem.harnesses.glm",
        template_sources=("harnesses/glm/templates/glm.toml",),
        capability_status=_matrix(
            commands="unsupported",
            skills="unsupported",
            hooks="unsupported",
            agents="unsupported",
            rules="unsupported",
            templates="unsupported",
            statuslines="unsupported",
            output_styles="unsupported",
            mcp_servers="unsupported",
            sub_agent_dispatch="unsupported",
            tool_surface_restrictions="unsupported",
            system_prompt_templates="unsupported",
            agent_memory="unsupported",
        ),
        unsupported_rationale=_unsupported(
            commands="GLM is a model backend configured via Anthropic/OpenAI-compatible env; it exposes no native command surface.",
            skills="GLM is a model backend configured via Anthropic/OpenAI-compatible env; it exposes no native skill surface.",
            hooks="GLM is a model backend configured via Anthropic/OpenAI-compatible env; it exposes no native hook surface.",
            agents="GLM is a model backend configured via Anthropic/OpenAI-compatible env; it exposes no native agent surface.",
            rules="GLM is a model backend configured via Anthropic/OpenAI-compatible env; it exposes no native rule surface.",
            templates="GLM is a model backend configured via Anthropic/OpenAI-compatible env; it exposes no native template surface.",
            statuslines="GLM is a model backend configured via Anthropic/OpenAI-compatible env; it exposes no native statusline surface.",
            output_styles="GLM is a model backend configured via Anthropic/OpenAI-compatible env; it exposes no native output-style surface.",
            mcp_servers="GLM is a model backend configured via Anthropic/OpenAI-compatible env; it exposes no native MCP-server surface.",
            sub_agent_dispatch="GLM is a model backend configured via Anthropic/OpenAI-compatible env; it exposes no native sub-agent-dispatch surface.",
            tool_surface_restrictions="GLM is a model backend configured via Anthropic/OpenAI-compatible env; it exposes no native tool-surface-restriction surface.",
            system_prompt_templates="GLM is a model backend configured via Anthropic/OpenAI-compatible env; it exposes no native system-prompt-template surface.",
            agent_memory="GLM is a model backend configured via Anthropic/OpenAI-compatible env; it exposes no native agent-memory surface.",
        ),
    ),
)


# Paths that more than one harness writes or loads. One registered owner per
# shared root: the adapter the path belongs to. A user-level folder that several
# adapters write with the same bytes lists the others as co_installers (the
# install ledger counts the installs that hold it, so an uninstall removes it
# only when no install still lists it); every other harness that only loads it
# is a reader. Installing a writer places Apothem content in front of every
# reader, and removing the last install that holds the folder removes it from
# every reader, so the install advisories name the readers. Evidence retrieved
# 2026-10-02, except ~/.agents/skills/, which was read
# on 2026-10-24 (the Antigravity reader of ~/.agents/skills/ on 2026-11-29),
# ~/.kiro/skills/, read on 2026-11-29, ~/.claude/CLAUDE.md and the Devin
# Desktop pages, read on 2026-11-02, and the Grok Build pages, read on
# 2026-12-21 (the two OpenCode pages for
# ~/.claude/CLAUDE.md again on 2026-11-03). The project AGENTS.md, GEMINI.md
# and .github/copilot-instructions.md roots carry 2026-11-03, when the Zed,
# Codex, CodeBuddy and Claude Code pages behind their reader conditions were
# read; their other pages date from 2026-10-02. The two Muse Code pages (the
# configuration page for the project AGENTS.md, the extending page for
# ~/.agents/skills/) were read on 2026-12-21. Muse Code reads the project
# AGENTS.md, the first of AGENTS.md, CLAUDE.md, .agents/AGENTS.md and
# .claude/CLAUDE.md that exists in a folder, only in a workspace the user
# trusts; its own install writes .agents/AGENTS.md, which it reads only when
# the folder has neither of the first two. The two Cline pages (the
# configuration page for ~/.agents/skills/, the rules page for the project
# AGENTS.md) were read on 2026-12-21; the rules page states no condition on the
# AGENTS.md load.
#
# Qwen Code reads QWEN.md and AGENTS.md unless context.fileName replaces that
# list (its memory page and memory-constants.ts, read on 2026-12-25).
#
# A reader is listed only where the vendor docs show a default load of that exact
# path. Windsurf reads the other tools' rule files through Devin's configuration
# import, on by default: AGENTS.md, .cursor/rules/*.mdc, CLAUDE.md and
# ~/.claude/CLAUDE.md (the Devin CLI configuration import and rules pages), and
# Devin Desktop's Local agent finds its files the way the CLI does (the Devin
# Local Customizations page, read 2026-11-02). So Windsurf is a reader of
# <project>/AGENTS.md, ~/.claude/CLAUDE.md and the Grok Build rules file. No install
# writes a project CLAUDE.md, so that path is not a shared root. Hermes loads one
# kind of project context per session, the first kind with a non-empty file, in
# the order .hermes.md or HERMES.md, the AGENTS.md chain (in each folder a
# non-empty AGENTS.override.md before AGENTS.md), CLAUDE.md, then the
# .cursor/rules/ files (.cursorrules with every .cursor/rules/*.mdc), per its pinned
# context-files page (read 2026-11-02) and agent/prompt_builder.py (read
# 2026-11-03). So it loads the Grok Build rules file only when the project has no
# .hermes.md, HERMES.md, AGENTS.override.md, AGENTS.md or CLAUDE.md, and
# <project>/AGENTS.md only when the project has no .hermes.md or HERMES.md and no
# AGENTS.override.md beside it, which replaces it. Codex also takes the first of
# AGENTS.override.md and AGENTS.md in each folder (its AGENTS.md page, read
# 2026-11-03). CodeBuddy Code uses <project>/AGENTS.md as project memory only
# when the project has no CODEBUDDY.md (its memory page, read 2026-11-03).
# TODO(clarify): that page also lists .codebuddy/CODEBUDDY.md as project memory,
# but its rule for AGENTS.md names only CODEBUDDY.md; whether a
# .codebuddy/CODEBUDDY.md alone keeps AGENTS.md out is not documented.
# Claude Code reads AGENTS.md from v2.1.277 on. Under its default Project
# instructions setting (claude-md-or-agents-md) it loads every AGENTS.md and
# .claude/AGENTS.md in the working folder and the folders above it at session
# start, but only when none of those folders holds a CLAUDE.md,
# .claude/CLAUDE.md or CLAUDE.local.md. It loads the AGENTS.md of a folder below
# the working folder, such as a project opened from a parent folder, when its
# Read tool opens a file there and that folder holds none of the three either; the
# condition names the project folder for that case. ~/.claude/CLAUDE.md, a
# managed CLAUDE.md and .claude/rules/ files do not count and load alongside
# it. claude-md-and-agents-md loads both kinds, while claude-md and
# managed-only load no AGENTS.md (its memory page, read 2026-11-03 and
# 2026-11-07). The sessions that read no AGENTS.md under any setting are in the
# Claude Code pin, not in the condition. No install writes .claude/AGENTS.md,
# and Claude Code reaches ~/.codex/AGENTS.md only from a session in ~/.codex or
# in a folder above it that reads a file in ~/.codex, so <project>/AGENTS.md is
# the one shared root the registry lists Claude Code as reading under this rule.
# Zed loads only the first project instruction file in the list
# .rules, .cursorrules, .windsurfrules, .clinerules,
# .github/copilot-instructions.md, AGENT.md, AGENTS.md, CLAUDE.md, GEMINI.md (its
# instructions page, read 2026-11-03), so it loads each of the three shared
# files in that list only when the project has none of the files ahead of it.
# The Zed install writes <project>/.rules, the head of the list, so in a project
# it was installed in, Zed loads none of the three. The Apothem block in the
# Grok Build rules file names no single tool as its reader, like the other shared
# instruction files test_shared_roots.py checks.
# These gaps are open, so the tools they name are not readers yet:
# TODO(clarify): ~/.agents/skills/ - the vendor docs show no default load for
# Trae (the project .agents/skills folder is an opt-in setting and
# ~/.agents/skills is not documented) or Hermes (its docs name ~/.agents/skills only as a
# skills.external_dirs example); read 2026-10-24.
# The adapters that write the user-level rules and templates corpus besides Codex.
SUPPORT_CO_INSTALLERS: tuple[str, ...] = (
    "cline",
    "codebuddy",
    "deepseek-harness",
    "github-copilot",
    "grok-build",
    "kiro",
    "muse-code",
    "trae",
    "windsurf",
    "zed",
)
SHARED_ROOTS: tuple[SharedRoot, ...] = (
    SharedRoot(
        path="~/.agents/skills/",
        owner="codex",
        co_installers=(
            "cline",
            "deepseek-harness",
            "github-copilot",
            "grok-build",
            "muse-code",
            "windsurf",
            "zed",
        ),
        readers=(
            "antigravity",
            "codebuddy",
            "gemini-cli",
            "kimi-code",
            "kiro",
            "open-claw",
            "opencode",
            "qwen-code",
        ),
        evidence=(
            "https://learn.chatgpt.com/docs/build-skills",
            "https://antigravity.google/docs/changelog",
            "https://docs.cline.bot/getting-started/config.md",
            "https://www.codebuddy.cn/docs/cli/skills",
            "https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/skill/skill-filesystem/README.md",
            "https://geminicli.com/docs/cli/skills/",
            "https://docs.github.com/en/copilot/concepts/customizations/agent-skills",
            "https://docs.grok.com/build/agents-window/skills",
            "https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills.html",
            "https://kiro.dev/docs/skills/",
            "https://docs.openclaw.ai/tools/skills",
            "https://opencode.ai/docs/skills/",
            "https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/",
            "https://docs.devin.ai/desktop/devin-local/customizations#skill-scopes",
            "https://zed.dev/docs/ai/skills",
            "https://dev.meta.ai/docs/muse-code/extending",
        ),
        retrieved="2026-10-24",
        # DeepSeek Harness reads $DSH_AGENTS_HOME/skills, which is this folder
        # unless DSH_AGENTS_HOME names another one (its skill-filesystem package
        # README at dsh-v0.4.0-rc.1, read 2026-12-28); its install writes the
        # folder and warns when the variable moves the root.
        # Open-Claw indexes ~/.agents/skills only under its default state
        # directory; with OPENCLAW_STATE_DIR pointing elsewhere it skips home
        # scoped roots such as this one. Kiro CLI loads the folder from 3.7.1
        # (2026-11-27), and a skill of the same name in ~/.kiro/skills/, which the
        # Kiro install writes, wins, so Kiro lists each Apothem skill once; the
        # skills page names only the CLI (read 2026-12-26). Antigravity discovers
        # the folder from CLI 1.5.16 (2026-11-24) and App 2.36.0 (2026-11-27), per
        # its changelog, and its customization discovery page lists it (read
        # 2026-12-26). The Antigravity install writes its skills into its own
        # plugin, where that page names them apothem:<skill> "so they don't
        # conflict with your other skills"; its plugins pages give the
        # unprefixed /<skill-name> instead. Under the prefixed form, on a machine
        # with both installs Antigravity lists each Apothem skill twice; under
        # the unprefixed one the two copies share a name, and the vendor docs do
        # not cover that case (their same-name ranking leaves plugins out). The
        # reader note names the install whose skills it finds here, and the
        # harness registry page and the Antigravity pin describe both readings.
        reader_conditions={
            "antigravity": "only in CLI 1.5.16, App 2.36.0 or later",
            "codebuddy": "only in CodeBuddy Code 2.192.0 or later",
            "kiro": "only in Kiro CLI 3.7.1 or later",
            "open-claw": "only under its default state directory",
        },
    ),
    # The rules and templates corpus the skills and the project anchors cite. Codex
    # writes it, and so do the rules-file adapters, with the same bytes. No
    # other tool loads these folders, so there are no readers and no vendor pages.
    SharedRoot(
        path="~/.config/apothem/rules/",
        owner="codex",
        co_installers=SUPPORT_CO_INSTALLERS,
        readers=(),
        evidence=(),
        retrieved="2026-10-24",
        kind="support",
    ),
    SharedRoot(
        path="~/.config/apothem/templates/",
        owner="codex",
        co_installers=SUPPORT_CO_INSTALLERS,
        readers=(),
        evidence=(),
        retrieved="2026-10-24",
        kind="support",
    ),
    # ~/.claude/skills/ and ~/.claude/agents/ are not shared roots: Grok Build
    # and OpenCode load them, but the Claude Code install does not write there.
    # Its skills and agents load from the Apothem plugin it registers (see
    # apothem.harnesses.claude_code.plugin). The Grok Build terminal app loads
    # that plugin too (its plugins page, read 2026-12-27), and lists each skill
    # beside the copy in ~/.agents/skills/. No path below names the plugin
    # folder, because Claude Code chooses it. The install
    # it removes the copies earlier releases wrote there.
    # ~/.codex/agents/, where Codex writes its TOML agents, is not a shared root:
    # the Grok Build subagents page (read 2026-12-21) lists no Codex folder, and
    # no other registered tool documents loading it.
    # Kiro writes its skills here. Devin (Windsurf) imports Kiro's skill folders
    # by default from Devin CLI v3000.13.4 (2026-11-16; read_config_from.kiro,
    # default true), read 2026-11-29 on the configuration import page and the
    # skills overview. Devin Desktop's Local agent finds skills the way the CLI
    # does. A machine with the Kiro and Windsurf installs then holds each Apothem
    # skill in ~/.kiro/skills/ and in ~/.agents/skills/, and Devin lists a skill
    # found in two places once per place with a location prefix (/agents:<name>,
    # /kiro:<name>; changelog). The reader condition names the switch that turns
    # the Kiro import off, and the harness registry page describes the double
    # listing.
    SharedRoot(
        path="~/.kiro/skills/",
        owner="kiro",
        readers=("windsurf",),
        evidence=(
            "https://kiro.dev/docs/skills/",
            "https://docs.devin.ai/cli/reference/configuration/read-config-from.md#kiro",
            "https://docs.devin.ai/cli/extensibility/skills/overview.md",
            "https://docs.devin.ai/cli/changelog/stable.md",
        ),
        retrieved="2026-11-29",
        reader_conditions={
            "windsurf": "while its read_config_from.kiro setting is on, the default"
        },
    ),
    SharedRoot(
        path="~/.claude/CLAUDE.md",
        owner="claude-code",
        readers=("grok-build", "muse-code", "opencode", "windsurf"),
        evidence=(
            "https://code.claude.com/docs/en/memory",
            "https://docs.grok.com/build/features/skills-plugins-marketplaces",
            "https://docs.grok.com/build/settings/reference",
            "https://dev.meta.ai/docs/muse-code/changelog",
            "https://opencode.ai/docs/instructions/",
            "https://docs.devin.ai/cli/reference/configuration/read-config-from.md#claude-code",
            "https://docs.devin.ai/cli/extensibility/rules.md#global-rules",
            "https://docs.devin.ai/desktop/devin-local/customizations.md",
        ),
        retrieved="2026-12-27",
        # The Grok Build terminal app loads this file and ~/.claude/rules/ while
        # the agents and rules cells of [compat.claude] are true, the default
        # (Grok 2.0.25, seen with `grok inspect` on 2026-12-27). The desktop
        # app's rules page names neither.
        # OpenCode falls back to ~/.claude/CLAUDE.md only when no
        # <config dir>/AGENTS.md exists, and skips it when
        # OPENCODE_DISABLE_CLAUDE_CODE_PROMPT=1 or OPENCODE_DISABLE_CLAUDE_CODE=1
        # is set (the OpenCode Instructions page, which the old rules page
        # redirects to, re-read 2026-11-28). The config dir is
        # OPENCODE_CONFIG_DIR when set, else $XDG_CONFIG_HOME/opencode, so
        # ~/.config/opencode by default (the v1.19.5 source). OpenCode 1 has
        # the fallback; OpenCode 2 gained it in v2.3.1 (2026-11-18), after
        # a 2026-11-03 reading that found none (v2.4.2
        # packages/core/src/config/plugin/instruction.ts).
        # Muse Code: the changelog for 1.4.23 (read 2026-12-27) calls its user
        # rules file "~/.claude/CLAUDE.md or your own config-directory rules".
        # Muse Code 1.5.5 loads ~/.config/muse/AGENTS.md when it exists and
        # ~/.claude/CLAUDE.md otherwise (seen on 2026-12-27; no page names the
        # first path).
        reader_conditions={
            "grok-build": "in its terminal app, while [compat.claude] agents is "
            "true, the default",
            "muse-code": "when ~/.config/muse/AGENTS.md does not exist",
            "opencode": "when its configuration folder holds no AGENTS.md",
        },
    ),
    # Grok Build loads each file here whole in every session and ignores its
    # paths key, so rules that Claude Code loads only for matching files cost
    # their full length there (its project-rules guide, Grok 2.0.25). Devin does
    # not import .claude/rules/ (its configuration import page).
    SharedRoot(
        path="~/.claude/rules/",
        owner="claude-code",
        readers=("grok-build",),
        evidence=(
            "https://code.claude.com/docs/en/memory",
            "https://docs.grok.com/build/features/skills-plugins-marketplaces",
            "https://docs.grok.com/build/settings/reference",
        ),
        retrieved="2026-12-27",
        reader_conditions={
            "grok-build": "in its terminal app, every file in full, while "
            "[compat.claude] rules is true, the default"
        },
    ),
    # DeepSeek Harness loads every AGENTS.md and CLAUDE.md from the project root
    # (the nearest folder holding .git) down to the working folder, and a CLAUDE.md
    # with the same text as its AGENTS.md is shown once (its agent-instructions
    # package README at dsh-v0.4.0-rc.1, read 2026-12-28), so it reads the file
    # with no condition.
    SharedRoot(
        path="<project>/AGENTS.md",
        owner="kimi-code",
        readers=(
            "antigravity",
            "claude-code",
            "cline",
            "codebuddy",
            "codex",
            "deepseek-harness",
            "github-copilot",
            "grok-build",
            "hermes",
            "kiro",
            "muse-code",
            "opencode",
            "qwen-code",
            "windsurf",
            "zed",
        ),
        evidence=(
            "https://moonshotai.github.io/kimi-code/en/customization/agents",
            "https://antigravity.google/docs/rules",
            "https://code.claude.com/docs/en/memory#agents-md",
            "https://docs.cline.bot/customization/cline-rules.md",
            "https://www.codebuddy.ai/docs/cli/memory",
            "https://learn.chatgpt.com/docs/agent-configuration/agents-md",
            "https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/context/agent-instructions/README.md",
            "https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions",
            "https://docs.grok.com/build/agents-window/rules",
            "https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/user-guide/features/context-files.md",
            "https://kiro.dev/docs/steering/",
            "https://opencode.ai/docs/instructions/",
            "https://raw.githubusercontent.com/QwenLM/qwen-code/main/docs/users/features/memory.md",
            "https://docs.devin.ai/desktop/devin-local/customizations.md#agents-md",
            "https://zed.dev/docs/ai/instructions",
            "https://dev.meta.ai/docs/muse-code/configuration",
        ),
        retrieved="2026-11-03",
        reader_conditions={
            "claude-code": "only in v2.1.277 or later, not under the claude-md or "
            "managed-only Project instructions setting, and under the default "
            "setting only when no CLAUDE.md, .claude/CLAUDE.md or CLAUDE.local.md "
            "is in the project folder, the working folder or a folder above it, "
            "not counting ~/.claude/CLAUDE.md",
            "codebuddy": "only when the project has no CODEBUDDY.md",
            "codex": "only when the project has no AGENTS.override.md beside it",
            "hermes": "only when the project has no .hermes.md or HERMES.md and no "
            "AGENTS.override.md beside it",
            "muse-code": "only in a workspace the user trusts",
            "qwen-code": "only when context.fileName is not set or names it",
            "zed": "only when the project has no .rules, .cursorrules, "
            ".windsurfrules, .clinerules, .github/copilot-instructions.md or "
            "AGENT.md",
        },
    ),
    SharedRoot(
        path="<project>/GEMINI.md",
        owner="gemini-cli",
        readers=("antigravity", "github-copilot", "zed"),
        evidence=(
            "https://raw.githubusercontent.com/google-gemini/gemini-cli/fb972b2f87fe7d5b06d37eac711490162d98de2c/docs/cli/gemini-md.md",
            "https://antigravity.google/docs/rules",
            "https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions",
            "https://zed.dev/docs/ai/instructions",
        ),
        retrieved="2026-11-03",
        reader_conditions={
            "zed": "only when the project has no .rules, .cursorrules, "
            ".windsurfrules, .clinerules, .github/copilot-instructions.md, "
            "AGENT.md, AGENTS.md or CLAUDE.md"
        },
    ),
    # Muse Code reads the first of AGENTS.md, CLAUDE.md, .agents/AGENTS.md and
    # .claude/CLAUDE.md in a folder; Antigravity loads .agents/AGENTS.md at
    # every workspace level, beside AGENTS.md (both pages read 2026-12-21).
    SharedRoot(
        path="<project>/.agents/AGENTS.md",
        owner="muse-code",
        readers=("antigravity",),
        evidence=(
            "https://dev.meta.ai/docs/muse-code/configuration",
            "https://antigravity.google/docs/rules",
        ),
        retrieved="2026-12-21",
    ),
    SharedRoot(
        path="~/.gemini/GEMINI.md",
        owner="antigravity",
        readers=("gemini-cli",),
        evidence=(
            "https://antigravity.google/docs/rules",
            "https://raw.githubusercontent.com/google-gemini/gemini-cli/fb972b2f87fe7d5b06d37eac711490162d98de2c/docs/cli/gemini-md.md",
        ),
        retrieved="2026-10-02",
    ),
    SharedRoot(
        path="<project>/.github/copilot-instructions.md",
        owner="github-copilot",
        readers=("zed",),
        evidence=(
            "https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions",
            "https://zed.dev/docs/ai/instructions",
        ),
        retrieved="2026-11-03",
        reader_conditions={
            "zed": "only when the project has no .rules, .cursorrules, "
            ".windsurfrules or .clinerules"
        },
    ),
    # Devin's import of .cursor/rules/*.mdc keeps a rule with
    # alwaysApply: true active in every session; the file's frontmatter sets it.
    # Hermes reads .cursor/rules/*.mdc, with .cursorrules, in the working
    # directory as the last kind of project context it looks for.
    SharedRoot(
        path="<project>/.cursor/rules/apothem-rules.mdc",
        owner="grok-build",
        readers=("hermes", "windsurf"),
        evidence=(
            "https://docs.grok.com/build/agents-window/rules",
            "https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/user-guide/features/context-files.md",
            "https://docs.devin.ai/cli/reference/configuration/read-config-from.md#cursor",
            "https://docs.devin.ai/cli/extensibility/rules.md#rules-from-other-tools",
            "https://docs.devin.ai/desktop/devin-local/customizations.md",
        ),
        retrieved="2026-11-02",
        reader_conditions={
            "hermes": "only when the project has no .hermes.md, HERMES.md, "
            "AGENTS.override.md, AGENTS.md or CLAUDE.md"
        },
    ),
)

# Instruction filenames that several vendors read under the same name. A
# registry target with one of these basenames is a shared root unless it sits
# under a directory only its own harness reads (listed here with the reason).
CROSS_TOOL_INSTRUCTION_FILES: frozenset[str] = frozenset(
    {"AGENTS.md", "CLAUDE.md", "GEMINI.md", "copilot-instructions.md"}
)
PRIVATE_INSTRUCTION_TARGETS: Mapping[str, str] = {
    "~/.codex/AGENTS.md": "Codex reads it from CODEX_HOME; no other registered "
    "harness documents loading this path.",
    "~/.dsh/AGENTS.md": "DeepSeek Harness reads it from DSH_HOME; no other "
    "registered harness documents loading this path.",
}
