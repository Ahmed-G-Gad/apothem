# Empirical-Comparison Rigor Floor

Reference surface for the [`research-suite`](../SKILL.md) skill. Houses the
floor a head-to-head comparison meets before its result earns a claim: the
general floor for every field, and the opt-in stochastic-method protocol
(repetition regime, reporting statistics, figures, and rank tests). Loads selectively, beside `SKILL.md`, so
the router's entry-point stays tight.

This surface adds operational detail to an existing rigor mandate: it
operationalizes **R7 — Evidence strength fits the contribution type** for
comparisons (and the repetition aspect of **R2 — Reproducibility**). It
introduces no new R-mandate; R1–R10 is a closed set of ten. It has two layers:
a general floor every comparison meets, and an opt-in protocol for comparing
randomized methods that the suite's discipline profile
([`discipline-profile.md`](discipline-profile.md)) picks only when it fits.

## General Floor

Every comparison, in any field, meets these clauses:

- **The field's accepted comparison protocol.** The comparison follows the protocol the discipline profile records for its method family and contribution type: the field's accepted tests, estimands, replication norms or evaluation design, cited per R1. Where the field has none, the profile records that and the stricter of the two closest protocols applies.
- **An effect size with its uncertainty.** Every reported difference carries an effect size in units a reader of the field can judge, reported **with** its uncertainty (a confidence or credible interval, a bootstrap interval, or the field's equivalent). A p-value alone is never sufficient: it says a difference exists without saying how large it is or how precisely it is known.
- **State the metric and its direction.** The primary metric is named and its direction stated (higher-is-better or lower-is-better), so best and worst are unambiguous.
- **Independence is real.** Each repetition, sample or case counted as independent is independent: a fresh seed, unit or source, with no shared mutable state, so the set is a sample and not a replay. Seeds and sampling records go to the reproducibility manifest per R2.
- **Deterministic methods run once.** A method whose outcome is fixed given its inputs runs exactly once per instance; repeating it fabricates a spurious distribution. A quantity that still varies between runs, such as run time, is repeated and reported with its spread. The report says which methods are deterministic and which are stochastic.
- **More than one test case.** A claim that a method generalizes rests on more than one dataset, metric, site or case, or the field's equivalent spread; a single test case supports a claim about that case only.
- **Null and negative results stand.** A comparison whose test does not clear its threshold, or whose effect size straddles the no-difference point, is recorded as that finding per R3: never rerun until it flips, never quietly dropped.

## Opt-in stochastic-method comparison

A suite whose discipline profile picks this protocol (randomized methods run on
a shared set of instances, as in optimization, simulation or machine-learning
benchmarks) meets these clauses on top of the general floor.

### Repetition Regime

- **Stochastic methods repeat.** A method whose outcome depends on a random draw (an initialization, a shuffle, a sampled trial) MUST run at least the `research.repetition_floor` setting (default 30) independent repetitions per instance, each with its own recorded seed, before any statistic derived from it is reported. The floor is a minimum, not a target.
- **Raise the count on high variance.** When the repetition spread on an instance is wide relative to the differences under test, the count MUST rise until the reported summary statistics are stable; a comparison decided inside the noise band of too few repetitions is not decided.

### Reporting Statistics

- **Report the full five per method-instance.** For every method-instance cell the report MUST carry the **best**, **mean**, **median**, **standard deviation**, and **worst** of the primary metric across repetitions. A lone mean hides skew and tail behavior; the five-number surface exposes them.
- **Deterministic cells report the single value.** A deterministic method-instance reports its one observed value in place of the distribution, marked as deterministic so a reader does not mistake a point for a collapsed spread.

### Figures

- **Convergence curves.** Where a method spends a budget to reach its result, the report SHOULD present the primary metric as a function of the consumed budget, so anytime behavior and the budget at which methods cross are legible, not only the terminal value.
- **Distribution plots.** The per-instance repetition distributions SHOULD be shown as box or violin plots so spread, skew, and outliers are visible at a glance.
- **Critical-difference visualization.** When more than two methods are ranked across instances, the report SHOULD present the ranking as a critical-difference visualization so which methods are statistically separable and which are tied is read directly from the figure.

### Significance and Effect Size

The procedures below are the defaults of this opted-in protocol, chosen because they assume little about the shape of the data. The frozen plan MAY name another procedure that the field's current published guidance supports (a parametric, permutation, hierarchical or Bayesian comparison). It then cites that guidance, states why the procedure fits the design, and is fixed before any outcome is seen. Every choice still accounts for the pairing by instance and for the number of comparisons, and reports an effect size with its uncertainty.

- **Pairwise uses a paired nonparametric test.** By default, a two-method comparison across a shared set of instances uses a paired nonparametric signed-rank test; the pairing is by instance, and the test does not assume that the differences are normal. It does assume that they are independent and symmetric about their centre; where they are clearly skewed, the plan names a sign test instead.
- **Many methods use an omnibus then a post-hoc correction.** By default, a comparison of more than two methods first applies an omnibus rank test across all methods; only on a positive omnibus result does it proceed to pairwise post-hoc tests, each with a multiple-comparison correction so the family-wise error rate is controlled.
- **Report a rank-based effect size with confidence intervals.** Every reported difference MUST carry an effect size **with** its interval. By default it is a rank-based (stochastic-superiority) effect size, the probability that a draw from one method beats a draw from the comparator; another procedure reports the effect size that belongs to it.
- **The interval's unit follows the claim.** The interval on that effect size MUST be computed over per-instance aggregates for a claim that generalizes across instances; computed over the repetitions, it supports only a claim about the instances run (see [`analysis-discipline.md`](analysis-discipline.md), Unit of Analysis and Dependence). A rank test is reported as addressing an ordering and is never presented as a difference in means or medians (same file, Test Selection by Design).

## Bindings

- **Drives →** ● The comparison protocol, repetition, statistics, and figure decisions in `/research-design` (Phase 4 preregistered repetition and reporting plan). ● The repetition regime in `/research-experiment` (Phase 2 stochastic repetition). ● The tests, effect sizes, and figures in `/research-analysis` (Phases 2, 3, and 5).
- **Satisfies →** ● The [`research-suite`](../SKILL.md) skill's reference-surface obligation (the empirical-comparison rigor floor loads selectively, beside the router).
- **Established by ↑** ● [`research-suite/SKILL.md`](../SKILL.md) (the knowledge surface this reference extends). ● [`references/rigor-mandates.md`](rigor-mandates.md) (the R7 mandate — with the R2 repetition aspect — this surface operationalizes).
- **Cross-bound with ↔** ↔ [`references/discipline-profile.md`](discipline-profile.md) (which picks the opt-in protocol). ↔ [`references/compute-utilization.md`](compute-utilization.md) (fair execution, budget parity, and disjoint tuning splits under which the repetitions run). ↔ [`references/experiment-program-scaffold.md`](experiment-program-scaffold.md) (where the runs, statistics, and figures land on disk). ↔ [`references/analysis-discipline.md`](analysis-discipline.md) (the unit behind the interval and the reading of a rank test). ↔ [`references/advancement-gate.md`](advancement-gate.md) (the thresholds the gate reads from this floor). ↔ `agents/fact-checker.md` (adversarial verification of every reported result).
