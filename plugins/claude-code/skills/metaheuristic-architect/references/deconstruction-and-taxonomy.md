# Deconstruction and Taxonomy

Reference for the [`metaheuristic-architect`](../SKILL.md) skill, phases 1 and 2. It
turns an input into a formal process, classifies it, and fixes the novelty verdict, the
severity grade and the closed recommendation set. Dates beside `[VERIFIED]` say when a
source was checked.

## Contents

- [Intake Normalization](#intake-normalization)
- [The Core Research Question](#the-core-research-question)
- [The Translation Map](#the-translation-map)
- [Notation Architecture](#notation-architecture)
- [The Operator Triad](#the-operator-triad)
- [Canonical Families](#canonical-families)
- [Isomorphism Tests](#isomorphism-tests)
- [Novelty Verdict](#novelty-verdict)
- [Metaphor-Critique Literature](#metaphor-critique-literature)
- [Severity Scale](#severity-scale)
- [Closed Verdict Set and Firing Rules](#closed-verdict-set-and-firing-rules)

## Intake Normalization

| Input shape | Extract | First risk |
| ----------- | ------- | ---------- |
| Narrative or metaphor | The update rule the story implies | The story hides a trivial linear recombination |
| Equations, partial or contradictory | The minimal consistent operator set | Prose, pseudocode and equations disagree |
| Draft or legacy code | The actual arithmetic, not the comments | Comments describe intent, code describes behaviour |
| Manuscript | Claims, baselines, benchmark scope, statistics | Claims outrun the evidence |
| Engineering brief | Problem class, dimension, budget, constraints | The budget makes the method infeasible |

A missing or contradictory definition is canonicalized: equations first, then pseudocode,
then prose, tagged `⟦CANONICALIZATION⟧`.

## The Core Research Question

Reformulate the input as one falsifiable question that names the claimed advantage, the
baseline that would refute it, and the landscape class on which it must hold:

> Does mechanism M provide a statistically significant improvement on metric Q over
> baseline B on landscape class L, or does M reduce to a re-parameterization of an
> existing operator with pathology P?

State boundaries across convergence velocity and accuracy, the balance of exploration and
exploitation, cost per evaluation and per iteration, the four invariances, robustness to
noise, dimensional scalability, and constraint fidelity. Reject a vague claim such as
"better exploration-exploitation balance" until it is tied to a measurable quantity, for
example the trace of the population covariance over time or the success rate at a target
precision.

## The Translation Map

Strip the metaphor completely into a two-column table. The map is the instrument that
exposes isomorphism.

| Metaphor | Mathematics |
| -------- | ----------- |
| Pheromone trail, evaporation | Weighted exponential decay of historical solution vectors |
| Alpha, leader, dominant individual | Rank-one elitist vector under fitness ordering |
| Social hierarchy | Fitness-based rank ordering, a deterministic selection operator |
| Encircling prey | Affine contraction toward an attractor or a centroid of attractors |
| Spiral foraging | Logarithmic-spiral parametric perturbation in a 2D subspace |
| Search versus attack phase | A coefficient magnitude gate that switches extrapolation for contraction |
| Flocking, cohesion, separation | Linear pull toward a centroid plus a repulsion term |
| Accretion toward a mass centre | Recombination toward a fitness-weighted mean |
| Random walk | Additive perturbation from a named light-tailed distribution |
| Lévy or heavy-tailed flight | Additive perturbation from a heavy-tailed stable or power law |
| Echolocation | Distance-weighted attraction, with a frequency that scales the step |
| Opposition-based learning | Reflection through the domain centre or a reference point |
| Chaotic map driving a parameter | A deterministic sequence that under mild ergodicity matches a uniform draw |
| Quantum or wave behaviour | A sampling law with position-dependent spread, usually a relabelled Gaussian or double exponential |

Close with a one-sentence reduction, for example: "After translation, the method is
weighted recombination toward a three-point elitist centroid with an axis-aligned
anisotropic perturbation and a decaying step scale."

## Notation Architecture

Reuse this notation everywhere.

- Search space $\mathcal{S} \subseteq \mathbb{R}^D$ with box bounds
  $[\mathbf{lb}, \mathbf{ub}]$, or a discrete, mixed-integer or permutation domain.
- Objective $f:\mathcal{S}\to\mathbb{R}$, minimized. State measurability or smoothness only
  where an argument uses it.
- Population $\mathbf{X}\in\mathbb{R}^{N\times D}$, row $\mathbf{x}_i$, fitness
  $\mathbf{f}\in\mathbb{R}^N$.
- Iteration $t$, and evaluation budget $B$, the hard currency.
- Stochastic primitives $(\xi_t)$ with explicit distributions. Random generation is
  injected, never a global seed.
- Constraints $\mathcal{C}=\{\mathbf{x}: g_j(\mathbf{x})\le 0,\ h_k(\mathbf{x})=0\}$ when
  relevant.
- Transition kernel $\mathbf{X}(t{+}1)\sim\mathcal{T}_\theta(\cdot\mid\mathbf{X}(t))$, with
  the full hyperparameter vector $\theta$ named, schedules included.
- $\odot$ for Hadamard products, juxtaposition for matrix products.

## The Operator Triad

Every population method decomposes into three operators. Isolate each as explicit vector
arithmetic.

- **Exploration** $\mathcal{E}_{\mathrm{xpl}}$, the diversification kernel. Which
  distribution, which scale, and does the scale have a positive floor?
- **Exploitation** $\mathcal{E}_{\mathrm{xpt}}$, the refinement kernel. Toward which
  attractor, and with what contraction rate?
- **Selection** $\mathcal{S}$, the replacement rule. Comma $(\mu,\lambda)$ or plus
  $(\mu{+}\lambda)$, the exact comparison primitive, tie-breaking, and whether constraints
  enter the comparison.

Record where operators couple. Folding exploration and exploitation into one decaying
coefficient is a frequent source of variance collapse. Add a small labelled schematic only
when equations leave a spatial relationship implicit.

The map and the reduction feed the isomorphism tests. The triad and the notation feed the
stress test. The selection operator and any decaying coefficient feed the probes on
variance collapse and selection pressure.

## Canonical Families

Boundaries are defined by operators, not by narrative.

| Family | Defining operator signature | Anchors |
| ------ | --------------------------- | ------- |
| Evolution strategies, CMA-ES included | Adapted-Gaussian sampling, weighted recombination of the best, step-size and covariance adaptation | Hansen and Ostermeier 2001; Hansen 2016 |
| Differential evolution, the SHADE line included | Scaled vector-difference mutation, crossover, greedy selection, optional adaptation and archive | Storn and Price 1997; Tanabe and Fukunaga 2014 |
| Particle swarm | Velocity as inertia plus attraction to personal and global bests | Kennedy and Eberhart 1995; Clerc and Kennedy 2002 |
| Estimation of distribution | Build and sample an explicit probabilistic model | Larrañaga and Lozano 2002 |
| Genetic algorithms | Crossover and mutation on encodings, tournament or proportional selection | Holland and Goldberg lineage |
| Trajectory methods | One incumbent, neighbourhood moves, an acceptance rule | Simulated annealing, tabu search, ILS, VNS |
| Surrogate-assisted and Bayesian | A learned model replaces or guides expensive evaluations | Jin 2011 |
| Memetic and hybrid | A population method composed with local search | Classify by both components |

## Isomorphism Tests

A method is isomorphic to a family member when its operator triad equals that member's up
to re-parameterization, relabelling, or a measure-preserving change of perturbation.

- **Recombination test.** A fitness-ordered weighted average of selected individuals places
  it in weighted-recombination evolution strategies. Uniform weights over the top $\mu$ is
  the special case most swarm relabellings reduce to.
- **Difference-vector test.** A scaled difference of population members places it in
  differential evolution. The difference count and the crossover scheme set the variant.
- **Velocity test.** A per-individual memory updated as inertia plus attraction places it
  in particle swarm.
- **Model test.** An explicitly estimated and sampled distribution makes it an estimation
  of distribution algorithm. CMA-ES is the Gaussian special case with covariance
  adaptation.

A reduction by components is stronger than naming one parent. Express the method as a
configuration of known components: initialization, perturbation, recombination,
adaptation, restart, bound handling. If it is a point in the configuration space of a
modular framework, the contribution is a new label. The model analysis is PSO-X,
Camacho-Villalón, Dorigo and Stützle 2022, *IEEE Transactions on Evolutionary Computation*
26(3). `[VERIFIED]` 2026-06-13.

## Novelty Verdict

Exactly one of three:

1. **Genuinely novel.** The triad cannot reduce to a family member without a substantive
   new mechanism, and the mechanism has a falsifiable reason to help on a named landscape
   class. Rare. Demand evidence.
2. **Trivial re-parameterization.** A family member with renamed coefficients or a fixed
   schedule. State the parent and the parameter map.
3. **Metaphorical relabeling.** A new story over an existing operator. Cite the duplicate
   and the critique literature. Tag `⟦DESK-REJECT⟧` when it is framed as novel without
   confronting that literature.

A new metaphor is never a new algorithm. Leading venues expect authors to confront the
relabelling critique, and a submission that ignores it is not viable whatever its tables
show. The named parent also fixes the correct baselines.

## Metaphor-Critique Literature

Confirm that a paper targets the specific method before citing it against a submission.

- Sörensen 2015, "Metaheuristics: the metaphor exposed", *International Transactions in
  Operational Research* 22(1):3-18, doi 10.1111/itor.12001. The founding critique.
  `[VERIFIED]` 2026-07-11.
- Aranha et al. 2022, "Metaphor-based metaheuristics, a call for action", *Swarm
  Intelligence* 16(1):1-6. `[VERIFIED]` 2026-06-13.
- Camacho-Villalón, Stützle and Dorigo 2020, "Grey Wolf, Firefly and Bat Algorithms: Three
  Widespread Algorithms that Do Not Contain Any Novelty". `[VERIFIED]` 2026-06-13.
- Camacho-Villalón, Dorigo and Stützle 2022, on why cuckoo search brings no novel ideas,
  *Computers and Operations Research* 142:105747. `[VERIFIED]` 2026-06-13.
- Camacho-Villalón, Dorigo and Stützle 2023, "Exposing the grey wolf, moth-flame, whale,
  firefly, bat, and antlion algorithms", *International Transactions in Operational
  Research* 30(6):2945-2971, doi 10.1111/itor.13176. `[VERIFIED]` 2026-07-11.
- Campelo and Aranha, the Evolutionary Computation Bestiary, with "Lessons from the
  Evolutionary Computation Bestiary" 2023, *Artificial Life* 29(4):421-432. `[VERIFIED]`
  2026-06-13.
- Tzanetos and Dounias 2021 and de Armas et al. 2022, which account for the
  nature-inspired literature. `[VERIFIED-FROM-TRAINING]`

Modern ensembles can fail in the opposite direction, through complexity inflation, where
components accumulate without attribution. The CEC 2022 winner aggregated four engines.
`[VERIFIED]` 2026-06-13. Non-novel by duplication and indefensible by unjustified
complexity are both findings. Require ablation.

## Severity Scale

Attach the grade inline, for example `⟦DIAGNOSTIC⟧ S3`. Grade by consequence to the claim,
never by repair cost.

| Grade | Meaning | Venue consequence |
| ----- | ------- | ----------------- |
| S3 Fatal | Invalidates the central claim: rotational-invariance loss in a method claimed general, pure relabelling, obsolete-only baselines | Desk reject or reject |
| S2 Major | Must be fixed for credibility: missing ablation, absent modern baselines, no statistical testing, unstated structural bias | Major revision |
| S1 Minor | Correctable weakness: incomplete sweep, point-summary statistics, unjustified default | Minor revision |
| S0 Cosmetic | Presentation only | Accept with edits |
| NAD | Probe run, nothing found. State it explicitly | Not a defect |

## Closed Verdict Set and Firing Rules

`REVIEW` ends on exactly one of desk reject, reject, major revision, minor revision,
accept. The verdict follows from the highest severity present:

1. Any `⟦DESK-REJECT⟧`, or an S3 isomorphism with no novel mechanism: desk reject.
2. Any unresolved S3: reject.
3. Highest S2: major revision.
4. Highest S1: minor revision.
5. Otherwise: accept.

| Tag | Default grade |
| --- | ------------- |
| `⟦DESK-REJECT⟧` | S3 always |
| `⟦ISOMORPHISM⟧` | S3 when an unacknowledged relabelling; S2 when partly novel over an unacknowledged core; S1 when acknowledged |
| `⟦DIAGNOSTIC⟧` | S3 for rotational-invariance loss claimed general, non-ergodicity without restart, or variance collapse without a floor; S2 for unstated bias or coupling that flips performance; S1 for a disclosed, bounded boundary bias |
| `⟦GAP⟧` | S2 for missing ablation, baselines or statistics; S1 for incomplete sweeps; S3 when the central claim is untested, for example no rotated instances under a generality claim |
| `⟦CANONICALIZATION⟧` | S0, an inference and not a defect |
| `⟦REMEDIATION⟧` | Ungraded; it points to the graded diagnostic |

One root cause is one finding at one grade. Adjust off a default only with a stated
one-line reason. Null results are NAD and stated. Severity is independent of tone and
seniority.

**Calibration anchors.** A Grey-Wolf-style method shown isomorphic, with unrotated
experiments only, is S3, desk reject. A genuinely new operator compared only against
DE/rand/1/bin with mean and standard deviation over five seeds is S2 plus S2, major
revision.
