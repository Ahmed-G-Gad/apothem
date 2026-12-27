# Rules

Behavioral instruction rules — flat `.md` files, each a self-contained directive set the harness loads to govern agent behavior. Each carries YAML frontmatter declaring `name`, `description`, `pathFilter`, and `alwaysApply`; a body of obligations; and a `## Bindings` section wiring it to its peers.

## Always-on vs path-filtered rules

Every rule is one of two kinds, declared in frontmatter:

- **Always-on** — `alwaysApply: true` with an empty `pathFilter:`. Loaded into every session. The always-on set is exactly five files: the four core rules `agnostic-posture.md`, `authority-inquiry.md`, `session-closure.md` and `context-management.md`, plus `apothem-rule-index.md`. Each always-on body is capped at 500 words, and the whole set at a byte ceiling, per `token-budget-discipline.md`.
- **Path-filtered** — `alwaysApply: false` with a non-empty `pathFilter:` glob list. Every other rule, companions included. A harness that scopes rules by path loads it when the agent reads or edits a matching file; any harness can reach it through `apothem-rule-index.md`, which names every parent rule and the situation that calls for it.

`alwaysApply` is true exactly when `pathFilter` is empty; `scripts/dev/validate_ecosystem.py` fails a rule that breaks the pairing. Promoting a rule to always-on edits the core list and the ceilings in `tests/unit/test_always_on_core.py` in the same change-set.

## The rule index

`apothem-rule-index.md` is the one always-on file that is not a behavioral rule: it lists every parent rule under the situation that calls for it, and says how a scoped rule loads (path match, a step that cites it as its procedure, or a read the agent makes itself). A rule with no path match is still reachable because the index names it. `tests/unit/test_always_on_core.py` fails when a parent rule is missing from the index or the index names a rule that does not exist, so adding a rule means adding its name to the index in the same change-set. Companions are not listed: each is opened from the anchor line in its parent. The file name is reserved. An install overwrites a same-named user file after backing it up, so do not use it for your own rule.

## The parent / companion-sub-rule pattern

When a parent rule's content exceeds the token ceiling, it decomposes along a path-filtered seam: the **parent** rule retains the standing directive plus a one-line summary and a `(Companion Sub-Rule Anchor) See <path>` pointer on its own line; the **companion** sibling — named `<parent>-<aspect>.md`, path-filtered — carries the operational depth (catalogs, worked examples, executable matchers, full tables). The companion demand-loads only when relevant, so detail pays its context cost only where it applies. A companion's `pathFilter` MUST NOT reach a file its parent's does not: the companion never loads without the parent. Pairs are reciprocally cited in each rule's `## Bindings` block.

## The `## Bindings` five-direction section

Every rule closes with a `## Bindings` section declaring its place in the rule graph along five reciprocal directions: **Drives →** (what it causes), **Driven by ← / Established by ↑** (what triggers / establishes it), **Gated by ←** (the activation condition or enforcer that gates it), **Satisfies →** (what end-state it meets), and **Cross-bound with ↔** (sibling rules that mutually reinforce). `scripts/dev/validate_ecosystem.py --check binding-five-direction` requires Drives, Satisfies, Established by, Gated by, and Cross-bound with on every rule, command, agent, and skill, and the three-direction subset (Drives, Established by, Cross-bound with) on every hook message. Every declared binding has a reciprocal back-pointer at the other end; the discipline is specified in `bidirectional-binding.md`.

## Rule families

### Cognitive identity & generation methodology

| Rule | Concern |
|------|---------|
| `cognitive-identity.md` · `cognitive-identity-techniques.md` | Working as an expert who owns the outcome in the task's field — five thinking steps, six ideation techniques, language standards, seven expertise axes read in any field. |
| `clean-room-generation.md` · `clean-room-generation-protocols.md` | Specification-derived original output — Writing / Re-Writing protocols, code-generation discipline. |
| `planning-techniques.md` | Nine planning review techniques for plan generation, review, execution. |

### Operational mandates & quality gates

