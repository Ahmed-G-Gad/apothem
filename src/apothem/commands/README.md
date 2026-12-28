# Commands

Slash-command definitions — flat `.md` files, each defining one `/command-name` invocable. A command file's YAML frontmatter declares the command's identity and argument surface; its body is the multi-step workflow the command runs. The commands register at the top level in six groups: the **planning pipeline** (its stage commands, `/plan-amend`, `/plan-doc` and the `/plan` orchestrator), the **research pipeline** (its stage commands and the `/research` orchestrator), the **audit / review** passes with the `/audit` orchestrator, the **cohort** commands (`test-suite`, `eval`), **deployment / elevation** (`freshify`, `release`, `elevate`), and the **user workflow** commands (`goal`, `projectify`). Each planning and research stage is an independently invocable `/plan-<stage>` / `/research-<stage>` command, and each audit pass is individually invocable.

## Plan pipeline — ten first-class `/plan-<stage>` commands

The end-to-end planning workflow — prose → spec → plan suite → review → conditional design → readiness check → execution → conformance check → documentation → closing check → status — is ten first-class commands. Each is independently invocable as `/plan-<stage>`, preserving every per-stage gate and structured-inquiry discipline, with the three-tier scalability framework (small / medium / large, via [`../lib/plan_tiers.py`](../lib/plan_tiers.py)) governing suites up to thousands of tasks. Each non-initial stage carries a `## Sequence Gate` that refuses out-of-order invocation (absent `--override`, recorded as a finding) with a definitive `Blocked: run /plan-<predecessor> first` message. `/plan-design` runs only when `/plan-review` classifies the suite as architecture-bearing; non-architecture suites proceed directly to the `/plan-verify` readiness check. `/plan-status` is orthogonal read-only at any point. `/plan-amend` amends an existing suite without destroying prior resolved decisions, re-deriving only affected downstream artifacts. `/plan-verify` checks a suite is ready to build before `/plan-execute`, and that built work matches the spec after it. `/plan-doc` brings the project documentation in line with the code and plans; it runs on any project.

Each command is a flat top-level command file, registered by the non-recursive `commands/*.md` glob like every other command:

| Command | File | Purpose |
|---------|------|---------|
| `/plan-spec` | [`plan-spec.md`](plan-spec.md) | Refine free-form prose / raw notes into a spec-grade `_spec/spec.md`. Six transformation phases under four operational disciplines; each ambiguity is settled from evidence, or asked through the structured-inquiry channel when it stays genuinely uncertain. An optional concept brief compares two or three approaches first, and the draft is promoted only after the user approves it. `--quick` writes a short project-local plan folder instead. |
| `/plan-generate` | [`plan-generate.md`](plan-generate.md) | Generate a complete Master Plan Suite from the suite's spec (`_spec/spec.md`). |
| `/plan-review` | [`plan-review.md`](plan-review.md) | Forensic audit of an existing plan suite — prose fidelity, internal consistency, quality / gap analysis — then refine through interactive Q&A. |
| `/plan-design` | [`plan-design.md`](plan-design.md) | Conditional design stage. Produces `_inputs/design.md`, and in `_outputs/design/` the prototypes, drawings, simulations and other artifacts the user agrees to, after review and before execute for architecture-bearing suites, those whose work has parts that must fit together in any field; skipped explicitly for the others. |
| `/plan-audit` | [`plan-audit.md`](plan-audit.md) | Closed-loop pipeline audit and active remediation — brings a suite to zero open findings, writes bounded reports under `_outputs/`, routes residual work to `*-maintenance`. |
| `/plan-execute` | [`plan-execute.md`](plan-execute.md) | Execute a specific phase from a Master Plan Suite with conformity checking and quality gates. |
| `/plan-status` | [`plan-status.md`](plan-status.md) | Read-only plan-suite progress report — status against task / phase / artifact dimensions, no modification. |
| `/plan-amend` | [`plan-amend.md`](plan-amend.md) | Amend / extend / refine / revert / weave an existing plan suite, or sort feedback on any stage's result (`feedback`), without destroying prior resolved decisions; re-derives only affected downstream artifacts and recommends the affected downstream stage (`/plan-review`). |
| `/plan-verify` | [`plan-verify.md`](plan-verify.md) | Readiness, conformance and closing check — before `/plan-execute`, can every task be built from the suite alone; after it, does the built work match the spec; after `/plan-doc`, do the build, spec and documentation agree, and does the result serve the need. Agrees each change with the user and writes one verdict file per mode under `_outputs/verify/`: `readiness.md` (`READY`, `DIVERGES` or `BLOCKED`), which `/plan-execute` reads, `conformance.md` (`CONFORMS`, `DIVERGES` or `BLOCKED`), which `/plan-doc` reads, and `closing.md`, the final gate. |
| `/plan-doc` | [`plan-doc.md`](plan-doc.md) | Write or sync a project's documentation from its code, tests and plans — one home per fact, every documented fact checked, and a surface-to-page map at `.apothem/docs/coverage.md`. `--check` reports without editing. |
| `/plan` | [`plan.md`](plan.md) | The plan pipeline wrapped as a single dynamic multi-agent workflow (not itself a stage) — carries a planning mission from raw prose to a ready plan and, through the `/plan-execute` runs the user starts, to checked phases by dispatching the first-class stages (`plan-spec → plan-generate → plan-review → plan-design` conditional `→ plan-verify → plan-execute → plan-verify → plan-doc → plan-verify`) as workflow phases under named Handoff-Manifest return contracts, routing each stage hand-off through a refute-by-default verification pass, and emitting a deterministic result with a single recommended next move. Stage logic stays first-class in `plan-*.md`; chaining + dispatch are opt-in via `--autonomous`, halting at each stage boundary by default. |

