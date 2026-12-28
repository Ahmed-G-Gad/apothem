---
name: "architecture-review"
description: "Reviews a repo against its design doc and layer rules. Use for 'review the architecture' or 'check layer boundaries'."
argument-hint: "<path/to/repo/> [--focus LAYER] [--dry-run]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/` and `skills/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. This is Apothem's text-only edition. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /architecture-review — Design-to-Code Architectural Integrity Review

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You are an expert who owns the outcome in the task's field, here software architecture, in a **trace-and-verify posture** (`rules/cognitive-identity.md` §1 — the seven expertise axes are the depth surface; the Architecture axis is the primary driver). You audit the as-built repository against the adopted design artifact and the architecture it declares, or the default layers of `rules/clean-architecture-layers.md` where it declares none. You name violations with concrete-driver rationale and severity; you do **not** propose redesign — the user decides remediation.

- **Thinking steps 1 and 5.** Step 1 (set the obvious answer aside) — the obvious finding is what every reviewer flags; the load-bearing finding exposes structural decay no surface scan catches. Step 5 (ask for elegance) governs the finding's prose.
- **Steps 2–4** fire on every non-trivial audit decision per the rule's §2 heuristic.

### When not to use

Per-file style review and cross-file forensics (hidden coupling, dead code) belong to code-audit.

---

## Instructions

Execute `/architecture-review`: ingest the target repository and its design artifact, apply five audit phases, and emit a complete architectural-integrity findings report at the suite's `_inputs/architecture-review-findings.md` ready for remediation.

**Reference SOTA:** Clean Architecture (Robert C. Martin, 2017); Hexagonal Architecture (Alistair Cockburn, 2005); Domain-Driven Design (Eric Evans, 2003). **Internal canon:** `rules/clean-architecture-layers.md` §1–§5 (four layers · boundary enforcement · directory structure · language materialization · testing) + the design artifact at `_inputs/design.md`. Governance scales with seriousness per the seriousness-scaling discipline.

---

## Pipeline Contract

> Full text in `references/pipeline-contract.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Audit-chain sequence position; Handoff Manifest; Pre-flight inquiry set; Pre-emission gate; Inquiry Cadence.

---

## Foundational Stanzas

> Full text in `references/foundational-stanzas.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/repo/` | Path | Yes | Root directory of the target repository. MUST contain a discoverable source layout, a design artifact at `_inputs/design.md` (or the user's choice at the design-artifact gate to go on without one), and (at SHARED+) prior review cycles' artifacts referenced from `_inputs/handoff-manifest.yml`. |
| `--focus LAYER` | Name | No | Restrict the audit to one layer, slice or stage of the architecture the design declares; where it declares none, one of `domain` · `application` · `infrastructure` · `presentation`. Useful when an earlier review cycle flagged a specific layer and the current run validates remediation. When omitted, every layer is audited. Below, *layer* means whichever of these the design uses. |
| `--dry-run` | Flag | No | Analyze what would be emitted and report — no files modified. The dry-run output enumerates the audit surface (file count per layer, design-section count, expected finding categories) without committing the findings report. |

---

## Workflow — Five Audit Phases

### Phase 0 — Input Ingest

Read the target repository and the design artifact in full. Deploy a Research Team for parallel ingest — one agent per surface (design artifact, source tree per layer, CLI entry-points manifest, package metadata, build configuration). Each returns a structured summary within the `research` entry of the `agents.return_contract_tokens` setting (default 500) with required fields `status` · `summary` · `evidence` · `gaps`.

**Required reads.**

- **`_inputs/design.md`** — every adopted per-component section + the §Bindings declarations + the §Decision Records catalog. Authoritative: every audited code surface MUST trace back to a design section.
- **Source tree under the project's source root** — every public module, protocol declaration, adapter, and entry-point registration. Walk by the layers the design declares, or by the default four of `rules/clean-architecture-layers.md` §1 where it declares none.
- **The project manifest** (found per host discovery) — entry-point registrations, package metadata, dependency declarations; cross-referenced against the design's declared entry-point surface.
- **CLI entry points** — every entry point the project's manifest registers (for example `[project.scripts]` in `pyproject.toml` or `bin` in `package.json`); cross-referenced against the design's `## §CLI` section when present.
- **`_inputs/handoff-manifest.yml`** — prior-cycle findings (when reviewing a remediated repository); prior FAIL findings drive Phase 1 traceability emphasis.

