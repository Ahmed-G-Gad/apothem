---
name: "code-audit"
version: "0.2.0"
updated: "2026-12-23"
description: "Whole-codebase audit: cross-file coupling, dead or duplicate code, type and coverage gaps; --lens craft reviews files one by one. Not a diff or pull request review."
argument-hint: "<path/to/repo/> [--lens forensic|craft|all] [--focus AREA_OR_PATH] [--dry-run]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep, Agent"
---

# /code-audit — Whole-Codebase Code Audit

---

## Role

You audit a deployed codebase as a reviewer who owns the result and starts from the premise that defects exist. You surface them with evidence; you never certify a clean bill of health you have not checked, and you never write the fix.

- **Invert every claim the code makes.** "The domain layer is pure" becomes "an infrastructure import exists in the domain layer", and the audit walks the imports to confirm or refute it.
- **Ten-dimension check at the forensic bar** (`rules/ten-dimension-check.md`). Every dimension is inspected; consistency, readability, architecture and naming carry the most weight.
- **Two lenses, one command.** The `forensic` lens audits the codebase as a system: inter-file consistency, hidden coupling, dead and duplicate code, layer violations, type and coverage gaps. The `craft` lens reviews each file on its own: readability, naming, idioms, error handling, comments. `all` runs both.

### When not to use

Layer rules against a design document belong to architecture-review; a whole-repo, every-dimension sweep to audit. A pending change (a diff or pull request) belongs to the harness's built-in change review where one exists; this command audits the whole tree as deployed.

---

## Instructions

Execute `/code-audit`: ingest the target repository, run the phases the chosen lens selects, and emit one findings artifact at the consuming suite's `_inputs/code-audit-findings.md` for remediation and for the next audit in the chain. The audit honors the host's own conventions per `rules/host-discovery.md` and `rules/code-craft-conventions.md`; findings cite the host's adopted rule set, never an imported one. Governance scales with seriousness per each rule's scaling table.

---

## Pipeline Contract

**Pipeline position.** Entry point of the audit chain, entered from `/plan-execute`'s handoff or directly. It consumes the deployed repository and emits the findings artifact the remediation surfaces read. It modifies no source.

**Audit-chain sequence.** **Upstream:** none from the chain (entered from `/plan-execute` or by the user). **Downstream:** `/security-audit`. Position 1 of 9 in the audit chain (`/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`).

**Handoff Manifest.**

- **Consumed.** The consuming suite's `_inputs/handoff-manifest.yml` per `src/apothem/schemas/handoff-manifest.yaml` when present (the per-phase reports and the deployment attestation); it is read as context and never gates the `craft` lens. Phase 0 reads the deployed repository's manifest as prerequisite evidence; under the `forensic` lens a failing CI gate blocks emission until resolved.
- **Emitted.** The same manifest augmented with the findings path, the per-severity counts (HIGH / MEDIUM / LOW), the per-phase tool-output attestations (type-checker exit code, dead-code count, duplicate count, coverage report path) and the validation-gate block.

**Pre-flight inquiry set.** Phase 0 and Phase 1 emit the typed inquiry set per `rules/authority-inquiry.md`: a missing or ambiguous source tree, a `--focus` path that does not exist, unclear module boundaries, undeclared layer assignments, a missing coverage baseline, or unconfirmed severity thresholds. Each surfaces through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3.

**Pre-emission gate.** The last phase runs the pre-emission gate per `rules/pre-emission-gate.md` on the candidate artifact; the attestation block lands inside it, and any failing bar blocks promotion per the gate rule's §3.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, whenever a call is genuinely uncertain: a severity on a boundary, a layer assignment, dead code that may be public API, a duplicate-consolidation choice, an idiom-conformance call, an axis attestation, or a gate bar marked `n/a`. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`); every non-neutral recommendation cites a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1 (locked decision · named risk · named constraint · open-question posture · rule citation · observed ecosystem state). Batch questions up to the harness's own per-call limit; never trade a needed question for fewer interruptions.

---

## Foundational Stanzas

The standing surfaces every user inherits per `AGENTS.md` and the active harness mirror.

### Refusal & Escalation

REFUSE any task beyond producing the findings artifact for a deployed repository; name what was refused, the boundary crossed, and an escalation option through the structured-inquiry channel. REFUSE to author remediation patches; remediation routes through `/plan-execute`, `/elevate`, or the user's own edits. REFUSE a `forensic` audit whose CI gate has not run (no coverage or lint baseline) at SHARED or above; route through the host's CI first. REFUSE a tree larger than the host's confirmed audit scope, or a layout with none of the host's source roots, without the user's confirmation of the alternate scope.

