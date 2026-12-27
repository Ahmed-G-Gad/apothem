---
name: "plan-design"
version: "0.1.0"
updated: "2026-12-23"
description: "Writes the design for a reviewed plan in any field: its parts, what each promises the others, diagrams, and any prototypes, drawings or simulations. Use for 'design the architecture'."
argument-hint: "[path/to/plan-suite/ | brief or notes file] [--artifacts propose|none|LIST] [--refine-existing] [--dry-run] [--override]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /plan-design — Produce the Architectural-Design Artifact

---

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

**Pipeline position — conditional mid-chain.** This command sits between `/plan-review` and the `/plan-verify` readiness check only for architecture-bearing suites: those whose work has parts that must fit together, in any field. Canonical sequence: `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)`; `/plan-status` is orthogonal read-only at any point. It consumes the reviewed plan suite plus its review-augmented Handoff Manifest and emits the design artifact downstream `/plan-execute` invocations consume. In draft mode it runs before the pipeline, from a brief or notes alone, and its design feeds `/plan-spec`.

**Stage files.** This is the Design stage of `rules/stage-files.md` §1: it reads the spec (or, in draft mode, the brief or notes) and writes `_inputs/design.md`, with the options set aside and their reasons. Non-architecture-bearing suites skip this command explicitly and proceed from `/plan-review` to `/plan-verify` with the reviewed suite as the authoritative trace surface.

**Handoff Manifest.**

- **Consumed.** The suite's `_inputs/handoff-manifest.yml` per `src/apothem/schemas/handoff-manifest.yaml`. The upstream manifest carries the Review Scorecards from `/plan-review`. The Phase 0 input-ingest step reads the scorecards as prerequisite evidence; FAIL scorecards block design authoring until resolved.
- **Emitted.** The same manifest augmented with the design-artifact path (`_inputs/design.md`), the design-gate attestation block from Phase 5, the per-axis attestation against the seven expertise axes, and the design's Bidirectional Binding Matrix summary. Downstream `/plan-execute` reads the design artifact at every architecture-bearing phase.

**Pre-flight inquiry set.** Phase 1 (Architectural Decomposition Pass) emits the typed inquiry set per `rules/authority-inquiry.md`. Every architectural-decomposition gap — open interface decisions, ambiguous component boundaries, undeclared dependency edges, infrastructure ratifications absent from the spec — that the evidence does not settle surfaces as a structured-inquiry invocation with the three-segment annotation per `rules/interactive-questions.md` §3.

