# Method Selection, Device, and Stopping

Reference for the [`optimize`](../SKILL.md) skill, steps 3 to 5. Choose the method by the class from [`problem-classes.md`](problem-classes.md), the size, how expensive one evaluation is, and whether the user needs a proof of optimality.

## Contents

- [Selection table](#selection-table)
- [Method families](#method-families)
- [Device choice](#device-choice)
- [Stopping and status](#stopping-and-status)
- [Solver features](#solver-features)
- [Choosing a solver in the project](#choosing-a-solver-in-the-project)

## Selection table

| Class | Small | Large | Proof needed | Proof not needed |
|-------|-------|-------|--------------|------------------|
| Linear | Simplex | Interior-point, or a first-order method when very large | Simplex or interior-point with a duality gap | First-order method to the gap tolerance |
| Quadratic (convex) | Active-set or interior-point | Interior-point or first-order | Interior-point | First-order |
| Conic | Interior-point | Interior-point or first-order | Interior-point | First-order |
| Mixed-integer | Branch-and-bound with cuts | Branch-and-bound with a good formulation and a heuristic start | Branch-and-bound to the gap tolerance | Large neighbourhood search or a metaheuristic, with a bound when one is cheap |
| Routing, scheduling, packing | Constraint programming or MIP | Metaheuristics and large neighbourhood search | MIP or constraint programming, often only for small cases | Metaheuristics |
| Nonlinear smooth | Gradient-based local method | Gradient-based with multiple starts | Convex: the local method; nonconvex: global branch-and-bound, small only | Multi-start local search |
| Black-box, cheap evaluations | Pattern search, evolutionary methods | Evolutionary and swarm methods | Not available in general | Metaheuristics |
| Black-box, expensive evaluations | Surrogate (model-based) search | Surrogate search with batched evaluations | Not available in general | Surrogate search |
| Multi-objective | Weighted sums or the epsilon-constraint method over an exact solver | Pareto-based evolutionary methods | Exact method per point on the curve | Pareto-based evolutionary methods |

"Small" means enumeration or an exact method finishes well inside `optimize.time_limit`; measure with a short trial run rather than guess.

## Method families

- **Enumeration and hand calculation.** Try every combination when there are few. Always run it on a reduced instance as a check on the real method.
- **Simplex and interior-point.** Exact for linear models. Both return dual values, which show what each constraint is worth.
- **Branch-and-bound with cutting planes.** Exact for integer models; reports a lower and an upper bound, and the gap between them is the honest measure of progress.
- **Dynamic programming.** Exact when the problem splits into stages whose best answers combine; memory grows with the number of states.
- **Constraint programming.** Strong for scheduling and timetabling with many logical rules; proves infeasibility well.
- **First-order methods.** Gradient-style updates on very large linear and quadratic models; fast per iteration and suited to a GPU, with lower accuracy per unit of time than interior-point on small models.
- **Local search family.** Hill climbing, simulated annealing, tabu search, and large neighbourhood search improve a solution by small or structured moves. Simple, strong, and the usual first heuristic to try.
- **Population methods.** Evolutionary, genetic, swarm, and ant-colony methods keep many candidates at once. Useful on rugged landscapes and for multi-objective fronts; they need more evaluations. To tell whether a named method is new or a known family under another name, and how to repair one that stagnates, read `skills/metaheuristic-architect/references/deconstruction-and-taxonomy.md` and `skills/metaheuristic-architect/references/diagnostics-and-remediation.md`.
- **Surrogate methods.** Fit a cheap model of the objective from the evaluations so far and choose the next point where the model predicts gain or is most uncertain. Use when each evaluation is costly.
- **Decomposition.** Column generation, Benders, and Lagrangian methods split a large structured model into a master problem and subproblems.

Mark any capability the solver's own documentation lists as experimental or beta as such in the report.

## Device choice

1. Read `optimize.device`. With `cpu`, skip the check.
2. With `auto` or `gpu`, check three things and record each result: a GPU is present, its driver answers, and the chosen solver documents GPU support for this method family. Read the solver's current documentation for the last point; do not rely on memory.
3. Use the GPU when all three hold and the method gains from it: first-order methods and, where the solver offers one, GPU interior-point on large models; a GPU heuristic phase that feeds good solutions to an integer solver; population methods whose evaluations run in batches; and surrogate model training. The branch-and-bound tree search itself, simplex, and most constraint programming gain little.
4. Otherwise run on the CPU. With `gpu` set explicitly, report the fallback and its reason.

## Stopping and status

| Status | Meaning | How to report it |
|--------|---------|------------------|
| Optimal within tolerance | The gap between the best solution and the best bound is at most `optimize.gap_tolerance` | "Optimal within the tolerance", with the gap |
| Feasible with gap | A valid solution and a bound exist, but the gap is larger | "Good, not proven best", with the gap |
| Feasible without bound | A heuristic found a valid solution and no bound exists | "Good, not proven best", with the baseline comparison |
| Infeasible | No solution meets every hard constraint | The smallest conflicting set of constraints, and which data feed them |
| Unbounded | The objective improves without limit | The missing constraint, usually a forgotten limit or a sign error |
| Stopped at the limit | `optimize.time_limit` ran out first | The best solution so far with its status, and what more time or a better formulation would gain |

A stochastic method's run is reproducible only with its seed, solver version, and settings recorded.

## Solver features

Check each feature in the chosen solver's current documentation before relying on it, and record in the report which ones were used and with what result.

| Feature | Use it when | Watch for |
|---------|-------------|-----------|
| **Warm start** | A good solution already exists: last week's rota, a greedy answer, or the solve before a small data change. Pass it as the starting solution, or the previous basis for a linear model. | The solver may reject a start that breaks a constraint; record whether it was accepted and how much time it saved. |
| **Presolve** | Almost always: the solver tightens bounds, removes redundant rows and fixes variables before the main search. | An infeasibility found in presolve still needs its conflicting constraints reported in the original model's terms. If an answer looks wrong, solve once with presolve off and compare. |
| **Crossover** | An interior-point or first-order solve of a linear model must end at a vertex: exact dual values, binding constraints for step 7, or a basic solution another step needs. | It can cost as much as the main solve; skip it when an approximate answer within the gap is enough, and say so. |
| **Model files** | The model should outlive the run: write it in a standard text format (MPS, free or fixed, or the LP format) to check it with a second solver, attach it to a bug report, or keep it under version control. | Read the file back and confirm the objective of a known solution is unchanged; formats differ in names, integer markers and quadratic terms. |
| **Incumbent callbacks** | Long or time-limited solves: record each new best solution with its time and gap, so a stopped run still returns its best answer and time-to-target can be measured. A callback can also hand the solver a solution found by a heuristic. | Keep the callback light; heavy work inside it slows the search it reports on. |
| **Batch solves** | Many independent models: scenarios, instances, a parameter sweep. Solve them side by side on CPU cores, or batched on a GPU where the solver supports it, with one settings record for all. | Report each model's status, not only the totals; one infeasible scenario is a finding. |
| **Reproducible runs** | Every reported result. | Fix the thread count, the seed and the tolerances (feasibility, integrality, optimality); a parallel solve may return a different equally good answer when these change. |

## Choosing a solver in the project

1. Look for a solver the project already depends on (its manifest, lockfile, or existing model code), per `rules/host-discovery.md`.
2. Check that it supports the class and method chosen above, from its current documentation.
3. When none fits, list candidates by class support, licence terms the user can accept, and hardware needs, and ask the user before anything is installed.
4. Keep the model independent of the solver where the project's language makes that cheap, so a second solver can check the first.
