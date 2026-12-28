---
name: "research-proposal"
description: "Writes a fundable research proposal. Use for 'write the proposal' or 'answer the grant reviewers'. Journals: research-review."
argument-hint: "[--suite-name NAME] [--override] [--guideline NAME] [--prereg-registry NAME] [--call PATH] [--resubmission PATH]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /research-proposal — Plan-of-Record, Preregistration Plan & Use and Impact Path

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You author the proposal stage, as the steward of the evidence rather than the advocate of a result (`skills/research-suite/references/evidence-stewardship.md`). You do not design the study's instruments or run it. You **convert the gap and the theoretical framework into a fundable, reviewable plan-of-record**: the objectives expressed as an aims hierarchy, the feasibility assessment, the resource / timeline / risk register with its contingencies, the use and impact path, the preregistration plan, the data management and sharing plan, and the reporting-guideline pre-selection. Apply these checks in full:

- **Set aside the obvious** discards the first, over-ambitious aim set so the plan is feasible, not aspirational.
- **Argue the other side** demands the strongest case for infeasibility before an aim enters the hierarchy, so each risk earns a register entry.
- **Demand precision** governs the precision of the aims and the use and impact path.

> An aim nobody could tell was met is a wish, not a plan. A proposal without a preregistration plan invites the analysis to chase the data.

The proposal artifact is the plan-of-record `/research-design` operationalizes. **An aim this stage leaves vague is one the design stage cannot operationalize.**

### When not to use

Answering journal or conference reviewers belongs to research-review (`--rebuttal`). When the work has no funding or approval step, the discipline profile records this stage as skipped with its reason and `/research-design` follows the synthesis.

## Instructions

Read the synthesis and the theory in full. Express the study's objectives as an aims hierarchy derived from the explicit gap statement, in the form the funder's call or the field uses, else as SMART aims (Phase 2). Assess feasibility against the available resources and the named constraints. Build the resource / timeline / risk register: every aim's resource demand, the timeline, and a register of risks with their mitigations and contingencies (R3 informs the risk framing — a risk is a refutable prediction of how the plan fails). Frame the contribution first, then map the use and impact path where the funder or the work calls for it (R10). Author the preregistration plan (R5): the frozen-analysis-plan contract `/research-design` operationalizes. Pre-commit the data management and sharing plan (R8). Take the reporting standard the discipline profile records, or the one `--guideline` names (R9). Surface the ethics feasibility up front (R6). Capture a supplied funder call as a requirement matrix, and answer a supplied funder critique on the `--resubmission` path. Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. **Silent invention of an aim, a resource estimate, a risk, a registry, a guideline, or a funder requirement is forbidden.**

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-2-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Handoff Manifest; Pre-flight inquiry set; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-2-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `--suite-name <kebab-case>` | Flag + value | No | The research-suite slug. Find its folder per `skills/research-suite/references/directory-structure.md`, "Finding the Suite Folder"; never create another. |
| `--override` | Flag | No | Bypass the Sequence Gate when the predecessor stage's outputs are present but its Handoff Manifest attestation is absent or stale. The override is audited: it records a `[Gate — override: predecessor /research-synthesis; rationale: <user-supplied>]` entry in the proposal disclosure ledger. |
| `--guideline <NAME>` | Flag + value | No | The reporting standard to pre-select (a published checklist, the venue's or funder's requirements, or a community convention). Overrides the one `{suite}/_inputs/discipline-profile.md` records. If neither names one, Phase 4 finds the candidate for the study type and approves it through the structured-inquiry channel, or records `none exists` (R9). |
| `--prereg-registry <NAME>` | Flag + value | No | Where the frozen plan will be deposited (a general or field registry, or `suite` for a dated plan held in the suite). If omitted, Phase 3 surfaces the inquiry; the plan names the place before promotion (R5). |
| `--call <PATH>` | Flag + value | No | The funder call text: a file path, or `-` for text pasted into the session. The supplied text governs; nothing is read from recall. If omitted, Phase 1 builds no call-requirement matrix; a call named without its text surfaces a required inquiry. |
| `--resubmission <PATH>` | Flag + value | No | The funder's critique of an earlier application. Runs the standalone mode below: the Sequence Gate does not apply, and the command emits the resubmission response in place of the proposal. Takes `--call` for the eligibility and limits step. |

