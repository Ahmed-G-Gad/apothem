# Field Lenses and Section Diagnostics

Reference for the [`academic-reviewer`](../SKILL.md) skill, steps 1 and 4, and for Mode
B sections 3 to 6. Open the lens and the sections the manuscript has.

## Contents

- [Field Lenses](#field-lenses)
- [Venue Calibration](#venue-calibration)
- [Where the Chain Breaks](#where-the-chain-breaks)
- [Section by Section](#section-by-section)
- [Restructuring Patterns](#restructuring-patterns)
- [Severity by Section](#severity-by-section)

## Field Lenses

Apply the standards of the field under review, never another field's: what counts as
evidence, contribution, and rigor here?

- **Biomedical, clinical, public health.** Ethics, consent, registration (Helsinki 2024); the
  matching standard plus its extension; PICO clarity; clinical relevance beyond significance;
  harms; confounding; calibration and external validation for prediction; GRADE for synthesis.
  Severe: unregistered or outcome-switched trials; missing ethics; causal recommendations from
  observational association; uncalibrated risk models. Distinguish statistical detectability
  from clinical importance. Bench science: batch effects, multiple testing, cell-line
  authentication, replication cohorts, image integrity, claims within assay limits.
- **Psychology and behavioral.** Construct validity and reliability; power or precision;
  preregistration for confirmatory claims; exploratory-confirmatory separation; multiplicity;
  effect sizes with intervals; WEIRD-sample scope limits; common-method bias. Severe:
  underpowered strong claims; post-hoc hypotheses as a priori. Neuroimaging: preprocessing
  flexibility, FWE/FDR correction, reverse-inference overreach.
- **Education.** Context and implementation conditions; valid outcomes; baseline equivalence;
  classroom clustering; fidelity; student privacy; practical significance. Severe: no comparison
  group; nesting ignored; grades without instructor controls; differential attrition.
- **Economics, finance, policy.** Explicit identification and estimand; pre-trends for DiD;
  weak-instrument diagnostics; RDD manipulation and bandwidth checks; robustness across
  specifications; policy claims scoped. Severe: time-varying confounders; naive staggered DiD;
  post-hoc timing. Finance: look-ahead and survivorship bias, transaction costs, regime shifts,
  backtest overfitting.
- **Management, organization, IS.** Theory beyond context; construct validity for proxies;
  endogeneity and common-method bias; multilevel structure; boundary conditions; artifact
  evaluation for design science. Severe: relabeled constructs; cross-sectional causal mediation;
  same-source predictor and outcome.
- **Sociology, political science, communication.** Mechanism-aligned theory; representativeness;
  measurement validity; causal discipline; ethics for vulnerable groups and trace data; platform
  bias and label validation in computational work. Severe: platform data as population behavior;
  ecological correlation as causality.
- **Computer science, AI, data science.** Task clarity; fair baselines; leakage-free evaluation;
  reproducible artifacts; ablations; efficiency; safety and fairness. Severe: SOTA from weak
  baselines; test-set tuning; no ablations; artifact papers without release. Sub-lenses:
  metaheuristics (fair suites, stochastic replication, Friedman with post-hoc tests, Cliff's
  $\delta$, No-Free-Lunch-aware claims); RL and robotics (seed variance, sim-to-real gap, reward
  hacking, learning curves with uncertainty); vision and NLP (duplicates, contamination,
  annotation agreement, domain shift); language-model systems (contamination, prompt
  sensitivity, judge calibration); software engineering (workload realism, runtime variance,
  threats-to-validity).
- **HCI and design.** User group, task, context; method fit; usability and adoption evidence
  matched to claims; user-study ethics; reflexivity; grounded implications. Severe: demos
  claiming user value without evaluation; formative studies generalized; accessibility claims
  without disabled-user or standards evidence.
- **Engineering and physical sciences.** Specifications and operating conditions; reproducible
  setup; calibration and uncertainty; controls; failure modes; scalability limits. Severe:
  unrealistic conditions; no uncertainty or repetition; prototypes as validated systems.
  Physics: systematics, the look-elsewhere effect. Materials: characterization, batch variation,
  microstructure-property linkage.
- **Environmental and climate.** Scale; sensor and model uncertainty; geographic and policy
  confounding; scenario sensitivity; life-cycle boundaries; autocorrelation. Severe: local
  models globalized; hidden scenario assumptions; ignored rebound effects.
- **Humanities and interpretive.** Clear thesis; primary-source engagement; followable method;
  accurate quotation in context; originality; fair counterarguments. Severe: descriptive theses;
  decontextualized quotation; ignored central scholarship; anachronism.
- **Legal, policy, normative.** Clear method; accurate authorities and jurisdiction; descriptive
  law separated from normative argument; counterarguments; verified currency. Severe: outdated
  or misapplied law; unprincipled conclusions; evidence-free empirical claims.
- **Interdisciplinary.** Satisfy each field's minimum standards or state which apply; genuine
  integration; translated terms; a legible contribution. Critique: imports Field A's concepts
  without its literature while applying Field B's method without its identification standards.
  [MAJOR]

## Venue Calibration

Tier-1/Q1: strong contribution, credible evidence, field-level relevance, a beyond-niche
audience. Flagship conference: timely novelty, reproducible evaluation, current-SOTA comparison.
Specialized outlet: incremental-useful work, replications, negative results acceptable when well
executed.

## Where the Chain Breaks

The manuscript must carry the reader: title and abstract, problem, gap, contribution, design,
evidence, interpretation, implication, limitations. Section review finds where the chain breaks.

## Section by Section

**Title.** Names the phenomenon, method, or contribution; no causal, generality, or novelty
overclaim; signals study type; discoverable. Flag causal "impact" over correlational designs,
vague scope, hype.

**Abstract.** Problem, objective, design, data, primary outcome, key results with effect size
and uncertainty, bounded conclusion. Red flags: qualitative description of quantitative results;
hidden limitations; unsupported "first"; a failed primary outcome hidden behind a secondary.
Abstract-only reviews state their limits.

**Introduction.** Four recoverable elements: motivation (why now), gap (what is unresolved and
why it matters, not "few studies"), contribution, organization. Flag laundry-list literature,
overclaimed novelty, missing theory, buried contributions; rebuild around one unresolved problem
with a precise contribution statement [MAJOR]. Contribution lists: enumerable, body-verifiable,
non-duplicative, adjective-free, evidence-tied.

**Literature review.** Synthesis over summary; fairness to competing and null findings;
differentiation from the closest work; no padding. Does the claimed gap survive the cited work?
Remediation: a gap table comparing the closest studies by data, method, construct, limitation.
[MAJOR]

**Theory.** Constructs defined; mechanisms explained; boundary conditions; hypotheses derived,
not aligned post hoc; causal versus predictive versus normative distinguished; rivals engaged.
Flag synonym constructs, empty box-and-arrow diagrams, theory tailored to findings. [MAJOR]

**Research questions.** Specific, testable, design-matched, few, primary-versus-exploratory
distinguished, not double-barreled. Weak "How does technology affect learning?" versus strong
"Among first-year undergraduates in blended statistics courses, does weekly adaptive feedback
improve final-exam performance relative to standard feedback, and is the effect moderated by
baseline preparation?"

**Methods.** Complete enough to evaluate and, where feasible, reproduce: design justified;
sample construction; instruments; criteria; assignment; blinding; preprocessing; analysis plan;
ethics; software. Name missing details individually. [MAJOR]

**Analytical rigor.** Correct unit of analysis; appropriate model; assumptions checked; effect
sizes with uncertainty; multiplicity and missingness handled; targeted robustness;
exploratory-confirmatory separation. Red flags: results organized by significance; omitted
nulls; covariates without rationale; p-values without effect sizes.

**Results.** Ordered by prespecified questions; flow and descriptives first; primary before
secondary; no causal drift; unfavorable results visible. Remediation: reorder around
prespecified outcomes; label subgroups exploratory unless interaction-tested. [MAJOR]

**Figures and tables.** Every visual carries analytical weight: labelled axes, units and
denominators, captions and titles that stand alone, uncertainty named (CI, SE, SD), raw data at
small n, identified tests, consistent rounding without pseudo-precision, and missing data shown.
The full floor is in `skills/research-suite/references/figure-integrity.md`.

**Discussion.** Starts from findings; interprets against theory and prior evidence; separates
supported conclusions from speculation; mechanisms only if supported; specific limitations;
proportional implications. Flag spin, boilerplate limitations, ignored alternatives.

**Conclusion.** Restates the contribution at accurate scope; no new evidence or claims; no
exaggerated implications. Flag "this proves," broad generalization, prescriptions from
correlational evidence.

**Limitations.** Specific and consequence-aware, tied to interpretation, not excuses for fatal
flaws. Strong pattern: "Because the sample is drawn from two urban hospitals without external
validation, the calibration may not hold elsewhere; interpret as internal validation only."
Cover internal, external, construct, statistical-conclusion, and ecological validity plus
reproducibility and governance. Minor-inconvenience lists that ignore central threats are a
major flaw.

**References.** Accurate, current, relevant; seminal work and closest comparators; claims
supported by cited source types; complete metadata; retractions checked where possible;
preprints labeled.

**Supplements.** Referenced correctly; aligned with the main text; not hiding essential material.

**Writing.** Logical flow; topic sentences; consistent terminology and notation; acronyms
defined once; SI units; correct mathematical typography; no redundancy or nominalization bloat.
When ambiguity impairs evaluation, restructure before copy-editing. [MAJOR]

**Claim strength.** Rewrite each overclaim with the table in
`skills/research-suite/references/study-type-checks.md`, Claim Language.

## Restructuring Patterns

Hidden contribution: problem and stakes, closest work and gap, precise contribution, design
overview, main result. Claims exceed evidence: narrow title, abstract, discussion; reframe as
exploratory or internal validation. Disorganized results: order by primary questions. Overbroad
literature: a closest-comparator gap table.

## Severity by Section

Abstract: missing limitation [MINOR]; misstated design [MAJOR]; contradicts results [CRITICAL].
Introduction: unjustified gap [MAJOR]; contribution false after verification [CRITICAL].
Methods: missing replicability detail [MAJOR]; design cannot answer the question [CRITICAL].
Results: missing uncertainty or selective reporting [MAJOR]; results contradict the claim
[CRITICAL]. Discussion: overstated implications [MAJOR]; unsupported central practice claim
[CRITICAL]. References: missing key comparator [MAJOR]; retracted source as core evidence
[CRITICAL].
