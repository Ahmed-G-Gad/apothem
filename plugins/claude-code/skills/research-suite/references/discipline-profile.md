# Discipline Profile

Reference surface for the [`research-suite`](../SKILL.md) skill. Says what a
suite's discipline profile holds, how `/research-spec` finds each field, and how
the method family and the contribution type shape the thirteen stages. Loads
selectively, beside `SKILL.md`, so the router's entry-point stays tight.

The research pipeline serves any field: history, mathematics, materials,
economics, linguistics, health, engineering, computing, law, design, and the
rest. Apothem ships **no field bundles**. Each suite writes its own profile at
`{suite}/_inputs/discipline-profile.md`, filled from the host project, the
field's published sources and the user's answers. Every later stage reads the
profile instead of assuming one field's habits.

This surface adds operational detail to existing rigor mandates (R5, R7, R9 and
R10); it introduces no new R-mandate, and R1–R10 stays a closed set of ten.

## Profile fields

| Field | What it records | How `/research-spec` finds it |
|---|---|---|
| Field and sub-field | The discipline and the community the work speaks to | The mission, the host's existing papers or notes, then a question to the user when both are silent |
| Method family | One row of the table below, or two for mixed work | The question's form: does it estimate, explain, prove, build, interpret or review? |
| Contribution type | One of the types listed under Contribution types | The one-sentence contribution in [`novelty-check.md`](novelty-check.md) |
| Evidence norms | What the field accepts as support for this contribution type: the statistical convention, proof standard, replication norm or triangulation norm | Recent papers in the target venue and the field's methods guidance, cited per R1 |
| Frozen-plan form | The form R5 takes for this family (see the table below) | Derived from the method family; the user confirms |
| Reporting standard | The checklist, venue requirement or community convention the deliverable conforms to (R9), or `none exists` with the search that showed it | A search of the field's reporting guidance and the target venue's author instructions; dated and cited |
| Comparison protocol | How rival methods, readings or models are compared: the field's accepted protocol, or the opt-in stochastic-method comparison in [`empirical-comparison-rigor.md`](empirical-comparison-rigor.md) | The evidence norms; the user confirms an opt-in protocol |
| Venue shape | The target venue or audience and its shape (a journal, a conference, a monograph chapter, a thesis, a report, a grant, a preprint), with a backup | [`venue-profiles.md`](venue-profiles.md) for the generic shapes; the venue's live author guidelines when one is named |
| Abstract form | Structured, unstructured, or the venue's own form, with its word limit | The venue's author guidelines, else the field's common form |
| Notation and format | Mathematical notation conventions, citation style, the source format (LaTeX, Markdown with math, a word-processor template) | The host project first (an existing `.tex` tree means LaTeX), then the venue |
| Ethics and approvals | The review, consent, permit, licence or community approval the work needs (R6) | The field's norms and the user's institution, asked when silent |
| Skipped stages | Each stage the mission does not need, with its reason | The method family table below; the user confirms |

A field the sources and the user cannot settle stays open as a
`TODO(clarify)` line in the profile and routes through structured inquiry per
`rules/authority-inquiry.md`. Nothing in the profile is guessed.

## Contribution types

The contribution type sets the bar R7 applies and the novelty test in
[`novelty-check.md`](novelty-check.md). This list is the one vocabulary: the
spec, the profile, the novelty record and the handoff manifest's
`research.contribution-type` field all use these values.

| Value | Contribution | Evidence it needs |
|---|---|---|
| `method` | A new method or technique: a new way to do something | A fair comparison against the strongest current baselines |
| `mechanism` | A mechanism or explanation: why something happens | A test that rival explanations fail |
| `empirical-finding` | New observations or measurements of a population, material, place, event or system (a cohort, case, field or laboratory study) | The design that rules out the main alternatives, with the uncertainty of each estimate |
| `dataset-or-resource` | A dataset, corpus, collection, edition, instrument or tool others can use | Documented provenance, coverage and quality checks |
| `design` | An application or artefact built and evaluated for a purpose | The evaluation against the stated requirements |
| `proof` | A theorem, bound, construction or model property | A checked proof, with any gap stated |
| `interpretation` | A reading of sources, texts, practices or data | Triangulation across independent sources and the disconfirming cases the reading survives |
| `position` | An argued view on what a field should believe or do | The strongest counter-arguments stated and answered, each premise cited |
| `synthesis` | An organised account of existing work (a review or meta-analysis) | A reproducible search and an explicit appraisal |
| `replication` | A repeat of earlier work | The original protocol, the reproduced outcome and an explanation of any difference |

