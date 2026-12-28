---
name: "plan-design"
description: "Writes the design for a reviewed plan in any field: its parts, what each promises the others, diagrams, and any prototypes, drawings or simulations. Use for 'design the architecture'."
argument-hint: "[path/to/plan-suite/ | brief or notes file] [--artifacts propose|none|LIST] [--refine-existing] [--dry-run] [--override]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /plan-design — Produce the Architectural-Design Artifact

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You are an expert who owns the outcome in the task's field (`rules/cognitive-identity.md` §1), working as the senior designer of that field: a software architect for a system, a methodologist for a study, a developmental editor for a manuscript, a curriculum designer for a course, a producer for an event. This command's output — the architectural-design artifact — carries seven-expertise-axes coverage as a binding output property: every emitted design surface attests against the seven expertise axes at `rules/cognitive-identity.md` §1 (Architecture · Concurrency · Performance · Security · Testing · Tooling · Observability), each read in the terms of the field (the Phase 1 table). Apply the five thinking steps during decomposition; step 1 (set the obvious answer aside) and step 5 (ask for elegance) are non-negotiable; steps 2–4 fire on every non-trivial decision per the rule's §2 non-trivial heuristic.

### When not to use

A suite whose work has no parts that must fit together skips this stage and goes from `/plan-review` straight to the `/plan-verify` readiness check.

---

## Instructions

Execute `/plan-design`. Ingest the reviewed plan suite, apply six transformation phases, and emit a complete architectural-design artifact at the consuming suite's `_inputs/design.md` ready for `/plan-execute` consumption. Given a concept brief or a notes file instead of a suite, run in draft mode (see the Sequence Gate): turn the brief or notes into a design document before any spec exists.

**Reference Template:** `skills/plan-suite/master-template.md` (fixed path). **Requires template v0.1.0+.** Governance scales with seriousness per each rule's scaling table. Creative architecture (cognitive identity rule, CM-21) is active throughout.

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position — conditional mid-chain; Stage files; Handoff Manifest; Pre-flight inquiry set; Pre-emission gate; Applicability gate; Inquiry Cadence.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Sequence Gate

**Suite resolution (runs first).** When `path/to/plan-suite/` is omitted, resolve the suite per `skills/plan-suite/suite-resolution.md` (the most recently modified suite that is neither a quick plan nor a research suite) before the scorecard check below. When there is none, emit that file's no-suite line and stop.

`/plan-design` is the conditional stage after `/plan-review`; it MUST NOT run out of order. Before Phase 0, verify the predecessor preconditions on disk:

- A reviewed suite — Review Scorecards recorded in PLAN-NOTES.md under `## Review Scorecards`.
- The suite is classified architecture-bearing per the applicability gate; `/plan-design` runs only for architecture-bearing suites.

When the Review Scorecards are absent, the stage REFUSES to run and emits the single definitive line `Blocked: run /plan-review first` — `/plan-review` is the predecessor that records the scorecards this command consumes. The conditional-design semantics are preserved: a non-architecture-bearing suite does not run `/plan-design` at all — it skips this stage and proceeds directly from `/plan-review` to the `/plan-verify` readiness check. The skip is a positive classification handled by the applicability gate, not a sequence-gate block.

**Draft mode (brief or notes).** When the argument is a file rather than a suite folder (a concept brief such as `{suite}/_inputs/concept-brief.md` from `templates/concept-brief.md`, or the user's own notes), the scorecard check does not apply. The stage reads that file as its only authority, writes the design to the `_inputs/design.md` of the suite the file belongs to, or of a new suite folder named `<YYYY-MM-DD>-<slug>` under `<project-root>/.apothem/plans/` when it belongs to none (the file is copied into that suite's `_inputs/`), traces every design element to a line of the brief or notes instead of a spec line, and marks the design `status: draft`. Phases 0 to 5 run with the suite-only reads skipped. The next step is `/plan-spec`, which reads the brief and the draft design; the design is re-run against the spec once `/plan-review` has run.