| Rule | Concern |
|------|---------|
| `agnostic-posture.md` · `agnostic-posture-checklist.md` | Default-off, opt-in posture for every shipped behavior; correctness gates stay advisory; harness-neutral surfaces; model / effort / workflow preference is end-user-invoked — plus the per-invariant verification checklist every phase's definition of done satisfies. |
| `agents-md-convention.md` | The root `AGENTS.md` is the single agent-facing canon; per-folder operating guidance lives in each folder's `README.md` (one file, both the human and agent reader); per-folder `AGENTS.md` companions are not required, and any present companion stays current and canon-coherent with the root AI-surface canon. |
| `operational-mandates.md` · `operational-mandates-expanded.md` | Operational mandates CM-1–CM-10 — critical evaluation, zero assumptions, search-before-implement with one job per part and one copy of each fact on every write, brutal honesty. |
| `pre-emission-gate.md` · `pre-emission-gate-bars.md` | The fifteen-bar pre-emission gate (M1–M15) every artifact passes before emission, with a recorded attestation. |
| `ten-dimension-check.md` · `ten-dimension-check-dimensions.md` | The ten quality dimensions applied to every artifact (M3). |
| `definitiveness.md` · `definitiveness-virtues.md` | Definitive, airtight statements; hedging elimination; the rigorous-systems virtues (M8). |
| `etc-extension.md` | Enumerations are seeds, not ceilings — every open-set marker (`etc.` / `e.g.` / `such as` / `like` / `including` / `…`) is a directive to extend comprehensively from intent; an explicitly-closed enumeration is exempt. |
| `logic-vigilance.md` | Watch for logical and operational errors — contradictions, impossible orderings, boundary and unit errors, disagreeing counts, false premises — argue against your own answer, and raise a problem at once. |
| `authoritative-referencing.md` · `authoritative-referencing-access.md` · `authoritative-referencing-homes.md` · `authoritative-referencing-quotation.md` · `authoritative-referencing-provenance.md` · `authoritative-referencing-assurance.md` | Every claim / argument / hypothesis / fact cites an authoritative, official, current source — the scattered dim-9 / sota named-exemplar / disclosure-ledger / output-style-citation discipline consolidated by reference; folklore and "industry standard" appeals are non-conformant. The `-homes` companion carries the four per-surface referencing-home list, the seriousness-scaling table, and the failure-tells enumeration; the `-quotation` companion binds the reproduction form: paraphrase by default with attribution, quote sparingly and briefly, never reproduce a full third-party work, attribute without a legal opinion. The `-assurance` companion binds a proof's assumptions and weakest step, a number's binding to its run, the closest prior work behind a novelty claim, the tool-and-model use statement, and a gate fixed before results are seen. |
| `dynamism.md` | Never write in a value a setting or live source should own — settings with defaults, a fixed source order, code for deterministic steps, a stable output shape, and one live authority for version / badge / release stamps (`static-version-grep`, `determinism-grep`, `magic-number-grep`); method, depth and process chosen to fit each task, with the choice and its reason recorded. |
| `sota-elevation.md` · `sota-elevation-exemplars.md` | State-of-the-art elevation as the default posture for published work — eight evaluation surfaces applied where a change touches them, current named exemplars from the work's own field, upper-bound calibration on request. |

### Host-project conduct (the M-mandate family)