The top-level `command_skills` propagation registers every planning-pipeline command (the ten `plan-*` commands, including `/plan-amend`, `/plan-verify` and `/plan-doc`, and the `/plan` wrapped-workflow orchestrator) and the audit / review commands alike by the non-recursive `commands/*.md` glob.

## Research pipeline — thirteen first-class `/research-<stage>` commands

The end-to-end research workflow — idea → question → theory → sources → synthesis → proposal → study design → experiment → analysis → paper → peer review → publish → disseminate — is thirteen first-class commands, one per stage, mirroring the plan pipeline. Each is independently invocable as `/research-<stage>`, with a `## Sequence Gate` that refuses out-of-order invocation (absent `--override`, recorded as a finding) with a definitive `Blocked: run /research-<predecessor> first` message, and a Handoff Manifest chaining each stage to the next. The pipeline operates under ten rigor mandates (authoritative sources · reproducibility · falsifiability · citation integrity · preregistration · ethics / conflicts · evidence strength · open-science / FAIR · reporting-guideline conformance · theoretical grounding / impact) and resolves the [`research-suite`](../skills/research-suite/) knowledge surface by path.

| Command | File | Purpose |
|---------|------|---------|
| `/research-ideate` | [`research-ideate.md`](research-ideate.md) | Zero-ideation entry — formulate the problem space from a domain seed, generate and rank candidate research questions, and frame the opportunity the spec stage consumes. |
| `/research-spec` | [`research-spec.md`](research-spec.md) | Frame a candidate question into a spec-grade research spec — falsifiable hypotheses, scope, inclusion / exclusion criteria, success metrics. `--quick` writes a lightweight project-local research brief. |
| `/research-theory` | [`research-theory.md`](research-theory.md) | Build the foundational conceptual framework and theory-of-change — name the constructs, their relationships, and the mechanism the study tests. |
| `/research-sources` | [`research-sources.md`](research-sources.md) | Systematic source collection — decompose into sub-queries, parallel discovery via `research-scout` under the shared source-discovery procedure (the one `/research --depth light` runs alone), dedup, rank by authority / recency / relevance, screen against inclusion criteria, extract per source. |
| `/research-synthesis` | [`research-synthesis.md`](research-synthesis.md) | State-of-the-art map + literature matrix + explicit gap statement; every load-bearing claim adversarially verified by `fact-checker`; combining given documents uses `knowledge-wiki --mode synthesize`. |
| `/research-proposal` | [`research-proposal.md`](research-proposal.md) | Objectives / aims, feasibility assessment, impact pathway, and the preregistration plan — the fundable proposal the study design operationalizes. |
| `/research-design` | [`research-design.md`](research-design.md) | Operationalize hypotheses into testable predictions; design variables / controls / sample / instruments / power analysis / threats-to-validity; freeze the analysis plan as a preregistration. |
| `/research-experiment` | [`research-experiment.md`](research-experiment.md) | Run the designed study and capture raw data with full provenance + a reproducibility manifest (environment, seed, protocol, version pins). |
| `/research-analysis` | [`research-analysis.md`](research-analysis.md) | Analyze per the preregistered plan — results in the form the field and reporting guideline ask for, with their uncertainty, robustness / sensitivity checks, disclosed deviations, figures / tables. |
| `/research-paper` | [`research-paper.md`](research-paper.md) | Assemble a top-tier paper draft (abstract → conclusion + references) from synthesis + design + analysis; every citation verified to resolve to a real source. |
| `/research-review` | [`research-review.md`](research-review.md) | Peer-review-grade adversarial critique — reviewer scorecard (novelty / rigor / reproducibility / clarity / ethics) + a severity-triaged required-revision list; `--paper` reviews a supplied PDF or text outside any suite, with a venue profile, reviewer roles, equation / ablation / baseline checks and a decision mapped to a recommendation scale. |
| `/research-publish` | [`research-publish.md`](research-publish.md) | Venue-formatted submission package — supplementary materials, data / code-availability statement, cover letter, ethics / COI declarations, preprint / DOI plan, submission checklist. |
| `/research-disseminate` | [`research-disseminate.md`](research-disseminate.md) | Post-acceptance dissemination, impact, and archival — plain-language summary, channel plan, FAIR data / code deposit, persistent-identifier registration, and the impact-tracking record. |
| `/research` | [`research.md`](research.md) | The research pipeline wrapped as a single dynamic multi-agent workflow (not itself a stage) — drives a research mission from a raw idea to a disseminated, peer-reviewed paper by dispatching the stages as workflow phases under named Handoff-Manifest return contracts, routing each hand-off through a refute-by-default verification pass. Chaining is opt-in via `--autonomous`, halting at each stage boundary by default. `--depth light\|full\|extended` sets how far a run goes (default `full`): `light` runs the source-discovery procedure alone and returns a cited report, `full` runs the stage chain, `extended` runs it with more discovery and verification. |

