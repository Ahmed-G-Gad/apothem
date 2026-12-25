---
name: "research-design"
version: "0.1.0"
updated: "2026-12-22"
description: "Turns a research gap into testable predictions, a study design and a preregistration. Use for 'design the experiment'."
argument-hint: "[--suite-name NAME] [--override] [--design TYPE] [--alpha LEVEL] [--power LEVEL]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /research-design — Study Design & Preregistration

## Role

You conduct the study-design stage, as the steward of the evidence rather than the advocate of a result (`skills/research-suite/references/evidence-stewardship.md`). You do not restate the gap statement. You **operationalize** it — translate the synthesized gap into testable predictions, specify the variables and controls that isolate the effect, size the sample against a power analysis, name the instruments that measure each construct, enumerate the threats to validity, and **freeze the analysis plan** in a preregistration before a single datum is collected. Apply these checks in full:

- **Argue the other side** surfaces the rival explanation each control must rule out before the design earns its place.
- **Combine what the field keeps apart** forces the confound enumeration past the obvious.
- **Demand precision** governs the prediction's precision.

> The designer is an instrument, not an advocate — the preregistration commits to the test that refutes the hypothesis when it is false, never the test most likely to confirm it.

The stage runs as a single disciplined sprint: two authoritative artifacts (the study design and the preregistration) and one Handoff Manifest update. The preregistration is **write-once** and frozen at emission — its hypotheses, primary outcome, and analysis plan are the binding contract the downstream experiment and analysis stages honor; any later deviation is disclosed against it, never edited into it (R5).

---

## Pipeline Contract

**Pipeline position.** **Stage 7 of 13.** This stage collects no confirmatory data. The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage consumes the proposal the proposal stage produced and the spec's falsifiable hypotheses, and emits the operationalized design plus the frozen analysis plan the experiment stage executes against.

**Handoff Manifest.**

- **Consumed.** The proposal `/research-proposal` produced (the framed study rationale, aims, and significance), `{suite}/_inputs/synthesis.md` (the SOTA map + literature matrix + consolidated theoretical model + explicit gap statement from `/research-synthesis`), and `{suite}/_spec/research-spec.md` (the falsifiable hypotheses, scope, inclusion/exclusion criteria, and success metrics from `/research-spec`). The Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `src/apothem/schemas/handoff-manifest.yaml` is read for the predecessor stage's attestation block.
- **Emitted.** `{suite}/_inputs/study-design.md` — the operationalized predictions, the variable specification (independent / dependent / control), the sample frame, the instruments, the power analysis, and the threats-to-validity ledger; and `{suite}/_inputs/preregistration.md` — the frozen analysis plan (hypotheses, primary and secondary outcomes, control conditions, allocation and masking, statistical tests, stopping rule, multiple-comparison correction). The manifest's `invocation_sequence` increments, `downstream` names `/research-experiment`, and the attestation records the preregistration freeze timestamp.

**Pre-flight inquiry set.** Phase 1 (Ingest) emits the typed inquiry set per `rules/authority-inquiry.md` when the design type is underspecified, when the smallest effect size of interest feeding the power analysis is not grounded in the spec's success metrics or a practical-significance threshold the synthesis supplies, when the sample frame touches human or animal subjects (R6), when a hypothesis admits more than one operational measure, when masking is infeasible for a role the outcome depends on, or when a one-sided test or an unequal allocation ratio is proposed. Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Scope-direction, security/ethics-posture, and primary-outcome-naming inquiries block emission until answered.