| Rule | Concern |
|------|---------|
| `host-discovery.md` · `host-discovery-manifests.md` | Discover and honor host-project conventions before emitting (M1). |
| `disclosure-ledger.md` · `disclosure-ledger-markers.md` | Disclosed amendments, never silent — the change ledger (M2). |
| `authority-inquiry.md` · `authority-inquiry-categories.md` | Inquire, do not invent — names, endpoints, scope, version pins (M5). |
| `expertise-posture.md` · `expertise-posture-elements.md` | Read intent, amend proactively, surface gaps (M6). |
| `human-sign-off.md` | Stop for a human only when an action is hard to undo — one gate at the highest-consequence step, separate planner / approver / executor, the human as sole author and signer. |
| `visual-leverage.md` · `visual-leverage-math.md` | Diagrams where structure is the subject and earns its place (M9); a choose-the-form table for every other visual, mathematical and supporting form, each used only when its condition holds; consistent notation, terms and acronyms; problem definitions, formulas, derivations, pseudocode, worked and numerical examples, and data-generated figures. Also when animation, video or audio is the right form, and how a piece that people take in once is kept short and clear. |
| `bidirectional-binding.md` | Reciprocal five-direction bindings; phase-execution threading (M10). |
| `agile-sprints.md` · `agile-sprints-elements.md` | Non-trivial multi-step work of any kind runs as disciplined Agile sprints (M11). |
| `canonical-layout.md` · `canonical-layout-reporting-tiers.md` | Two-tier phase reporting; standard output layout; orphan prevention (M12). |
| `systemic-participation.md` · `systemic-participation-relations.md` | Artifacts join the host as systemic participants — no orphans, no silos (M14). |
| `production-ready-prs.md` · `production-ready-prs-surfaces.md` | Software projects: every change ships production-ready — tests, docs, CHANGELOG, CI green (M15). |
| `own-voice-reimplementation.md` | Reference-derived features reauthored in the project's own voice — zero verbatim copy, mandatory elevation, harness-doc-aligned. |
| `living-docs.md` | Every change to a documented public surface updates its docs page in the same change-set — the documentation analogue of the production-ready discipline; CI's docs-reference-sync drift gate enforces it. |
| `freshness-facade.md` | Shipped public surfaces stay a current-version-only facade — no AI-disclosure, backward / legacy / placeholder, or fix-and-refinement narrative; the `freshness-token-grep` matcher gives the closed token-class list mechanical teeth on README plus site copy. |
| `surgical-manipulation.md` | Surgical, anchor-bounded, minimal-diff mutation discipline — scoped edits over blunt whole-file overwrites across every file class; paired with the `surgical-guard` skill's post-edit quality pass. |
| `propagation.md` | Every change revises every dependent in the same change-set — code, docs, tests, examples, configuration, generated artifacts, indexes, cross-references, and in non-code work every section and downstream stage that relies on it; generalizes `living-docs.md` + `systemic-participation.md`. This repository's own drift checks are listed under Propagation in this repository below. |
| `refactoring-discipline.md` | Refactoring is test-gated (green before AND after), one concern at a time, plan-first, and continuous; a found duplicate is removed as its own refactor. The one-job, one-copy obligation for every write lives in `operational-mandates.md`. |
| `harness-adapter-shape.md` · `harness-adapter-shape-schemas.md` | Every adapter in the 20-harness cohort performs host discovery, converges on the sibling adapter shape, declares divergences, carries the adapter-test matrix, and ships a co-resident STANDARD-CONVENTION-PIN. |
| `i18n-discipline.md` · `i18n-discipline-locale-cohorts.md` | Any translated deliverable ships in every locale of the `i18n.locales` setting or surfaces the gap — framework i18n integration, machine-seeded text with optional human review, per-locale glossary, right-to-left and language-attribute discipline. |
| `plain-language.md` | User-facing narrative free of process-tooling leak — AI / harness / plan-stage / process vocabulary stays out of README / docs / site copy; the `plain-language-grep` matcher enforces the closed set with domain carve-outs. |
| `user-experience-first.md` | The user's task comes first on every surface they use — lead with what they need, errors that say what to do, sensible defaults, detail on demand. |

### Code craft (M13, per language)

| Rule | Concern |
|------|---------|
| `code-craft-conventions.md` | The code-craft floor for every language — discover and honor the host's conventions, then the universal floor; language rules add bindings on top. |
| `code-craft-comments.md` | Comments and docstrings in any language — file header, summary, parameters, returns, raises, example, references, notes; kept in step with the signature. |
| `code-craft-python.md` | Python bindings on the floor — design principles in Python terms, type hints for the supported version, the host's docstring syntax, the host's test framework, security guardrails. |
| `code-craft-shell.md` | Shell bindings on the floor — POSIX bash + PowerShell idioms, strict mode, injection prevention. |
| `code-craft-markdown.md` | Markdown / prose — purpose-driven structure, sentence-level justification, active voice. |
| `code-craft-ui.md` | User-interface source — the craft floor (verify and refuse lists), the rule-category priority order, and stated defaults; demand-loaded on UI files. |
| `clean-architecture-layers.md` | Software projects: Domain / Application / Infrastructure / Presentation layer discipline. |