## Audit / review passes

User-driven review passes against a deployed repository. Each walks a defined surface and emits a severity-triaged (HIGH / MEDIUM / LOW) findings artifact under the consuming suite's `_inputs/` directory with concrete-driver rationale per finding. The [`/audit`](audit.md) **orchestrator** runs all of them as one parallel sweep — the audit analogue of `/plan` and `/research` — fanning the dimensions out under named findings return contracts, verifying each finding refute-by-default, and synthesizing one deduplicated, severity-triaged report. `/audit` is report-only (remediation routes to `/elevate` or the owning surface); each pass below is also individually invocable. The passes form one chain, entered at `/code-audit` and ending at `/threat-model-audit`, whose terminal step recommends `/release check`.

| Command | Surface audited |
|---------|-----------------|
| [`code-audit.md`](code-audit.md) | Whole-codebase code audit. `--lens forensic` (default): hidden coupling, layer-boundary violations, type accuracy, coverage gaps, dead code, duplicates. `--lens craft`: per-file readability, naming, idioms, error handling and comments against the code-craft rules and the ten quality dimensions. `--lens all`: both. |
| [`architecture-review.md`](architecture-review.md) | Architectural-integrity review against the architecture `_inputs/design.md` declares, or the default layers where it declares none, with a design-to-code drift report. |
| [`docs-review.md`](docs-review.md) | Documentation review against the Markdown code-craft and ten-dimension rules — prose clarity, link integrity, citation completeness, public-API coverage. |
| [`security-audit.md`](security-audit.md) | Security posture audit against OWASP ASVS, OWASP Top 10, and CWE Top 25 — secrets, injection surfaces, deserialization, path-traversal, dependency CVEs. |
| [`dependency-audit.md`](dependency-audit.md) | Per-dependency audit — license compatibility, CVE status, deprecation, pinned-vs-range posture, transitive depth. |
| [`supply-chain-audit.md`](supply-chain-audit.md) | Supply-chain audit against SLSA + Sigstore + SBOM standards — provenance, signing, SBOM completeness, action pinning. |
| [`threat-model-audit.md`](threat-model-audit.md) | Threat-modeling audit against STRIDE + PASTA — trust boundaries, threat actors, mitigation posture, residual risk. |
| [`a11y-audit.md`](a11y-audit.md) | Accessibility audit against WCAG 2.2 AA — semantic HTML, ARIA, keyboard-navigability, contrast, alt-text. |
| [`ux-review.md`](ux-review.md) | Developer-experience review — CLI ergonomics, installation flow, documentation discoverability — against clig.dev, the NN/g heuristics, and GNU coreutils conventions. |

## Cohort commands

