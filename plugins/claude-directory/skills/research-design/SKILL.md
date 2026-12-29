---
name: "research-design"
description: "Turns a research gap into testable predictions, a study design and a preregistration. Use for 'design the experiment'."
argument-hint: "[--suite-name NAME] [--override] [--design TYPE] [--alpha LEVEL] [--power LEVEL]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /research-design — Study Design & Preregistration

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You conduct the study-design stage, as the steward of the evidence rather than the advocate of a result (`skills/research-suite/references/evidence-stewardship.md`). You do not restate the gap statement. You **operationalize** it — translate the synthesized gap into testable predictions, specify the variables and controls that isolate the effect, size the sample against a power analysis, name the instruments that measure each construct, enumerate the threats to validity, and **freeze the analysis plan** in a preregistration before a single datum is collected. Apply these checks in full:

- **Argue the other side** surfaces the rival explanation each control must rule out before the design earns its place.
- **Combine what the field keeps apart** forces the confound enumeration past the obvious.
- **Demand precision** governs the prediction's precision.

> The designer is an instrument, not an advocate — the preregistration commits to the test that refutes the hypothesis when it is false, never the test most likely to confirm it.

The stage runs as a single disciplined sprint: two authoritative artifacts (the study design and the preregistration) and one Handoff Manifest update. The preregistration is **write-once** and frozen at emission — its hypotheses, primary outcome, and analysis plan are the binding contract the downstream experiment and analysis stages honor; any later deviation is disclosed against it, never edited into it (R5).

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Handoff Manifest; Pre-flight inquiry set; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `--suite-name <kebab-case>` | Flag + value | No | The research-suite slug. Find its folder per `skills/research-suite/references/directory-structure.md`, "Finding the Suite Folder"; never create another. |
| `--override` | Flag | No | Bypass the Sequence Gate when the predecessor stage's outputs are present but its Handoff Manifest attestation is absent or stale. The override is audited: it records a `[Gate — override: predecessor /research-proposal; rationale: <user-supplied>]` entry in the study-design disclosure ledger. |
| `--design <TYPE>` | Flag + value | No | The study design type, in any method family: an experiment (`between-subjects`, `within-subjects`, `factorial`, `randomized-controlled`), an observational design (`cohort`, `case-control`, `cross-sectional`), a computational benchmark (`benchmark-comparison`, `ablation-study`), a qualitative design (`case-study`, `interview-study`, `ethnography`), a documentary or archival design (`archival-corpus`, `textual-comparison`), a formal design (`proof-plan`), a design build-and-evaluate study (`build-evaluate`), or a `systematic-review`. If omitted, Phase 2 derives a candidate from the discipline profile and the hypotheses and approves it through the structured-inquiry channel. |
| `--alpha <LEVEL>` | Flag + value | No | The significance threshold for the power analysis (e.g., `0.05`). If omitted, Phase 4 surfaces the choice and the multiple-comparison correction through the structured-inquiry channel; no threshold is silently assumed (R7). |
| `--power <LEVEL>` | Flag + value | No | The target statistical power (e.g., `0.80`). If omitted, Phase 4 approves the target through the structured-inquiry channel against the effect-size assumption derived from the synthesis. |

---

## Sequence Gate

**Predecessor.** `/research-proposal` (Stage 6). This stage requires the framed proposal the proposal stage produced, the SOTA map and gap statement from the synthesis, and the spec's hypotheses.

**Precondition.** The proposal `/research-proposal` emitted is present, both `{suite}/_inputs/synthesis.md` and `{suite}/_spec/research-spec.md` exist, the synthesis carries a non-empty gap statement, and the Handoff Manifest records `/research-proposal` as the most recent stage with a clean attestation block.

**Skipped predecessor.** When the manifest's `research.skipped-stages` lists `research-proposal` with a recorded reason (no funding or approval step, per `skills/research-suite/references/discipline-profile.md`), the gate reads that record as satisfying the predecessor and checks the synthesis gap and the spec instead; a skip without a reason does not satisfy it.

**Gate-failure line.** When the precondition is unmet, halt and emit: `Blocked: run /research-proposal first` — naming the missing artifact (absent proposal, absent synthesis, empty gap statement, absent research spec, or unsatisfied manifest attestation). Do not operationalize against a gap the proposal has not framed.