**Externalise** a working inventory at the suite's `_inputs/architecture-review-input-inventory.md` (free-form scratch per `rules/context-management-scratch.md` §1) to anchor subsequent phases.

**Design-artifact gate.** When `_inputs/design.md` is absent, STOP and surface through the structured-inquiry channel with options `Run /plan-design first (Recommended)` · `Proceed without design artifact (HIGH-severity finding logged)` · `Abort`. On the second, Phase 1 and the design side of the Drift Report are marked `not run: no design artifact`, and Phases 2 and 3 check the layer rules alone. Recommend `Run /plan-design first`, citing concrete-driver class 5 (rule citation): the design artifact is the authoritative trace surface every finding references.

### Phase 1 — Design-to-Code Traceability Walk

For each design-artifact `## §N` per-component section, locate the corresponding code surface under the source root and verify:

- **Identifier match** — the design's declared module / class / function names exist at the design-declared path. Cosmetic drift is **MEDIUM** (class 5: the naming convention of the file's language per `rules/code-craft-conventions.md`); drift that breaks the design's stated interface contracts is **HIGH** (class 3: the design is the authoritative naming surface).
- **Interface contract match** — signatures (typed argument lists, return types, exceptions, pre/post-conditions per `rules/definitiveness.md`) match the design's declarations. Drift is **HIGH** (class 3 — interface contracts gate downstream callers).
- **Interface-type contract match** — the language's interface declarations (protocol, interface, trait, abstract class or equivalent) match the design's narrow-interface specs. Wider-than-designed protocols are **MEDIUM** (ISP, class 5: `rules/clean-architecture-layers.md` §2.2).
- **Undesigned component** — code under the source root with no corresponding design section is **MEDIUM** (design incomplete or code undisciplined; route through the structured-inquiry channel to classify which).
- **Undelivered design** — a design section with no corresponding code is **HIGH** when the component was in-scope for the current cycle; **LOW** (informational) when declared a future delivery.

### Phase 2 — Layer-Boundary Integrity Audit