### Context, memory & conventions

| Rule | Concern |
|------|---------|
| `context-management.md` · `context-management-protocol.md` · `context-management-scratch.md` | Context-rot mitigation, blind-execution protocol, externalization, plan-workflow scratch convention, context budget and per-task effort calibration. |
| `auto-memory.md` | Memory — what to store (only what cannot be looked up again), the index and topic files, project and global tiers, the promotion ledger. |
| `persistent-conventions-vigilance.md` · `persistent-conventions-vigilance-checklist.md` | Ecosystem-convention adherence and proactive artifact evolution (CM-22). |
| `large-files.md` | Reading and writing large files — size bands from a setting, locate-before-read, section plans with incremental appends, and small linked files with one job each at every seriousness level. |
| `apothem-rule-index.md` | The always-on rule index — names the four core rules, says how every other rule loads, and groups every rule by the situation that calls for it. |
| `stage-files.md` | Each stage of a piece of work — intent, spec, design, plan, build, verify, review, release, signal — writes one small file the next stage reads. |
| `token-budget-discipline.md` | The 500-word ceiling on always-on rule bodies, the byte ceiling on the always-on set, and the byte ceilings on the scoped rules a routine file read loads. |
| `token-efficiency-rewrite.md` · `token-efficiency-rewrite-protocol.md` | Token-efficiency as a rewrite discipline — preserve L2 semantic content + L3 structural anchors, discard L1 scaffolding; pairs with `token-budget-discipline.md` (caps) to fit the always-on ceiling. |

### Agent orchestration & interaction

| Rule | Concern |
|------|---------|
| `agent-orchestration.md` · `agent-orchestration-patterns.md` | When to delegate and how — the delegation gate, agent briefs, return contracts, separate roles, and the opt-in independent-critique workflow. |
| `model-routing.md` | Per-task model tier (`fast` / `balanced` / `deep` / `peak`) and effort while the profile's `orchestration.blender` is on: task classes, how a tier becomes a model, the execution signal, the composite strategy, and effort-first escalation. Names no vendor model. |
| `agent-capability-discipline.md` · `agent-capability-discipline-matrix.md` | Per-harness agentic-capability matrix across the 20-harness cohort — MCP support, sub-agent dispatch, tool-surface restriction, agent-memory convention, output-style / custom-command / hooks / skills surfaces. |
| `tool-use-discipline.md` · `tool-use-discipline-failure-tells.md` | Ordinary tool use as a disciplined loop — independent calls batched, observe → decide → act, a verifiable exit — and the home for tool choice, tool output as data, safe retries, and environment variables and secrets. |
| `interactive-questions.md` · `interactive-questions-detail.md` · `interactive-questions-canonical-shapes.md` · `interactive-questions-sweep-matchers.md` | The structured-inquiry channel — when to ask, option annotation with the reason behind a recommendation, standard shapes, sweep matchers. |
| `goal-plan-action.md` | Agent work as goal, plan and action: a check named for every step and run before the next, run-time check points, a JSONL trace of every step (`schemas/trace.schema.json`), and retrieval planned as checked steps. |
| `recommend-next-step.md` | Every terminal surface and every interaction closes with a definitive, named next step. |
| `session-closure.md` · `session-closure-scaling.md` | Every session — ad-hoc conversational sessions included, not only plan phases — ends with a formal, verifiable close: a terminal Recommended Next Step, a done/deferred ledger that accounts for every item the request named, and a verification attestation; harness-agnostic. The path-filtered companion carries the under-/over-close scaling bound, the delta-only re-engagement mechanics, and the clause for a skill whose contract fixes the last element of its reply. |
| `performance-discipline.md` | Per-class performance budgets read from the host's configuration, with quantitative gates. |

## Conventions

- One flat `.md` file per rule; kebab-case filenames; companion files suffix the parent name with the aspect.
- Every file carries a non-empty `description` frontmatter field.
- Cross-references between rules use relative paths and are reciprocal in the `## Bindings` section.

## Operating in this folder

