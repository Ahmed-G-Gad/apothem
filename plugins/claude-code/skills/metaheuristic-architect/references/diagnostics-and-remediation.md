# Diagnostics and Remediation

Reference for the [`metaheuristic-architect`](../SKILL.md) skill, the stress test of phase
2 and the variants of phase 4. Grades and tags are in
[`deconstruction-and-taxonomy.md`](deconstruction-and-taxonomy.md).

## Contents

- [The Seven Probes](#the-seven-probes)
- [The Remediation Contract](#the-remediation-contract)
- [Family Alpha: Conditioning and Invariance](#family-alpha-conditioning-and-invariance)
- [Family Beta: Diversity and Restarts](#family-beta-diversity-and-restarts)
- [Family Gamma: Parameters, Noise, Constraints](#family-gamma-parameters-noise-constraints)
- [Selecting the Family](#selecting-the-family)

## The Seven Probes

Run them as a checklist, each a separate sub-finding. Tag a confirmed pathology
`⟦DIAGNOSTIC⟧` with a grade. Mark an unconfirmed one `[SUSPECTED]` with the probe that
would confirm it. State a clean probe as NAD.

1. **Complexity.** State cost per iteration and per evaluation in $N$, $D$ and model size;
   they diverge by the evaluations per iteration. Pairwise interaction is
   $\mathcal{O}(N^2 D)$. A full covariance update is $\mathcal{O}(D^2)$ memory and up to
   $\mathcal{O}(D^3)$ per eigendecomposition, dominant above roughly one thousand
   dimensions. Overhead matters only when the objective is cheap; a surrogate is the lever
   when it is expensive.
2. **Structural bias:** drift of the search distribution toward a fixed region,
   independent of the objective. Forms: pull to the domain centre from centroid
   recombination, axis-parallel bias from coordinate-wise operators, cluster or lattice
   artefacts. Detect it on a flat objective, where only the operator acts, so any drift
   reveals the bias. Tooling: BIAS, Vermetten, van Stein, Caraffini, Minku and Kononova
   2022, *IEEE Transactions on Evolutionary Computation* 26(6), doi
   10.1109/TEVC.2022.3189848, and Deep-BIAS, van Stein et al. 2023. `[VERIFIED]`
   2026-06-13. A specific method's bias stays `[SUSPECTED]` until the test runs.
3. **Invariance,** the central diagnostic. An operator is equivariant when transforming the
   input and then applying it equals applying it and then transforming. Performance is
   invariant when the runtime distribution to a target is unchanged. Equivariance plus a
   transformed initialization gives performance invariance away from axis-aligned
   boundaries. State which of the four hold, which fail, and the operator-level reason:
   - *Orthogonal rotation* $\mathbf{Q}\in O(D)$. Offenders: elementwise absolute values,
     coordinate-wise (binomial) crossover, independent per-coordinate scaling, per-axis
     step control. A non-invariant method exploits separability and collapses on rotated
     versions. It is the most consequential failure in the field, always `⟦DIAGNOSTIC⟧`,
     and S3 under a generality claim. Rotation-equivariant operators use coordinate-free
     arithmetic: vector sums and scaled differences as in current-to-rand DE, per-row
     linear combinations with shared scalar coefficients, or full-covariance Gaussian
     sampling as in CMA-ES.
   - *Anisotropic scaling* $\mathrm{diag}(s_1,\dots,s_D)$. A single global step size cannot
     adapt. Per-coordinate or full-covariance adaptation can.
   - *Translation.* Centre-biased methods fail, hence shifted benchmarks are mandatory.
   - *Monotone fitness transformation* $\phi\circ f$. Comparison-based selection is
     invariant. Numeric use of fitness (proportional weights, fitness-scaled steps) is not.
4. **Variance collapse and ergodicity.** Inspect $\mathrm{tr}\,\mathrm{Cov}(\mathbf{X}(t))$
   over time. A perturbation multiplied by a schedule that decays to zero collapses the
   spread whatever the progress, after which escape is impossible. Ask for a positive floor
   or success-based re-inflation. Ask whether the chain can reach any region in finite
   time: a contraction-only method is non-ergodic and cannot recover without restarts.
   Where it is clean, sketch a drift or martingale argument (Doerr and Neumann 2020
   survey), labelled `[DERIVED]` with its assumptions.
5. **Boundary handling.** Clipping piles mass on the boundary. Reflection is mild but
   axis-aligned, so strict rotational invariance breaks at the boundary: name this
   residual. Reinitialization adds variance and can stall. Toroidal wrapping distorts
   boundary distance. Midpoint moves interact with centre bias.
6. **Parameter coupling.** Identify coefficients whose product sets the effective
   perturbation, flag defaults the authors do not justify, and require an automated
   sensitivity sweep on held-out instances, not hand-tuning.
7. **Selection pressure.** Comma selection can lose the best without elitism, and plus
   selection can freeze diversity. Takeover time sets the trade. Pure rank-based elitist
   replacement contracts monotonically toward the current best with no recovery of
   diversity.

## The Remediation Contract

Every variant states five things:

1. The targeted `⟦DIAGNOSTIC⟧`, by name.
2. The change to the update rule, in formal notation.
3. The cost delta, per iteration and per evaluation.
4. The invariance delta against the four transformations.
5. The expected profile, `[DERIVED]` when it follows from theory and `[SUSPECTED]` when
   phase 5 must test it.

When one pathology dominates, concentrate on it and say so. The three families are a menu,
not a quota. Never propose a new metaphor.

## Family Alpha: Conditioning and Invariance

**Targets** rotation and scaling failures and slow progress on ill-conditioned landscapes.

**Mechanism:** CMA-ES (Hansen and Ostermeier 2001; tutorial Hansen 2016). Sample from
$\mathcal{N}(\mathbf{m},\sigma^2\mathbf{C})$, recombine the best $\mu$ by weights, adapt
$\mathbf{C}$ by rank-one and rank-$\mu$ terms, and adapt $\sigma$ by cumulative step-size
adaptation. It is coordinate-free and comparison-based, so it is invariant under rotation
and monotone fitness transformations by construction, and it learns the metric under
anisotropic scaling. Cost: $\mathcal{O}(D^2)$ memory, up to $\mathcal{O}(D^3)$ for the
eigendecomposition.

**Degrade paths.** sep-CMA-ES (Ros and Hansen 2008) is diagonal with linear cost and
surrenders rotation invariance: recommend it only on near-separable problems and state the
surrender. lm-CMA (Loshchilov 2014) uses limited memory, $\mathcal{O}(Dm)$, and keeps
adaptation in the dominant subspace. Justify any mechanism by ablation with a modular
framework: ModCMA (de Nobel, Vermetten, Wang, Doerr and Bäck 2021), built on ModEA (van
Rijn et al. 2016). `[VERIFIED]` 2026-06-13.

## Family Beta: Diversity and Restarts

**Targets** premature convergence, variance collapse and non-ergodicity.

**Mechanism:** restart scheduling with population control. IPOP-CMA-ES (Auger and Hansen
2005) doubles the population at each stagnation-triggered restart. BIPOP-CMA-ES (Hansen
2009) interleaves large and small population regimes by consumed budget, and is the
strongest single-objective restart variant on the noiseless suite. Triggers: best-so-far
stagnation over a window, step size below a floor, condition number above a cap.

**Niching** (restricted tournament, clearing or crowding) keeps several optima at
$\mathcal{O}(N^2 D)$ naive neighbour cost. A niche radius in raw coordinates is
axis-aligned and breaks strict rotation invariance unless the distance uses the adapted
metric.

Restarts trade slower early convergence on unimodal landscapes for coverage that improves
with budget, `[DERIVED]`. The crossover point is empirical.

## Family Gamma: Parameters, Noise, Constraints

**Targets** brittle hand-set parameters, fragility under noise, and infeasibility.

- **Parameters:** success-history adaptation. SHADE (Tanabe and Fukunaga 2013), L-SHADE
  with linear population reduction (2014), and the descendants jSO (Brest et al. 2017) and
  NL-SHADE-RSP (Stanovov et al. 2021). `[VERIFIED]` 2026-06-13. Draw $F_i, CR_i$ from a
  success memory with Cauchy and Normal jitter, mutate by current-to-pbest/1 with an
  archive, and update the memory by an improvement-weighted Lehmer mean. The tension:
  binomial crossover is coordinate-wise and breaks strict rotation invariance. If that
  invariance binds, prefer current-to-rand without binomial crossover, or family alpha, and
  state the trade.
- **Noise:** re-evaluate or average with an adaptive sample size, prefer comparison-based
  selection, and name the assumed noise model.
- **Constraints:** the feasibility rules of Deb 2000 (feasible before infeasible, ties by
  objective or total violation), or stochastic ranking (Runarsson and Yao 2000), which
  avoids a hand-set penalty weight, or repair and projection with a disclosed boundary
  bias.
- **Variance floor:** any decaying perturbation schedule carries a positive floor or
  success-based re-inflation. Otherwise the fix inherits the collapse it was meant to
  remove, the most common self-inflicted defect in proposed remedies.

## Selecting the Family

| Pathology | Family |
| --------- | ------ |
| Rotation or scaling failure, ill-conditioning | Alpha |
| Premature convergence, collapse, multimodality | Beta |
| Brittle parameters, noise, constraints | Gamma |

When two bind, compose them and state the interaction. A restart wrapper around a
covariance-adapting sampler is exactly BIPOP-CMA-ES.