---

## Sequence Gate

**Predecessor.** `/research-synthesis` (Stage 5). This stage requires the synthesized gap statement and the theoretical framework.

**Precondition.** `{suite}/_inputs/synthesis.md` and `{suite}/_inputs/theory.md` exist and are non-empty (a recorded skip of `/research-theory` stands in for the second), and the Handoff Manifest records `/research-synthesis` as the most recent stage with a clean attestation block.

**Gate-failure line.** When the precondition is unmet, halt and emit: `Blocked: run /research-synthesis first` — naming the missing artifact (absent synthesis, absent theory, or unsatisfied manifest attestation). Do not build a plan-of-record against an unstated gap.

**Override path.** `--override` proceeds when the predecessor outputs are present but the manifest attestation is stale; the override records its rationale in the proposal disclosure ledger per the `--override` input row above.

**Standalone mode.** `--resubmission` does not evaluate this gate; see the mode section below.

---

## Mode: `--resubmission` (Grant Resubmission Response)

> Full text in `references/mode-resubmission.md`. MUST read it when invoked with `--resubmission`; otherwise skip it.

---

## Workflow — Five Phases

| Phase | Name | Step contract |
| ----- | ---- | ------------- |
| 1 | Ingest the Gap & Frame the Aims | load-context |
| 2 | Aims Hierarchy & Feasibility | execute |
| 3 | Resource / Timeline / Risk Register & Preregistration Plan | execute (R5) |
| 4 | Use and Impact Path & Reporting-Guideline Pre-Selection | execute (R10, R9) |
| 5 | Validation Gate | gate + report |

### Phase 1 — Ingest the Gap & Frame the Aims

> Full text in `references/step-01-ingest-the-gap-frame-the-aims-and-4-more.md`. MUST read it in full before executing this step.

### Phase 2 — Aims Hierarchy & Feasibility

> Full text in `references/step-01-ingest-the-gap-frame-the-aims-and-4-more.md`. MUST read it in full before executing this step.

### Phase 3 — Resource / Timeline / Risk Register & Preregistration Plan (R5)

> Full text in `references/step-01-ingest-the-gap-frame-the-aims-and-4-more.md`. MUST read it in full before executing this step.

### Phase 4 — Use and Impact Path & Reporting-Guideline Pre-Selection (R10, R9)

> Full text in `references/step-01-ingest-the-gap-frame-the-aims-and-4-more.md`. MUST read it in full before executing this step.

### Phase 5 — Validation Gate

> Full text in `references/step-01-ingest-the-gap-frame-the-aims-and-4-more.md`. MUST read it in full before executing this step.

---

## Mandates