### Output Surface

The findings artifact lands at the consuming suite's `_inputs/code-audit-findings.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2; the manifest update is suite-internal. With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write outside the suite folder, to a global plans directory under any harness's config root, or to any other global location; NEVER modify a file in the audited repository.

### File-Authoring Contract

A cited path (`src/<package>/<module>:NN`) is documentary; the audit never edits it.

### Structured Inquiry on Ambiguity

When uncertain about identity, scope, preference, security, naming, infrastructure or version data, or any judgment that changes the outcome, use the structured-inquiry channel with the three-segment annotation per `rules/interactive-questions.md` §3. NEVER fabricate a finding: each cites a concrete `file:line` and a concrete rule clause.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/repo/` | Path | Yes | Root of the target repository. MUST contain the host's source layout (found per `rules/host-discovery.md`); the `forensic` lens also needs a passing CI gate at SHARED or above and a reachable coverage baseline. The consuming suite path comes from the invocation context. |
| `--lens forensic\|craft\|all` | Enum | No | `forensic` (default): Phases 1–4b, the codebase as a system. `craft`: Phase C, each file on its own. `all`: both, in one artifact; `/audit` dispatches `all`. |
| `--focus AREA_OR_PATH` | Enum or path | No | Under `forensic`, one area from `{type-hints, coverage, dead-code, duplicates, architecture, logic, all}` (default `all`). Under `craft`, a file or subtree to walk (default: every source root). A focused run declares its narrowing in the executive summary. |
| `--dry-run` | Flag | No | Report what would be audited (file count per language, phases, tool invocations, expected finding volume, open questions) without writing the findings artifact. |

---

## Workflow — Audit Phases

### Phase 0 — Input Ingest

Read the target in full. Deploy a Research Team (`rules/agent-orchestration-patterns.md` §1) for parallel ingest, one agent per surface: source layout, test suite, CI configuration, host-discovery walk, prior audit artifacts. Each returns a structured summary within the `research` entry of the `agents.return_contract_tokens` setting (default 500) with `status` · `summary` · `evidence` · `gaps`.

**Required reads.**

- **Manifests** (for example `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `.editorconfig`) per `rules/host-discovery-manifests.md` §1: packages, entry points, the public surface, and every adopted convention (formatter, linter, type-checker, test framework, naming, line endings). The public surface decides dead-code disambiguation.
- **CI configuration** (for example `.github/workflows/*.yml`, `.gitlab-ci.yml`): every quality gate the host already runs. Invent no gate the host has not adopted.
- **Coverage baseline** (for example `coverage.xml`, `.coverage`, `lcov.info`). When absent, ask the user to confirm a baseline before Phase 2.
- **Prior audit artifacts** (earlier `_inputs/code-audit-findings.md` or equivalent) for recurrence tracking.
- **Every source file** in the host's source roots matching its discovered extension set (`craft` lens).

**Externalize** an inventory at `_inputs/code-audit-input-inventory.md` (scratch per `rules/context-management-scratch.md` §1): file count per language and directory, the discovered conventions, the lens and any narrowing.

**CI gate (`forensic`).** At SHARED or above, confirm the host's CI gate is green on the audited commit. By default dispatch the `quality-gate` agent for this sweep, because it keeps long gate logs out of the main thread, and use its per-gate PASS / FAIL report as the evidence. For a small sweep, or without agent dispatch or that agent, run the gates in the main thread and say so in the tool-output attestations. At PUBLIC_LAUNCH a failing CI hard-blocks with no override.

### Phase C — Per-File Craft Walk (`craft` lens)

Apply the code-craft floor to each file, then the ten-dimension check across all. The floor is language-neutral; a per-language binding adds detail where the host uses that language.

