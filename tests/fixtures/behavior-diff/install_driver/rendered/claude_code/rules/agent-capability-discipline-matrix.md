---
name: "agent-capability-discipline-matrix"
description: "Path-filtered companion to `agent-capability-discipline.md` — carries the per-harness agentic-capability matrix (§1), the per-harness MCP-surface catalog (§3), and the per-harness agent-memory-convention catalog (§7) the parent rule's anchors delegate to. Demand-loaded when the assistant edits any adapter sub-package, cross-harness capability-matrix input, or per-harness MCP-config artifact."
pathFilter: "**/src/apothem/harnesses/**, **/_inputs/cross-harness-agent-capability-matrix.md, **/.mcp.json, **/mcp.json"
alwaysApply: false
paths:
  - "**/src/apothem/harnesses/**"
  - "**/_inputs/cross-harness-agent-capability-matrix.md"
  - "**/.mcp.json"
  - "**/mcp.json"
---

<!-- SPDX-License-Identifier: MIT -->

# Rule: Agent Capability Discipline — Per-Harness Matrix (Companion Sub-Rule)

## Purpose

Carry the per-harness agentic-capability matrix, the per-harness MCP-surface catalog, and the per-harness agent-memory-convention catalog that the parent `rules/agent-capability-discipline.md` rule's §1 / §3 / §7 anchors delegate to. Path-filtered: loads when the assistant edits adapter sub-packages under `src/apothem/harnesses/<name>/`, the cross-harness capability-matrix scratch input under `_inputs/cross-harness-agent-capability-matrix.md`, or per-harness MCP-config artifacts (`.mcp.json`, `mcp.json`). The parent rule retains the standing directive, the plain-language boundary, the disclosure surface, the failure tells, and the bindings; this companion carries the per-harness operational catalogs.

## Obligations

### 1. Per-Harness Agentic-Capability Matrix