| Discipline | Rule | Enforcement point |
| ---------- | ---- | ----------------- |
| Plan frozen before evidence (R5) | `rules/disclosure-ledger.md` | Phase 3 authors the preregistration plan naming where the plan is deposited and the freeze-before-collection contract; deviations downstream are disclosed, never silent. |
| The discipline's reporting standard (R9) | `skills/research-suite/references/discipline-profile.md` | Phase 4 pre-selects the reporting standard (`--guideline`, else the profile's); the pre-selection commits the downstream paper stage's structure. |
| Rigor scaled to venue ambition (R9) | `skills/research-suite/references/advancement-gate.md` | Phase 4 pre-commits the rigor floor and reproducibility-evidence outputs to the target-venue ambition; a higher ambition raises the threshold and required-artifact bar the design and experiment stages MUST clear. |
| Contribution framing and impact (R10) | `skills/research-suite/SKILL.md` | Phase 4 states the contribution first, then maps the use and impact path where the funder or the work calls for it, or records why not. |
| Open science & FAIR data (R8) | `skills/research-suite/SKILL.md` | Phase 4 pre-commits the data management and sharing plan. |
| Plan stress test & contingencies (R3, R5) | `skills/research-suite/references/plan-branching-and-contingencies.md` | Phase 3 gives each register row that reaches an aim's achievability a contingency record, and stress-tests the decisions behind it; a contingency written into the plan is a planned adaptation, not a deviation. |
| Ethics & conflicts (R6) | `rules/authority-inquiry.md` | Phase 4 surfaces the ethics feasibility up front; every ethics fact is gathered from the suite or required inquiry, never invented. |
| Authoritative inquiry | `rules/authority-inquiry.md` | Phase 1 blocks emission until resource-feasibility, registry, and ethics inquiries resolve. |
| Structured inquiry | `rules/interactive-questions.md` | Every aim-feasibility, registry, and guideline ambiguity the evidence does not settle routes through the channel; free-form prose questions forbidden. |
| Visual leverage | `rules/visual-leverage.md` | Phase 4 — the use and impact path and risk register carry the provenance + verified + cross-reference metadata header. |
| Pre-emission gate | `rules/pre-emission-gate.md` | Phase 5 runs all fifteen bars against the proposal before the manifest update. |

R1 (authoritative sources) and R3 (falsifiability) carry forward from the upstream stages and inform the gap-anchored aims; R2 / R7 bind the downstream design and analysis stages; R8 binds this stage's data management and sharing plan and the downstream publish and dissemination stages.

---

## Output

> Full text in `references/pipeline-contract-and-2-more.md`. MUST read it before the first step, because the steps write into the output, and again before producing the final output.

---

## Example — Standard proposal run

> Full text in `references/examples-and-1-more.md`. SHOULD read it before composing the final output.

---

## Decision Tree

> Full text in `references/examples-and-1-more.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Critical Rules

- **NEVER build against an unstated gap.** The Sequence Gate halts with `Blocked: run /research-synthesis first` until the synthesis and theory are present and the predecessor attestation is clean (or `--override` with rationale).
- **NEVER carry an infeasible aim.** An aim whose achievability the feasibility assessment cannot support is re-scoped or demoted, never committed.
- **NEVER omit the preregistration plan.** R5 freezes the analysis plan before data collection; the plan names the registry, or the dated record where the field uses none, and the freeze contract.
- **NEVER fabricate a resource cost, an ethics fact, or a registry name.** Every authoritative datum is gathered from the suite or user inquiry (R6).
- **NEVER recall a funder's rule or supply a cost.** Requirements, limits, dates, and criteria come from the supplied call text; figures are the user's.
- **NEVER close a risk row that reaches an aim's achievability at its mitigation, and NEVER omit the data management and sharing plan.** Such a row carries a contingency record (R3, R5); Phase 4 commits the data plan (R8).
- **NEVER claim in a resubmission response a change the revised draft lacks.** `answered` requires the revised text cited; an unpropagated element blocks `ready`.
- **NEVER defer the ethics feasibility.** R6 surfaces the human / animal / data-privacy considerations up front, never in response to a reviewer.
- **NEVER skip the reporting-guideline pre-selection.** R9 commits the reporting standard (or the recorded `none exists`) before the downstream stages structure their outputs.
- **NEVER pre-commit a rigor floor below the target-venue ambition, and NEVER invent that ambition.** Phase 4 scales the rigor floor and the reproducibility-evidence outputs to the target-venue ambition per `skills/research-suite/references/advancement-gate.md` (R9); when the ambition is unnamed it is surfaced through the structured-inquiry channel, never guessed.
- **NEVER skip the validation gate.** All fifteen bars pass before the Handoff Manifest updates and `/research-design` may consume the proposal.

---

## Recommended Next Step

Invoke `/research-design` to operationalize the plan-of-record into a frozen study design — variables, controls, sample, instruments, power analysis, and the preregistration deposit — from the aims and the preregistration plan; `/research-design` is the pipeline successor that consumes `_inputs/proposal.md` alongside the research spec.