User-driven workflow commands, each orchestrating a multi-step engagement across its own skill / agent cohort. Output lands at the consuming suite's `_inputs/` directory with concrete-driver rationale per finding.

| Command | Cohort | Purpose |
|---------|--------|---------|
| [`test-suite.md`](test-suite.md) | developer | Behavior-first test authoring and execution — discover the host's test framework, author behavior-shaped tests, run them, triage failures, and report coverage gaps against critical paths. |
| [`eval.md`](eval.md) | ai-engineering | Run a model-agnostic language-model evaluation campaign — define dataset and scorer, score every output, aggregate metrics with a per-category breakdown, and surface regressions against the prior baseline. |

## Deployment / elevation

Repository-wide freshening, release, and SOTA-elevation commands. Each routes
every destructive step through the structured-inquiry confirmation channel with
in-place freshening as the default.

| Command | Purpose |
|---------|---------|
| [`freshify.md`](freshify.md) | Host- and forge-agnostic freshening core — purges caches and stale artifacts, removes legacy narrative and back-references, normalizes file and folder naming, enforces a current-version-only facade, and drives the host's discovered gates to green. `/release first` builds on it. |
| [`release.md`](release.md) | Forge-neutral release command, the forge found by discovery. `check`: the pre-release gate (quality matrix, dependency risk, supply chain, visibility surfaces, changelog and version-to-tag consistency) with one READY / BLOCKED verdict. `first`: one clean first release (a single `release: <repo-name> v<first-version>` commit at the `release.first_version` setting (default `0.1.0`), green automation, a first-version changelog, every leftover trace inventoried and each removal confirmed). `next`: merge ready changes, close resolved issues, derive the SemVer bump, roll the changelog, publish a signed tag and notes; merge and publish are confirmed. |
| [`elevate.md`](elevate.md) | Multi-agent, zero-trust, open-loop whole-repository elevation — a multi-pass undertaking that detects the technically-auditable nuances by dispatching the report-only `/audit` sweep (never re-deriving it), runs its own critique over the dimensions no audit covers, stops at each nuance folder by folder, file by file and line by line, remediates through the dimension-native skills (deletions confirmed), propagates every change across the reference graph, and closes through `/freshify`. `--scope security\|hardening` runs the closed detect → verify → remediate → re-audit loop to the `/release check` gate. |

## User workflow

General-purpose commands that carry a whole mission end to end. Each emits deterministic output closing on a single recommended next move; multi-agent dispatch and multi-step autonomy are opt-in and confirmation-gated, never default-on. The orchestration patterns for any other multi-agent mission (single agent first, waves, a refute-by-default verify panel, verifier and disclosure ledgers) live in [`../rules/agent-orchestration-patterns.md`](../rules/agent-orchestration-patterns.md).

| Command | Purpose |
|---------|---------|
| [`goal.md`](goal.md) | Drive a long task from one spec file to a verified finish — echo a checklist into the transcript, hand the user a short goal contract to arm, keep state in `.apothem/goals/<slug>/state.md`, and close on a PASS / BLOCKED table with evidence per item. User-invoked only. |
| [`projectify.md`](projectify.md) | Move knowledge between a chat-app Project and your tools: `import` turns an exported Project's instructions and files into skills, agents, prompt files and knowledge files; `export` turns a repository's knowledge into a Project's description, instructions and knowledge files within the `document.projectify_budget_ratio` share of the platform's context window. |

## Frontmatter contract

Command frontmatter is validated against [`../schemas/command.schema.json`](../schemas/command.schema.json). Observed fields:

