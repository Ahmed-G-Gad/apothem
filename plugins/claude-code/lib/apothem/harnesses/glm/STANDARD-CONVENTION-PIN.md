# GLM (Z.ai) Standard Convention Pin

## Snapshot

- Snapshot date: 2026-11-28
- Snapshot note: refreshed against the Z.ai ZCode guide at `docs.z.ai/devpack/tool/zcode` and the Z.ai Claude Code guide at `docs.z.ai/devpack/tool/claude`. The 2026-11-28 refresh re-read every vendor source: the Claude Code guide, the Coding Plan quick-start, the model-switching guide and `@z_ai/coding-helper` 0.2.1 (the three endpoints and the model mapping; see Vendor Sources), and the ZCode guide and the `zai-org/ZCode` repository (see Official Surface Refresh). It found one new statement, the model-switching guide's mapping of all three roles to `glm-5.4[1m]` (see Model Mapping Conflict). The 2026-10-24 refresh covered three facts only: ZCode is a first-party Z.ai coding tool, Z.ai's documentation calls it an "Agentic Development Environment", and the Claude Code guide's model mapping and compaction window disagree with other Z.ai statements (see Model Mapping Conflict). The 2026-10-03 refresh, against the same Claude Code guide, found the Anthropic-compatible base URL `https://api.z.ai/api/anthropic`, the `ANTHROPIC_AUTH_TOKEN` / `ANTHROPIC_BASE_URL` / `API_TIMEOUT_MS` variables, and the `ANTHROPIC_DEFAULT_OPUS_MODEL` / `ANTHROPIC_DEFAULT_SONNET_MODEL` / `ANTHROPIC_DEFAULT_HAIKU_MODEL` variable names on the page. The adapter pins no model id. Previous 2026-10-24, 2026-10-03.
- Adapter source: `src/apothem/harnesses/glm/`
- Evidence level: adapter-local projection; no vendor-native coding-tool UI claim is made here. The adapter configures GLM as a model backend. ZCode, Z.ai's first-party coding tool, is recorded as vendor context only and is not an adapter target.

## Official Surface Refresh

- Refreshed 2026-10-24 (ZCode and model mapping; see the Snapshot note) and
  2026-10-03 (the rest) against the Z.ai documentation (`docs.z.ai`). Every
  source was re-read on 2026-11-28: the backend endpoints and the model mapping
  against the Claude Code guide, the Coding Plan quick-start and the
  model-switching guide, and ZCode against its guide and repository (see
  Vendor Sources). No
  immutable version pin is exposed (mutable docs site), so every captured
  convention carries a no-immutable-source exception.
- Z.ai ships a first-party coding tool, **ZCode**. Z.ai's ZCode guide calls it
  an "Agentic Development Environment", and its source is published in Z.ai's
  GitHub organization at `zai-org/ZCode` under the Apache-2.0 license
  (re-read 2026-11-28: not archived, v4.0.0 dated 2026-11-23). That
  repository's English README calls it an "AI coding workspace" with desktop,
  browser and terminal interfaces, and the repository description calls it
  "Z.ai's coding agent harness", so the "Agentic Development Environment"
  wording comes from the documentation. The ZCode guide names both Coding Plan
  base URLs for manual setup in ZCode's Model Providers settings
  (`https://api.z.ai/api/coding/paas/v4` as the OpenAI base URL and
  `https://api.z.ai/api/anthropic` as the Anthropic base URL), consistent with
  the endpoints below. This adapter
  does not configure ZCode. Every statement below that GLM is a model backend
  describes what this adapter configures, not ZCode.
- TODO(clarify): ZCode's own configuration surface (config format, paths,
  rules, skills, hooks, MCP servers) is still unexamined. The ZCode guide
  re-read on 2026-11-28 documents only the Model Providers settings page, and
  the repository README documents build and runtime settings (`.env` files,
  `ZCODE_BUILTIN_PROVIDER_CONFIG_FILE`, `ZCODE_DATA_BASE_DIR` with data under
  `.zcode/`, the `~/.zcode/runtime` CLI install directory), not user-facing
  rules, skills, commands, agents, hooks or MCP servers. So this pin records
  none and the adapter targets none. Decide
  whether ZCode needs an adapter target once that surface is checked.