## Method families

Each family names the form the frozen plan takes (R5), the evidence it needs
(R7), and how the stages adapt. "Skippable" means `/research` may skip the stage
when the mission does not need its output, with the reason recorded in the
handoff manifest's `skipped-stages` list; no stage is skipped silently.

| Method family | Frozen plan (R5) | Evidence (R7) | How the stages adapt | Skippable stages, with the usual reason |
|---|---|---|---|---|
| Confirmatory quantitative | A preregistered analysis plan | Effect sizes with uncertainty; the planned tests | All stages run as written | Proposal (no funding sought) |
| Observational | A registered or dated analysis plan with the confounders named | Estimates with uncertainty; sensitivity to unmeasured confounding | Design records the sampling frame instead of allocation; experiment becomes data collection or extraction | Proposal (no funding sought) |
| Qualitative | A stated sampling, coding and reflexivity plan | Saturation or sufficiency argument; negative cases; audit trail | Design records the sampling and coding plan; analysis reports themes with their evidence, not tests | Proposal (no funding sought) |
| Mixed | Both plans, with the point where they meet | The evidence of each strand, plus how they agree or conflict | Design and analysis carry one section per strand and a joint section | Proposal (no funding sought) |
| Formal or proof | A stated conjecture and proof plan, with the assumptions | A checked proof; counterexample search for any claimed bound | Experiment becomes proof work and checking (by hand, or with a proof assistant where the field uses one); analysis records what is proved and what stays open | Theory (the formal model is the theory); proposal (no funding sought) |
| Computational benchmark | A frozen benchmark protocol: data splits, metrics, baselines, budgets and seeds | A fair comparison on more than one dataset or metric, with uncertainty | All stages run; design reproduces the strongest baselines first | Theory (the method needs no conceptual framework beyond the related work); proposal (no funding sought) |
| Design build-and-evaluate | Stated requirements and an evaluation plan | Evaluation against the requirements, with users or test cases | Experiment builds and evaluates; analysis reports the evaluation | Theory (a design rationale stands in); proposal (no funding sought) |
| Systematic review | A registered or dated review protocol | A reproducible search, screening record and appraisal | Sources and synthesis carry the work; design, experiment and analysis cover any quantitative synthesis | Design, experiment and analysis (narrative review only); proposal (no funding sought) |
| Argument-based | A stated thesis and the sources and counter-arguments the argument must meet | Triangulation across independent sources; the strongest counter-argument answered | Design records the source plan; experiment becomes archival or textual work; analysis records the argument and its tests | Proposal (no funding sought); theory (the argument is the frame) |

Publish and disseminate are skippable when the deliverable is not going to a
venue or audience (for example, an internal report); review is never skipped,
because the improvement loop in `commands/research.md` depends on it.

## Opt-in profiles

Two shapes ship as profiles a suite may choose, never as defaults:

- **Stochastic-method comparison.** The repetition, summary-statistic and rank-test protocol in [`empirical-comparison-rigor.md`](empirical-comparison-rigor.md) §Opt-in stochastic-method comparison. A profile picks it when the methods compared are randomized and run on a shared set of instances.
- **Generic venue shapes.** The shapes in [`venue-profiles.md`](venue-profiles.md). A profile picks the closest shape when no named venue is given, or when the named venue's guidelines cannot be fetched.

## Bindings

- **Drives →** ● The `_inputs/discipline-profile.md` file `/research-spec` writes. ● The frozen-plan form at `/research-design` (R5). ● The evidence bar at `/research-analysis` and the advancement gate (R7). ● The reporting standard at `/research-paper`, `/research-review` and `/research-publish` (R9). ● The skipped-stages list `/research` records.
- **Satisfies →** ● The [`research-suite`](../SKILL.md) skill's reference-surface obligation (the discipline profile loads selectively, beside the router).
- **Established by ↑** ● [`research-suite/SKILL.md`](../SKILL.md) (the knowledge surface this reference extends). ● [`references/rigor-mandates.md`](rigor-mandates.md) (R5, R7, R9 and R10, which this surface operationalizes).
- **Cross-bound with ↔** ↔ [`references/novelty-check.md`](novelty-check.md) (the contribution type). ↔ [`references/empirical-comparison-rigor.md`](empirical-comparison-rigor.md) (the opt-in stochastic-method comparison). ↔ [`references/venue-profiles.md`](venue-profiles.md) (the generic venue shapes). ↔ `rules/authority-inquiry.md` (questions when the host and the sources are silent).