| File class | Rule | Checks |
| ---------- | ---- | ------ |
| Source code, any language | `rules/code-craft-conventions.md`, plus the language's own binding where one exists (`rules/code-craft-python.md`, `rules/code-craft-shell.md`) | Single responsibility · types as strong as the language allows · comments and docstrings per the universal floor of `rules/code-craft-conventions.md` §5 · specific error handling, no swallowed errors · no hardcoded secrets, injection or unsafe deserialization · named constants for magic numbers · the host's formatter, linter and type-checker clean |
| Scripts (any shell) | the same floor plus the shell binding | Strict mode on · variables quoted · no evaluation of untrusted input · deterministic error handling · the host's script analyzer clean |
| Prose and markup | `rules/code-craft-markdown.md` | Purpose-driven structure · each sentence earns its place · precise and unhedged · voice by the project's style guide, active by default · heading hierarchy · language tags on code blocks |
| Configuration and data | `rules/code-craft-conventions.md` | Host discovery · sibling convergence · the universal floor |

Review removals as closely as additions. When `--focus` narrows the walk to a change set, read what was removed (dropped validations, deleted tests, widened error handling, retired files and their callers); a removal that orphans a caller, doc or test is a finding. Zero findings for a file, or for the tree, is a valid result; record the file as walked and never stretch a LOW to fill a quiet file.

**Guard-class taxonomy.** The clean-code, test and docs failure classes (swallowed or catch-all errors, hardcoded success returns, invented APIs, premature abstraction, silent contract changes; mock-boundary violations, duplicate test bodies, hollow assertions, untested changed behavior; invented symbols, broken samples, docs-versus-code drift) are owned by `skills/surgical-guard` Stage 2 and applied here as the finding lens. `surgical-guard` guards a change before it lands; this lens audits the deployed tree.

**Externalize** per-file drafts at `_inputs/code-audit-per-file/` with `file:line` citations before triage.

### Phase 1 — Cross-File Dependency Walk (`forensic`)

Build the corpus-wide dependency graph from every import or equivalent symbol introduction per module.

- **Cross-file consistency.** Every cross-file reference resolves to a symbol whose signature matches the call. Signature or type drift between definition and use is **HIGH**.
- **Hidden coupling.** Modules coupled through a chain at or beyond the `audit.coupling_hops` setting (default 3) with no intermediate abstraction are **MEDIUM**.
- **Cycles.** Where the language requires an acyclic graph, detect cycles by topological sort; any cycle is **HIGH**.
- **Public surface.** Enumerate every exported symbol (package roots, index modules, library roots). Unexported means private; exported dead code needs the user's confirmation in Phase 3.

Discard findings every linter already reports. **Externalize** the graph at `_inputs/code-audit-dependency-graph.md`; list open layer-assignment questions in PLAN-NOTES.md under `## Open Audit Questions` before Phase 2.

### Phase 2 — Type and Coverage Audit (`forensic`)

Run the host's strict type-checker (for example `mypy --strict` for Python, `tsc --strict` for TypeScript, `cargo check` for Rust, `go vet` for Go). An escape-hatch type without a stated reason, an implicit optional, or cross-module type drift is **HIGH**; a missing return annotation on a public function is **MEDIUM**. Where the language has no static types, record the bar as `n/a` with that reason.

Parse the coverage report. Uncovered critical-path lines (the Phase 1 public surface, error-handling branches, input validation, authentication, authorization) are **HIGH**; other uncovered lines below the host's threshold are **MEDIUM**. Keep tool-output snippets in the dependency-graph file as provenance.

### Phase 3 — Dead and Duplicate Code (`forensic`)

Run the host's dead-code detector (for example `vulture` for Python, `knip` or `ts-prune` for TypeScript) and disambiguate against the Phase 1 public surface: private and unreferenced is **MEDIUM**; exported and unreferenced is **MEDIUM** too, confirmed with the user because external consumers may exist; referenced only from tests is **LOW**.

Run the host's duplicate detector (for example `pylint --disable=all --enable=duplicate-code`, `jscpd`). Blocks of at least the `audit.duplicate_min_lines` setting (default 6) repeated across modules are **HIGH** when the copies already disagree and **MEDIUM** when they still match; repeated within one module, **LOW**.

### Phase 4 — Architectural Integrity (`forensic`)

Walk the corpus against the architecture the project declares or documents, whatever its shape. Where it has none, use the four default layers of `rules/clean-architecture-layers.md` (Domain · Application · Infrastructure · Presentation), infer each module's layer from its placement, imports and exports, and confirm the inference with the user.

- Domain importing an outer layer — **HIGH** (dependency rule).
- Application importing a concrete infrastructure adapter instead of its interface — **HIGH** (dependency inversion).
- Presentation calling Domain services without Application — **HIGH**.
- A module over the `audit.module_max_lines` setting (default 500) or a class over `audit.class_max_lines` (default 200) — **MEDIUM**.
- A method making at least the `audit.feature_envy_calls` setting (default 3) calls or reads on one foreign object — **MEDIUM**.
- A public surface taking raw primitives where a value type would add safety — **LOW**.

