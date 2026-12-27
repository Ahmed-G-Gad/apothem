# Study-Type Checks

Reference surface for the [`research-suite`](../SKILL.md) skill, read by
`/research-review` on its rigor and statistical-review axes, by
`/research-design` when it fixes a design, and by the `academic-reviewer` and
`research-architect` skills. Houses what each study type owes a reader:
constructs, sampling, statistical reporting, causal designs, surveys,
qualitative and mixed work, and the words a design licenses. Loads selectively,
beside `SKILL.md`, by section.

## Contents

- [The Universal Question](#the-universal-question)
- [Methods-Section Minimum](#methods-section-minimum)
- [Question Alignment](#question-alignment)
- [Construct Validity and Measurement](#construct-validity-and-measurement)
- [Sampling and Generality](#sampling-and-generality)
- [Statistical Reporting](#statistical-reporting)
- [Causal Inference](#causal-inference)
- [Trials](#trials)
- [Quasi-Experimental Designs](#quasi-experimental-designs)
- [Mediation and Mechanism](#mediation-and-mechanism)
- [Surveys and Questionnaires](#surveys-and-questionnaires)
- [Qualitative and Mixed-Methods Research](#qualitative-and-mixed-methods-research)
- [Longitudinal, Clustered and Network Data](#longitudinal-clustered-and-network-data)
- [Confirmatory and Exploratory Work](#confirmatory-and-exploratory-work)
- [Claim Language](#claim-language)
- [Remediation Patterns](#remediation-patterns)
- [Bindings](#bindings)

This surface adds operational detail to an existing rigor mandate: it
operationalizes **R7 — Evidence strength** (the evidence each design owes its
claim), with the prespecification checks serving **R5 — Plan frozen before
evidence**. It introduces no new R-mandate; R1–R10 is a closed set of ten.
Test choice, units, missing-data mechanisms and null readings are in
[`analysis-discipline.md`](analysis-discipline.md); allocation and masking are in
[`study-allocation-and-structure.md`](study-allocation-and-structure.md); the
common misreadings are in [`external-paper-checks.md`](external-paper-checks.md)
§11. This surface points to them and does not restate them.

Severity tags are those of `skills/academic-reviewer/SKILL.md`, Step 5. A
`/research-review` run records [CRITICAL], and a [MAJOR] on a main claim, as
HIGH; any other [MAJOR] as MEDIUM; and [MINOR] or [NIT] as LOW.

## The Universal Question

Does the design generate evidence that can support the claims the paper makes?
Check the alignment link by link: research question, construct definitions,
design, sample or data, measurement, analysis, results, interpretation, claims.
A paper fails methodologically when any link is missing, incoherent, or weaker
than the stated conclusion.

## Methods-Section Minimum

A reader can recover: the design and its rationale; population, setting, sampling
frame, recruitment, and inclusion and exclusion criteria; data sources and the
collection period; measures, instruments, coding, operational definitions and
transformations; the intervention or exposure; outcomes, with primary apart from
secondary; the statistical model, covariates, assumptions and software; handling
of missing data and multiplicity; sensitivity and robustness checks; ethics
approval, consent and privacy where relevant; and the preregistration or analysis
plan where one applies.

When an element matters to the central claim and is missing, assign [MAJOR] or
[CRITICAL] by repairability and name the element. "Improve the methods" is not a
finding.

## Question Alignment

A strong question names the population, phenomenon, intervention or exposure,
comparison, outcome, setting and horizon; matches a design that can answer it;
rests on a real gap; and is framed at the right strength (descriptive,
associational, predictive, explanatory, causal).

Weak forms: "we explore X" with no estimand or decision it serves; "impact of X"
from cross-sectional correlations; "we propose a framework" with no evaluation
criteria; "we compare methods" with no task definition, metric rationale or
baseline fairness.

## Construct Validity and Measurement

- **Definition.** Constructs are defined before they are measured and can be told
  apart from their neighbours.
- **Operationalization.** The instrument captures the construct, not whatever was
  easy to collect.
- **Validity evidence.** Content, criterion, convergent, discriminant and
  structural validity; for use in several groups, measurement invariance and
  differential item functioning; in an experiment, a check that the manipulation
  worked.
- **Reliability evidence.** Internal consistency (Cronbach's $\alpha$, McDonald's
  $\omega$), test-retest, and agreement between raters, chosen per
  `analysis-discipline.md`, Test Selection by Design.

A main construct measured through a proxy that fits several phenomena: define the
construct, justify the proxy, add convergent or discriminant evidence, or narrow
the claim. [MAJOR]

## Sampling and Generality

Check the sampling frame, recruitment, weighting rationale, attrition and whether
it differs between groups, the period, and the setting. Red flags: a convenience
sample behind a broad population claim; exclusions applied after outcomes were
seen; unexplained attrition; "representative" with no evidence; small subgroups
over-interpreted.

**Constraints on generality.** A strong paper states the populations, stimuli,
settings and periods its result is and is not expected to hold for. Silent
generalization calls for that statement or a narrower claim. [MAJOR]

**Bias mechanisms to test by name.** Confounding; selection; survivorship;
attrition; recall; Berkson's bias; immortal time; collider conditioning;
confounding by indication; contamination between arms; post-treatment adjustment;
over-adjustment; outcome switching; analyst discretion. For each material one,
state the likely direction of the distortion when it can be inferred, and a
concrete remedy: redesigned sampling, inverse-probability weighting, negative
controls, placebo tests, or target-trial emulation.

## Statistical Reporting

- **Descriptives.** Sample size at each stage; denominators for percentages;
  distributions, not only means; missingness by variable; balance tables for
  group comparisons; units and coding.
- **Effect sizes and uncertainty.** Significance alone never suffices. Expect
  effects in interpretable units with a confidence, credible or prediction
  interval, the smallest difference that matters where one is known, and both
  absolute and relative effects for risks. Suitable measures include Cohen's $d$,
  Hedges' $g$, Cliff's $\delta$, Vargha-Delaney $A$, odds, risk and hazard ratios,
  partial $\eta^2$, and adjusted $R^2$.
- **Comparing two estimates.** The difference between significant and not
  significant is not itself significant (Gelman and Stern, 2006). A claim of
  "present in A, absent in B" or "moderated by" needs a direct interaction test or
  contrast. [MAJOR]
- **Interactions.** An interaction needs several times the sample of a comparable
  main effect; a common planning figure is four times for an interaction of equal
  size. A subgroup or moderation claim from one study is hypothesis-generating
  unless it was powered and tested directly. [MAJOR]
- **Power.** Expect a prospective calculation or a precision rationale, sized per
  [`power-and-sample-size.md`](power-and-sample-size.md), and a minimum detectable
  effect for an observational design.
- **Multiplicity.** Primary outcomes stand apart from secondary and exploratory
  ones; corrections or an ordered testing plan are used where they apply;
  exploratory findings are labelled. [MAJOR]
- **Model specification.** Check the model and link, distributional assumptions,
  nonlinearity, interactions, clustering, overdispersion or unequal variance,
  autocorrelation, separation, collinearity, identifiability and diagnostics. Ask
  for a model that fits the data-generating structure and the claim, not the most
  complex one.
- **Variance decomposition.** For stochastic models, simulations and learned
  models, expect variation across seeds, splits, initialization, ordering and
  hyperparameter selection. A single best run is inadequate: require the mean,
  the spread, an interval and a reason for the number of runs.
- **Robustness.** A check targets a credible threat: another operationalization or
  specification, influential observations removed, another missingness assumption,
  placebo outcomes, negative controls, other bandwidths or weights, sensitivity to
  unmeasured confounding. Weak robustness is a battery with no stated reason, a
  check that avoids the main threat, or selective reporting. Where analyst
  discretion is material, a multiverse or specification-curve analysis shows more.
- **Internal consistency.** Recompute what the reported numbers allow. The
  forensic screens and their limits are in
  [`integrity-signals.md`](integrity-signals.md); a hit is a request for source
  data, never a finding on its own.

## Causal Inference

**First principle.** A causal claim needs a causal design, or assumptions strong
enough to identify the estimand. Adjustment alone does not establish causality.
The *estimand* is the causal quantity targeted, *identification* is the set of
assumptions that recovers it from data, and a *causal diagram* (DAG) encodes the
assumed relations that guide adjustment.

**What each phrase needs.**

| Phrase | Evidence it needs |
| ------ | ----------------- |
| "associated with" | An observed association with uncertainty and a confounding caveat |
| "predicts" | Out-of-sample performance or temporal precedence |
| "explains" | Theory plus evidence that discriminates rival mechanisms |
| "causes", "effect of", "impact of" | Randomization, quasi-experimental identification, or explicit assumptions plus sensitivity |
| "mechanism" | Mediation evidence, temporal ordering, and tests of alternatives |

**Minimum checklist.** Treatment, outcome, population, horizon and comparator; the
estimand; the identifying assumptions; handling of confounders, mediators,
colliders and post-treatment variables; falsification, placebo, negative-control
or sensitivity checks; spillovers, interference, noncompliance and attrition.
Where causal language appears, name the strategy (randomized trial, instrumental
variables, regression discontinuity, difference-in-differences, synthetic control,
front-door, mediation, g-methods, target-trial emulation) and require sensitivity
to unmeasured confounding (E-value, Rosenbaum bounds, tipping point). Adjusting
for a variable downstream of the exposure can bias the effect: ask for a diagram,
the confounder and post-treatment distinction, and a justified adjustment set.
[CRITICAL]

**Diagram review.** Nodes cover the key pre-treatment confounders; arrows encode a
plausible direction; the adjustment set avoids mediators and colliders; the time
order is clear; unobserved confounders are acknowledged; the diagram justifies the
analysis and does not merely decorate it.

**Contribution statement for a causal paper.** "This paper estimates [estimand] of
[treatment] on [outcome] in [population], using [strategy] under [assumptions]; the
estimate matters for [audience] because [decision or theory it changes]."

## Trials

Beyond allocation and masking, check: compliance, crossover, contamination and
deviations; attrition and missing outcomes by arm; the intention-to-treat analysis
beside the per-protocol one; prespecified outcomes; harms; registration and access
to the protocol; and baseline balance, read without leaning on significance tests.

Critical: compromised randomization; undisclosed outcome switching; severe
differential attrition; an unmasked subjective outcome with no mitigation; missing
ethics approval or consent.

## Quasi-Experimental Designs

| Design | Check | Red flags |
| ------ | ----- | --------- |
| Difference-in-differences | Treated and comparison groups; pre-treatment trends and an event study; adoption timing; spillovers; other windows and comparators; heterogeneity-robust estimators for staggered adoption | Naive two-way fixed effects under staggered adoption |
| Regression discontinuity | Forcing variable and cutoff; density test for manipulation; covariate balance near the cutoff; justified bandwidth; local interpretation; sensitivity to bandwidth and polynomial order | High-order polynomials; global claims |
| Instrumental variables | Relevance with weak-instrument diagnostics; a defended exclusion restriction; independence; monotonicity for a local effect; interpretation for compliers | Plausible direct effects; population-average framing with no argument |
| Matching and weighting | Pre-treatment covariates only; balance before and after; positivity and overlap; sensitivity to unmeasured confounding | Post-treatment matching; a specification chosen by its outcome; "matching solved causality" |
| Natural experiment | A detailed account of how assignment arose; evidence that it is as good as random; tests for selection and manipulation; a bounded causal scope | An event called exogenous with no evidence |

## Mediation and Mechanism

A significant mediator coefficient is not enough. Require the time order of
treatment, mediator and outcome; control of mediator-outcome confounding; handling
of confounders the treatment itself affects; a mechanism stated before it was
tested; sensitivity analysis; and alternative mechanisms. When mediator and
outcome were measured together with no control of confounding, reframe the result
as an exploratory pathway analysis. [MAJOR]

## Surveys and Questionnaires

Check sampling and recruitment; response rate and nonresponse bias; instrument
validation, translation and adaptation; pilot testing; reliability and
dimensionality; common-method bias when predictor and outcome come from one
self-report; social-desirability and recall bias; and weighting. A self-selected
online sample generalized to a national population with no frame or weighting is
[CRITICAL].

## Qualitative and Mixed-Methods Research

**Qualitative.** Judge by qualitative standards: fit of question and design;
sampling rationale; collection context and protocol; reflexivity and the
researcher's position; the analytic method (thematic analysis, grounded theory,
discourse analysis, ethnography, case study); an evidence trail of quotations,
memos, coding examples and negative cases; credibility, dependability,
confirmability and transferability; saturation or information power where claimed;
and ethical handling of identifiable data. Terms such as triangulation, member
checking, audit trail, thick description and inter-coder reliability apply only
where they fit the study's epistemology. Interpretive work owes transparency,
traceability and coherence, not post-positivist reliability. Red flags: themes
without excerpts; no account of coding; broad generalization from local data;
quotations that identify a person.

**Mixed methods.** Check why both components are needed; the design (sequential,
convergent, embedded, explanatory); whether constructs align across methods;
whether one method explains, validates, expands or challenges the other; visible
points of integration; and how contradictions were handled. Parallel components
that never meet in a joint inference: add an integration framework and revise the
conclusions. [MAJOR]

## Longitudinal, Clustered and Network Data

**Longitudinal and time series.** Time order; interval and lag structure;
attrition across waves; time-varying confounding; autocorrelation and
nonstationarity; trends and seasons; correlation of repeated measures. Red flags:
repeated measures treated as independent; lags chosen after results; change
claimed with no baseline.

**Clustered and network.** Match the units of assignment, measurement and analysis
per `analysis-discipline.md`, Unit of Analysis and Dependence; then check the
intraclass correlation and design effect, the limits of inference from few
clusters, and interference across network ties. Nested observations treated as
independent misstate standard errors and effective sample size. [MAJOR]

## Confirmatory and Exploratory Work

Confirmatory work needs a preregistration or registered report, a map from each
hypothesis to its analysis, and confirmatory results kept apart from exploratory
ones. Exploratory work needs honest framing, robustness and restrained claims.

Human-participant methods also support ethical review: approval or exemption,
consent or waiver, recruitment safeguards, de-identification, risk mitigation,
protection of vulnerable groups, compensation and adverse-event monitoring. Absent
from human-participant research: at least [MAJOR]. Required and missing:
[CRITICAL].

## Claim Language

| Evidence | Write | Never |
| -------- | ----- | ----- |
| Cross-sectional association | "is associated with" | "causes", "drives", "impacts" |
| Prediction | "predicts out of sample under this split" | "explains"; "diagnoses" without validation |
| Qualitative | "participants described" | "proves"; "generalizes to all" |
| Underpowered null | "did not detect evidence of" | "has no effect" |
| Exploratory subgroup | "hypothesis-generating pattern" | "effect present only in X" without an interaction test |
| Quasi-experiment | "estimated effect under stated assumptions" | "definitively caused" |

Standard downgrades: "causes" to "is associated with" when nothing identifies the
effect; "improves generalization" to "improves performance on the evaluated split"
without an out-of-distribution test; "robust" to "stable under the reported
perturbations"; "clinically meaningful" to "statistically detectable" without a
practical threshold; "validated" to "internally evaluated" without external
validation; "this proves" to "provides evidence that"; "generalizes to" to "may
apply to similar settings, subject to validation"; "state of the art" to
"outperformed the evaluated baselines under the reported protocol"; "first" to "to
our knowledge, the first", after the search that supports it.

## Remediation Patterns

| Defect | Remedy |
| ------ | ------ |
| Claim exceeds the design | Reframe the claim, or add the design or analysis it needs |
| Ambiguous population | Define the frame, the criteria and the boundaries |
| Weak construct measure | Define, justify, validate, or narrow |
| Missing covariates | Justify the confounder set with a diagram, or limit causal language |
| Underpowered | Report precision or the minimum detectable effect; avoid strong nulls |
| Underpowered interaction | Test it directly and label it exploratory |
| Missingness or multiplicity unmanaged | Report, justify, correct, and add a sensitivity analysis |
| Poor robustness | Add checks aimed at the main threat |
| Not reproducible | Provide protocol, code, versions, seeds and preprocessing |

## Bindings

- **Drives →** ● The rigor and statistical-review axes of `/research-review` for the study type at hand. ● The design checks of `/research-design` and `research-architect`. ● The methods findings of `academic-reviewer`.
- **Satisfies →** ● The [`research-suite`](../SKILL.md) skill's reference-surface obligation (study-type detail loads selectively, beside the router).
- **Established by ↑** ● [`research-suite/SKILL.md`](../SKILL.md) (the knowledge surface this reference extends). ● [`references/rigor-mandates.md`](rigor-mandates.md) (the R7 and R5 mandates this surface operationalizes).
- **Cross-bound with ↔** ↔ [`references/analysis-discipline.md`](analysis-discipline.md) (tests, units, missing data, null readings). ↔ [`references/study-allocation-and-structure.md`](study-allocation-and-structure.md) (allocation, masking, controls). ↔ [`references/external-paper-checks.md`](external-paper-checks.md) (§11 claim types and misreadings). ↔ [`references/reporting-standards.md`](reporting-standards.md) (the checklist each study type follows). ↔ `skills/academic-reviewer/SKILL.md` (the severity tags).
