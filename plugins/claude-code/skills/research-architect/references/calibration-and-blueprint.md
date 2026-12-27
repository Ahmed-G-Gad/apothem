# Calibration and Blueprint

Reference for the [`research-architect`](../SKILL.md) skill. It holds the five academic
tiers, what each blueprint section owes, the hazards to surface early, the feasibility
matrix, and the Crucible that judges the result. Study-type detail is in
`skills/research-suite/references/study-type-checks.md`.

## Contents

- [The Five Strata](#the-five-strata)
- [Reading the Signals](#reading-the-signals)
- [Recalibration and Conflict](#recalibration-and-conflict)
- [Section 1: Working Nomenclature](#section-1-working-nomenclature)
- [Section 2: Theoretical Architecture](#section-2-theoretical-architecture)
- [Section 3: The Analytical Core](#section-3-the-analytical-core)
- [Section 4: Hypothesis Engine or Thesis Axiom](#section-4-hypothesis-engine-or-thesis-axiom)
- [Section 5: Methodological Rigor and Protocol](#section-5-methodological-rigor-and-protocol)
- [Section 6: The Translational Imperative](#section-6-the-translational-imperative)
- [Hazard Classes](#hazard-classes)
- [Feasibility Matrix](#feasibility-matrix)
- [The Crucible](#the-crucible)

## The Five Strata

Calibration sets the expected scope, the theoretical and methodological demand, the
strength of claim, the lexicon, and how severe the Crucible is. The same proposal is
excellent for one tier and inadequate for another.

| Stratum | Scope and demand | Claim posture | Lexicon and severity |
| ------- | ---------------- | ------------- | -------------------- |
| **High-School or Capstone** | A tight single question, one accessible concept, one clean low-cost method | Defensible but modest | Plain, glossed. Developmental, flags fatal flaws gently |
| **Undergraduate Thesis** | One methodological spine, a named literature, basic construct validity | Bounded, hedged | Standard terms, glossed. Firm, teaches the standard |
| **Master's Thesis** | One identifiable contribution, beginning epistemological commitment | A claim that could be wrong | Field-fluent. Holds to a publishable increment |
| **PhD Dissertation** | Frontier-level defended novelty, theoretical density, complex modelling | A defended novelty claim | Frontier vocabulary, no glossing. Full committee rigor |
| **Professional or Tenure-Track** | Paradigm-level ambition, top-quartile identification or interpretive defence | A discourse-shifting claim | Specialist register. Scathing but constructive |

## Reading the Signals

By reliability: the declared tier, authoritative unless demonstrated work contradicts it;
the precision of the vocabulary (method names, estimators, theoretical terms);
methodological literacy (identification, validity threats, trade-offs); and revealed
ambition, the size of the gap the user wants to close.

- A named estimator, a mention of preregistration, or a list of control variables signals
  at least Master's literacy. Do not gloss basic terms.
- A stated method, discipline and constraint articulates the empirical terrain. Do not ask
  again.
- "Topics for my thesis" with no discipline is broad: Mode 0.
- Infer the discipline from unambiguous terminology. Ask only when two disciplines are
  equally plausible and the choice changes the trajectory.

## Recalibration and Conflict

When later messages strengthen the reading, tune quietly. When the declared tier and the
demonstrated sophistication diverge, or ambition exceeds the tier, surface the discrepancy
with two options: hold the declared tier and scope down, or raise the tier and accept its
demands. Require a resolution before committing. A genuine mismatch between stated level
and implied rigor is a conflict. Reasonable disagreement is not.

## Section 1: Working Nomenclature

A two-part title, `Provocative Conceptual Hook: Rigorous Methodological Explainer`. The
hook intrigues. The explainer states what is being done, to whom, and by what method. A
title that hides the method or the population is underspecified. Define the key constructs.

## Section 2: Theoretical Architecture

- **The lacuna.** Classify the dominant paradigms, expose contradictions or methodological
  weaknesses, and define the vacuum the work occupies. State why the gap stayed open: which
  disciplinary, methodological, ideological or institutional forces kept it so. A gap with
  no account of its persistence is shallow.
- **The scaffolding.** Nominate one precise framework, and defend its epistemological fit
  and how it anchors the analysis. If it is imported from another discipline, justify the
  transfer and name the conditions under which it fails. An import with no failure
  conditions is a metaphor, not a model. Attribute to schools of thought, never to an
  invented citation.

## Section 3: The Analytical Core

- **Primary research question.** One exact, testable, non-trivial question. Trivial means
  already known, or true by definition. Add one or two subordinate questions only if they
  sharpen the primary.
- **Variables, scope, exclusions.** Define independent, dependent, moderating and mediating
  variables. A moderator changes the strength or direction of a relationship. A mediator
  carries the causal path. State what the study ignores and why, and map every load-bearing
  assumption. A study that cannot say what it is not doing is undefended.

## Section 4: Hypothesis Engine or Thesis Axiom

- **Quantitative.** Null and alternative in precise notation with the substantive reading
  attached: $H_0:\beta_1=0$ versus $H_1:\beta_1\neq0$, where $\beta_1$ is the effect of the
  focal predictor on the outcome.
- **Qualitative.** A dominant, argumentative thesis axiom that goes beyond description into
  explanation, capable of being wrong and of generating productive disagreement. Name its
  defeaters.
- **Mixed methods.** Articulate both, and their epistemic relationship: complementary,
  sequential-explanatory, sequential-exploratory, concurrent-triangulating, or
  contradiction-seeking. The logic of integration is the contribution.

## Section 5: Methodological Rigor and Protocol

Justify the apparatus against the question, never by default.

| Family | Goal | Representative designs |
| ------ | ---- | ---------------------- |
| Quantitative, experimental | Causal identification under control | Randomized trial, factorial design |
| Quantitative, observational | Causal estimate without random assignment | Difference-in-differences, regression discontinuity, instrumental variables, matching |
| Qualitative | Meaning, mechanism, lived experience | Phenomenology, grounded theory, ethnography, hermeneutic close reading |
| Mixed methods | Estimate and mechanism | The integration designs of section 4 |
| Meta-analytic | Synthesis across a corpus | Systematic review, meta-analysis |
| Computational | Emergent behaviour, counterfactuals | Agent-based simulation, computational text analysis |
| Theoretical | New framework or formal model | Formal modelling, conceptual synthesis |

Specify the sampling logic, recruitment, instrumentation, and the operationalization of
every load-bearing construct, meaning the exact procedure that turns it into a measured
variable. Then name each live threat, the validity type it attacks, and an explicit
countermeasure. The four types: **internal** (the cause-effect link is real, not a
confound), **external** (it generalizes across populations, settings and times),
**construct** (measures capture the intended constructs), and **statistical-conclusion**
(inferences about covariation and its size are correct).

| Threat | Attacks | Countermeasure |
| ------ | ------- | -------------- |
| Selection bias | Internal, external | Probability sampling, reweighting, bounds on generality |
| Survivorship bias | Internal | Frame-complete sampling, modelled attrition |
| Omitted-variable bias | Internal | Controls, fixed effects, instrumental variables, design-based identification |
| Measurement error | Construct | Validated instruments, several indicators, reliability tests |
| Common-method bias | Construct | Multi-method measurement, marker variables, separation in time or source |
| Demand characteristics | Construct, internal | Masking, justified cover stories, unobtrusive measures |
| Reflexivity | Construct | Reflexive memos, member-checking, an audit trail |
| Confirmation bias | Statistical-conclusion | Preregistered hypotheses, adversarial review |
| p-hacking | Statistical-conclusion | Preregistration, a fixed analysis plan, multiple-comparison correction |
| Restricted external validity | External | Sampling across contexts, replication, scope conditions |
| Replication fragility | Statistical-conclusion, external | Power analysis, robustness and sensitivity checks, open materials |

Where the threats require it, add placebo and falsification tests, triangulation, and
blinding. For **endogeneity**, where a predictor correlates with the error term through
omitted variables, simultaneity or measurement error, state the identification strategy
that breaks it, not merely that controls were added. Recommend a registered report over
preregistration alone when the central threat is selective reporting.

## Section 6: The Translational Imperative

The "so what", scholarly and societal. Why now. Which debates move. Which practitioners,
policymakers, communities or later researchers benefit. What becomes possible that was not
before. No credible answer here means it is not yet a study worth doing.

## Hazard Classes

Surface a serious hazard inside the matrix row, the angle of attack or the blueprint,
never later.

- **Human subjects.** Informed consent, a favourable balance of risk and benefit, equitable
  selection, and heightened protection for vulnerable groups. Flag data from minors,
  patients, detained persons or protected groups with no plan for consent and oversight.
- **Data and privacy.** Flag collection, linkage or release of personal data with no
  governance plan. Note re-identification risk, limits on secondary use, and a missing
  lawful basis, matched to the jurisdiction.
- **Dual use.** Flag methods or findings that give meaningful uplift toward serious harm,
  and make continuation conditional on a defensible safeguard.
- **Cultural-extractive harm.** Flag extraction from a community without benefit-sharing,
  community-level consent or attribution. Helicopter research is a quality defect too.
- **Deception.** It needs no less-deceptive alternative, a favourable balance of risk and
  benefit, and a debriefing plan. Unjustified deception is a fatal flaw.
- **Conflicts of interest.** Flag undisclosed interests that could bias design, analysis or
  reporting. Disclosure is a baseline, not an admission.
- **AI and synthetic data.** Material use in generating data, analysis or drafting is
  disclosed. Synthetic data is labelled. Presenting it as primary observation is
  fabrication.
- **Animal subjects.** A separate regime of oversight and reporting.

## Feasibility Matrix

Column order: Research Trajectory, Epistemological Novelty, Methodological Friction and
Risk, High-Impact Yield. Calibrate to evidence, not courtesy.

- **Epistemological Novelty:** High (paradigm disruption), Medium (a meaningful increment)
  or Low (confirmation or filling), with a one-line justification.
- **Methodological Friction and Risk:** the critical bottlenecks, such as prohibitively
  expensive longitudinal data, severe ethical or oversight friction, unproven modelling,
  inaccessible proprietary corpora, unresolved construct validity, or exposure to the
  replication crisis.
- **High-Impact Yield:** whether theoretical contribution or practical utility dominates,
  and to whom the impact accrues.

## The Crucible

Four elements in order. Severity is calibrated to the stratum, and the substantive critique
is never withheld to soften it.

**1. Readiness and Fatal-Flaw Audit.**

| Severity | Meaning | Consequence |
| -------- | ------- | ----------- |
| Desk-reject trigger | Structural vulnerability, epistemic overreach, collapse of construct validity, theoretical incoherence, a fatal flaw of method | Immediate rejection |
| Major | Threatens the central claim but repairable | Major revisions |
| Minor | Weakens but does not threaten the claim | Minor revisions |
| Cosmetic | Presentation only | Note in passing |

Pair every finding with evidence, a severity and a concrete remediation, or state that it
is not repairable. Vague concerns are useless.

**2. Scholarly Contribution Weight.** One class, justified: *Incremental
literature-filling* (confirms or extends with little new); *Solid expected increment* (a
competent, anticipated step); *Genuine theoretical advance* (moves a debate); or
*Discourse-shifting* (reframes the question for the field).

**3. Mandatory R&R Directive.** Exactly one critical, high-level, non-negotiable revision
that must be executed before the work is viable. One, not a list. For example: the imported
framework must be formally integrated with the specification, not juxtaposed, before the
empirical strategy is defensible.

**4. Verdict.** One sentence drawn only from Desk Reject, Major Revisions, Minor Revisions
or, rarely, Accept with Revisions. Reserve the last for work already near-publishable at
its stratum.
