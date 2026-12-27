---
name: "optimize"
version: "0.1.0"
updated: "2026-12-23"
description: "Models and solves optimization: schedules, routes, budgets, mixes. Use for 'find the best schedule'. Few options: decision-matrix."
archetype: "optimization-template"
userInvocable: true
argument-hint: "[problem] [--mode frame|solve|benchmark] [--device auto|cpu|gpu] [--time-limit SECONDS] [--gap TOLERANCE]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, WebSearch"
---

## Purpose

Turn a decision with many possible answers into a stated optimization model, solve it with a method that fits its structure and size, and report how good the answer is and how that was checked. The skill works for everyday and professional decisions alike: a weekly staff rota, delivery routes, splitting a budget across projects, a meal plan that meets nutrition targets, a production mix, cutting stock from fixed lengths, an exam timetable, or the tuning of a simulation's parameters.

Every answer carries its status. A solution proven optimal within the gap tolerance says so. A feasible solution found within the time limit is reported as "good, not proven best", with its gap when a bound exists. A result is never called optimal on the strength of the method's reputation or the solver's confidence.

## Detection Signal

The user asks to find the best, cheapest, fastest, fairest, or shortest plan subject to limits: "make a schedule that covers every shift", "plan the routes for these deliveries", "how should I split this budget", "minimize waste when cutting these", "tune these parameters", "which mix maximizes profit", or hands over data with a goal and constraints. A request to compare an optimization method against others on benchmark instances also matches (`--mode benchmark`).

**Falsifiable counter-signal.** A choice among a few named alternatives (two vendors, three designs) is NOT a match; that is `decision-matrix`. A question about what optimization is, or a request to explain one algorithm, is answered directly.

## Non-Goals

- **Not a few-options chooser.** A handful of named options goes to `skills/decision-matrix/SKILL.md`; many, continuous, or combinatorial options come here.
- **Not a data source.** Costs, capacities, demands, and rules come from the user or the project's files. A missing quantity is asked for and never invented.
- **Not a solver library.** The skill chooses a method and drives whatever solver or language the project already uses, found per `rules/host-discovery.md`. It installs nothing without the user's approval.
- **Not a publishable method study.** A comparison meant for a paper runs through the research pipeline (`commands/research-design.md`); `--mode benchmark` here produces an engineering comparison with the same statistical floor.

## Settings

Each value below is read from the user's settings; a flag overrides it for one run. The report names where each value came from.

| Setting | Type | Default | Used for |
|---------|------|---------|----------|
| `optimize.device` | `auto`, `cpu` or `gpu` | `auto` | Where the solve runs; `auto` checks the hardware first and falls back to the CPU |
| `optimize.time_limit` | seconds | 60 | Wall-clock limit for one solve |
| `optimize.gap_tolerance` | relative gap | 0.01 | When a solve with a bound may stop and claim "optimal within tolerance" |
| `optimize.benchmark_seeds` | integer | 30 | Independent seeded runs per method and instance in `--mode benchmark` |
| `eval.discovery_budget` | integer | 5 | Rounds of a search for better rules or parameters; it stops sooner when a round finds nothing better |

## Workflow

The mode comes from `--mode`, else from the request: `frame` stops after step 2, `solve` runs steps 1 to 7, `benchmark` runs steps 1 to 3 and then step 8.