- Template text: the `glm.toml` template changed on 2026-11-28 (the OpenAI
  Responses backend and the current mapping in the `TODO(clarify)`), and before
  that on 2026-10-24 (ZCode context and the mapping `TODO(clarify)`). The
  uninstall deletes an unedited file Apothem created when it equals the current
  template or matches a digest in the manifest entry's `earlier_digests` list,
  which holds the SHA-256 digest of each earlier shipped template (v1.0.1 to
  v1.1.0, v1.2.0 to v1.2.2, and v1.3.0 to v1.6.0). A change to the template
  adds the previous digest in the same change-set.
- GLM (Z.ai) is configured here as a **model backend**. An
  Anthropic-compatible or OpenAI-compatible coding agent is pointed at GLM by
  setting backend environment variables.
- Anthropic-compatible backend: base URL `https://api.z.ai/api/anthropic`. An
  operator sets `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, and optionally
  `API_TIMEOUT_MS`, and maps the agent's model roles with
  `ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL`, and
  `ANTHROPIC_DEFAULT_HAIKU_MODEL`.
- OpenAI-compatible backends: the Coding Plan quick-start's endpoint table
  (retrieved 2026-11-28) lists two OpenAI protocols. OpenAI Chat Completions
  uses the base URL `https://api.z.ai/api/coding/paas/v4`, and OpenAI Responses
  uses `https://api.z.ai/api/v1`; the model-switching guide names the
  Responses URL for Codex and the Chat Completions URL for other
  OpenAI-compatible tools.
- `OPENAI_BASE_URL` and `OPENAI_API_KEY`: `glm.toml` records each OpenAI
  endpoint and the key under these names, which are Apothem's choice. Z.ai's
  quick-start, model-switching and other-tools pages (read 2026-12-24) give the
  URLs and ask for a Z.ai API key but name no variable, so whether a tool reads
  these two depends on the tool.
- Canonical filename: `.apothem/providers/glm.toml`. The adapter is
  project-scope and writes only `<project>/.apothem/providers/glm.toml`, an
  Apothem-owned TOML provider file recording the three endpoints, an
  auth-token placeholder (never a real secret), and the model-mapping
  placeholders. No GLM model id is pinned (model ids are version-volatile); the
  operator selects one from the current Z.ai catalog.
- The adapter authors no coding-agent cohort (rules, commands, skills, agents,
  hooks): a model backend exposes none. Every capability is `unsupported`.

## Model Mapping Conflict

Z.ai's statements about the Anthropic-compatible role-to-model mapping and the
compaction window disagree. The pin records all four and claims none (re-read
2026-11-28):

- The manual `settings.json` example on `docs.z.ai/devpack/tool/claude` maps
  opus and sonnet to `glm-5.4[1m]` and haiku to `glm-5.3-flash[1m]`, and sets
  `CLAUDE_CODE_AUTO_COMPACT_WINDOW` to `1000000`. A tip at the top of the page
  points to the model-switching guide for GLM-5.4. On 2026-10-24 the same
  example mapped opus and sonnet to `glm-5.3[1m]`.
- The same page's default mapping lists `GLM-5.3-Flash` for all three roles
  (opus, sonnet, haiku).
- The model-switching guide at `docs.z.ai/devpack/latest-model` maps all
  three roles, haiku included, to `glm-5.4[1m]` and sets
  `CLAUDE_CODE_AUTO_COMPACT_WINDOW` to `1000000` (first recorded 2026-11-28).
- Z.ai's `@z_ai/coding-helper` 0.2.1 (npm, published 2026-11-23) defaults to
  `glm-5.3-flash` for all three roles and appends `[1m]` to each. Its model
  registry treats every known GLM model as a 1,000,000-token window and writes
  `CLAUDE_CODE_AUTO_COMPACT_WINDOW` as `1000000`, except `512000` for
  `glm-5.4`, which disagrees with the manual example's `1000000` for that
  model. Version 0.1.1 wrote 1048576.