Every cell is one of: **yes** (vendor-supported per the adapter's pinned snapshot), **no** (vendor does not support), **partial** (vendor supports a subset; the adapter's STANDARD CONVENTION PIN names the subset boundary), **discovery-pending** (the capability has not yet been discovered against the harness's pinned snapshot; surfaces as a finding per the disclosure ledger).

The matrix axes:

- **Rows (17 harnesses):** antigravity, claude_code, codebuddy, codex, cursor, gemini_cli, github_copilot, hermes, kimi_code, kiro, open_claw, opencode, qwen_code, trae, windsurf, zed, glm.
- **Core columns (9 capabilities):** MCP server support · sub-agent dispatch · tool-surface restrictions · system-prompt template surface · agent-memory convention · output-style support · custom-command support · hooks-pipeline support · skills-directory support.
- **Supplemental operational columns:** recommended-postfix rendering · long-context/compaction continuity · context-ignore surface · layered-context surface · LSP/symbol-navigation surface · hook-learning capture surface · standard-convention pin pointer · web-fetch / browser-retrieval surface (the `web_fetch` projection backing `rules/source-accessibility.md` step 1's "retrieve through the host's browser / fetch capability" escalation).

Each row's authoritative cell values live co-resident with the adapter's STANDARD CONVENTION PIN at `src/apothem/harnesses/<name>/STANDARD-CONVENTION-PIN.md` per `rules/harness-adapter-shape.md` §6. Until every adapter pin carries the full evidence chain, `src/apothem/harnesses/<name>/capabilities.yml` is the interim machine-readable projection for installed checks; it carries the legacy five required fields plus `custom_command_support`, `recommended_postfix_rendering`, `long_context_compaction`, `context_ignore_surface`, `layered_context_surface`, `lsp_symbol_navigation`, `hook_learning_capture`, `standard_convention_pin`, and `web_fetch` (the web-fetch / browser-retrieval surface per §1A). The aggregate cross-harness matrix is materialized at `_inputs/cross-harness-agent-capability-matrix.md` during the cross-harness convergence walks.

Per-cell evidence requirement: every **yes** / **partial** cell MUST cite the vendor-doc-url + commit-sha + snapshot-date triple from the adapter's pin. Every **no** cell cites the same triple plus a one-sentence rationale naming the vendor surface that lacks the capability. Every **discovery-pending** cell carries an inquiry-id per `rules/authority-inquiry.md` so the gap is tracked.

Per-row attestation surface: the adapter's gate-attestation block per `rules/pre-emission-gate.md` carries an `agent-capability-coverage: <yes | partial | no | discovery-pending>` field per column, mirrored from the matrix row.

Matrix-staleness check: a cell whose snapshot-date is older than 90 days against current vendor reality surfaces as a finding per `rules/harness-adapter-shape.md` §6 stale-pin discipline. The companion's evidence chain is the parent rule's STANDARD CONVENTION PIN evidence chain — never duplicated, always referenced.

### 1A. Web-Fetch / Browser-Retrieval Surface — the M2 Source-Accessibility Backing Dimension

The `web_fetch` supplemental column is the per-harness declaration of whether the harness exposes a vendor-native web-fetch / URL-retrieval / web-search / browser tool. It is the real backing dimension for `rules/source-accessibility.md` step 1's escalation — "retrieve it directly through the host's browser / fetch capability" — so the escalation reads a declared cell instead of assuming a capability. Each harness's `capabilities.yml` carries the `web_fetch` field as one of: **yes** / **no** / **partial** / **discovery-pending**, with the same per-cell evidence requirement as §1: a **yes** / **partial** cell cites the vendor-doc-url + commit-sha + snapshot-date triple from the adapter's pin; a **no** cell cites the triple plus a rationale; a **discovery-pending** cell carries the tracked-gap note. When a harness's `web_fetch` cell is **no** or **discovery-pending**, `rules/source-accessibility.md` step 2 (operator-interview escalation per `rules/authority-inquiry.md`) is the live path — the absence of a fetch capability does not abandon the trusted source, it routes the retrieval to the operator.

Current sweep state, across the 17 registered harnesses (the web-fetch evidence pass of 2026-06-21, the 2026-10-03 pin refresh, and the 2026-11-28 re-read of every pin): **yes** for twelve — `antigravity` (built-in web-page reader gated by `read_url` grants, plus a browser subagent), `claude_code` (built-in WebFetch + WebSearch), `codebuddy` (built-in WebFetch + WebSearch, permission-gated), `codex` (first-party web search tool, default-on for local tasks), `cursor` (the agent's Browser tool visits URLs, evidence in its pin), `gemini_cli` (built-in `web_fetch` + `google_web_search`, commit-pinned to the adapter's own immutable snapshot), `github_copilot` (Copilot CLI `web_fetch` tool, URL-permission-gated), `kimi_code` (built-in `FetchURL` + `WebSearch`, evidence in its pin), `kiro` (built-in `web_fetch` + `web_search` on every surface, admin-toggle-gated), `open_claw` (built-in `web_fetch`, on by default), `trae` (built-in WebFetch + WebSearch) and `windsurf` (Cascade Web Search + URL Read, admin-toggle-gated); **partial** for four — `hermes` (`web_search` and `web_extract` need a search-provider key; the `browser` toolset needs none), `opencode` (`webfetch` unconditional, `websearch` provider/env-gated), `qwen_code` (built-in `web_fetch` yes, built-in `web_search` only on a DashScope or Qwen subscription backend, MCP search otherwise) and `zed` (built-in `fetch` yes, built-in `search_web` only for Zed Pro with the Zed provider); **discovery-pending** for none. `glm` is a model backend with no agent runtime, so its cell reads `not-applicable-model-backend` rather than one of the four values. Each populated cell carries an inline evidence triple (vendor-doc-url + snapshot-id + snapshot-date) in the adapter's `capabilities.yml` `web_fetch` comment block; the canonical evidence home remains the adapter's STANDARD CONVENTION PIN per §1's per-cell requirement, and the inline triple is the interim machine-readable carrier until a pin refresh folds it into the pin's "Native Surfaces" block (the open follow-up). Each of the 17 harnesses carries a STANDARD CONVENTION PIN; the pins catalog config-materialization surfaces (rules files, MCP registration surfaces, hooks, skills, commands, memory), not the vendor runtime tool catalog, so the pin-refresh follow-up adds the web-fetch tool row to each populated harness's pin.

### 1B. Per-Harness "(Recommended)"-Annotation Enforcement Gap (M5)

The `(Recommended)` option-label postfix is specified behaviorally at `rules/determinism.md` §1, `rules/option-annotation.md` / `rules/option-annotation-form.md`, and `rules/interactive-questions-canonical-shapes.md` §2.1. The **runtime well-formedness guard** for that postfix is `hooks/askuserquestion_validator.py`, which fires on the `AskUserQuestion` tool event and checks the rendered option set's recommended-marker placement and bidirectional bind at call time. That guard is wired into exactly **one** harness:

- **claude_code** — the validator is registered in the generated `harnesses/claude_code/templates/settings.json` (matcher `AskUserQuestion` → the `pretooluse-askuserquestion-recommended` hook message). claude_code is the **only** harness whose operators get a call-time guard on the `(Recommended)` rendering.
- **The other 16 harnesses.** Fifteen of them (antigravity, codebuddy, codex, cursor, gemini_cli, github_copilot, hermes, kimi_code, kiro, open_claw, opencode, qwen_code, trae, windsurf, zed) receive the `(Recommended)` discipline as **behavioral rules text only** — the rule prose is materialized into each harness's instruction surface, but no call-time validator inspects the rendered option set. The enforcement floor for these 15 is the pre-emission conformity sweep on authored artifacts (`conformity/option_annotation_grep.py`, `conformity/determinism_grep.py`), not a runtime call-time guard. The sixteenth, glm, is a model backend with no rule or instruction surface (the registry marks its rules cohort unsupported), so it receives neither the rule text nor a validator.

**Wiring candidates.** Among the 15 text-only harnesses, **codex** (`~/.codex/hooks.json` hook surface) and **qwen_code** (`settings.json` hooks namespace) are the hook-capable candidates for wiring the same `AskUserQuestion`-equivalent validator, since both ratify a hooks-pipeline surface in their pins (codex `hooks.json`; qwen_code `hook_learning_capture: settings.json-hooks`). gemini_cli also documents a native settings.json hooks surface but the adapter keeps hook prose as support material and registers no native hooks (see its `capabilities.yml`), so it is a secondary candidate behind codex and qwen_code. Wiring those two would close the runtime-enforcement gap for the harnesses that can host a call-time guard; the remaining rules-only harnesses stay on the authored-artifact conformity floor. This is a tracked divergence, not a defect — the `(Recommended)` discipline is materialized in every harness that has an instruction surface; only the call-time guard is claude_code-exclusive today.

### 3. Per-Harness MCP-Surface Catalog

Per-harness MCP server registration surfaces. The shared profile's canonical MCP inventory (`mcp_servers`) is rendered into a harness's own config file only by the adapters that render one (hermes, opencode, qwen_code); every other adapter names the servers in its instruction context and authors no entries:

- **claude_code** — operator-owned. Servers register with `claude mcp add` into `~/.claude.json` (user and local scope) and the project-level `.mcp.json` (project scope), not into `settings.json`. The adapter has no materializer and authors no entries, and the template `settings.json` carries no `mcpServers` block.
- **cursor** — `~/.cursor/mcp.json` (user-scope) plus project-level `.cursor/mcp.json` analogue where the vendor supports per-project MCP scoping. Both are operator-owned; the adapter authors no entries.
- **codex / opencode / open_claw / qwen_code / antigravity / hermes / gemini_cli / windsurf / github_copilot** — per-harness MCP surface declared at the adapter's STANDARD CONVENTION PIN under `canonical-filename:` and `canonical-schema:` fields per `rules/harness-adapter-shape.md` §6. Where the harness does not yet expose an MCP surface (matrix column 1 cell is **no** or **discovery-pending**), the adapter declares the absence and the profile's MCP inventory is materialized into a sibling fallback surface (e.g., a system-prompt-embedded MCP descriptor) where the vendor surface permits, or omitted with an explicit `[Refusal — …]` ledger row per the parent rule's disclosure surface.

Sharing discipline: the profile's MCP inventory is the single source of truth; a per-harness surface MUST NOT silently diverge from the inventory. Operator-authored per-harness override rows (a harness-specific MCP server the operator declares for one harness only) are recorded explicitly in the profile's `harnesses.<harness-id>.mcp_servers` block and carry a concrete-driver rationale per `rules/interactive-questions-canonical-shapes.md` §3.2.1.

Project-vs-user scoping: a profile MCP entry carries no per-server scope field. The adapters that render a native config (hermes, opencode, qwen_code) write to the one surface their STANDARD CONVENTION PIN names. Where a vendor offers both a user-level and a project-level MCP file (for example cursor's `~/.cursor/mcp.json` and `.cursor/mcp.json`), both are operator-owned and the adapter projects nothing into either. For claude_code the two scopes are `.mcp.json` and `~/.claude.json`, also operator-owned.

Discovery-pending MCP surfaces: when a harness's pinned snapshot does not yet document an MCP surface, the adapter carries a `mcp-surface: discovery-pending` field in its STANDARD CONVENTION PIN until the vendor surface ratifies; the materializer refuses MCP materialization for that harness per the parent rule's §8 refusal-and-override flow.

### 7. Per-Harness Agent-Memory-Convention Catalog

Per-harness agent-memory persistence semantics:

- **persists-across-sessions** — the harness's memory surface survives session boundaries (vendor-ratified durable memory; e.g., a `memory/` directory or a memory-store file the harness reads at session start). The adapter's materializer emits the cohort's shared memory content into the harness's ratified durable surface.
- **does-not-persist** — the harness has no durable memory surface; agent memory is session-local. The adapter declares the absence and the profile's memory content is projected into the harness's system-prompt template surface (parent rule §6) as a read-only memory snapshot at session start where the vendor surface permits, or omitted with an explicit ledger row.
- **migrates** — the harness's memory surface admits import from an adjacent harness's memory format (vendor-ratified memory portability). The adapter declares the migration source-and-target pair, the migration script (under `src/apothem/harnesses/<name>/memory_migration.py` or equivalent), and the migration's idempotency guarantees.

The per-harness memory-convention cell maps to matrix column 5 (agent-memory convention) of §1. The adapter's STANDARD CONVENTION PIN carries the memory-convention field under `agent-memory: persists-across-sessions | does-not-persist | migrates` with per-harness specifics (the durable surface's path, the migration source-and-target pair, the read-only-snapshot projection surface).

Cross-harness memory portability table: the aggregate per-harness memory-convention map lives at `_inputs/cross-harness-agent-capability-matrix.md` alongside the §1 matrix, with the `migrates` rows pointing to the migration scripts and the `does-not-persist` rows pointing to their fallback projection surface. The table is the canonical reference for cross-harness skill authorship that depends on durable memory.

Stale memory-convention detection: a memory-convention cell whose snapshot-date diverges from current vendor reality (e.g., the vendor introduced a memory surface after the pin's snapshot date) surfaces as a finding per the stale-pin discipline.

## Enforcement

Path-filtered (the four glob patterns in this rule's `pathFilter` field — `**/src/apothem/harnesses/**`, `**/_inputs/cross-harness-agent-capability-matrix.md`, `**/.mcp.json`, `**/mcp.json`), demand-loaded companion to `rules/agent-capability-discipline.md` §1 / §3 / §7. The parent rule retains the standing directive, the plain-language boundary, the disclosure surface, the failure tells, and the bindings; this companion carries the per-harness capability matrix, the MCP-surface catalog, and the agent-memory-convention catalog.
