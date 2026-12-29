---
name: "code-audit"
description: "Whole-codebase audit: cross-file coupling, dead or duplicate code, type and coverage gaps; --lens craft reviews files one by one. Not a diff or pull request review."
argument-hint: "<path/to/repo/> [--lens forensic|craft|all] [--focus AREA_OR_PATH] [--dry-run]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, Agent"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /code-audit — Whole-Codebase Code Audit

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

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

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Audit-chain sequence; Handoff Manifest; Pre-flight inquiry set; Pre-emission gate; Inquiry Cadence.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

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

> Full text in `references/step-02-per-file-craft-walk-craft-lens-and-1-more.md`. MUST read it in full before executing this step.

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

> Full text in `references/step-02-per-file-craft-walk-craft-lens-and-1-more.md`. MUST read it in full before executing this step.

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

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Output

- The findings artifact at `_inputs/code-audit-findings.md`.
- The updated Handoff Manifest at `_inputs/handoff-manifest.yml`.
- Working files: `_inputs/code-audit-input-inventory.md`, `_inputs/code-audit-dependency-graph.md`, `_inputs/code-audit-per-file/`.

---

## Recommended Next Step

Invoke `/security-audit` to advance the audit chain; it is the next audit after `/code-audit`. For a fix pass instead, route the HIGH findings to `/elevate` or to `/plan-execute`.