Z.ai's Chinese-language page for the Claude Code guide repeats the first two
statements; it is the same vendor, not an independent source. The template
keeps the `<GLM_MODEL_ID>` placeholders and carries a `TODO(clarify)` comment
above them, and the operator decides which mapping to use.

## Browser and Computer Use

- Capability: `computer_use` = browser **not-applicable-model-backend**, desktop **not-applicable-model-backend**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Not applicable: GLM is a model backend the adapter projects into a provider file, not an agent with tools of its own; the tool that uses the backend decides browser and desktop control.

## Vendor Sources

Retrieved 2026-11-28 unless marked.

- <https://docs.z.ai/devpack/tool/claude> (Anthropic-compatible setup and model mapping)
- <https://docs.z.ai/devpack/quick-start> (the Coding Plan endpoint table: Anthropic Messages, OpenAI Chat Completions, OpenAI Responses)
- <https://docs.z.ai/devpack/latest-model> (switching to GLM-5.4: the role-to-model mapping and compaction window it gives; which base URL Codex and other OpenAI-compatible tools use)
- <https://cdn.jsdelivr.net/npm/@z_ai/coding-helper@0.2.1/dist/lib/model-registry.js> and <https://cdn.jsdelivr.net/npm/@z_ai/coding-helper@0.2.1/dist/lib/claude-code-manager.js> (`@z_ai/coding-helper` 0.2.1 as published to npm: the default models, the `[1m]` suffix and the compaction windows)
- <https://docs.z.ai/devpack/tool/zcode> (ZCode, Z.ai's first-party coding tool, and its Model Providers settings)
- <https://github.com/zai-org/ZCode> (ZCode source repository, license, README and description)

## Discovery Targets

- None. No capability cell for this harness is discovery-pending.

## Long Context and Compaction

- Status: profile-managed.
- Mechanism: long-context and compaction are properties of the coding agent
  the operator points at GLM, not of the backend. Apothem's context-management
  discipline lives in the agent harness, not in this backend provider file.
- Boundary: this pin claims no vendor-native autocompaction or long-context
  size for the backend itself.
- Compaction-window values: Z.ai's own statements differ for `glm-5.4`
  (1000000 in the Claude Code guide's manual example and the model-switching
  guide, 512000 from
  `@z_ai/coding-helper` 0.2.1, which writes 1000000 for its other models).
  The pin records both and claims neither; see Model Mapping Conflict.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://docs.z.ai/devpack/latest-model> and <https://docs.z.ai/devpack/tool/claude>, read 2026-12-26.

## Large-Codebase Practice Projection

- Layered context: not applicable — GLM is a backend endpoint, not an agent
  with a context hierarchy. The provider config file carries backend wiring
  only.
- LSP symbol navigation: not applicable — provided by the agent runtime the
  operator points at GLM, never by the backend.
- Hook learning capture: routed through the `persistent-conventions-vigilance`
  artifact-evolution cycle; the backend exposes no hook surface.

## Plugin-alone Persistence

The GLM backend exposes **no vendor plugin or extension install surface** that
Apothem ships; ZCode's was not examined (see the `TODO(clarify)` above). The adapter is project-scope and writes a single Apothem-owned
provider config file at `<project>/.apothem/providers/glm.toml`. There is no
standalone-installable bundle; the file is written only by the
`apothem install --harness glm --project <path>` engine run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Provider config | No — requires `apothem install` | The `glm.toml` backend-provider file is written only by the engine into `<project>/.apothem/providers/`. Nothing persists before that run. |
| Commands / Skills / Agents / Rules / Hooks | No — platform limit | The GLM backend exposes no coding-agent primitive Apothem targets, and ZCode's primitives were not examined (see the `TODO(clarify)` above), so these cohorts are not materialized for this harness. |
| Auth / model mapping | Operator-owned | The auth token and model ids are operator placeholders; Apothem never writes a real secret or pins a version-volatile model id. |

The GLM backend has no plugin surface for Apothem to ship, so the
backend-provider file via `apothem install` is the sole persistence surface.