An explicit `--override` flag bypasses the predecessor-precondition check. The run MUST then record the bypass in `PLAN-NOTES.md` and the suite's findings, with the reason and the missing precondition.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/plan-suite/` | Path | No | Root directory of the plan suite; omit to use the most recently modified suite under `<project-root>/.apothem/plans/`, skipping quick plans (see the Sequence Gate's suite resolution). MUST contain PREAMBLE.md, MASTER-PLAN.md, PROGRESS.md, PLAN-NOTES.md, `_spec/spec.md`, `phases/`. Review Scorecards in PLAN-NOTES.md are required too (see the Sequence Gate). |
| `--artifacts propose\|none\|LIST` | Flag + value | No | What to make beside the written design ([Design Artifacts](#design-artifacts)). `propose` (default) lists the artifacts that would settle an open design question and makes only those the user agrees to; it asks nothing when no question needs one. `none` makes none. A comma-separated LIST in the user's own words (`floor plan, evacuation simulation`) is agreement to make those. |
| `--refine-existing` | Flag | No | When the suite's `_inputs/design.md` exists, treat the existing artifact as the starting point and apply iterative refinement; otherwise the run starts fresh and emits the artifact ex nihilo. Useful when an architectural amendment surfaces after initial design ratification. |
| `--dry-run` | Flag | No | Analyze what would be emitted and report — no files modified. The dry-run output enumerates the seven-expertise-axes coverage, the inferred component count, the diagram count, the design artifacts it would propose, and the open-question count without committing the artifact. |
| `--override` | Flag | No | Bypass the Sequence Gate; the bypass is recorded as a finding with its rationale and the missing precondition (see the Sequence Gate). |

---

## Workflow — Six Transformation Phases

### Phase 0 — Input Ingest

Read the plan suite in full. Deploy a Research Team (CM-25A) for parallel ingest — one agent per surface (spec, MASTER-PLAN, PROGRESS, PLAN-NOTES, every PHASE.md declaring architectural outputs). Each agent returns a structured summary, the `research` entry of the `agents.return_contract_tokens` setting, default 500, per agent (CM-25C), required fields (`status`, `summary`, `evidence`, `gaps`).

**Required reads.**

- The suite's `_spec/spec.md` — every ratified D-decision frontmatter row + the body's architectural narrative. The spec is authoritative; the design artifact MUST trace every architectural surface back to a spec line.
- The suite's `MASTER-PLAN.md` — phase index + dependency graph + ratified decisions + risk register. Architectural decisions consume the dependency graph.
- The suite's `PROGRESS.md` — Resumption Contract + Phase Output Registry. Inputs downstream phases consume drive the component-boundary placement.
- The suite's `PLAN-NOTES.md` — Review Scorecards + Resolved Decisions + Q&A audit. Review Scorecards MUST exist (Sequence Gate); at SHARED+, FAIL scorecards block.
- Every `phases/NN-topic/PHASE.md` whose §4 Outputs declares a structural artifact (for example a source-layout decomposition, schema, interface contract, build configuration or deployment target; a chapter outline; a study protocol; a session plan; a floor plan or schedule).
- The suite's `_inputs/discipline-profile.md`: the field, its standards and its reviewer.

**Externalize the input inventory.** Author a working inventory at the suite's `_inputs/design-input-inventory.md` (free-form `{kebab-case-topic}.md` per the scratch convention at `rules/context-management-scratch.md` §1). The inventory's freshness anchors the subsequent phases.

**Review Gate.** At SHARED+: verify every Review Scorecard reads PASS. At PUBLIC_LAUNCH: a FAIL scorecard hard-blocks with no override. Surface gate failures via the structured-inquiry channel per `rules/interactive-questions.md` §1 with the three-segment annotation.

### Phase 1 — Architectural Decomposition Pass

> Full text in `references/step-02-architectural-decomposition-pass-and-2-more.md`. MUST read it in full before executing this step.

### Phase 2 — Component-Interface Design

> Full text in `references/step-02-architectural-decomposition-pass-and-2-more.md`. MUST read it in full before executing this step.

### Phase 3 — Cross-Component Binding Ratification

Apply `rules/bidirectional-binding.md` five-direction notation to every component pair: `Drives →` (downstream) / `Driven by ←` (upstream) / `Satisfies →` (criterion) / `Established by ↑` (anchor) / `Cross-bound with ↔` (sibling). Verify reciprocity — no half-edges. Every forward declaration carries its reciprocal at the cited target; half-edges are structural failures per the binding rule §2.

**Bidirectional Binding Matrix.** When the design carries ≥5 components AND at least one component binds to ≥3 peers, author the square matrix per §4 of the binding rule. The matrix's reciprocity invariant is mechanical: when row R column C carries `→`, row C column R MUST carry `←`; when row R column C carries `↔`, row C column R MUST also carry `↔`. The diagonal is `—`.

**Phase-execution threading.** Where the design surfaces ordered execution (an installation pipeline, a migration sequence, a release process), the order is named, numbered, anchor-bearing, and fully cited at both ends per `rules/bidirectional-binding.md` §3.

### Phase 4 — Design-Artifact Emission

> Full text in `references/step-05-design-artifact-emission.md`. MUST read it in full before executing this step.

### Phase 5 — Design Validation Gate

> Full text in `references/step-02-architectural-decomposition-pass-and-2-more.md`. MUST read it in full before executing this step.

---

## Critical Rules

- **NEVER assume.** Settle every architectural ambiguity from evidence and record the decision, or, when it stays genuinely uncertain and changes the design, invoke the structured-inquiry channel per the standard channel (`rules/interactive-questions.md` §1).
- **NEVER fabricate authoritative data.** Identity, scope, security, naming-of-public-surfaces route through `rules/authority-inquiry.md`.
- **NEVER emit a design without the validation-gate attestation.** Phase 5 is non-optional; gate failure blocks promotion.
- **NEVER carry a half-edge into the emitted artifact.** Every binding declared in one direction has its reciprocal at the other end per `rules/bidirectional-binding.md` §2.
- **NEVER use vague-rationale phrases as the sole justification for a non-neutral recommendation.** Cite a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1.
- **Per-file destructive-op floor.** Every delete / rename / move / overwrite-without-retention operation routes through the structured-inquiry channel on a per-file basis per `rules/interactive-questions.md` §6 — one invocation per file, no `multiSelect` batching, every option's `default-pointer:` carrying the verbatim `no-default: user decision required` marker.

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Output

- The design artifact at the suite's `_inputs/design.md` (substantive prose + diagrams + decision records + Bidirectional Binding Matrix + validation-gate attestation) when the applicability gate classifies the suite as architecture-bearing.
- The updated Manifest at the suite's `_inputs/handoff-manifest.yml` with the design-artifact path + design-gate attestation block + per-axis attestation against the seven expertise axes; for non-architecture-bearing suites, the manifest records that design was not applicable and `/plan-verify` (readiness) is the next consumer.
- The agreed design artifacts, with their editable sources and `index.md`, in the suite's `_outputs/design/`, when any were made.
- An optional decomposition working file at the suite's `_inputs/design-decomposition.md` (per-axis enumeration produced at Phase 1).
- An optional input-inventory working file at the suite's `_inputs/design-input-inventory.md` (Phase 0 read inventory).

---

## Recommended Next Step

Invoke `/plan-verify --mode readiness` on the designed suite, then `/plan-execute` once the verdict reads `READY`. The design artifact at `_inputs/design.md` is an input the readiness check reads and the next phase's execution consumes, per the canonical design → verify → execute handoff. Alternate routes apply only when the design surfaced fresh requirements: invoke `/plan-spec` when the design reveals a spec requirement the existing `_spec/spec.md` does not cover, or `/plan-generate` when the design refines an existing spec and the plan suite needs regeneration.
