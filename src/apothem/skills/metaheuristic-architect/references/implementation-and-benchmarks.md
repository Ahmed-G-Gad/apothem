# Implementation and Benchmarks

Reference for the [`metaheuristic-architect`](../SKILL.md) skill, phases 3 and 5. The
general rules for a fair comparison are in
`skills/optimize/references/benchmarking.md`; this file adds what black-box continuous
optimization expects: suites, strong baselines, distributional statistics, and the
checklist that closes an audit.

## Contents

- [Engineering Constraints](#engineering-constraints)
- [Reference Algorithm and Validation Driver](#reference-algorithm-and-validation-driver)
- [Benchmarking Principle and Suites](#benchmarking-principle-and-suites)
- [Baselines That Are Strong](#baselines-that-are-strong)
- [Protocol](#protocol)
- [Statistics](#statistics)
- [Reproducibility-Artifact Checklist](#reproducibility-artifact-checklist)
- [Confirmed Identifiers](#confirmed-identifiers)

## Engineering Constraints

All mandatory.

- **Vectorized.** An array library only for tensor math, and zero loops over the population
  dimension $N$. Loops over the iteration index $t$ are permitted. Use broadcasting,
  summed-index contractions, batched objective calls that map $(N,D)\to(N)$, and argsorted
  random keys to draw distinct partner indices without per-row rejection loops.
- **Typed and modular.** Type hints, frozen dataclasses for hyperparameters, a protocol for
  the objective and the constraints, a public optimize entry and a private step.
- **Injected random generation,** never a global seed. Derive parallel streams from one
  seed sequence. Surface the seed publicly, keep the output deterministic given seed and
  inputs, and record a random-state checksum at termination.
- **Numerical hygiene.** Masked or epsilon-guarded division. Non-finite gates at iteration
  boundaries. Subtract a running maximum before exponentials. Double precision unless a
  demotion is justified. A linear solve over an explicit inverse, with a conditioning
  check. Symmetrize covariances and floor eigenvalues before use.
- **Telemetry:** an optional logging hook that COCO post-processing and the IOHprofiler
  analyzer can read.

## Reference Algorithm and Validation Driver

The canonical rotation-equivariant reference is DE/current-to-rand/1, with mutation
$\mathbf{u}_i = \mathbf{x}_i + k(\mathbf{x}_{r1}-\mathbf{x}_i) + F(\mathbf{x}_{r2}-\mathbf{x}_{r3})$,
greedy plus-selection, and triangular reflection into the box. It uses only vector sums and
scaled differences and no coordinate-wise crossover, so the search operator is equivariant
under any invertible linear map. The axis-aligned reflection is the only non-equivariant
component, and only at the boundary: name this residual. Accuracy is modest on
ill-conditioned ellipsoids, since no covariance is adapted. Family alpha adds that.

**Driver standard.**

1. A sphere sanity check, plus Rastrigin, Rosenbrock, Ackley, and a rotated, shifted,
   ill-conditioned, non-separable ellipsoid with condition near $10^6$.
2. Two dimensions and at least five seeds, with fixed instances and varying run seeds.
3. Assert finite results, a best-so-far that never increases, and operator equivariance
   under a random Haar orthogonal matrix (QR of a Gaussian with sign correction). A correct
   vectorized implementation shows a deviation near $10^{-15}$ in double precision.

The smoke test is not a benchmark. After real runs, show median and interquartile
convergence curves over at least fifteen seeds, the population-diversity trajectory as the
centered Frobenius norm, and the empirical distribution of runtimes. State whether the
driver was run here. When it was not, say so and mark the result `[UNKNOWN]`.

## Benchmarking Principle and Suites

A benchmark earns its place only if it can falsify the claim. Separable, axis-aligned,
unrotated, unshifted functions cannot falsify a generality claim. Refuse a private suite
without a standard one beside it.

- **COCO with the 24-function BBOB noiseless testbed:** Hansen, Auger, Ros, Mersmann,
  Tušar and Brockhoff 2021, *Optimization Methods and Software* 36(1). Fixed procedure,
  measures and post-processing.
- **IOHprofiler with IOHexperimenter:** de Nobel, Ye, Vermetten, Wang, Doerr and Bäck,
  *Evolutionary Computation* 2024 32(3):205-210, doi 10.1162/evco_a_00342. Complements
  COCO. `[VERIFIED]` 2026-07-11.
- **CEC 2022 single-objective bound-constrained suite:** Kumar, Price, Mohamed, Hadi and
  Suganthan 2022. All functions are shifted and fully rotated, a strict filter for
  rotational invariance. `[VERIFIED]` 2026-06-13.
- **MA-BBOB:** affine combinations of BBOB functions, Vermetten, Ye, Bäck and Doerr,
  journal version 2025. It tests generalization beyond the fixed 24. `[VERIFIED]`
  2026-06-13.

**Centre-bias caution.** Many legacy functions place the optimum at the domain center,
which inflates centre-biased methods: Kudela 2022, *Nature Machine Intelligence*
4:1238-1245, doi 10.1038/s42256-022-00579-0. `[VERIFIED]` 2026-07-11. Shifted suites are
mandatory.

## Baselines That Are Strong

Beating a weak baseline is not evidence. Use modern baselines of the right family.

- **Differential evolution:** L-SHADE (Tanabe and Fukunaga 2014); jSO (Brest, Maučec and
  Bošković 2017); NL-SHADE-RSP (Stanovov, Akhmedova and Semenkin 2021); EA4eig, the CEC
  2022 winner, which combines CoBiDE, IDEbd, CMA-ES and jSO; and L-SRTDE, a 2024 top
  performer based on success rate. `[VERIFIED]` 2026-06-13.
- **Evolution strategies:** CMA-ES with restarts, IPOP (Auger and Hansen 2005) and BIPOP
  (Hansen 2009).

A proposal from the differential evolution family faces at least one of L-SHADE, jSO or a
CEC-winning ensemble. Tag an obsolete-only comparison set `⟦GAP⟧`, and escalate it to
`⟦DESK-REJECT⟧` when the whole set predates the modern era. Winners change every year:
open the current competition page before naming one.

## Protocol

Every axis is specified.

- **Dimensions:** a sweep, for example 2, 5, 10, 20 and 40, and into the hundreds under a
  scalability claim.
- **Budget:** a fixed multiple of $D$, equal across methods. Wall-clock time is a secondary
  note with the hardware stated.
- **Repetition:** at least fifteen seeds, with the count reported, and several instances or
  rotations per function, never one.
- **Tuning:** equal effort for every method, baselines included, by automated configuration
  on held-out instances (irace, López-Ibáñez et al. 2016, or SMAC3). Tuning on test
  functions inflates results. State the split and the tuning budget, or tag `⟦GAP⟧`.

## Statistics

Distributions, never point summaries alone.

- Fixed-target and fixed-budget views. The empirical distribution of runtimes to targets is
  the primary view, then expected running time with success rates, then the median and
  interquartile range. Mean and standard deviation are a secondary summary only.
- Nonparametric tests: Wilcoxon signed-rank for a pair, Friedman with a post-hoc test
  across several methods and problems (García, Molina, Lozano and Herrera 2009; Derrac et
  al. 2011), with Holm or Hochberg correction, plus effect sizes. Optionally the Bayesian
  alternative with a region of practical equivalence (Benavoli, Corani, Demšar and Zaffalon
  2017).
- Verify invariances empirically. The difference between rotated and unrotated results
  measures the loss that probe 3 predicts. Run the flat-objective bias test.
- Require an ablation that isolates each added component, and state the caution on
  complexity inflation: a gain nobody can attribute to a component is not a contribution.

## Reproducibility-Artifact Checklist

Pass or fail per item. This is the last element of `AUDIT` and `BENCHMARK`.

1. Code released, with version, random-generation scheme and seeds.
2. Suite and version named, with its standard post-processing.
3. Dimensions, budget per dimension and repetition count stated and equal.
4. Modern, family-appropriate baselines, with their tuning protocol.
5. Tuning instances held out, with the split stated.
6. Distributional statistics with nonparametric tests, correction and effect sizes.
7. Ablation per component.
8. Hardware stated, and wall-clock time secondary only.

A paper that fails the early items is not yet evaluable: `⟦GAP⟧` or `⟦DESK-REJECT⟧` by the
firing rules.

## Confirmed Identifiers

The mathematics of the canonical methods is stable. The frontier (winners, baselines,
suites, tool versions) needs a live check. Identifiers confirmed in this skill: doi
10.1111/itor.12001, 10.1111/itor.13176, 10.1109/TEVC.2022.3189848, 10.1162/evco_a_00342 and
10.1038/s42256-022-00579-0. Never attach an unconfirmed one.