- **File shape.** YAML frontmatter (`name`, `description`, `pathFilter`, `alwaysApply`) → the obligations body → a closing `## Bindings` section. The frontmatter `description` field MUST be populated; `conformity/frontmatter_grep.py` reports a file where it is missing or empty.
- **Token budget.** An always-on body (`alwaysApply: true`, empty `pathFilter`) is capped at 500 words per `token-budget-discipline.md`, and the always-on set at a byte ceiling; over-budget content decomposes into a path-filtered companion rather than inflating the parent.
- **Reciprocal bindings.** Every `## Bindings` cross-reference has a matching back-pointer at the cited peer; half-edges fail the bindings-reciprocity gate.
- **Harness-neutral prose.** This folder is swept by the agnosticism and reference-token matchers. Name a harness only by its catalog slug — one entry among the registered set — never by a privileging brand phrase, and pre-set no model or effort preference.
- **Adding a rule:** author the file with the shape above, with `alwaysApply: false` and a `pathFilter` that matches only the files the rule governs (a bare `**` scopes nothing, so the `claude_code` harness loads the rule at launch like an always-on one, and a source-wide glob such as `**/*.md` loads it in nearly every session, which the path-loaded ceiling in `token-budget-discipline.md` §8 fails; a general authoring rule names the rule, command, skill and agent trees, not `**/CLAUDE.md`, `**/AGENTS.md`, `**/.github/**` or `**/docs/**`, whose reads hold their own ceilings (a lower one for `CLAUDE.md`, `AGENTS.md` and `.github/copilot-instructions.md`, a higher one for documentation pages) and load the rules that govern those files); add its row to the registry table above, name it in `apothem-rule-index.md` under the situation that calls for it, and wire it into the rule graph via its `## Bindings` section. A rule joins the always-on set only by an explicit edit to the core list and ceilings, never by default. **Splitting an over-budget always-on rule:** move depth to a `<parent>-<aspect>.md` companion, leave the `(Companion Sub-Rule Anchor)` pointer in the parent, and make both `## Bindings` blocks cite each other.
- Validate every change with `python -m apothem.conformity.gate --all .` (frontmatter, token-budget, bindings-reciprocity, agnosticism, reference-token matchers) and `python -m pytest`.

## Propagation in this repository

`propagation.md` states the host-generic obligation. In this repository its dependents and drift checks are:

- **Dependents beyond the generic list** — the harness-rendered templates and the shared disciplines section synced into them (`scripts/dev/sync_anchor_disciplines.py`), the harness registry (`src/apothem/lib/harness_registry.py`), the plugin manifests regenerated by their generator, the docs-site catalog, and the source-generated reference pages (`site/scripts/update-reference-inventory.mjs`).
- **Drift checks** — `conformity/orphan_output_grep.py` (orphan outputs: no consumer, index or provenance); `conformity/binding_reciprocity_grep.py` and `conformity/binding_reciprocity_corpus_grep.py` (half-edge bindings); `conformity/cited_path_grep.py` (cited paths that no longer exist); `.github/workflows/docs-drift.yml` with the reference-page regeneration (docs drift); the plugin-manifest generator consistency test (manifest drift); the behavior-diff regression wall under `tests/fixtures/behavior-diff/` (install-output drift).

## Bindings

- **Drives →** The rule registry tables above and the file shape every rule in this folder follows, including its closing `## Bindings` section.
- **Satisfies →** The agent-guidance locality canon in `AGENTS.md` (each folder's operating contract lives in its README).
- **Established by ↑** `AGENTS.md` (the root agent-instruction canon). `rules/agents-md-convention.md` (the per-folder README contract). `rules/bidirectional-binding.md` (the five-direction notation this folder's rules use). `rules/token-budget-discipline.md` (the always-on budget that decides parent versus companion).
- **Gated by ←** `scripts/dev/check_readme_file_coverage.py --strict` (every shipped rule is named here). The propagation manifest's `README.md` exclusion (this file never ships into a harness discovery directory, where it would load as a rule).
- **Cross-bound with ↔** `agents/README.md` + `commands/README.md` (the sibling contracts for the other convention directories).