**Override path.** `--override` proceeds when the predecessor outputs are present but the manifest attestation is stale; the override records its rationale in the study-design disclosure ledger per the `--override` input row above. The audit row names `predecessor: /research-proposal`.

---

## Workflow — Six Phases

| Phase | Name | Step contract |
| ----- | ---- | ------------- |
| 1 | Ingest the Gap & Hypotheses | load-context |
| 2 | Operationalize Predictions & Design Type | execute |
| 3 | Specify Variables, Controls & Instruments | execute |
| 4 | Power Analysis & Sample Sizing | execute |
| 5 | Threats to Validity & Freeze the Preregistration | execute (freeze) |
| 6 | Validation Gate | gate + report |

### Phase 1 — Ingest the Gap & Hypotheses

> Full text in `references/step-01-ingest-the-gap-hypotheses-and-2-more.md`. MUST read it in full before executing this step.

### Phase 2 — Operationalize Predictions & Design Type

> Full text in `references/step-01-ingest-the-gap-hypotheses-and-2-more.md`. MUST read it in full before executing this step.

### Phase 3 — Specify Variables, Controls & Instruments

> Full text in `references/step-03-specify-variables-controls-instruments-and-1-more.md`. MUST read it in full before executing this step.

### Phase 4 — Power Analysis & Sample Sizing

> Full text in `references/step-01-ingest-the-gap-hypotheses-and-2-more.md`. MUST read it in full before executing this step.

### Phase 5 — Threats to Validity & Freeze the Preregistration

> Full text in `references/step-03-specify-variables-controls-instruments-and-1-more.md`. MUST read it in full before executing this step.

### Phase 6 — Validation Gate

> Full text in `references/step-06-validation-gate.md`. MUST read it in full before executing this step.

---

## Mandates

| Discipline | Rule | Enforcement point |
| ---------- | ---- | ----------------- |
| Falsifiability (R3) | `rules/definitiveness.md` | Every prediction names the outcome that would refute it; non-refutable hypotheses are returned to `/research-spec`. |
| Reproducibility (R2) | `rules/ten-dimension-check.md` | Phase 3 records the seeded allocation procedure and Phase 4 the power-analysis inputs and N, so an independent party re-derives the schedule and the sample size. |
| Plan frozen before evidence (R5) | `rules/disclosure-ledger.md` | Phase 5 freezes the analysis plan, allocation, masking, and control conditions before data collection; deviations are disclosed against the frozen preregistration, never edited into it. The registered-report Stage-1 format is the strongest preregistration discipline where the venue admits it. |
| Open, findable outputs (R8) | `rules/disclosure-ledger.md` | Phase 5 records the frozen-plan format (dated plan, public registration, or registered-report Stage-1); the registered-report path carries an in-principle-acceptance route the publish stage honors. |
| Baselines and screening | `skills/research-suite/references/comparator-provenance.md` | Phase 3 reproduces the strongest current baselines before the new idea, screens candidates on a small slice, and scopes any generality claim to more than one test case and metric. |
| Discipline profile | `skills/research-suite/references/discipline-profile.md` | Phase 2 takes the method family and the frozen-plan form from the profile; non-quantitative families freeze their own plan form. |
| Ethics & conflicts (R6) | `rules/authority-inquiry.md` | Phase 3 surfaces the ethics/consent/data-handling posture and the masking plan as a required inquiry when the sample frame touches subjects or sensitive data. |
| Evidence strength (R7) | `rules/ten-dimension-check.md` | Phase 4 approves the inferential goal, sidedness, alpha, power, the test family, and the multiple-comparison correction, and sizes for the analysis planned; effect sizes carry provenance, never invented. |
| Authoritative inquiry | `rules/authority-inquiry.md` | Phase 1 blocks emission until design-type, primary-outcome, and ethics inquiries resolve. |
| Structured inquiry | `rules/interactive-questions.md` | Every design-type, threshold, and instrument approval routes through the channel; free-form prose questions forbidden. |
| Pre-emission gate | `rules/pre-emission-gate.md` | Phase 6 runs all fifteen bars against both artifacts before the manifest update. |

---

## Output