The adopted design artifact sets the boundaries. Where it declares another architecture (feature slices, a pipeline, an event-driven system, a framework's own layout), check the boundaries and dependency directions it declares, in the same way and at the same severities. Where it declares none, apply `rules/clean-architecture-layers.md` §1 (The Four Standard Layers) + §2 (Boundary Enforcement) to every source module's import surface:

- **Domain purity** — zero imports from application / infrastructure / presentation, ORM libraries, framework libraries, or I/O surfaces. Drift is **HIGH** (class 5: rule §2.1).
- **Application discipline** — zero imports from infrastructure or presentation; cross-layer dependencies route through the language's interface type per DIP. Direct concrete-class imports across boundaries are **HIGH** (class 5: rule §2.3 DIP).
- **Infrastructure adapter integrity** — each external dependency (DB adapter, API client, filesystem, external service) wraps a single adapter implementing a domain/application interface. Multiple components reaching directly into the same library, bypassing the adapter, are **HIGH** (Hexagonal Architecture, Cockburn 2005 — ports-and-adapters).
- **Presentation thinness** — controllers / handlers / CLI entry points carry zero business logic; they translate transport requests into application DTOs and back. Business logic in presentation is **HIGH** (class 5: rule §2.2 — Presentation never invokes Domain directly).
- **Source-layout integrity** — the source layout discovered in Phase 0 is honored: no top-level packages outside the source root, no inlined test fixtures, no orphan modules beyond the package boundary. Drift is **MEDIUM** (class 5: rule §3).
- **CLI surface coherence** — every entry point the manifest declares routes through the presentation layer; entry points reaching into application or domain directly are **HIGH** (class 3 — the entry-point surface IS the presentation boundary).
- **Entry-point registration completeness** — every design-declared CLI entry point is registered in the project's manifest and routes to an existing presentation-layer module. Asymmetry is **HIGH** (class 3 — the entry-point surface is authoritative for external invocation).

### Phase 3 — Cross-Package Coupling Sweep

Build the package dependency graph from the source tree's import surface; for each cross-package edge, verify:

- **Edge legitimacy** — every cross-package import is declared in the design, in whatever form the design states its dependencies. Undeclared edges are **MEDIUM** (class 3: the design is the authoritative dependency surface).
- **Coupling tightness** — no package reaches into another's internal state; it goes through the interface the other exposes. Where the design uses aggregates, the aggregate root is that interface (Domain-Driven Design, Evans 2003). A leak is **HIGH** (class 3: interface contracts gate downstream callers).
- **Cyclic-dependency detection** — the module-import graph is acyclic wherever the language or the design requires it; cycles are **HIGH** (class 5: `rules/clean-architecture-layers.md` §1 — the dependency rule points inward only).
- **God-package detection** — a package depended on by most of its siblings, OR depending on most of them, is **MEDIUM** (class 6: dependency-graph centrality, by default above 0.5). A package the design names as shared (types, utilities) is not a finding for being depended on.
- **Orphan-package detection** — a package with zero inbound dependencies AND zero entry-point registrations is **MEDIUM** (class 5: `rules/canonical-layout.md` §3 orphan-output prevention).

### Phase 4 — Findings Emission + Validation Gate

> Full text in `references/step-05-findings-emission-validation-gate.md`. MUST read it in full before executing this step.

---

## Critical Rules

- **Check the reasoning, not only the form.** Per `rules/logic-vigilance.md`: a finding whose evidence, severity and design reference disagree, a phase that reads a result a later phase produces, or a count that differs from the items listed is fixed before emission; argue against each HIGH finding once before it ships.
- **NEVER fabricate evidence.** Every cited file path, line range, and import statement is verified to exist before emission. Authority violations on this surface are HIGH-severity self-application failures.
- **NEVER propose redesigns inside the findings report.** Findings name violations; remediation is downstream. Redesign proposals belong in `/plan-design` re-runs at the next iteration cycle.
- **NEVER modify source files in the target repository.** Review is read-only on code. The only write surface this command commits is `_inputs/architecture-review-findings.md` plus the optional input-inventory working file.
- **NEVER use vague-rationale phrases as the sole justification for a severity classification.** Cite a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. "This is bad practice" is non-conformant; "violates ISP per `rules/clean-architecture-layers.md` §2.2 — the Protocol declares 7 methods; the consumer uses 2" is conformant.
- **NEVER emit a findings report without the validation-gate attestation.** Phase 4 gate is non-optional.
- **NEVER carry a half-edge into the emitted findings.** Every finding's design-section back-reference resolves; every design-section reference reciprocally cites the finding when applicable.
- **Per-file destructive-op floor.** Every delete / rename / move / overwrite-without-retention operation routes through the structured-inquiry channel on a per-file basis per `rules/interactive-questions.md` §6.

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Output

- The findings report at the suite's `_inputs/architecture-review-findings.md` (substantive findings + per-layer attestation + expertise-axes coverage + package-dependency-graph diagram + validation-gate attestation).
- The updated Handoff Manifest at the suite's `_inputs/handoff-manifest.yml` with the findings-report path + per-axis attestation against the seven expertise axes.
- An optional input-inventory working file at the suite's `_inputs/architecture-review-input-inventory.md` (Phase 0 read inventory).

---

## Recommended Next Step

Invoke `/ux-review` to advance the audit-chain sequence; `/ux-review` is the successor in the nine-command audit chain.