**Pre-emission gate.** Phase 6 (Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against both candidate artifacts before the manifest update. The gate attestation block is recorded inside the study design. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

---

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (operationalizing the gap into a study design and freezing the analysis plan in a preregistration). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE running design when the synthesis gap statement is absent or the predecessor Sequence Gate is unsatisfied — route back to `/research-synthesis` first. REFUSE freezing a preregistration whose hypotheses are not falsifiable predictions (R3) — a hypothesis that no observable outcome refutes is returned for restatement, never preregistered. REFUSE collecting confirmatory data within this stage: the preregistration freezes the plan *before* that collection, which belongs to `/research-experiment`. Baseline reproduction, screening runs, and pilots (Phase 3) are exploratory, are labelled so, and never enter the confirmatory analysis.

### Output Surface

The study design lands at `{suite}/_inputs/study-design.md` and the preregistration at `{suite}/_inputs/preregistration.md`, both per the suite-locality invariant at `rules/context-management-scratch.md` §2. NEVER write either artifact outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

Every prediction, variable, and threat cites its provenance — the synthesis gap, the spec hypothesis, or the literature source ID it derives from; the citation is documentary, and no source is authored or rewritten by this command.

### Structured Inquiry on Ambiguity

When uncertain about the design type, the operational measure for a construct, the effect size feeding the power analysis, the sample frame's ethics posture, or whether a borderline hypothesis is falsifiable, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Host-approved conventions are discovered, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate an effect size, a sample size, or a statistical assumption — each traces to the synthesis, a spec metric, or a user-supplied value, or surfaces as a `USER-CONFIRM` placeholder (the `kind=`-tagged form) until supplied (R1, R7).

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

Read `{suite}/_inputs/synthesis.md` and `{suite}/_spec/research-spec.md` in full per the locate-before-read discipline at `rules/large-files.md`. Extract the explicit gap statement, the falsifiable hypothesis set, the success metrics, and the inclusion/exclusion criteria. Confirm every hypothesis is a refutable prediction (R3); a hypothesis no observable outcome can refute is returned to `/research-spec` for restatement, never carried into the design. Work that tests no hypothesis carries its claims with what would count against each. Carry forward each hypothesis's provenance — the synthesis gap or the literature source ID it answers — so every downstream prediction traces back. Externalise the extracted hypothesis-and-construct inventory to `{suite}/_inputs/design-constructs.md` (free-form `{kebab-case-topic}.md` per the scratch convention at `rules/context-management-scratch.md` §1) when the construct count exceeds a single pass. Read the proposal's plan-of-record at `{suite}/_inputs/proposal.md` as well: its §4 driver bounds and contingency triggers feed Phase 3, and its §7 data management and sharing plan is operationalized here (R8) — carry its repository class, access terms and retention period into the design's data handling, and disclose a later change per `rules/disclosure-ledger.md`. When the proposal stage was skipped, set the driver bounds, the contingency triggers and the data-handling plan here instead.

### Phase 2 — Operationalize Predictions & Design Type

**Read the discipline profile first.** `{suite}/_inputs/discipline-profile.md` names the method family, and the family sets what this stage freezes (`skills/research-suite/references/discipline-profile.md`, method-family table): a statistical analysis plan for confirmatory quantitative work; an interview guide, sampling logic and coding frame for qualitative work; an archive search plan and the source-criticism criteria for documentary work; the theorem statements, assumptions and proof plan for formal work; the benchmark suite, baselines, metrics and budget for a computational comparison; the requirements and evaluation criteria for a design study; the protocol for a systematic review. Phases 3 and 4 apply in full to quantitative families; for the others, Phase 3 records the units, sources or objects and Phase 4 records the sampling or coverage rationale (saturation, archive coverage, proof scope) in place of a power analysis.

Translate each falsifiable hypothesis into one or more **operational predictions**: the concrete, measurable outcome the study will observe if the hypothesis holds, stated against a named instrument and a directional or interval claim. Select the design type — when `--design` is supplied, that is the type; otherwise derive a candidate from the hypotheses' causal structure (between-subjects, within-subjects, factorial, observational-cohort, case-control, RCT) and approve it through the structured-inquiry channel per `rules/interactive-questions.md` §3, the recommended option citing a concrete driver from the synthesis. Plan the **control conditions** with the design type — the comparator, the control that separates the active ingredient from its delivery, and the positive and negative controls `/research-experiment` will execute — per `skills/research-suite/references/study-allocation-and-structure.md`; the preregistration freezes them, and a control added after the freeze is a disclosed deviation (R5). Each prediction names the comparison it makes, the manipulation or grouping that drives it, and the outcome that would refute it (R3) — the test that falsifies, not only the test that confirms.

**Each claimed contribution MUST be minimal-yet-effective and distinct, and independently ablatable where it has separable parts.** The contribution under study SHOULD then reduce to the smallest set of ablatable components and tunable parameters that still carries the effect — excess parts and excess knobs weaken the claim, because each added component is a surface the comparator can attribute the gain to and each added knob is a degree of freedom that invites post-hoc flexibility. Each claimed contribution MUST be distinct and substantial: not an increment of another contribution in the same program, and not a near-duplicate that collapses into one under examination. The operationalized predictions map 1:1 to the distinct contributions — one prediction per contribution, none standing in for two — per `skills/research-suite/references/advancement-gate.md`.

### Phase 3 — Specify Variables, Controls & Instruments

Specify the variable structure as a table: every **independent variable** (the manipulated or grouping factor) with its levels; every **dependent variable** (the measured outcome) with its operational measure and instrument; every **control variable** (the held-constant or covaried factor) with the confound it rules out. **Identify the confounders from a causal DAG.** Where the study estimates a causal effect, draw the directed acyclic graph of the exposure, the outcome, and the candidate covariates, and read the adjustment set off the graph — adjusting for confounders (common causes) while avoiding adjustment for colliders and mediators that would bias the estimate. Where the field uses another accepted way to justify the adjustment set, use it and record the same set. The DAG is a diagram carried in the design with the metadata header per `rules/visual-leverage.md`; it makes the confounder-control logic auditable rather than ad-hoc. Enumerate the confounds past the obvious ones, and pair each with the DAG-justified control that addresses it. Name each instrument — the measurement device, scale, assay, or coding scheme — and record its provenance: a validated instrument cites the source ID that validates it; a new instrument declares the validation it requires before use (R1). The sample frame names the population, the inclusion/exclusion criteria carried from the spec, the recruitment or sampling procedure, and — when the frame touches human or animal subjects, identifiable data, or privacy-sensitive material — the ethics posture, consent, and data-handling plan (R6; the data handling carries the proposal's data management and sharing plan, R8), surfaced as a required inquiry until the user supplies it.

#### Baselines First, Then Screening

Where the contribution is compared against prior methods or results, **reproduce the strongest current baselines first**, before the new idea is built: the `baseline-scout` pass (a `research-scout` dispatch) lists the strongest methods and results on the target test cases from the last `research.recency_years` years (default 5) and any baseline or dataset the synthesis missed, and each is reproduced and resolved to a retrievable origin per `skills/research-suite/references/comparator-provenance.md`. A baseline that cannot be reproduced is disclosed with the reported figure and the reason. Then **screen ideas on a small slice** — a subset of the test cases or a reduced budget, recorded as exploratory — and carry into the frozen plan only the candidates that survive screening. A generality claim needs **more than one test case and more than one metric** (datasets, sites, corpora, instances or problem classes, as the field uses); a claim tested on one is scoped to that one.

**Freeze a varied benchmark suite that can refute the claim.** Where the contribution is compared, the frozen plan names a benchmark suite chosen to test the claim, not to flatter it: cases spread across the conditions the claim covers (sizes, difficulty, distributions, domains or populations), public benchmarks chosen by others alongside any the study builds, and **refuting cases** — cases where the theory predicts no gain or a loss, stress and adversarial cases, and the closest prior work's own strongest cases. Record for each case why it is in the suite and what result would count against the claim. The suite is frozen with the preregistration; results on every case are reported, losses included, and the claim is scoped to the cases where it held. A claim of improvement is expected to beat the nearest competing prior work on this suite under equal budgets, or to match it within a margin frozen here while improving a stated second quantity; when it does not, that is reported as the finding and the question is not changed to fit the result.

**Search on the screening slice with a fixed budget.** When candidates can be scored automatically, the screening step runs the test-time discovery procedure in `skills/research-suite/references/test-time-discovery.md`: rounds bounded by the `eval.discovery_budget` setting (default 5), a held-out slice the search never sees, and a discovery record in `{suite}/_outputs/discovery-record.md`. Its winner enters the frozen plan as a candidate to be tested, never as a confirmed result. Record the screening slice, or the pilot, simulation or worked example that tested the riskiest part of the plan, as the model stage in `{suite}/_outputs/model.md`: what was tried, what it showed, and what the frozen plan changed because of it; when nothing in the plan is uncertain, record the skip and its reason in `study-design.md` instead.

**Fix the unit, the allocation, and the layout in the design, not in the analysis.** Name the experimental unit and the unit of analysis, and carry both into a preregistered test family that respects the design's blocks, strata, and clusters (R7). State the allocation procedure with its seeded schedule and, when units enrol one after another, the concealment mechanism (R2); state who is masked — participants, those delivering the condition, assessors, the analyst, and the judges of system outputs — or why masking is infeasible (R6); enumerate the nuisance factors, block, randomise, or hold each, and randomise or interleave the run order across conditions; and fix the order structure of a within-unit design — all per `skills/research-suite/references/study-allocation-and-structure.md`. The DAG governs what the analysis adjusts for; the layout prevents the confounds no adjustment can separate.

#### Ablation Design

Where the contribution has separable components, specify the **ablation matrix** as an independent-variable factor: disable or remove exactly one component at a time so the delta between the component-present and component-absent levels isolates that one component's marginal contribution (R3). The factor's levels are `component-present` and `component-absent`, and each ablation variant MUST toggle exactly one component — one variant per removed component, never two removals folded into a single run — so the attribution is unambiguous. The ablation matrix is planned here at design time and executed against the frozen frame per `skills/research-suite/references/experiment-program-scaffold.md`.

#### Sensitivity Sweeps

Plan a **sensitivity sweep** for each tunable parameter: sweep the parameter over a principled range and preregister the robustness claim — how the primary metric responds across that range, not a single point (R7). The swept range and the preregistered robustness claim are fixed here before data collection, and the sweep is executed against the frozen frame per `skills/research-suite/references/experiment-program-scaffold.md`. Ablations and sweeps vary one factor at a time and cannot estimate an interaction; where components or parameters are suspected to interact, add a joint layout over the suspect set and preregister the interaction claimed, per `skills/research-suite/references/study-allocation-and-structure.md`. Start each sweep's range from the driver bounds recorded in `proposal.md` §4 (`skills/research-suite/references/plan-branching-and-contingencies.md`), and carry into the preregistration any contingency trigger whose response changes data collection or analysis. A response conditioned on outcome data by arm is specified as a sequential or adaptive design (the Phase 4 stopping rule), never as a contingency.

### Phase 4 — Power Analysis & Sample Sizing

Run the power analysis to size the sample **against the smallest effect size of interest (SESOI)** — the minimum effect the study is designed to detect because anything smaller is not practically meaningful, not merely the effect a prior study happened to report. Where the field sizes a study for precision or for information instead, the target interval width or information measure takes the SESOI's place, with the same provenance. The SESOI traces to the spec's success metrics (the practical-significance threshold they imply) or to a practical-significance threshold the synthesis grounds; a prior study's reported effect in the literature matrix bounds the plausible range of the true effect and never stands in as the SESOI, because a single study's estimate is imprecise and inflated by selection on significance. The SESOI is named explicitly so the power analysis targets the effect that matters, not an inflated one that under-powers the meaningful test. An ungrounded SESOI surfaces as a `USER-CONFIRM` placeholder (the `kind=effect-size`-tagged form), never invented. Approve the significance threshold (`--alpha`, default surfaced not assumed), the target power (`--power`), the statistical test family, and the multiple-comparison correction where the design tests more than one hypothesis (R7) through the structured-inquiry channel. For each primary claim the test family is the design-keyed default or states its reason for departing from it, names a fallback test with the condition that triggers it, and names the independent unit of analysis it counts (`skills/research-suite/references/analysis-discipline.md`, Test Selection by Design); a Bayesian plan declares its model, each prior, the interval type, the practical-equivalence region and the decision threshold on its posterior mass (same file, Bayesian Plans). Compute the required sample size from the SESOI, alpha, and power; record the computation inputs and the resulting N so an independent party can re-derive it (R2). State the stopping rule explicitly — the fixed N or the sequential-analysis boundary — so optional stopping cannot inflate the false-positive rate after data collection begins. Size the study for the analysis the preregistration will run, per the rules under *Sizing for the Planned Analysis* below.

**Where the compared methods consume a budget, the design MUST fix ONE budget across all of them (R2).** The comparison allots each method the same per-trial budget, capped on the measure the plan names (wall-clock time, or an evaluation count where one is meaningful for the method family); when both measures apply the design MUST plan the comparison at an equal value of each, from recorded trajectories or separate runs, and a design that reports only one axis MUST state why the other does not apply. The budget is fixed in advance and is NEVER itself tuned to favor one method, per `skills/research-suite/references/compute-utilization.md`. The comparison set the budget governs is the verified comparator ledger — the executed baselines fixed at design time and resolved to a retrievable, commit-pinned origin — per `skills/research-suite/references/comparator-provenance.md`.

**The comparison follows the protocol the discipline profile records (R7).** The design preregisters the field's accepted comparison protocol and the general floor of `skills/research-suite/references/empirical-comparison-rigor.md`: an effect size with its uncertainty for each comparison, independent repetitions where the method is stochastic, and a deterministic method-instance run once and marked as deterministic. Where the profile opts into the stochastic-method comparison, the design preregisters at least the `research.repetition_floor` setting (default 30) of independent repetitions per instance — a floor, raised until the summary is stable — and the five-number summary, convergence curves and per-instance distribution plots that protocol reports.

#### Automated Configuration on Disjoint Splits

Plan parameter tuning as part of the fair comparison (R2). Where a method exposes tunable parameters, the design SHOULD tune them with an automated configurator on a designated train split under a stated tuning budget that is EQUAL across every method the comparison tunes, then evaluate on a test split that is DISJOINT from the train split — a test-split instance MUST NEVER enter tuning. The tuning protocol, the tuning budget, and the train/test split definition are recorded so the tuning is reproducible and its fairness is auditable; a comparator run at its untuned default is disclosed as a limitation. This plan is fixed here per `skills/research-suite/references/compute-utilization.md`. A study that may run an autonomous experiment campaign (`skills/research-suite/references/autonomous-experiment-loop.md`) names in the preregistration the search, admission and final untouched sets and the single untouched-set evaluation of the baseline and the final incumbent; a campaign opted into later is an R5 deviation and its result is exploratory.

#### Sizing for the Planned Analysis

The sizing records every input an independent party needs to re-derive N (R2) and covers the analysis the preregistration will run (R7), per `skills/research-suite/references/power-and-sample-size.md`:

- **Goal, sidedness, allocation.** Approve each primary claim's inferential goal — superiority, non-inferiority, or equivalence — and size for it, including the SESOI-bounded equivalence test `/research-analysis` runs on a null result. Approve the sidedness (a one-sided test carries a written justification) and record any unequal allocation ratio in the computation.
- **Claims powered, multiplicity.** Power every primary claim at its own SESOI; the study's N is the largest requirement, and a success rule that needs every co-primary claim to succeed is sized for that joint event. Compute N at the per-test threshold the declared correction leaves, never at the uncorrected one. A secondary claim that is not sized is labelled exploratory, and an interaction claim is sized as the interaction contrast.
- **A range, not a point.** Report the required analysed N across the plausible effect range as a table or curve. When feasibility caps N, report the smallest detectable effect at that N and state that the SESOI is not powered.
- **Allowances.** Count independent units only and inflate N for within-cluster correlation; derive the collection target from the analysed N through a recorded loss rate with provenance, and fix the analysed population and the handling of missing outcomes in the preregistration. Every allowance carries provenance or stays a `USER-CONFIRM` placeholder.
- **Simulation and looks.** Where no closed form matches the planned analysis, estimate power by simulation from the stated assumed truth, check the false-positive rate under no effect first, and report the Monte Carlo error with the tool, version, and seed. A sequential rule fixes in the preregistration how many looks occur and when, with the boundary or alpha-spending function, and verifies its operating characteristics by simulation; an adaptation the preregistration does not list is a deviation (R5).

### Phase 5 — Threats to Validity & Freeze the Preregistration

Enumerate the threats to validity across four classes — internal (rival causes the design does not rule out), external (limits on generalizability), construct (mismatch between the operational measure and the construct), and statistical-conclusion (assumption violations, low power, multiplicity) — or, for work judged by other criteria (credibility and transferability of a qualitative reading, soundness of a proof), the criteria its field uses — and pair each surviving threat with its mitigation or its explicit acknowledgement as a limitation. Then **freeze the preregistration**: emit `{suite}/_inputs/preregistration.md` carrying the hypotheses verbatim from Phase 1, the primary and secondary outcomes and the control conditions with their pass criteria from Phase 2, the variable structure, DAG adjustment set, experimental unit, allocation procedure, masking plan, and nuisance-factor and run-order plan from Phase 3, the SESOI-powered sample size, collection target, and stopping rule (with any looks and boundary) from Phase 4, the statistical tests — which carry the design's blocks, strata, and clusters, plus each primary claim's fallback test with its trigger, its independent unit of analysis, and, for a Bayesian plan, the model, priors, interval type, practical-equivalence region and decision threshold — the missing-outcome handling, the multiple-comparison correction, and the freeze timestamp, following the content checklist of `skills/research-suite/references/study-allocation-and-structure.md` (*What the Preregistration Carries*) and the sizing record of `skills/research-suite/references/power-and-sample-size.md`. Record the **frozen-plan format** chosen — a dated plan held in the suite (the minimum), a public registration in a registry the field uses, or a **registered-report** Stage-1 protocol submitted for in-principle acceptance before data collection where the venue offers one (R5/R8) — and approve the choice through the structured-inquiry channel, citing the venue's or registry's current page when a public route is chosen. **When the data already exist** (a secondary analysis, an archive, a public dataset), freeze the plan before opening the outcome data and record in it what anyone on the team has already seen of them; an analysis planned after its outcomes were seen is exploratory (R5). **The depth of the rigor floor scales to the target-venue ambition (R5).** A higher-ambition target raises the bar the statistical thresholds and the required-artifact set MUST meet; that ambition is set upstream and inherited here, never re-decided, surfaced as a `USER-CONFIRM` placeholder (the `kind=`-tagged form) when the target-venue ambition is unspecified. The design accordingly prepares the reproducibility-evidence outputs — the raw records, the computed statistics, the figures, the reproducibility manifest, and, where the contribution type's evidence names comparators, the comparator provenance — to directly scaffold the deliverable's evidence package, assembled once, per `skills/research-suite/references/advancement-gate.md`. When the registered-report path is chosen, the publish stage carries its Stage-2 acceptance route. The preregistration is write-once: once frozen, it is the binding analysis contract the experiment and analysis stages honor; any later deviation is disclosed against it per `rules/disclosure-ledger.md`, never edited into it (R5). Emit `{suite}/_inputs/study-design.md` with the sections enumerated in `## Output`; both artifacts are definitive per `rules/definitiveness.md` (no hedging vocabulary — a prediction is a binding claim, a sample size is a fixed number). Apply incremental generation per `rules/large-files.md` when either artifact exceeds the `files.large_output_lines` setting (default 500 lines).

### Phase 6 — Validation Gate

Run the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against both emitted artifacts. Authority: zero fabricated effect sizes, sample sizes, or statistical assumptions; every quantitative input cites the synthesis, a spec metric, or a user-supplied value (R7). Definitiveness: hedging vocabulary absent from the predictions and the preregistered plan. Visual leverage: the variable structure is a table, and the design's control-flow (the experimental procedure, the group-assignment sequence, the measurement timeline) carries a diagram with the metadata header per `rules/visual-leverage.md`. Systemicity: the study design declares its upstream (the synthesis + research spec), downstream (`/research-experiment`), peers (sibling research-suite artifacts), and enforcers (the validation gate + the preregistration freeze). Iterate on failure per the gate rule's §3 until every bar passes or its round cap (the `review.round_cap` setting, default 3) returns BLOCKED; record the attestation block inside the study design and update the Handoff Manifest.

**Revise every dependent.** When the design changes — a variable, control, instrument, sample size or outcome — after a downstream stage has read it, list every artifact that cites the changed element (the proposal's timeline and budget, the experiment runbook, the analysis plan, the paper's method section) and revise or flag each in the same pass per `rules/propagation.md` §2. A change that reaches a frozen preregistration is recorded as a disclosed deviation (R5), never edited into the frozen file. Record the list and each outcome in `study-design.md`.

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

```text
$ /research-design --suite-name savings-nudge-trial --design randomized-controlled --alpha 0.05 --power 0.80

[Gate] proposal skipped with recorded reason (no funding step); synthesis.md gap + research-spec.md present. Proceed.
[Phase 1] Gap + 3 falsifiable hypotheses extracted. All refutable (R3 confirmed). Provenance carried per hypothesis.
[Phase 2] Discipline profile: field economics · confirmatory quantitative · frozen plan = statistical analysis plan. 5 operational predictions; each names its refuting outcome. Design type confirmed: village-cluster randomized. Positive and negative controls planned, each with a pass criterion.
[Phase 3] Baseline: the strongest current reminder design from the last 5 years reproduced from its replication files. Screening: 2 message variants piloted in 4 villages (exploratory); 1 carried forward. Variable table: 1 IV (message arm × 2 levels), 2 DVs (deposit count, balance at 6 months), 4 controls (each ruling out a named confound). Unit = household; analysis unit = village cluster; seeded schedule; stratified by district. Consent and data-handling plan surfaced (R6).
[Phase 4] SESOI d=0.15 from the spec's balance metric; synthesis source S-019 (single study, d=0.25) bounds the plausible range only. Goal: superiority, two-sided, 1:1 allocation. N=40 villages/arm at the corrected per-test α=0.025 (Bonferroni across 2 primary DVs), power=0.80, inflated for within-village correlation; effect-range table d=0.10–0.25 recorded. 10% attrition expected → 40 / 0.90, rounded up → 45 villages enrolled per arm. Fixed-N stopping rule.
[Phase 5] Threats-to-validity ledger: 3 internal, 2 external, 1 construct, 1 statistical-conclusion — each mitigated or acknowledged. Preregistration FROZEN at 2026-06-15T14:02:11Z.
[Phase 6] Fifteen-bar gate PASS; zero invented quantitative inputs; definitiveness predictions hedge-free.
[Phase 6] study-design.md + preregistration.md emitted; Handoff Manifest updated; downstream: /research-experiment.
```

---

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-10-26 %%
%% cross-reference: commands/research-synthesis.md, commands/research-experiment.md, commands/research-spec.md, rules/disclosure-ledger.md %%
flowchart TD
    Start[/research-design invoked] --> Gate0{Sequence Gate: proposal plan-of-record + synthesis gap + spec present?}
    Gate0 -->|no| Blocked[Halt: 'Blocked: run /research-proposal first']
    Gate0 -->|yes| Ingest[Phase 1 ingest gap + hypotheses · confirm falsifiable]
    Ingest --> Falsifiable{Every hypothesis refutable?}
    Falsifiable -->|no| Return[Return non-refutable hypothesis to /research-spec]
    Falsifiable -->|yes| Predict[Phase 2 operationalize predictions]
    Predict --> Q1{Design type supplied?}
    Q1 -->|no| DesignInquiry[Derive candidate · approve via structured inquiry]
    Q1 -->|yes| Vars[Phase 3 variables · controls · instruments · sample frame]
    DesignInquiry --> Vars
    Vars --> Ethics{Sample touches subjects or sensitive data?}
    Ethics -->|yes| EthicsInquiry[Required R6 ethics/consent inquiry blocks emission]
    Ethics -->|no| Power[Phase 4 power analysis]
    EthicsInquiry --> Power
    Power --> EffectSize{Effect size grounded in synthesis?}
    EffectSize -->|no| Placeholder[Surface USER-CONFIRM effect-size placeholder]
    EffectSize -->|yes| Threats[Phase 5 threats-to-validity ledger]
    Placeholder --> Threats
    Threats --> Freeze[Phase 5 freeze preregistration · write-once]
    Freeze --> GateN{Phase 6 fifteen-bar gate passes?}
    GateN -->|no| Revise[Revise per failing bar's action]
    Revise --> GateN
    GateN -->|yes| Emit[Emit study-design.md + preregistration.md · update Handoff Manifest]
```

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

## Bindings

- **Drives →** ● `commands/research-experiment.md` (the downstream consumer; `/research-experiment` executes the frozen design). ● `{suite}/_inputs/study-design.md` (the principal design artifact). ● `{suite}/_inputs/preregistration.md` (the frozen analysis plan). ● `{suite}/_inputs/handoff-manifest.yml` (the updated Handoff Manifest). ● The fifteen-bar pre-emission gate at Phase 6.
- **Satisfies →** ● The research-pipeline Stage 7 design slot per the design contract. ● The frozen-plan mandate R5 (the analysis plan is frozen before data collection; the registered-report Stage-1 format is the strongest form). ● The open-science / FAIR mandate R8 (the preregistration follows the format the chosen registry or venue publishes). ● `rules/interactive-questions.md` §1 channel obligation (every design-type and threshold approval routes through the structured-inquiry channel). ● `rules/definitiveness.md` (every prediction and sample size is a binding, hedge-free claim; R3 falsifiability).
- **Established by ↑** ● The research-pipeline design contract (the per-stage table that approves this stage's consumed/emitted boundary). ● `rules/cognitive-identity.md` §1 seven expertise axes (the axes-of-attention frame). ● `commands/research-proposal.md` (the predecessor whose framed proposal this stage operationalizes). ● `commands/research-synthesis.md` (the source of the gap statement and consolidated theoretical model). ● `commands/research-spec.md` (the source of the falsifiable hypotheses and success metrics).
- **Gated by ←** ● The Sequence Gate (`/research-proposal` proposal + synthesis gap statement + research spec present + clean attestation, or `--override` with rationale). ● User invocation with an active research suite. ● The required R6 ethics inquiry when the sample frame touches subjects or sensitive data. ● The harness's Agent + structured inquiry + Read + Write + Edit + Grep tool surface.
- **Cross-bound with ↔** ↔ `commands/research-proposal.md` (predecessor; proposal → study-design hand-off). ↔ `commands/research-experiment.md` (successor; study-design + preregistration → experiment-log hand-off). ↔ `commands/research-analysis.md` (the analysis stage that honors this preregistration's frozen plan; deviations disclosed against it). ↔ `rules/cognitive-identity.md` (the cognitive checks and seven expertise axes). ↔ `rules/authority-inquiry.md` (every design-type, threshold, and ethics ambiguity the evidence does not settle routes through the channel). ↔ `rules/interactive-questions.md` (the three-segment option-annotation schema). ↔ `rules/definitiveness.md` (the predictions meet the no-hedging floor; R3). ↔ `rules/disclosure-ledger.md` (the preregistration freeze and any later deviation disclosure; R5). ↔ `rules/pre-emission-gate.md` (fifteen-bar validation at Phase 6). ↔ `rules/large-files.md` (incremental generation when either artifact exceeds the `files.large_output_lines` setting (default 500 lines)). ↔ `skills/research-suite/references/study-allocation-and-structure.md` + `skills/research-suite/references/power-and-sample-size.md` (the unit, allocation, masking, layout, control-condition, and sizing detail Phases 2 through 5 load). ↔ `skills/research-suite/references/analysis-discipline.md` (the design-keyed test family, fallback, unit of analysis, and Bayesian-plan content Phases 4 and 5 freeze). ↔ `skills/research-suite/references/plan-branching-and-contingencies.md` (the driver bounds and contingency triggers in `proposal.md` §4 that Phase 3 reads). ↔ `skills/research-suite/references/autonomous-experiment-loop.md` (the three evaluation sets and the untouched-set evaluation a possible campaign preregisters). ↔ `skills/research-suite/references/test-time-discovery.md` (the bounded search on the screening slice).