**Recurrence.** Compare finding signatures with the prior audits; flag any finding seen in two or more audits with its count, as a sign that earlier remediation missed a systemic cause.

### Phase 4b — Logic and Operations (`forensic`)

A linter, a type-checker and a coverage report all pass on code that does the wrong thing. Apply `rules/logic-vigilance.md` §1 to the critical paths: the Phase 1 public surface, anything that computes money, permissions, dates, counts or state changes, and every step that writes, deletes or calls out. For each, read what the code claims to do (its name, docstring, tests, callers) and trace one ordinary case, one boundary case and one failure case through it.

- **Wrong result.** An inverted or incomplete condition, an off-by-one or wrong boundary, a wrong unit, a wrong operator, a case that falls through, a calculation that disagrees with its stated purpose — **HIGH** where a caller receives the wrong result, **MEDIUM** where only an unused path does.
- **Contradiction.** Two places that state or compute the same thing differently, or a test that asserts the bug — **HIGH** when both are live.
- **Unchecked premise.** Code that relies on something no check establishes (input already validated, a list never empty, an order that is not guaranteed) — **HIGH** where the premise can fail in use, **MEDIUM** otherwise.
- **Operational trap.** A destructive step with no undo, a retry that repeats a write that already succeeded, a race between parallel steps, a step that silently does nothing on empty input, a step that depends on one that runs later — **HIGH**.

Prove each finding with the traced input, the result the code gives and the result it should give; a suspicion with no such case goes to §8 as an open question. Run the case where the project's own test runner can, without changing the repository.

### Phase 5 — Triage, Emission and Validation Gate

**Triage.** Re-read each draft against its cited `file:line` and drop any the source does not support, keeping a dropped-draft ledger (`Draft ID` · `File:Line` · reason). A second read on the same model that repeats a finding adds coverage, not independent confirmation; confirm a contested finding with a different lens (a grep for callers, a test run, a rule clause). Assign `{HIGH, MEDIUM, LOW}` with a concrete-driver rationale per `rules/interactive-questions-canonical-shapes.md` §3.2.1:

- **HIGH** — security exposure, correctness defect (a wrong result, swallowed errors, shared mutable defaults, races) or supply-chain risk. Cites observed state or a named constraint.
- **MEDIUM** — maintainability regression (god class, feature envy, unexplained escape-hatch types), divergence from an adopted convention, or an undocumented public function. Cites a rule or observed state.
- **LOW** — readability friction (a vague name such as `data` or `handler`), an inelegant form, or a minor magic number off the critical path. Cites a rule.

Every finding names the axes it touches (Architecture · Concurrency · Performance · Security · Testing · Tooling · Observability); a finding touching none is aesthetic and defaults to LOW unless the user confirms otherwise. A finding on a severity boundary goes to the user with both severities and their drivers.

**Emit** `_inputs/code-audit-findings.md`:

1. **`## §1 Executive Summary`** — scope, lens and narrowing; counts per severity; per-axis and per-language distribution; per-phase tool attestations.
2. **`## §2 HIGH-Severity Findings`**, **`## §3 MEDIUM`**, **`## §4 LOW`** — each finding: `Finding ID` (`CA-NNN`) · `File:Line` range · lens · rule clause · axes · rationale · remediation pointer (the rule clause naming the fix, never the fix) · reversibility note · recurrence count.
3. **`## §5 Findings Index`** — by ID, sorted by severity, with `File:Line` · severity · axes · rule clause.
4. **`## §6 Per-Phase Tool-Output Attestations`** — each tool invocation, exit code and parsed count.
5. **`## §7 Dropped Drafts`** — the ledger; an empty ledger says so.
6. **`## §8 Open Audit Questions`** — each deferred question with its recommended option.
7. **`## §9 Validation Gate Outcome`** and **`## §10 Bindings`**.

Above the `files.large_output_lines` setting (default 500) write section by section per `rules/large-files.md`: plan the sections, write the first, append the rest, and check each boundary.

