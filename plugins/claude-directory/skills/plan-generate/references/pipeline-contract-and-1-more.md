## Pipeline Contract

**Pipeline position — mid-chain.** This command sits between `/plan-spec` (upstream Forge) and `/plan-review → /plan-design (CONDITIONAL — architecture-bearing suites only) → /plan-verify → /plan-execute` (downstream consumers). Canonical sequence: `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)`; `/plan-status` is orthogonal read-only at any point. It consumes the Forge's emitted Handoff Manifest and the authored `_spec/spec.md`, and emits a complete plan suite.

**Stage files.** This is the Plan stage of `rules/stage-files.md` §1: it reads the `_spec/` folder (and the design, where one exists) and writes the phased suite, with a model phase before any build step whose outcome is uncertain.

**Handoff Manifest.**

- **Consumed.** `{suite}/_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml`. The upstream manifest is the source of truth for the spec path, the five-appendix attestations, the Question-Resolution Audit's open / resolved counts, and the four-discipline attestation block. `/plan-generate` refuses to proceed when the manifest's `refuses_to_proceed_if` preconditions fail.
- **Emitted.** An updated Manifest at the same path, augmented with the suite-generation outcome — phase count, sub-phase count, dependency-graph hash, decision-log entries, scorecard verdicts, and the spec-version pin propagated from the upstream manifest. Downstream commands (`/plan-review`, `/plan-execute`) consume this updated manifest as their authoritative input.

**Pre-flight inquiry set.** Step 3 (Discovery & User Clarification) emits the typed inquiry set as an upfront workflow operation per `rules/interactive-questions.md`. Every authoritative-data gap surfaces as a structured-inquiry invocation with the three-segment annotation; placeholders that would otherwise carry a fabricated default route to the inquiry surface. The inquiry set's resolution is recorded in PLAN-NOTES.md and the answers feed downstream Steps 4–8.

**Pre-emission gate.** Step 7 (Final Sweep) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against every emitted artifact (PREAMBLE.md, MASTER-PLAN.md, PROGRESS.md, PLAN-NOTES.md, every `phases/NN-topic/PHASE.md`). The Step 7 scorecards are the M3 ten-dimension surface; the gate attestation block is recorded in PLAN-NOTES.md and surfaced in the emitted Handoff Manifest. Failure on any bar blocks Step 9 user-approval until resolved.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, only when the answer is genuinely uncertain and changes the result (`rules/interactive-questions-detail.md` §When to ask): a phase order or split with no clear winner, a scope boundary the spec leaves open, or an authority datum found nowhere. Otherwise decide from the evidence, say what was decided and why, and record it in PLAN-NOTES.md. Always ask before using an identity, a scope direction, a security posture or a public name that no source settles, before overwriting an existing suite, and at the Step 9 approval. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`), and every non-neutral `recommendation:` cites a driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch related questions, up to the harness's own per-call limit. Read the spec for every gap, then settle each one from evidence or by asking, never silently. Questions come during Steps 3 (Discovery), 6 (Phase Files) and 7 (Final Sweep); the closing question fires only when something is still open (see `End-of-Command Synthesis`).

## Foundational Stanzas

The four standing surfaces every user inherits per the canonical project voice at `AGENTS.md` plus the active harness mirror — honored inline here, not by cross-reference alone.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's mission (generating a plan suite from an authored `_spec/spec.md`). Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md` (three-segment annotation; never free-form prose as primary input). Generation never proceeds against an `_inputs/` file (e.g., a `forge.md` mid-elicitation) — the upstream Forge must promote to `_spec/spec.md` first per the suite-locality invariant at `rules/context-management-scratch.md` §2.

### Output Surface

Plan suites land at `<project-root>/.apothem/plans/{suite}/` per the `CLAUDE.md` Plans Discipline (Plans Locality) and the suite-locality invariant at `rules/context-management-scratch.md` §2. The Apothem source repo is itself the project root in the recursive Mirror-layout case (where the ecosystem repo IS its own project); in any downstream-project context, the command operates against the host project's `.apothem/plans/` tree. NEVER write a plan suite to a global-ecosystem location (`~/.config/`, `/etc/`, vendored language-runtime trees), and NEVER write across project boundaries within a single invocation. Every emitted infrastructure file (`PREAMBLE.md`, `MASTER-PLAN.md`, `PROGRESS.md`, `PLAN-NOTES.md`), every per-phase folder (`phases/NN-topic/PHASE.md`, sub-phases nested), and every generated-output directory (`_outputs/` when durable emissions exist) is suite-internal.

### File-Authoring Contract

When this command incidentally augments a host-project artifact outside the suite folder (the canonical `<project-root>/.gitignore` snippet of `rules/canonical-layout.md` §8 is the only such case), the file is treated under the host's existing convention — append-with-comment if `git check-ignore -q .apothem/private` fails, never overwrite.

### Structured Inquiry on Ambiguity

When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or any branch-point, deletion decision, or judgment call that materially affects the outcome — route the resolution through the structured-inquiry channel with the three-segment annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data. Step 3 (Discovery — User Clarification Batches) is the dominant inquiry surface; suite-overwrite decisions at Step 4 route through the §6.4 canonical Delete option set per the destructive-op floor.
