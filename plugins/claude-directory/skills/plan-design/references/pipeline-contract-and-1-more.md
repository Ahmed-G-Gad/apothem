## Pipeline Contract

**Pipeline position — conditional mid-chain.** This command sits between `/plan-review` and the `/plan-verify` readiness check only for architecture-bearing suites: those whose work has parts that must fit together, in any field. Canonical sequence: `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)`; `/plan-status` is orthogonal read-only at any point. It consumes the reviewed plan suite plus its review-augmented Handoff Manifest and emits the design artifact downstream `/plan-execute` invocations consume. In draft mode it runs before the pipeline, from a brief or notes alone, and its design feeds `/plan-spec`.

**Stage files.** This is the Design stage of `rules/stage-files.md` §1: it reads the spec (or, in draft mode, the brief or notes) and writes `_inputs/design.md`, with the options set aside and their reasons. Non-architecture-bearing suites skip this command explicitly and proceed from `/plan-review` to `/plan-verify` with the reviewed suite as the authoritative trace surface.

**Handoff Manifest.**

- **Consumed.** The suite's `_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml`. The upstream manifest carries the Review Scorecards from `/plan-review`. The Phase 0 input-ingest step reads the scorecards as prerequisite evidence; FAIL scorecards block design authoring until resolved.
- **Emitted.** The same manifest augmented with the design-artifact path (`_inputs/design.md`), the design-gate attestation block from Phase 5, the per-axis attestation against the seven expertise axes, and the design's Bidirectional Binding Matrix summary. Downstream `/plan-execute` reads the design artifact at every architecture-bearing phase.

**Pre-flight inquiry set.** Phase 1 (Architectural Decomposition Pass) emits the typed inquiry set per `rules/authority-inquiry.md`. Every architectural-decomposition gap — open interface decisions, ambiguous component boundaries, undeclared dependency edges, infrastructure ratifications absent from the spec — that the evidence does not settle surfaces as a structured-inquiry invocation with the three-segment annotation per `rules/interactive-questions.md` §3.

**Pre-emission gate.** Phase 5 (Design Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate design artifact before promotion. The gate attestation block is recorded inside the emitted artifact and surfaced in the Manifest. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

**Applicability gate.** Before Phase 0, classify the suite as architecture-bearing or non-architecture-bearing. A suite is architecture-bearing when its work has parts that must fit together, so that a wrong split or a broken promise between parts would mean rework. In software: component boundaries, source layout, public interfaces, protocols, schemas, configuration contracts, cross-component data flow, release topology, security boundaries, performance/concurrency posture, observability contracts, and adapter behavior. In a manuscript: the argument's chain of sections, and the claims, figures and results they share. In a study: arms, measures, instruments and the analysis that uses them. In a course: sessions, prerequisites and assessments. In an event: sessions, rooms, people, suppliers and their timing. In a visual or product design: screens, states, components and flows. If none are present and the user did not ask for design artifacts with `--artifacts LIST`, STOP without emitting `_inputs/design.md`; record that `/plan-design` is not applicable and hand off to `/plan-verify` for the readiness check. The skip is a positive classification, not a failure.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, only when the answer is genuinely uncertain and changes the result (`rules/interactive-questions-detail.md` §When to ask): a decomposition the spec leaves open with no clear winner, an interface contract others depend on, a choice of artifacts that costs time or money, or a gate bar marked `n/a`. Otherwise decide from the evidence, say what was decided and why, and record it in PLAN-NOTES.md. Always ask before using an identity, a scope direction, a security posture or a public name that no source settles, and before any delete or overwrite (Critical Rules). Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`), and every non-neutral `recommendation:` cites a driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch related questions, up to the harness's own per-call limit. Look for every gap, then settle each one from evidence or by asking, never silently.

## Foundational Stanzas

The four standing surfaces every user inherits per the canonical project voice at `AGENTS.md` plus the active harness mirror.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's mission (producing the architectural-design artifact for a reviewed plan suite). Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel. REFUSE design authoring against an un-reviewed suite (no Review Scorecards in PLAN-NOTES.md) at SHARED+ — route through `/plan-review` first. REFUSE design authoring whose architectural surface exceeds the spec's ratified scope — surface the scope drift as an inquiry.

### Output Surface

The design artifact lands at the consuming suite's `_inputs/design.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2. Design artifacts land in `{suite}/_outputs/design/` ([Design Artifacts](#design-artifacts)). The Manifest update at `_inputs/handoff-manifest.yml` is suite-internal. NEVER write the design artifact outside the suite folder; NEVER write to a global plans directory under any harness config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

When the command incidentally references a codebase artifact path (a future `src/<package>/<module>.py`, chapter file or protocol document the design specifies), that reference is documentary; the artifact is authored later at `/plan-execute` time and follows the rule for its kind then (for code, its language's code-craft rule).

### Structured Inquiry on Ambiguity

When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or any branch-point or judgment call that materially affects the architectural outcome — route the resolution through the structured-inquiry channel with the three-segment annotation per `rules/interactive-questions.md` §3. Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data. The Phase 1 architectural-decomposition pass is the dominant inquiry surface; every open architectural question is settled there, by evidence or by asking.