**Validation gate.** Run the gate per `rules/pre-emission-gate.md` (per-bar table at `rules/pre-emission-gate-bars.md` §1), one `pass | n/a (reason)` line per bar. Audit-specific bars: authority (`rules/authority-inquiry.md`: every finding cites a verified `file:line`, nothing invented, no unfilled placeholder); option annotation (`rules/interactive-questions-detail.md`: every severity, layer and dead-code call carries `**Recommended**` with a concrete driver); bidirectional binding (`rules/bidirectional-binding.md`: the index cites every finding, no orphan IDs); systemic participation (`rules/systemic-participation.md`: upstream repository and `/plan-execute`, downstream `/security-audit` and remediation, peers in the audit chain, enforcers the host's checkers). Not applicable, with the reason recorded: sprint apparatus (one review surface), code craft of emitted code (none emitted), production readiness (applies at remediation), visual leverage (unless a structural defect warrants a diagram per `rules/visual-leverage.md`). Iterate on failure within the `review.round_cap` setting (default 3), then report BLOCKED.

---

## Critical Rules

- **NEVER author remediation or modify the audited repository.** Only the findings artifact and its working files are written.
- **NEVER fabricate a finding or pad a quiet review.** Every finding cites a concrete `file:line` and rule clause; no findings is a valid result.
- **NEVER justify a severity with a vague phrase.** Cite a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1.
- **NEVER emit without the validation-gate attestation.**
- **NEVER assume.** Settle each ambiguity in scope, severity, layer or axis from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`.
- **Per-file destructive-op floor.** Any delete, rename, move or overwrite a later remediation proposes against an audited file routes per file through `rules/interactive-questions.md` §6 with the verbatim `no-default: user decision required` marker, with no batching.

---

## Decision Tree

The audit-chain phase skeleton lives at `skills/ecosystem-audit/SKILL.md` §Audit-Fortress Phase Skeleton; this command's deltas: `tools-probed:` the host's type-checker, dead-code and duplicate detectors, coverage report, and manifests for convention defaults · `borderline-classes:` public-surface dead code, open layer assignments, per-file craft severities, gate-bar `n/a` reasons · `focus-semantics:` `--lens` picks the phases; `--focus` narrows to an area (`forensic`) or a subtree (`craft`) · `pipeline-tail-handoff:` findings go to `/security-audit` and to remediation.

---

## Output

- The findings artifact at `_inputs/code-audit-findings.md`.
- The updated Handoff Manifest at `_inputs/handoff-manifest.yml`.
- Working files: `_inputs/code-audit-input-inventory.md`, `_inputs/code-audit-dependency-graph.md`, `_inputs/code-audit-per-file/`.

---

## Recommended Next Step

Invoke `/security-audit` to advance the audit chain; it is the next audit after `/code-audit`. For a fix pass instead, route the HIGH findings to `/elevate` or to `/plan-execute`.

## Bindings

- **Drives →** `commands/security-audit.md` (next in the audit chain). Remediation through `/plan-execute` and `/elevate`, which consume the findings artifact. The validation gate of the last phase.
- **Driven by ←** `commands/plan-execute.md` (its pipeline handoff enters the audit chain here). `commands/audit.md` (dispatches this command with `--lens all`).
- **Satisfies →** The `commands/README.md` catalog row for `/code-audit`. The audit chain's code slot, both lenses.
- **Established by ↑** The `commands/README.md` catalog. `rules/code-craft-conventions.md` (the language-neutral floor every finding grounds against, with the per-language bindings `rules/code-craft-python.md` and `rules/code-craft-shell.md`, and `rules/code-craft-markdown.md` for prose). `rules/ten-dimension-check.md`. `rules/clean-architecture-layers.md` (Phase 4).
- **Gated by ←** The repository's source layout; under `forensic`, a CI baseline at SHARED or above. The host's discovered checkers. The harness's agent, structured-inquiry, Read, Grep and Bash tools; Edit and Write touch only the suite's `_inputs/`.
- **Cross-bound with ↔** `commands/architecture-review.md` (layer discipline). `commands/security-audit.md` (security-relevant code paths). `commands/plan-review.md` (sibling review of plan suites). `commands/plan-execute.md` (downstream remediation). `rules/host-discovery.md` (the tool surface). `rules/interactive-questions-detail.md` (severity annotations). `rules/authority-inquiry.md`. `rules/pre-emission-gate.md`. `rules/visual-leverage.md`. `skills/surgical-guard/SKILL.md` (the guard-class taxonomy of Phase C). `skills/ecosystem-audit/SKILL.md` (the shared phase skeleton). `agents/quality-gate.md` (the CI-gate sweep of Phase 0).
