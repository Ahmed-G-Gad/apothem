# Learned-Model Evaluation

Reference surface for the [`research-suite`](../SKILL.md) skill, read by
`/research-review` for an empirical-method or benchmark paper, by
`/research-design` and `/research-analysis` when a study trains or evaluates a
model, and by the `academic-reviewer` skill. Houses what a claim about a
prediction model, a language model, a benchmark or a dataset needs before it can
be believed. Loads selectively, beside `SKILL.md`, by section.

## Contents

- [Match the Evidence to the Claim](#match-the-evidence-to-the-claim)
- [Prediction-Study Checklist](#prediction-study-checklist)
- [Data Leakage](#data-leakage)
- [State-of-the-Art Claims](#state-of-the-art-claims)
- [Metrics and Thresholds](#metrics-and-thresholds)
- [Calibration](#calibration)
- [External Validation and Shift](#external-validation-and-shift)
- [Ablation Quality](#ablation-quality)
- [Language Models and Agents](#language-models-and-agents)
- [Benchmarks and Datasets](#benchmarks-and-datasets)
- [Bindings](#bindings)

This surface adds operational detail to an existing rigor mandate: it
operationalizes **R7 — Evidence strength** (what a model claim must show), with
the split, seed and disclosure rules serving **R2 — Reproducibility**. It
introduces no new R-mandate; R1–R10 is a closed set of ten. Baseline and ablation
arithmetic is in [`external-paper-checks.md`](external-paper-checks.md) §4 and §5,
comparison statistics in
[`empirical-comparison-rigor.md`](empirical-comparison-rigor.md), and artifacts in
[`artifact-and-reproducibility.md`](artifact-and-reproducibility.md). Severity tags
follow [`study-type-checks.md`](study-type-checks.md).

## Match the Evidence to the Claim

Judge a technical contribution against the claim it makes. Prediction: is it
reliable on suitable unseen data? Method: does it improve capability, efficiency,
robustness, interpretability, fairness or guarantees against credible
alternatives? Benchmark: does it measure the target validly and resist leakage,
shortcuts and saturation? Dataset: is it documented, licensed, representative and
ethically collected?

Two rules cut across all of them.

- **Superiority has a scope.** No method dominates across all problems (the
  No-Free-Lunch results). A general claim states the problem distribution,
  assumptions or data conditions under which the method should win.
- **A claimed theoretical property needs theory.** Convergence, sample complexity,
  identifiability, an information-theoretic or PAC bound, a regret bound, an
  approximation guarantee, or a proof of invariance or consistency. Empirical wins
  do not substitute for it.

**Contribution statement for a model paper.** "This paper addresses [task] under
[data and shift conditions] with [method]; it improves [metric with uncertainty]
over [strongest tuned baseline] on [independent evaluation], and the gain comes
from [component shown by ablation]."

## Prediction-Study Checklist

Clear task and target; data provenance, criteria, annotation and period; a split
unit that prevents leakage (by patient, not by image); preprocessing fitted only on
training data; the tuning procedure and search space; strong, current, fairly tuned
baselines; metrics aligned with the use and the class balance; uncertainty across
seeds or splits; external validation when deployment or generalization is claimed;
calibration where probabilities are interpreted; error and subgroup analysis where
harm or fairness matters; compute cost. For learned-model results offered as
scientific findings, REFORMS (Kapoor et al., *Science Advances*, 2024) is the
consensus checklist; verify the current item set when invoking it.

## Data Leakage

Leakage is the most common reason a performance claim is invalid. The types below
align with Kapoor and Narayanan (*Patterns*, 2023); verify the current taxonomy
when citing it.

| Type | Example | Severity |
| ---- | ------- | -------- |
| Split | The same subject, document or event in train and test | Often [CRITICAL] |
| Temporal | Future information predicts the past or present | Often [CRITICAL] |
| Preprocessing | Normalization, feature selection, imputation or PCA fitted before the split | [MAJOR] to [CRITICAL] |
| Label | A feature encodes the label or post-outcome information, including prompts, metadata and file names | Often [CRITICAL] |
| Benchmark contamination | Test items in pretraining, fine-tuning or development loops | [MAJOR] to [CRITICAL] |
| Duplicates | Repeated or paraphrased items across the split boundary | [MAJOR] to [CRITICAL] |
| Annotation | Annotators see labels or revealing metadata | [MAJOR] |
| Test-set overuse | Repeated tuning against a public test set or leaderboard | [MAJOR] |
| Distribution | The test set does not come from the claimed population | [MAJOR] to [CRITICAL] |

## State-of-the-Art Claims

A state-of-the-art comparison is credible only when these conditions match or the
paper justifies the difference: (1) same splits, or justified resampling with
leakage controls; (2) same preprocessing; (3) matched compute, or the asymmetry
stated; (4) matched tuning effort; (5) identical metric definitions; (6) equal
access to external data, pretraining, retrieval and tools; (7) repeated runs where
randomness matters; (8) current baselines, not straw men; (9) no comparator tuned
to lose; (10) failures, variance, intervals and cost reported.

Any failure downgrades the claim to "performance under non-identical conditions".
Remedy: rerun under shared preprocessing, identical splits and comparable tuning
with at least one strong contemporary baseline, and report mean, variance and
intervals across runs. [MAJOR]

## Metrics and Thresholds

| Problem | Suitable metrics | Watch for |
| ------- | ---------------- | --------- |
| Balanced classification | Accuracy, F1, ROC-AUC | Accuracy hides subgroup and calibration failures |
| Imbalanced classification | PR-AUC, sensitivity, specificity, PPV, NPV | ROC-AUC looks high while PPV is poor |
| Clinical or safety | Sensitivity, specificity, calibration, decision curves, harms | Discrimination offered as usefulness |
| Ranking and retrieval | NDCG, MAP, MRR, recall@k | A cut-off chosen after the results |
| Regression | MAE, RMSE, $R^2$, prediction intervals | RMSE dominated by outliers |
| Generative | Human evaluation, task success, factuality, cost | Automatic metrics as weak proxies |
| Reasoning or code | pass@k, hidden tests | Contamination; extra attempts not counted |

A threshold states where it came from. A threshold chosen on test data is leakage.

## Calibration

For probabilities that a reader will act on: a reliability plot, calibration
intercept and slope, the Brier score, expected calibration error (sensitive to
binning), a decision-curve or utility analysis, prediction intervals, and conformal
or another uncertainty method where it fits. Discrimination without calibration
means the probabilities cannot serve as decision risks. [MAJOR]

## External Validation and Shift

Internal cross-validation does not support a deployment claim. Where generalization
or robustness is claimed, expect nested cross-validation when tuning; validation
across sites, periods, populations or devices; performance under covariate, label,
concept or domain shift; adversarial and stress tests where relevant; subgroup and
fairness audits; failure modes; and a drift-monitoring plan if deployment is
discussed. With no external validation: [MAJOR] or [MINOR] under a pure
method-development claim, often [CRITICAL] under a clinical, policy, safety or
deployment claim.

## Ablation Quality

Which component creates the gain? Look for removal or replacement of each
component, simpler alternatives, hyperparameter sensitivity, the compute-performance
trade-off, data-size scaling, prompt or retrieval analysis for language-model
systems, and an error breakdown. Removing one part at a time misses interactions,
so prefer a design that can see them. Weak ablations use toy tasks only, skip the
key component, report no variance, or change compute or data along with the
component.

## Language Models and Agents

This area moves fastest. Verify named techniques and versions live.

- **Disclosure floor.** Model identity, version, provider and access date (a family
  name alone is not reproducible, and hosted models change silently); decoding
  parameters (`temperature`, `top_p`, `max_tokens`, `seed`); prompt templates,
  system prompts, in-context examples, retrieval and tool configuration;
  contamination checks; the human-evaluation protocol (training, blinding,
  agreement, rubric); validity of automatic metrics; repeated runs; safety
  evaluation as relevant; cost, latency and compute; and the reproducibility limits
  of closed models.
- **Contamination comes first.** Did benchmark items or paraphrases appear in
  pretraining or alignment data, so that the score shows memorization? Methods:
  n-gram or substring overlap where the corpus is open; canary strings;
  membership-inference or perplexity-gap tests; held-out sets dated after the
  training cut-off. A public-benchmark claim for a hosted model with no
  contamination check is at least [MAJOR].
- **Prompt sensitivity.** Results shift with phrasing, option order, few-shot choice
  and formatting. One prompt reported as a capability is an overclaim: require
  variants, option-order controls for multiple choice, and the variance.
- **A model as the judge.** Address position bias (randomize and swap the order),
  verbosity bias, self-preference (a judge from the same model family is a conflict
  that needs an independent check), and sensitivity to rubric and prompt. It is
  credible only with human calibration on a subset, judge-human agreement
  statistics, and bias controls. An uncalibrated judge behind a headline number is
  [MAJOR].
- **Agentic and multi-step tasks.** Nondeterminism compounds, so one trajectory is
  weak evidence. Expect repeated runs with variance, a fixed and described
  environment, controlled tool and interface versions, task success apart from
  partial credit, and scrutiny of shortcuts.
- **Extra inference compute.** Best-of-n, self-consistency and pass@k buy accuracy
  with compute. Hold budgets comparable or state the asymmetry.
- **Stated reasoning.** A written chain of thought is not a guaranteed account of
  what the model computed. Treating it as process evidence needs a faithfulness
  test.

Standard finding: an evaluation of a hosted model with no version, access date,
prompts, decoding parameters, variance or contamination check is neither
reproducible nor interpretable. Require the full protocol, a contamination
analysis, variance across runs, and qualified claims. [MAJOR]

## Benchmarks and Datasets

**Benchmarks.** Construct validity (the target ability, not a shortcut); difficulty
and expected life before saturation; diversity; annotation quality; correct splits
with a protected hidden test; contamination resistance; metrics that match the
task's value; strong baselines; governance, ethics and licence. Red flags: items
likely in pretraining data; labels produced by an evaluated model with no
independent validation; "human-level" with no human-baseline protocol. Near
saturation, small differences carry no information, and an apparent "emergent" jump
can come from a discontinuous metric (Schaeffer et al., NeurIPS 2023).

**Datasets.** Motivation and intended uses; collection and permissions; annotation
task, annotators, adjudication and quality control; schema, labels and missingness;
sampling bias; licence, consent, privacy and takedown; subgroup coverage; version,
persistent identifier and maintenance; utility baselines; a datasheet. Critical:
identifiable data with no governance; an unclear licence; claims the data cannot
support; circular annotation.

**Model cards and datasheets.** Intended and out-of-scope use, data provenance,
preprocessing and annotation, subgroup performance, ethical considerations,
limitations and failure modes, licence, and maintenance. Absence is [MAJOR] when
the artifact is meant for reuse or deployment.

## Bindings

- **Drives →** ● The rigor axis of `/research-review` for method, benchmark and dataset papers. ● The evaluation plan of a model study in `/research-design` and `/research-analysis`. ● The validation findings of `academic-reviewer`.
- **Satisfies →** ● The [`research-suite`](../SKILL.md) skill's reference-surface obligation (model-evaluation detail loads selectively, beside the router).
- **Established by ↑** ● [`research-suite/SKILL.md`](../SKILL.md) (the knowledge surface this reference extends). ● [`references/rigor-mandates.md`](rigor-mandates.md) (the R7 and R2 mandates this surface operationalizes).
- **Cross-bound with ↔** ↔ [`references/external-paper-checks.md`](external-paper-checks.md) (§4 ablation and §5 baseline checks). ↔ [`references/empirical-comparison-rigor.md`](empirical-comparison-rigor.md) (comparison statistics). ↔ [`references/artifact-and-reproducibility.md`](artifact-and-reproducibility.md) (code, data and environment). ↔ [`references/reporting-standards.md`](reporting-standards.md) (the checklists for prediction and language-model studies).