1. **Frame the problem.** Write the model in plain words and in mathematical form, each part with its units:
   - **Decision variables:** what is being chosen, its type (continuous, integer, yes/no, order, assignment), and its range.
   - **Objective:** what is minimized or maximized, with its direction. Several objectives are named and either weighted with the user's weights or kept separate for a trade-off curve.
   - **Constraints:** each hard limit and each soft preference, with the penalty for breaking a soft one.
   - **Data:** each parameter with its source (file and line, the user's message, or a measured value).
   Ask, through the structured-inquiry channel per `rules/interactive-questions.md`, for every quantity the request leaves out. Check the units of every term and every constraint; a mismatch stops the work. Give a tiny worked example (two or three variables) so the user can confirm the model means what they meant. Use LaTeX for the formal model when the project's documents already use it.
2. **Classify.** Name the problem class from `references/problem-classes.md` and the features that decide it (linear or not, integer or not, convex or not, how costly one evaluation is, how many variables and constraints). Record the size estimate.
3. **Choose the method.** Pick from `references/method-selection.md` by class, size, and whether a proof of optimality is needed:
   - **Exact methods** (simplex and interior-point for linear models, branch-and-bound and cutting planes for integer models, dynamic programming, constraint programming) when the model fits and a guarantee matters.
   - **First-order methods** for very large linear and quadratic models, where they can run on a GPU.
   - **Metaheuristics** (local search, simulated annealing, tabu search, evolutionary and swarm methods, large neighbourhood search) for large combinatorial or black-box problems where a good answer in time beats a proof that never arrives.
   - **Surrogate methods** when one evaluation is expensive, such as a simulation or a lab run.
   - **Enumeration or a hand calculation** when the problem is tiny; it doubles as the check for anything larger.
   Prefer a solver the project already depends on. Name the method family and why in the report. Decide which solver features the run uses (warm start, presolve, crossover, model files, incumbent callbacks, batch solves) per the solver-features table in `references/method-selection.md`.
4. **Set the device.** With `optimize.device` at `auto`, check for a usable GPU (present, with a working driver, and supported by the chosen solver for this method) and record the check. Use the GPU only for methods that gain from it (listed in `references/method-selection.md`, "Device choice"); everything else runs on the CPU. With `gpu` set and no usable GPU, say so and fall back to the CPU rather than fail silently.
5. **Solve.** Run under `optimize.time_limit` and `optimize.gap_tolerance`. Record the status: optimal within tolerance, feasible with a gap, feasible with no bound, infeasible, unbounded, or stopped at the limit. For an infeasible model, find the smallest set of constraints that conflict and report it; never drop a hard constraint to make a model solve. Fix and record the seed of any randomized method.
6. **Verify independently.** In plain code separate from the solver, recompute the objective from the returned values and check every constraint with its units. Compare the answer with at least one baseline from `references/benchmarking.md` (a hand calculation, a greedy rule, or random search). A solution that fails a check is not reported as a solution.
7. **Test the answer's stability.** Perturb the parameters the user is least sure of and report whether the decision changes. For a linear model, report which constraints bind and what relaxing each one is worth.
8. **Benchmark (`--mode benchmark`).** Follow `references/benchmarking.md`: the same instances, time budget, and hardware for every method; `optimize.benchmark_seeds` seeded runs per randomized method; baselines and known optima where published; time-to-target and final gap; medians with spread and an effect size with its uncertainty; a held-out instance set for any method that was tuned.

When many instances share structure and a heuristic's rules or a solver's parameters could do better, search for a better version on those instances with the test-time discovery procedure in `skills/research-suite/references/test-time-discovery.md`: rounds bounded by the `eval.discovery_budget` setting (default 5), instances held out from the search to check the winner, and every version tried counted in the report.

Code the skill writes follows the project's conventions and `references/code-conventions.md`.

## Return Contract

| Field | Content |
|-------|---------|
| `model` | Variables, objective, constraints, and data, in plain words and in formal notation, with units and sources |
| `class` | Problem class, size, and the features that decided it |
| `method` | Method family, solver used (as found in the project), why it fits, and the solver features used |
| `settings` | Device with the hardware check result, time limit, gap tolerance, seeds, each with its source (setting, flag, or default) |
| `status` | Optimal within tolerance, feasible with gap, feasible without bound, infeasible with the conflicting constraints, unbounded, or stopped at the limit |
| `solution` | The decision in the user's terms, plus the objective value |
| `checks` | The independent feasibility check, the baseline comparison, and the stability result |
| `benchmark` | In `--mode benchmark`: the results table with seeds, spread, effect sizes, and held-out results |

A result without its status or its independent check is non-conformant.

## Foundational Stanzas

### Refusal & Escalation

REFUSE to invent a cost, capacity, demand, or rule; to call a heuristic result optimal; to drop a hard constraint to make a model feasible; and to install a solver without the user's approval. Name what was refused and the boundary crossed, then offer the way forward through the structured-inquiry channel per `rules/interactive-questions.md`.

### Output Surface

The report prints in the conversation. Model and solve code, data files, and benchmark results go where the user names, or where the project keeps similar work, found per `rules/host-discovery.md`. Planning notes stay under `<project-root>/.apothem/plans/`.

### New Files

A new file follows the project's own conventions, found per `rules/host-discovery.md`; the skill runs the project's own tools, never Apothem's.

### Structured Inquiry on Ambiguity

Missing data, the weights between objectives, which constraints are hard, the acceptable gap, and whether to install a solver are the user's decisions. Ask each with a rationale, a recommendation, and a default pointer per `rules/interactive-questions.md`.

## Recommended Next Step

**Check the tiny worked example from step 1 first**: when it matches what you meant, run the full solve and read the status line before the solution.

## Bindings

- **Drives →** ● Every optimization model, solve, and benchmark this skill produces. ● The code it writes, under `references/code-conventions.md`.
- **Satisfies →** ● `skills/README.md` registry (skills/ class). ● `CLAUDE.md` Ambiguity Handling (missing quantities are asked for, never invented).
- **Established by ↑** ● `skills/README.md` (this skill's index entry). ● `rules/host-discovery.md` (the project's solver and language are discovered).
- **Gated by ←** ● User-confirmed data and constraints before solving. ● The host's tools for running code, used with the user's approval.
- **Cross-bound with ↔** ↔ `skills/decision-matrix/SKILL.md` (few named options go there). ↔ `rules/interactive-questions.md` (the inquiry channel). ↔ `rules/dynamism.md` (settings over fixed values). ↔ `commands/research-design.md` (publishable method comparisons). ↔ `skills/eval-harness/SKILL.md` (scoring a solver or heuristic as a candidate). ↔ `skills/research-suite/references/test-time-discovery.md` (bounded search for better rules or parameters). ↔ `skills/metaheuristic-architect/SKILL.md` (the critique, repair, and benchmark of a metaheuristic itself).
