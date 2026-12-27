# Baselines and Benchmarking

Reference for the [`optimize`](../SKILL.md) skill, steps 6 and 8. A method is only as good as what it beats, under the same budget, on instances it was not tuned on.

A benchmark of a metaheuristic meant for publication follows the stricter protocol in [`metaheuristic-architect`](../../metaheuristic-architect/references/implementation-and-benchmarks.md): suites, dimensions, runs, budgets, tests and ablation.

## Contents

- [Baselines](#baselines)
- [Fair comparison](#fair-comparison)
- [Seeds and repetitions](#seeds-and-repetitions)
- [Measures](#measures)
- [Statistics](#statistics)
- [Results table](#results-table)

## Baselines

Every solve is compared with at least one baseline; a benchmark uses all that apply.

| Baseline | When it applies | What it shows |
|----------|-----------------|---------------|
| Hand calculation or enumeration | The instance, or a reduced copy of it, is tiny | That the model and the method agree on a case a person can check |
| Greedy rule | Almost always: cheapest first, nearest next, largest first | How much the method adds over common sense |
| Random search | Black-box and combinatorial problems | Whether the method beats chance under the same evaluation budget |
| The current practice | The user already has a schedule, route, or plan | The gain the user actually gets |
| Known optimum or best known value | A published instance set, or a bound from an exact method | The remaining gap |
| A second solver or method | The project can run one cheaply | That the first result is not an artefact of one tool |

## Fair comparison

- The same instances, the same wall-clock or evaluation budget, and the same hardware for every method. Report the hardware.
- Tuning time counts. A method tuned on the test instances is compared only on a separate, held-out set.
- Each method gets its documented or default settings, or the same tuning effort as the others; say which.
- Instances come from the user's real data where possible, plus generated ones that cover the sizes the user expects. Record how generated instances were made, with their seeds.

## Seeds and repetitions

- A randomized method runs the `optimize.benchmark_seeds` setting (default 30) times per instance with independent, recorded seeds.
- A deterministic method runs once per instance, plus a timing repeat when times are close. An exact integer solver is the exception when speed is the claim: its time can change several-fold with the solver seed or the order of the constraints, so run it under several seeds and compare the distributions.
- Report every run's outcome in a data file; summaries come from that file, not from memory of the runs.

## Measures

- **Final objective and gap** at the budget.
- **Time to target:** the time each run takes to reach a stated quality, such as within one percent of the best known value. Runs that never reach it are counted as such, never dropped.
- **Success rate:** the share of runs that reach the target.
- **Feasibility rate** for methods that can return infeasible answers.
- **Anytime profile:** best value against time, which shows whether a method is quick to good answers or slow to great ones.

## Statistics

The comparison protocol the instance set's own benchmark, the project or the field already uses comes first, cited. Where there is none, use these defaults, chosen because run results are often skewed and shared instances make paired comparison possible:

- Summarize per instance with the median and the spread (interquartile range or the minimum and maximum), not the mean alone.
- Compare two methods across instances with a paired test on per-instance results, and report an effect size with its uncertainty, not a bare p-value.
- When comparing several methods over many instances, use a rank-based comparison across instances and correct for the number of comparisons.
- Say how many instances and runs each claim rests on. A difference smaller than the spread between seeds is reported as no clear difference.

## Results table

| Instance | Size | Method | Runs | Median objective | Spread | Gap to best known | Median time to target | Success rate |
|----------|------|--------|------|------------------|--------|-------------------|-----------------------|--------------|

Close with the overall verdict per method, the effect sizes behind it, the held-out results, and any instance where the ranking flips.