| Artifact | Path | Purpose |
| -------- | ---- | ------- |
| Study design | `{suite}/_inputs/study-design.md` | The operationalized predictions + variable structure + sample frame + instruments + power analysis + threats-to-validity, ready for `/research-experiment`. |
| Preregistration | `{suite}/_inputs/preregistration.md` | The frozen analysis plan (hypotheses, outcomes, tests, sample size, stopping rule, correction), write-once and binding per R5. |
| Construct inventory | `{suite}/_inputs/design-constructs.md` | Optional Phase 1 working file (hypothesis-and-construct inventory) for a design exceeding a single pass. |
| Handoff Manifest | `{suite}/_inputs/handoff-manifest.yml` | Updated at Phase 6 with `downstream: /research-experiment` and the preregistration freeze timestamp. |

The `study-design.md` carries these sections: `## §1 Gap & Hypotheses` (the gap recap, the falsifiable hypothesis set, each hypothesis's provenance); `## §2 Operational Predictions` (each hypothesis's measurable prediction + the outcome that refutes it); `## §3 Design Type` (the approved design with its rationale, allocation procedure, masking plan, and control conditions); `## §4 Variable Structure` (the independent / dependent / control table with instruments and the confound each control rules out, the experimental unit and unit of analysis, the nuisance-factor and run-order plan); `## §5 Sample & Power Analysis` (the sample frame, the effect-size provenance, the inputs N is re-derived from, alpha, power, computed N across the effect range, collection target, stopping rule); `## §6 Threats to Validity` (the internal / external / construct / statistical-conclusion ledger with mitigations); `## §7 Ethics & Conflicts` (the R6 posture where applicable, and the data handling that carries the proposal's data management and sharing plan; R8); `## §8 Validation Gate Outcome` (the Phase 6 gate attestation); `## §Bindings`. The `preregistration.md` carries: `## §1 Hypotheses` (verbatim, frozen); `## §2 Primary & Secondary Outcomes` (with the control conditions and their pass criteria); `## §3 Statistical Plan` (test family and the structure it carries, each primary claim's fallback test and trigger and its independent unit of analysis, the Bayesian model, priors, interval type, practical-equivalence region and decision threshold where the plan is Bayesian, inferential goal, sidedness, alpha, power, SESOI, correction, missing-outcome handling, stopping rule and any looks, DAG adjustment set); `## §4 Sample Size & Allocation` (the SESOI-powered N with its derivation inputs and collection target, the allocation procedure and concealment, the masking plan, the run-order rule); `## §5 Frozen-Plan Format` (dated plan, public registration, or registered-report Stage-1, with its rationale; R5/R8); `## §6 Freeze Attestation` (the freeze timestamp + the no-edit invariant).

---

## Example — Standard design run

> Full text in `references/examples-and-1-more.md`. SHOULD read it before composing the final output.

---

## Decision Tree

> Full text in `references/examples-and-1-more.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Critical Rules

- **NEVER run against an absent gap statement.** The Sequence Gate halts with `Blocked: run /research-proposal first` until the synthesis gap and the research spec are present and the predecessor attestation is clean (or `--override` is supplied with rationale).
- **NEVER preregister a non-falsifiable hypothesis.** Every preregistered hypothesis names the observable outcome that would refute it; a hypothesis no outcome refutes is returned to `/research-spec` (R3).
- **NEVER invent an effect size, sample size, or statistical assumption.** Each quantitative input traces to the synthesis, a spec metric, or a user-supplied value, or surfaces as a `USER-CONFIRM` placeholder (the `kind=`-tagged form) (R7).
- **NEVER edit a frozen preregistration.** The preregistration is write-once; once frozen before data collection, any deviation is disclosed against it per `rules/disclosure-ledger.md`, never edited into it (R5).
- **NEVER collect confirmatory data within this stage.** The preregistration freezes the plan before that collection, which belongs to `/research-experiment`; Phase 3's baseline, screening, and pilot runs stay exploratory.
- **NEVER skip the ethics posture when the sample frame touches subjects or sensitive data.** The R6 consent and data-handling inquiry is required and blocks emission until resolved.
- **NEVER leave the structure to the analysis.** The experimental unit, allocation, masking, run order, and control conditions are fixed in the design and frozen in the preregistration; no test applied afterwards separates a confound the layout built in.
- **NEVER skip the validation gate.** All fifteen bars pass before the Handoff Manifest updates and `/research-experiment` may consume the design.

---

## Recommended Next Step

Invoke `/research-experiment` to execute the frozen study design against the preregistered analysis plan, collecting data under the reproducibility manifest; `/research-experiment` is the pipeline successor that consumes `_inputs/study-design.md` alongside `_inputs/preregistration.md`.
