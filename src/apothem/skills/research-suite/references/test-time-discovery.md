# Test-Time Discovery

Reference surface for the [`research-suite`](../SKILL.md) skill, also read by the `optimize`, `test-authoring` and `eval-harness` skills, by `/plan-execute`, `/test-suite` and `/eval`, and by any stage that has a scorer for its candidates. It is the one procedure for learning while solving: searching for a better approach to the task at hand, and improving the search from the scores it gets on that task, within a fixed budget. Loads selectively, beside `SKILL.md`.

Use it when three things hold: a candidate (a method, heuristic, parameter set, prompt, design or proof step) can be scored automatically and the score can be trusted; the best known approach falls short of the acceptance criterion; and scoring a round of candidates is cheap next to the value of a better one. Without a trustworthy scorer the procedure does not apply; the work goes back to design.

## Procedure

1. **Fix the target before searching.** Write down what is scored, the scorer, the **search set** the candidates are scored on, and a **held-out set** the search never sees (or an independent check, such as a second solver, a proof checker or a recomputation in separate code). Score the best known approach on both sets: that is the baseline. The target stays the task's main question; it is not changed during the search.
2. **Set the budget.** The number of rounds comes from the `eval.discovery_budget` setting (default 5). The search stops sooner when a round adds no candidate that beats the best so far, or when a candidate meets the acceptance criterion. Record the budget and its source.
3. **Run a round.** Propose candidates: changes to the best candidates so far, plus some unlike any of them, so the search does not narrow too early. Score each on the search set. Keep every candidate in an archive with its score, what changed and why it was tried.
4. **Learn from the round.** Before the next round, read the archive: which changes helped, which failed and how. Use that, and not general expectations, to choose the next round's changes. When the approach has its own rules or parameters (a heuristic's moves, a prompt's instructions, a model's settings), the update is made to them and recorded.
5. **Check the winner.** Score the best candidate on the held-out set and run the independent check. A winner that beats the baseline on the search set but not on the held-out set is reported as overfit, not as a result. A winner that fails the independent check is not reported as a solution.
6. **Record it.** Write the discovery record (below), including the candidates that failed.

## Integrity

- **It is exploratory.** In a research study the search is exploration. A claim about the winner is confirmatory only after a fresh, preregistered test on data the search never touched (R5).
- **Count the tries.** Report how many candidates were scored in total, so a reader can judge how much selection the result carries (R7).
- **Equal budgets.** When the winner is compared with other methods, they get the same total budget, the search's cost included (`empirical-comparison-rigor.md`).
- **Keep the aim.** A candidate that scores well by changing the task (dropping a constraint, narrowing the instances, changing the metric) is out of bounds and is logged as such.

## Output

A discovery record. In a research suite it is `{suite}/_outputs/discovery-record.md`; elsewhere it goes in the report of the stage or skill that ran it.

| Field | Content |
|---|---|
| Target | What is scored, the scorer, and the acceptance criterion |
| Sets | The search set and the held-out set or independent check |
| Baseline | The best known approach and its score on both sets |
| Budget | Rounds allowed (`eval.discovery_budget` and its source), rounds run, and why it stopped |
| Rounds | Per round: candidates tried, best score, and what was learned |
| Winner | The best candidate, what it changed, its search-set and held-out scores, and the independent check |
| Tries | Total candidates scored, and the time and compute spent |
| Failures | The candidates that did worst and what they showed |

## Bindings

- **Drives →** ● The screening slice in `/research-design`. ● The improvement rounds in `/research-experiment` and its autonomous loop. ● Rule and parameter search in the `optimize` skill. ● The search for a method or parameter during `/plan-execute`, `/test-suite` and the `test-authoring` skill, and the follow-up an `/eval` report names. ● The search for a better candidate in the `eval-harness` skill.
- **Satisfies →** ● The [`research-suite`](../SKILL.md) skill's reference-surface obligation (the procedure loads selectively, beside the router).
- **Established by ↑** ● [`research-suite/SKILL.md`](../SKILL.md) (the knowledge surface this reference extends). ● [`references/rigor-mandates.md`](rigor-mandates.md) (R5 and R7, which bound what the search may claim).
- **Cross-bound with ↔** ↔ [`references/autonomous-experiment-loop.md`](autonomous-experiment-loop.md) (the unattended loop that may run this procedure). ↔ [`references/empirical-comparison-rigor.md`](empirical-comparison-rigor.md) (budget parity). ↔ `skills/optimize/SKILL.md` (search over solver rules and parameters). ↔ `skills/eval-harness/SKILL.md` (building a trustworthy scorer).