**Pre-emission gate.** Phase 5 (Design Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate design artifact before promotion. The gate attestation block is recorded inside the emitted artifact and surfaced in the Manifest. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

**Applicability gate.** Before Phase 0, classify the suite as architecture-bearing or non-architecture-bearing. A suite is architecture-bearing when its work has parts that must fit together, so that a wrong split or a broken promise between parts would mean rework. In software: component boundaries, source layout, public interfaces, protocols, schemas, configuration contracts, cross-component data flow, release topology, security boundaries, performance/concurrency posture, observability contracts, and adapter behavior. In a manuscript: the argument's chain of sections, and the claims, figures and results they share. In a study: arms, measures, instruments and the analysis that uses them. In a course: sessions, prerequisites and assessments. In an event: sessions, rooms, people, suppliers and their timing. In a visual or product design: screens, states, components and flows. If none are present and the user did not ask for design artifacts with `--artifacts LIST`, STOP without emitting `_inputs/design.md`; record that `/plan-design` is not applicable and hand off to `/plan-verify` for the readiness check. The skip is a positive classification, not a failure.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, only when the answer is genuinely uncertain and changes the result (`rules/interactive-questions-detail.md` §When to ask): a decomposition the spec leaves open with no clear winner, an interface contract others depend on, a choice of artifacts that costs time or money, or a gate bar marked `n/a`. Otherwise decide from the evidence, say what was decided and why, and record it in PLAN-NOTES.md. Always ask before using an identity, a scope direction, a security posture or a public name that no source settles, and before any delete or overwrite (Critical Rules). Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`), and every non-neutral `recommendation:` cites a driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch related questions, up to the harness's own per-call limit. Look for every gap, then settle each one from evidence or by asking, never silently.

---

## Foundational Stanzas

The four standing surfaces every operator inherits per the canonical project voice at `AGENTS.md` plus the active harness mirror.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's mission (producing the architectural-design artifact for a reviewed plan suite). Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel. REFUSE design authoring against an un-reviewed suite (no Review Scorecards in PLAN-NOTES.md) at SHARED+ — route through `/plan-review` first. REFUSE design authoring whose architectural surface exceeds the spec's ratified scope — surface the scope drift as an inquiry.

### Output Surface

The design artifact lands at the consuming suite's `_inputs/design.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2. Design artifacts land in `{suite}/_outputs/design/` ([Design Artifacts](#design-artifacts)). The Manifest update at `_inputs/handoff-manifest.yml` is suite-internal. NEVER write the design artifact outside the suite folder; NEVER write to a global plans directory under any harness config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

When the command incidentally references a codebase artifact path (a future `src/<package>/<module>.py`, chapter file or protocol document the design specifies), that reference is documentary; the artifact is authored later at `/plan-execute` time and follows the rule for its kind then (for code, its language's code-craft rule).

### Structured Inquiry on Ambiguity

When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or any branch-point or judgment call that materially affects the architectural outcome — route the resolution through the structured-inquiry channel with the three-segment annotation per `rules/interactive-questions.md` §3. Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data. The Phase 1 architectural-decomposition pass is the dominant inquiry surface; every open architectural question is settled there, by evidence or by asking.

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

Walk the seven expertise axes at `rules/cognitive-identity.md` §1 against the spec's architectural surface. Read each axis in the terms of the field the discipline profile names:

| Axis | In software | In other work, for example |
|---|---|---|
| Architecture | Modules, layers, interfaces | Sections of an argument, study arms, course units, event tracks, screens and flows |
| Concurrency | Threads, processes, shared state | Work that runs side by side: parallel sessions, overlapping field work, several writers |
| Performance | Latency, memory, throughput | Reader or learner time, sample size and power, budget, room capacity |
| Security | Trust boundaries, secrets, access | Consent, privacy, safety, confidential material, rights to use a source |
| Testing | Tests at each level | A source per claim, a pilot, a rehearsal, a usability check |
| Tooling | Build, lint and release tools | The formats, templates and instruments the field uses |
| Observability | Logs, metrics, traces | How a problem is noticed while the work runs: attendance, data-quality checks, feedback |

For each axis, enumerate:

- **Components in scope.** The discrete parts the axis admits (modules, packages, services, schemas, agents, adapters or scripts; chapters, study arms, sessions, process steps, screens). Each component carries a stable identifier.
- **Inter-component edges.** Every component pair carrying a dependency, data-flow, control-flow, or binding relationship. Edges are typed (function call · message pass · file read · schema validation · entry-point discovery · symlink resolution; builds on · supplies data to · must finish before · shares a person or room with).
- **Open architectural questions.** Every decomposition decision the spec leaves implicit — naming choices, layer-assignment choices, configuration-surface choices, infrastructure-pin choices. An open question that is genuinely uncertain and changes the design routes through the structured-inquiry channel per `rules/authority-inquiry.md` with the three-segment annotation; the rest are decided from the evidence and recorded with their reason; required-category placeholders block subsequent phases until resolved.

**Apply the thinking steps.** Step 1 (set the obvious answer aside) — discard the first decomposition that comes to mind; the obvious decomposition is what everyone in the field would produce. Steps 2–4 — look from another field, invert an assumption, combine what has not been combined — fire on every non-trivial decomposition decision. Step 5 (ask for elegance) — the decomposition has a soul, a shape, conceptual elegance.

**Externalize the decomposition surface.** Author the per-axis enumeration at the suite's `_inputs/design-decomposition.md`. Surface the inventory of open questions in PLAN-NOTES.md under a `## Open Architectural Questions` section so the operator can audit before Phase 2 begins.

### Phase 2 — Component-Interface Design

For every component identified at Phase 1, design its public interface: what it promises the others, and what it needs from them. In work other than software, state for each part what it takes in, what it delivers, in which form, by when, and the condition that shows it is done (a methods section promises the reader enough detail to repeat the study; a session promises the skill the next one assumes; a supplier promises the room ready at a stated time). In software, state it as:

- **Function signatures.** Per public function: name, argument list with types, return type, exceptions raised, pre-conditions, post-conditions per `rules/definitiveness.md`.
- **Protocol contracts.** For interfaces consumed by multiple components: declare the interface in the host language's own form (an interface, trait, protocol, abstract base, type class, module signature or service contract), with each method's contract specified. Prefer narrow interfaces over one large one (interface segregation), per `rules/code-craft-conventions.md` and the host language's code-craft rule where one exists.
- **Configuration schemas.** For surfaces consuming operator-supplied configuration: declare the schema in the form the host already uses (a JSON Schema, a typed configuration class, a typed record) with field types, defaults, and validation rules.
- **Runtime invariants.** For surfaces with stateful behavior: declare the invariants that hold across every method invocation (idempotency · thread-safety · order-preservation · failure-atomicity).

Let the parts that change often depend on the parts that stay stable, never the reverse. In software, apply the Dependency Inversion Principle (DIP) per `rules/clean-architecture-layers.md` §2.3. Outer layers depend on inner-layer abstractions; concrete implementations inject at the composition root. Cite design patterns explicitly where applicable: Strategy, Adapter, Repository, Factory, Observer, Visitor, Command, Mediator. Pattern citations route through `rules/interactive-questions-canonical-shapes.md` §3.2.1 concrete-driver class 5 (rule citation) — the pattern's canonical reference is the rationale, not the pattern name alone.

### Phase 3 — Cross-Component Binding Ratification

Apply `rules/bidirectional-binding.md` five-direction notation to every component pair: `Drives →` (downstream) / `Driven by ←` (upstream) / `Satisfies →` (criterion) / `Established by ↑` (anchor) / `Cross-bound with ↔` (sibling). Verify reciprocity — no half-edges. Every forward declaration carries its reciprocal at the cited target; half-edges are structural failures per the binding rule §2.

**Bidirectional Binding Matrix.** When the design carries ≥5 components AND at least one component binds to ≥3 peers, author the square matrix per §4 of the binding rule. The matrix's reciprocity invariant is mechanical: when row R column C carries `→`, row C column R MUST carry `←`; when row R column C carries `↔`, row C column R MUST also carry `↔`. The diagonal is `—`.

**Phase-execution threading.** Where the design surfaces ordered execution (an installation pipeline, a migration sequence, a release process), the order is named, numbered, anchor-bearing, and fully cited at both ends per `rules/bidirectional-binding.md` §3.

### Phase 4 — Design-Artifact Emission

Emit the suite's `_inputs/design.md` with the following canonical sections:

1. **`## §1 Executive Summary`** — one paragraph stating the architectural mission + the expertise-axes coverage + the component count.
2. **`## §2 ... §N` Per-Component Sections** — one section per principal component carrying Purpose · Interface · Contracts · Bindings. Components ordered by dependency depth (the most stable part first; in software the innermost domain first and the outermost adapters last, per Clean Architecture layer discipline).
3. **`## §Diagrams` Diagrams** — every structural relationship carries its diagram per the `rules/visual-leverage.md` §1 trigger catalog, in the notation its §3 resolves: the project's own, else the `visuals.notation` setting, or the notation the field itself uses (a floor plan, a circuit schematic, a participant flow chart). Cover, where the design has them: the parts and how they are arranged, how they interact in order, the states something moves through, and what depends on what. Every diagram carries the three metadata fields (provenance, verified, cross-reference) per the rule §2.
4. **`## §Decision Records`** — every ratified architectural decision recorded as `AD-<N>: <one-sentence summary>` followed by Rationale (concrete-driver classes per `rules/interactive-questions-canonical-shapes.md` §3.2.1) + Alternatives Considered + Trade-offs + Reversibility note.
5. **`## §Validation Gate Outcome`** — the Phase 5 fifteen-bar gate attestation block per `rules/pre-emission-gate-bars.md` §2.
6. **`## §Bidirectional Binding Matrix`** — the square matrix authored at Phase 3, when the ≥5-components-with-≥3-peers threshold triggers.
7. **`## §Bindings`** — the artifact's own outward bindings to upstream and downstream surfaces.
8. **`## §Design Artifacts`** — when any were made: a link to `_outputs/design/index.md`, and for each one what it showed and what changed in the design because of it.

Apply section-by-section writing per `rules/large-files.md` §3 when the artifact reaches the large band of the `files.size_tiers` setting (default 500 lines). Plan the section structure before authoring; emit the first section via Write; append subsequent sections via Edit; verify transition coherence at every boundary.

#### Design Artifacts

Some design questions are settled only when someone can see, use or try the product. For those, the design also carries artifacts: prototypes, mockups, drawings, models, simulations, storyboards, animations, videos, recordings, samples, or scenarios played through. A design whose questions its text and diagrams already answer has none, and none is made as decoration.

1. **Start from the question.** For each design question that is still open or costly to get wrong, write what must be decided, who judges it, and which result would change the design. Then pick the form with `rules/visual-leverage.md` §1A and the conventions of the product's own field, looked up in its current standards and recent professional work and cited (`rules/authoritative-referencing.md`). Use the roughest version that can answer the question, and refine only when it did not. Examples, never a closed list:

   | The question | Forms that can answer it | For example |
   |---|---|---|
   | What shape and size, and does it fit? | Dimensioned drawing, 3D or cardboard model | A building's plan and section; a device's case around its parts |
   | Can people use it? | Clickable mockup, storyboard, walk-through | The first task in an app; a visitor's way through a clinic |
   | What happens over time, under load or across cases? | Calculation, simulation | Time to leave a building; a study's analysis run on simulated data |
   | How does it move, or in what order? | Animation, video, timeline, run-through | A hinge closing; the first ten minutes of a lesson |
   | What will people hear, and when? | Sample recording, narrated storyboard, sound mock-up | An alarm against the noise of its room; a museum audio guide |
   | Does the content work on its audience? | A finished sample tried on a reader | One lesson, one questionnaire, one page |
   | Does the whole hold when something goes wrong? | Scenarios played against the design | A supplier fails; two sensors disagree |

2. **Cover the situations.** Play the design through named scenarios: the usual case, the limits, a part failing, misuse, and people with different needs, including people with disabilities. Take them from the spec, propose missing ones, and use the same names in every artifact.
3. **Look for the tools.** Find what this workspace can already do per `rules/host-discovery.md`: the project's own tools and files, what the harness makes natively, installed skills, connected services, programs on the machine. The harness's own feature or an installed skill that makes the form goes first; name it and use it. Interface mockups go to `skills/ui-design/SKILL.md` with `--mockup`, diagrams to `skills/diagram-authoring/SKILL.md`, and storyboards that will move, animations, videos and recordings to `skills/media-authoring/SKILL.md`. Ask before installing anything, spending money, or sending project material to an outside service.
4. **Step down openly when a tool is missing.** In order: the field's usual tool with an editable source file; a source any machine can open (SVG, one self-contained HTML file, a script, a text scene file); labelled stills or a storyboard with timings; a written specification complete enough for a person or another tool to make it. Say which step was used and what it cannot show. NEVER report an artifact as drawn, run, watched or heard when it was not.
5. **Agree the list, then one sample.** Show each proposed artifact with its question, form, tool, and time and cost where known, and make only what the user agrees to. With no answer, make none. For a large set, make one of each kind first and agree it, then make the rest from one shared source of names, dimensions, parameters and style, in parallel where they do not depend on each other (`rules/agent-orchestration.md`), checking every one.
6. **Chain them.** An artifact names the files it was made from: a scenario feeds a storyboard, the storyboard its stills, the stills an animation; a layout feeds a model, the model a simulation, the simulation its plots. When one changes, everything made from it is stale until it is remade or confirmed (`rules/propagation.md`).
7. **Check it as its audience meets it.** Open, run, watch or listen to the finished file and fix what is wrong before showing it. A simulation states its model, assumptions, inputs, tool version and random seed, and what it cannot tell; it is compared with a known case or a hand calculation, and its numbers come from the run. A video, an animation or a recording follows `rules/visual-leverage.md` §1A and the checks in `skills/media-authoring/references/checks-and-delivery.md`. Give pictures a text alternative, give video with sound captions and sound alone a transcript, let the viewer stop motion, and never flash.
8. **Say what it is.** Label a concept as one, in the file and beside it, with the `[Aspirational — …]` form of `rules/visual-leverage.md` §4. No real person's face or voice, no brand and no protected material without permission, and no invented data or quotes shown as real. A drawing, calculation or simulation that someone's safety, health or legal duty could rest on reads "not for construction or use" until a qualified person has signed it off (`rules/human-sign-off.md`).
9. **Record it.** Each artifact and its editable source go in `{suite}/_outputs/design/`. `index.md` there has one row each: artifact, question, form, source file, made from, tool and version, scenarios, status (`draft`, `agreed`, `stale`, `set aside`), what it showed. Chosen interface mockups stay in `_spec/mockups/` and the model of the riskiest part in `_outputs/model.md`; the index links to them. An artifact is evidence, not a requirement: when an agreed one settles something the spec does not say, put it in the spec (`/plan-amend`, or `/plan-spec` in draft mode).

### Phase 5 — Design Validation Gate

Run the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the emitted artifact:

- **M1 host-discovery.** Every identifier / interface / convention honors the host's discovered idioms per `rules/host-discovery.md`.
- **M2 editorial disclosure.** Every amendment / extension / refinement during design authoring is disclosed in the artifact's working trace per `rules/disclosure-ledger.md`.
- **M3 ten-dimension check.** Each of the ten dimensions per `rules/ten-dimension-check.md` passes individually.
- **M4 Self-application.** The gate attestation block is present in the artifact's §Validation Gate Outcome section.
- **M5 authority.** Zero authoritative-confirmation placeholders remain unfilled; no fabricated authoritative data.
- **M6 expertise.** A surfaced-gaps section is present where adjacent gaps exist.
- **M7 option annotation.** Every multi-option choice surfaced inline carries `**Recommended**` + concrete-driver rationale per `rules/interactive-questions-detail.md` §1.
- **M8 definitiveness.** Hedging vocabulary absent in prescriptive contexts; pre / post / failure conditions stated per `rules/definitiveness.md`.
- **M9 visual leverage.** Every structural section carries its diagram with a `verified:` date per `rules/visual-leverage.md`. Every design artifact made has a complete row in `_outputs/design/index.md`, was opened, run, watched or listened to, and answers the question it was made for.
- **M10 bidirectional binding.** Every binding is reciprocally closed; no half-edges per `rules/bidirectional-binding.md`.
- **M11 agile sprints.** N/A — design authoring is a single-sprint surface.
- **M12 phase reporting & layout.** The design artifact lands at the canonical `_inputs/design.md` per `rules/canonical-layout.md`.
- **M13 code craft.** N/A unless the artifact emits executable code blocks; when present, code blocks honor `rules/code-craft-conventions.md` and the code-craft rule for their language where one exists.
- **M14 systemicity.** Every new component declared at Phase 1 carries its upstream / downstream / peers / enforcers per `rules/systemic-participation.md`.
- **M15 production-ready.** N/A at the design tier; production-ready discipline applies at `/plan-execute` time when the design is built.

**Iterate on failure.** One bar failure blocks promotion. Fix the failed bar, then recheck it and any bar the fix touched, up to the `review.round_cap` setting (default 3); past the cap the verdict is BLOCKED. `rules/pre-emission-gate-bars.md` §3 has the protocol, and its table names the rule that owns each bar's revision. Then emit the attestation block.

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

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-23 %%
%% provenance: commands/plan-design.md §Workflow %%
%% cross-reference: src/apothem/commands/ (slash-command cohort) %%
flowchart TD
    Start[/plan-design invoked/] --> Arg{Argument is a brief or notes file?}
    Arg -->|yes: draft mode| Fresh
    Arg -->|no| Found{Any suite under .apothem/plans/?}
    Found -->|no| NoSuite[STOP — no suite yet · recommend /plan-spec]
    Found -->|yes| Suite{Suite files present?}
    Suite -->|no| Recommend[STOP — recommend /plan-generate]
    Suite -->|yes| Review{Review Scorecards present?}
    Review -->|no| AskRev[STOP — Blocked: run /plan-review first · --override records a finding and continues]
    Review -->|yes, FAIL| AskFail[structured inquiry: resolve · override · abort]
    Review -->|yes, PASS| Bearing{Architecture-bearing suite?}
    Bearing -->|no, and no --artifacts LIST| Skip[STOP — design not applicable · handoff to /plan-verify]
    Bearing -->|yes, or --artifacts LIST| Refine{--refine-existing flag set?}
    Refine -->|yes, design.md exists| Iter[Iterative refinement on existing artifact]
    Refine -->|no| Fresh[Author fresh artifact]
    Iter --> P0[Phase 0: Input Ingest]
    Fresh --> P0
    P0 --> P1[Phase 1: Architectural Decomposition Pass]
    P1 --> Open{Open architectural questions remain?}
    Open -->|yes| AskOpen[structured inquiry: surface each open question]
    AskOpen --> P1
    Open -->|no| P2[Phase 2: Component-Interface Design]
    P2 --> P3[Phase 3: Cross-Component Binding Ratification]
    P3 --> Recip{All bindings reciprocally closed?}
    Recip -->|no| Fix[Close half-edges]
    Fix --> P3
    Recip -->|yes| P4[Phase 4: Design-Artifact Emission]
    P4 --> Art{A design question needs an artifact, and the user agrees?}
    Art -->|yes| Make[Make, check and index the artifacts · revise the design]
    Make --> P5[Phase 5: Design Validation Gate]
    Art -->|no| P5
    P5 --> Bar{All fifteen bars pass?}
    Bar -->|no| Revise[Revise the failing bar · recheck it and any bar touched]
    Revise --> Bar
    Bar -->|yes| Promote[Promote artifact · update Handoff Manifest]
    Promote --> Done[Pipeline handoff to /plan-verify readiness]
```

The tree distinguishes deterministic forks (suite-file presence, scorecard state, flag presence, gate-bar verdicts) from structured-inquiry forks (open architectural questions, scorecard-FAIL disposition) from iteration forks (Phase 1 open-question loop, Phase 3 binding-closure loop, Phase 5 gate-bar loop).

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

## Bindings

- **Drives →** `commands/plan-execute.md` (every architecture-bearing phase consumes the design artifact at execution time). `commands/plan-review.md` (subsequent review cycles audit against the ratified design). The Phase 1 architectural-decomposition pass at every architecture-bearing plan suite. The fifteen-bar pre-emission gate at Phase 5.
- **Satisfies →** the commands registry row "/plan-design". the `/plan` pipeline (the design stage between review and the readiness check, for architecture-bearing suites). The consuming suite's spec D-decisions ratifying architectural surfaces when present.
- **Established by ↑** the `/plan` pipeline. the commands registry. `skills/plan-suite/master-template.md` (the template every plan suite materializes). `rules/cognitive-identity.md` §1 seven expertise axes (the canonical depth the design artifact attests against).
- **Gated by ←** The plan suite's mandatory file presence (PREAMBLE.md + MASTER-PLAN.md + PROGRESS.md + PLAN-NOTES.md + `_spec/spec.md` + `phases/`). The Review Scorecards in PLAN-NOTES.md at SHARED+. The harness's Agent + structured inquiry + Edit + Write tool surface.
- **Cross-bound with ↔** `commands/plan-spec.md` (prose refinement is the upstream antecedent of the suite this command designs against). `commands/plan-generate.md` (suite generation precedes design). `commands/plan-review.md` (forensic audit precedes design at SHARED+). `commands/plan-verify.md` (the readiness check that reads the design before execution). `commands/plan-execute.md` (consumes the design artifact). `rules/cognitive-identity.md` (seven expertise axes drives Phase 1). `rules/clean-architecture-layers.md` (Phase 2 SOLID interface design). `skills/software-architect/references/engineering-doctrine.md` (for a software system: topology, seam contracts, reversibility and data design). `rules/bidirectional-binding.md` (Phase 3 reciprocal-closure invariant). `rules/visual-leverage.md` (Phase 4 diagram requirement and the choice of form for design artifacts). `skills/ui-design/SKILL.md`, `skills/diagram-authoring/SKILL.md` and `skills/media-authoring/SKILL.md` (make the artifacts they own). `rules/pre-emission-gate.md` (Phase 5 fifteen-bar validation). `rules/interactive-questions-detail.md` (every architectural decision record cites a concrete-driver class). `rules/authority-inquiry.md` (every open architectural question routes through the standard channel).
