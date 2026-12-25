# Thirteen-Stage Research Lifecycle

Reference surface for the [`research-suite`](../SKILL.md) skill. Houses the
thirteen-stage lifecycle and the per-stage invoking-surfaces table the
`/research` pipeline stages chain against. Loads selectively, beside
`SKILL.md`, so the router's entry-point stays tight.

The `/research` pipeline stages chain through thirteen stages by Sequence
Gates and Handoff Manifests, mirroring the `/plan` pipeline. The
chain is `/research-ideate → /research-spec → /research-theory →
/research-sources → /research-synthesis → /research-proposal →
/research-design → /research-experiment → /research-analysis → /research-paper
→ /research-review → /research-publish → /research-disseminate`. Resolving
this surface yields the lifecycle in one fixed order — the same cold
invocation always yields the same load:

1. `/research-ideate` — problem space → `_inputs/ideation.md` (problem formulation, question generation, scan for invalidated prior hypotheses, novelty check, hypothesis backlog).
2. `/research-spec` — raw question → `_spec/research-spec.md` (contribution type and acceptance criteria, falsifiable hypotheses, scope, criteria, metrics) + `_spec/mission.md` (verbatim) + `_inputs/discipline-profile.md`.
3. `/research-theory` — spec → `_inputs/theory.md` (conceptual, interpretive or formal framework, theory-of-change where causal, defined constructs and their relations per R10). Skippable with a recorded reason.
4. `/research-sources` — spec + theory → `sources/<id>.md` + `_inputs/source-ledger.md` (discovery via `research-scout`, extraction per [`source-discovery.md`](source-discovery.md)).
5. `/research-synthesis` — ledger + sources → `_inputs/synthesis.md` (SOTA map, gap statement; `fact-checker`-verified; uses the synthesis procedure of `knowledge-wiki`).
6. `/research-proposal` — synthesis + theory → `_inputs/proposal.md` (objectives → plan-of-record with checkable aims, feasibility, resource and risk plan, contribution and use path per R10, preregistration plan per R5, reporting-standard pre-selection per R9). Skippable with a recorded reason when there is no funding or approval step.
7. `/research-design` — proposal + spec → `_inputs/study-design.md` + `_inputs/preregistration.md` (baselines first, frozen plan in the method family's form per R5).
8. `/research-experiment` — design + preregistration → `_outputs/experiment-log.md` + raw data + `_outputs/reproducibility-manifest.md` (R2).
9. `/research-analysis` — raw data + preregistration → `_outputs/analysis.md` + figures/tables (the evidence the contribution type needs per R7; deviations disclosed).
10. `/research-paper` — synthesis + design + analysis → the paper deliverable at a host-natural location (every citation verified per R4; the discipline's reporting standard per R9).
11. `/research-review` — paper → `_outputs/review-report.md` (adversarial, refute-by-default reviewer scorecard + severity-triaged revisions; `--rebuttal` and `--recover` after a venue decision). Never skipped.
12. `/research-publish` — paper + review report → venue-formatted submission package + `_outputs/publication-record.md` + archival/DOI plan (FAIR deposit per R8), gated on the submission-readiness check. Skippable with a recorded reason for internal reports.
13. `/research-disseminate` — publication record → `_outputs/dissemination-plan.md` (post-acceptance dissemination, preprint, archival, reach and impact tracking where warranted, registered-report stage-2 per R8). Skippable with a recorded reason.

**Improvement loop.** Under `/research`, when the analysis or the review shows the acceptance criteria are not met, the pipeline routes back to `/research-design` or `/research-experiment`, records the round in `_outputs/loop-record.md` and the manifest's `loop-round`, and stops at the `research.max_rounds` setting (default 3) with a BLOCKED report. **Skipped stages** are listed in the manifest's `research.skipped-stages` with their reasons; a successor's Sequence Gate reads that record as satisfying the predecessor ([`discipline-profile.md`](discipline-profile.md)).

**The general stage chain.** The thirteen stages are the research form of the stage chain in `rules/stage-files.md` §1 (intent, spec, design, plan, model, build, verify, review, release, signal), so a research suite resumes and hands over like any other piece of work:

| General stage | Research stages and the file each writes |
|---|---|
| Intent | `/research-spec` saves `_spec/mission.md` verbatim |
| Spec | `/research-ideate` and `/research-spec` (`_spec/research-spec.md`) |
| Design | `/research-theory`, `/research-sources`, `/research-synthesis` and `/research-design` (`_inputs/study-design.md`) |
| Plan | `/research-proposal` (`_inputs/proposal.md`) and the frozen `_inputs/preregistration.md` |
| Model | The pilot: a small working model of the riskiest part (a screening slice, simulation, worked example or pilot run) and what it showed, in `_outputs/model.md`, run by `/research-design` before the plan is frozen; any scored search on it follows [`test-time-discovery.md`](test-time-discovery.md). Skipped, with the reason recorded in `study-design.md`, when nothing in the plan is uncertain. |
| Build | `/research-experiment` (`_outputs/experiment-log.md`) |
| Verify | `/research-analysis` (`_outputs/analysis.md`) |
| Review | `/research-paper` and `/research-review` (`_outputs/review-report.md`) |
| Release | `/research-publish` (`_outputs/publication-record.md`) |
| Signal | `/research-disseminate` (`_outputs/dissemination-plan.md`); reviews, citations and replications it records open the next `/research-ideate` |

Each stage's surface anchor (its Step-0 consumption point in the Invoking
Surfaces table below) resolves against this skill's `research-template.md` by
path. A cold stage that cannot resolve this skill STOPs per the Resolution &
Recovery clause; it does not proceed on assumed context.

## Invoking Surfaces

The thirteen `/research` pipeline stages consume this skill's
`research-template.md` by direct path resolution:

| Command | Consumption point | What the command reads |
|---------|-------------------|------------------------|
| `/research-ideate` | Step 0 (surface anchor) | R3 / R10 mandates governing problem formulation, question generation, and invalidated-prior-hypothesis scanning |
| `/research-spec` | Step 0 (surface anchor) | R1 / R3 / R4 mandates governing question framing and falsifiable-hypothesis authoring; operationalizing detail: [`references/discipline-profile.md`](discipline-profile.md) |
| `/research-theory` | Step 0 (surface anchor) | R10 conceptual-framework / theory-of-change / construct-definition criteria |
| `/research-sources` | Step 0 (surface anchor) | R1 / R4 source-authority and citation-integrity criteria + source-ledger skeleton; operationalizing detail: [`references/comparator-provenance.md`](comparator-provenance.md) (executed-comparator provenance ledger), [`references/search-record.md`](search-record.md) (search record, study-level flow counts, risk-of-bias record) |
| `/research-synthesis` | Step 0 (surface anchor) | R1 / R4 adversarial-verification floor + synthesis / gap-statement structure; operationalizing detail: [`references/search-record.md`](search-record.md) (studies counted rather than reports; the search coverage a gap rests on) |
| `/research-proposal` | Step 0 (surface anchor) | R5 / R9 / R10 mandates governing objectives, checkable aims, contribution and use path, preregistration plan, and reporting-standard pre-selection; operationalizing detail: [`references/plan-branching-and-contingencies.md`](plan-branching-and-contingencies.md) |
| `/research-design` | Step 0 (surface anchor) | R3 / R5 / R7 mandates governing study design, preregistration, and power analysis; operationalizing detail: [`references/study-allocation-and-structure.md`](study-allocation-and-structure.md), [`references/power-and-sample-size.md`](power-and-sample-size.md), [`references/analysis-discipline.md`](analysis-discipline.md), [`references/experiment-program-scaffold.md`](experiment-program-scaffold.md), [`references/empirical-comparison-rigor.md`](empirical-comparison-rigor.md), [`references/compute-utilization.md`](compute-utilization.md), [`references/advancement-gate.md`](advancement-gate.md), [`references/test-time-discovery.md`](test-time-discovery.md) |
| `/research-experiment` | Step 0 (surface anchor) | R2 / R6 mandates governing reproducibility-manifest and ethics declarations; operationalizing detail: [`references/study-allocation-and-structure.md`](study-allocation-and-structure.md), [`references/plan-branching-and-contingencies.md`](plan-branching-and-contingencies.md), [`references/experiment-program-scaffold.md`](experiment-program-scaffold.md), [`references/compute-utilization.md`](compute-utilization.md), [`references/empirical-comparison-rigor.md`](empirical-comparison-rigor.md), [`references/autonomous-experiment-loop.md`](autonomous-experiment-loop.md), [`references/test-time-discovery.md`](test-time-discovery.md) |
| `/research-analysis` | Step 0 (surface anchor) | R5 / R7 mandates governing the frozen-plan analysis and the evidence the contribution type needs; operationalizing detail: [`references/analysis-discipline.md`](analysis-discipline.md), [`references/figure-integrity.md`](figure-integrity.md), [`references/empirical-comparison-rigor.md`](empirical-comparison-rigor.md), [`references/advancement-gate.md`](advancement-gate.md) |
| `/research-paper` | Step 0 (surface anchor) | R1 / R4 / R9 citation-verification and reporting-guideline floor + paper-section structure; operationalizing detail: [`references/blinding-and-disclosure.md`](blinding-and-disclosure.md), [`references/advancement-gate.md`](advancement-gate.md) |
| `/research-review` | Step 0 (surface anchor) | R1–R10 reviewer-scorecard rubric + severity-triage convention; operationalizing detail: [`references/rebuttal-and-recovery.md`](rebuttal-and-recovery.md), [`references/novelty-check.md`](novelty-check.md), [`references/submission-readiness.md`](submission-readiness.md), [`references/advancement-gate.md`](advancement-gate.md), [`references/empirical-comparison-rigor.md`](empirical-comparison-rigor.md), [`references/analysis-discipline.md`](analysis-discipline.md), [`references/figure-integrity.md`](figure-integrity.md), [`references/blinding-and-disclosure.md`](blinding-and-disclosure.md) |
| `/research-publish` | Step 0 (surface anchor) | R4 / R6 / R8 mandates governing the submission package, FAIR deposit, and archival/DOI plan; operationalizing detail: [`references/blinding-and-disclosure.md`](blinding-and-disclosure.md), [`references/figure-integrity.md`](figure-integrity.md), [`references/talk-and-poster.md`](talk-and-poster.md) |
| `/research-disseminate` | Step 0 (surface anchor) | R8 / R10 mandates governing dissemination, use and impact path, reach tracking, and registered-report stage-2; operationalizing detail: [`references/blinding-and-disclosure.md`](blinding-and-disclosure.md), [`references/talk-and-poster.md`](talk-and-poster.md) |

No agent invokes the skill directly; the `/research` pipeline commands are the
consumption surface.

## Bindings

- **Drives →** ● Every `/research` stage's lifecycle-order resolution and Handoff-Manifest chaining. ● Every stage's Step-0 surface-anchor consumption point.
- **Satisfies →** ● The [`research-suite`](../SKILL.md) skill's reference-surface obligation (the lifecycle + invoking-surfaces tables load selectively, beside the router).
- **Established by ↑** ● [`research-suite/SKILL.md`](../SKILL.md) (the knowledge surface this reference extends).
- **Cross-bound with ↔** ↔ `commands/research-ideate.md` … `commands/research-disseminate.md` (the thirteen consumer commands whose Step-0 anchors resolve this lifecycle). ↔ `agents/research-scout.md` + `agents/fact-checker.md` (the discovery / verification surfaces the stages dispatch). ↔ [`references/empirical-comparison-rigor.md`](empirical-comparison-rigor.md) + [`references/comparator-provenance.md`](comparator-provenance.md) + [`references/experiment-program-scaffold.md`](experiment-program-scaffold.md) + [`references/compute-utilization.md`](compute-utilization.md) + [`references/autonomous-experiment-loop.md`](autonomous-experiment-loop.md) + [`references/advancement-gate.md`](advancement-gate.md) + [`references/blinding-and-disclosure.md`](blinding-and-disclosure.md) + [`references/study-allocation-and-structure.md`](study-allocation-and-structure.md) + [`references/power-and-sample-size.md`](power-and-sample-size.md) + [`references/analysis-discipline.md`](analysis-discipline.md) + [`references/figure-integrity.md`](figure-integrity.md) + [`references/search-record.md`](search-record.md) + [`references/plan-branching-and-contingencies.md`](plan-branching-and-contingencies.md) + [`references/talk-and-poster.md`](talk-and-poster.md) (the operationalizing detail surfaces the stages load at Step 0). ↔ [`references/test-time-discovery.md`](test-time-discovery.md) (bounded search at the model and build stages). ↔ `rules/stage-files.md` (the general stage chain this lifecycle maps onto).