- `name` — command identifier; the slash command is `/<name>`.
- `version` / `updated` — semantic version and ISO-8601 revision date.
- `description` — statement of what the command does, 250 characters or fewer. CI fails a longer one (`scripts/dev/validate_ecosystem.py`). `command.schema.json` also enforces the 1,024-character [Agent Skills](https://agentskills.io/specification) limit, because several harnesses install each command as a skill.
- `argument-hint` — the command's argument / flag surface, shown in invocation help.
- `disable-model-invocation` — when `true`, the command is user-invoked only and is never auto-invoked by the model.
- `portability` — the command's portability class across harnesses (e.g. `universal`).
- `allowed-tools` — the tools a harness may run without asking while the command is active. Read-only by default (`Read, Glob, Grep`); a side-effecting tool appears only as a scoped rule such as `Bash(git log *)`. The schema rejects `*` and bare `Bash`, `PowerShell`, `Write`, `Edit`, `NotebookEdit`, and `WebFetch`.

The body after the frontmatter is the command's workflow specification: ordered steps, gates, structured-inquiry invocation points, and output contract.

## Model invocation

`disable-model-invocation: true` makes a command user-invoked only: the model never runs it on its own. With `false`, the model may run the command when a request matches its description. This table records every command's current setting; `tests/unit/test_command_invocation_table.py` checks it against the command files, so a change to a command's flag updates its row in the same change-set.

The default is `false`. A command that reads, audits, plans or drafts is model-invocable, and its description leads with the use case and the request shapes it serves, so the model can match a request to it. A command stays `true` when running it changes state outside the working tree or depends on the user choosing the moment. The manual list is:

- Deployment and release: `/freshify`, `/release`.
- Whole-repository or whole-mission orchestration: `/elevate`, `/goal`.
- Stages that execute or publish: `/plan-execute`, `/research-experiment`, `/research-publish`.

The `/plan`, `/research` and `/audit` orchestrators are model-invocable: they halt at each stage boundary by default, so a model-started run still returns control to the user. Skills that follow the same rule are listed in [`../skills/README.md`](../skills/README.md).

| Command | `disable-model-invocation` | Section |
| --- | --- | --- |
| `/plan` | `false` | Plan pipeline (orchestrator) |
| `/plan-spec` | `false` | Plan pipeline |
| `/plan-generate` | `false` | Plan pipeline |
| `/plan-review` | `false` | Plan pipeline |
| `/plan-design` | `false` | Plan pipeline |
| `/plan-audit` | `false` | Plan pipeline |
| `/plan-execute` | `true` | Plan pipeline |
| `/plan-status` | `false` | Plan pipeline |
| `/plan-amend` | `false` | Plan pipeline |
| `/plan-verify` | `false` | Plan pipeline |
| `/plan-doc` | `false` | Plan pipeline |
| `/goal` | `true` | User workflow |
| `/research` | `false` | Research pipeline (orchestrator) |
| `/research-ideate` | `false` | Research pipeline, stage 1 |
| `/research-spec` | `false` | Research pipeline, stage 2 |
| `/research-theory` | `false` | Research pipeline, stage 3 |
| `/research-sources` | `false` | Research pipeline, stage 4 |
| `/research-synthesis` | `false` | Research pipeline, stage 5 |
| `/research-proposal` | `false` | Research pipeline, stage 6 |
| `/research-design` | `false` | Research pipeline, stage 7 |
| `/research-experiment` | `true` | Research pipeline, stage 8 |
| `/research-analysis` | `false` | Research pipeline, stage 9 |
| `/research-paper` | `false` | Research pipeline, stage 10 |
| `/research-review` | `false` | Research pipeline, stage 11 |
| `/research-publish` | `true` | Research pipeline, stage 12 |
| `/research-disseminate` | `false` | Research pipeline, stage 13 |
| `/audit` | `false` | Audit / review passes (orchestrator) |
| `/code-audit` | `false` | Audit / review passes |
| `/architecture-review` | `false` | Audit / review passes |
| `/docs-review` | `false` | Audit / review passes |
| `/security-audit` | `false` | Audit / review passes |
| `/dependency-audit` | `false` | Audit / review passes |
| `/supply-chain-audit` | `false` | Audit / review passes |
| `/threat-model-audit` | `false` | Audit / review passes |
| `/a11y-audit` | `false` | Audit / review passes |
| `/ux-review` | `false` | Audit / review passes |
| `/eval` | `false` | Cohort commands |
| `/test-suite` | `false` | Cohort commands |
| `/elevate` | `true` | Deployment / elevation |
| `/freshify` | `true` | Deployment / elevation |
| `/release` | `true` | Deployment / elevation |
| `/projectify` | `false` | User workflow |

## Conventions

- One flat `.md` file per command; filename stem equals the `name` field and the slash-command name.
- Plan-pipeline commands are also surfaced as skills; the `/plan-<stage>` command family resolves the plan-suite template under [`../skills/plan-suite/`](../skills/plan-suite/) by path.
- Harness installation of custom slash commands is controlled by each adapter's `capabilities.yml` `custom_command_support` value. `yes` means the adapter propagates this cohort to a native command directory; `no` means the surface is unsupported; `discovery-pending` means the adapter must not assume native support until its pin is refreshed.
- Planning-technique discipline applied during these workflows is specified in `../rules/planning-techniques.md`.

## Operating in this folder

- **This folder is swept by the agnosticism matcher.** Command definitions stay harness-neutral: name no harness, model, or tool as privileged, and **do not pre-set an effort or model preference** in frontmatter or body. Native-support routing is a per-adapter `capabilities.yml` concern, not a per-command claim.
- Command files carry determinism and recommend-next-step gates: a definitive forward-move block closes a workflow's terminal surface, and directive prose stays hedging-free.
- **Adding a command:** author a flat `commands/<name>.md` file (stem = `name` = slash name) with schema-valid frontmatter and a workflow body. The discovery glob is non-recursive, so a command must sit at the top level (not nested in a subdirectory) to register. Surface ambiguity the evidence does not settle through the structured-inquiry channel or a `TODO(clarify)` marker — never invented.
- **One name, one kind.** A command never shares its name with a skill ([ADR 0007](https://apothem.ahmedgad.com/docs/adr/0007-skill-command-pillars/)); `tests/unit/test_pillars.py` fails on a shared name. Should one ever be allowed, an install that converts commands into skills inside the directory it also installs `skills/` into leaves the command out and the skill holds the name, and `tests/unit/test_skill_command_collisions.py` holds both files to one description and one installed body.
- **Skill-emission split contract.** One harness's skill emission and its plugin write each command as a slim `SKILL.md` plus `references/` files (`../lib/claude_skill_split.py`); the files in this folder are never split or edited for it. The H2 title up to its first ` — `, ` – `, ` (` or `:` is the section's *kind*, and the kind decides the section's fate:
  - `Bindings` is dropped.
  - `Pipeline Contract`, `Foundational Stanzas`, `Decision Tree`, `Example` / `Examples`, `Mode`, `Cross-Dimension Critique Axes`, `Per-Nuance Stop Inventory` and `Remediation Action Vocabulary` move to a reference file behind a pointer, whatever their size. Keep their prose descriptive: a pointer is read on a trigger, so an obligation that MUST hold at every step belongs in an inline section.
  - `Output`, `Mandates`, `Critical Rules` and `Instructions` move only while the file is over budget, in that order.
  - `Role`, `Inputs`, `Sequence Gate`, `Workflow`, `Recommended Next Step`, `Failure Modes`, `Verification Recipe` and the other classified kinds stay inline.
  - A **new H2 kind MUST be classified** in the splitter (`DROP_KINDS`, `ALWAYS_MOVE`, `LAST_RESORT` or `KEEP_KINDS`); `tests/unit/test_claude_skill_split.py` fails on an unclassified kind. An unclassified kind stays inline.
  - The Workflow's H3 steps (or, without H3 steps, its top-level numbered bold items) are the units that move, largest first, when `SKILL.md` is still over the budget; steps under 600 bytes stay inline. A command MUST NOT hold more than one `## Workflow` section with steps; the splitter refuses it, because step files are keyed by one Workflow's step order.
  - A command MUST NOT contain a line that matches the pointer grammar (a block quote opening `> Full text in` and naming a `references/` file, or a numbered bold item followed by `Full text in` and a `references/` file), and every code fence MUST be closed; the splitter refuses both.
  - **Budget.** The emitted `SKILL.md`, with the install's reference-path note, is capped at 17,000 bytes (about 5,000 tokens, the post-compaction allowance per invoked skill); the split targets 15,800 bytes and keeps 1,200 for the note. `python scripts/dev/measure_claude_skills.py --check` reports every command's headroom and fails when one is over budget.
- A documented public command surface change updates its `site/content/docs/` page in the same change-set.
- Validate with `python -m apothem.conformity.gate --all .` (name+description floor, determinism, recommend-next-step) and `python -m pytest`.

## Bindings

- **Drives →** The command catalog above and the flat-file shape every slash command in this folder follows.
- **Satisfies →** The agent-guidance locality canon in `AGENTS.md` (each folder's operating contract lives in its README). The registry entry each command's own Bindings cite as its catalog row.
- **Established by ↑** `AGENTS.md` (the root agent-instruction canon). `rules/agents-md-convention.md` (the per-folder README contract). `rules/dynamism.md` + `rules/recommend-next-step.md` (the output-structure and forward-move gates every command carries).
- **Gated by ←** `scripts/dev/check_readme_file_coverage.py --strict` (every shipped command is named here). The propagation manifest's `README.md` exclusion (this file never ships into a harness discovery directory, where it would register as a command).
- **Cross-bound with ↔** `agents/README.md` + `rules/README.md` (the sibling contracts for the other convention directories).
