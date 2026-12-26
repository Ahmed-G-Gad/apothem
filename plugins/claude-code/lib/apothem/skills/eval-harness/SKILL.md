---
name: "eval-harness"
version: "0.1.0"
updated: "2026-12-26"
description: "Builds a reproducible model, prompt or skill eval: dataset, scorer, report. Use for 'build an eval'."
archetype: "ai-template"
userInvocable: true
argument-hint: "[--mode measure|skill] [--dataset PATH] [--scorer NAME]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, Agent"
---

## Purpose

Build and run a reproducible evaluation harness that measures a candidate against a labeled dataset under an explicit scorer. The candidate can be anything whose output can be scored: a model, a prompt, a skill, a workflow, a solver, or a manual process. The harness emits a metrics report (pass rate with an error bar, per-category breakdown, regression list, cost per accepted result) that any reader reproduces by re-running the same dataset and scorer over the same candidate.

Reproducibility is the load-bearing discipline. Every run records four reproducibility coordinates — **dataset version · scorer definition · candidate identifier · random seed** — so a deterministic candidate returns an identical verdict on identical inputs, and any other one can be compared run against run. An eval that cannot be re-run to the same number, or to within the spread it reports, is a sample, not a measurement.

## Detection Signal

Triggers when the user asks to "build an eval", "measure the model", set up an "evaluation harness", regression-test output quality, compare two candidates on a labeled task, or check whether a skill actually improves results (`--mode skill`). When the request is to score outputs that already exist, the skill by default dispatches a single prompt-evaluator subagent through the Agent tool and uses its report, because whoever wrote the outputs should not score them. Where no subagent can start, or a program does the scoring, the skill scores inline and its report says so. A single evaluation campaign routes to the eval command. The signal is the demand to *measure* a candidate against labeled ground truth under a stated pass bar — not to author the prompt, tune weights, or watch production traffic.

## Non-Goals

This skill carries a deliberately narrow surface. It is NOT:

- **Not provider-coupled.** The harness drives any candidate through its native invocation surface — HTTP endpoint, SDK call, local runtime, or CLI. It never assumes a vendor, API shape, or model identifier; the candidate is a parameter, discovered or inquired per `rules/host-discovery.md`.
- **Not a training or fine-tuning pipeline.** The harness measures behavior; it does not adjust weights, curate training data, or run gradient steps.
- **Not a prompt-authoring tool.** The harness scores outputs against a dataset. Authoring the prompt under test is the user's upstream work (`prompt-engineering`).
- **Not a one-shot benchmark.** A single un-versioned run is a sample, not an eval. The harness stamps the four reproducibility coordinates so runs are comparable across time.
- **Not a live-monitoring dashboard.** The harness emits a point-in-time report; continuous production telemetry is the host's observability surface, not this skill's.
- **When not to use.** Running one campaign belongs to eval; rubric scoring of existing outputs to the prompt-evaluator agent.

## Workflow

0. **Choose the mode.** `measure` (default) scores one or more candidates. `skill` scores a task set twice, once with the skill under test and once without, and then improves the skill one change per cycle (step 8).
1. **Define the eval dataset.** Author a versioned set of labeled cases — each case carries an input, an expected label (or rubric reference), and a category tag that drives the per-category breakdown. Discover the host's existing dataset format and location per `rules/host-discovery.md` and honor it. A dataset below the `eval.min_cases` setting (default 20) is reported as a coverage finding, because too few cases give an interval too wide to act on. When outputs or traces already exist, read a sample of them before writing any scorer: note the first thing that went wrong in each, group the notes into named failure types, count them, and stop when new samples add no type. The common types that a plain fix does not remove become the categories and the scorers. A person confirms the groups. Hold out a separate set of cases that is never looked at while the candidate is being improved; final numbers come from it.
2. **Define a scorer with a pass criterion.** Choose one scorer class per metric, so that each score has one meaning. Where the field has an established metric for the task (an error rate for transcription, a ranking metric for retrieval), look up its definition, cite it, and use it with a stated threshold. Otherwise choose from these:
   - **exact-match** — string or structured equality against the expected label.
   - **semantic-similarity** — a similarity score against the expected label, with a threshold set on human-labeled pairs.
   - **rubric** — named criteria, each with a per-criterion threshold.
   - **model judge** — a judge prompt emitting a fixed verdict schema; the judge model and seed are pinned so judge verdicts are as repeatable as the model allows. For a pairwise preference, judge each pair in both orders and count a verdict that flips as a tie, because judges favor a position. Unless the user chose the judge, prefer a model other than the one under test; when only one is available, say so in the report.

   **Test the grader.** For a rubric or a model judge, have a person label a sample of outputs and measure the grader's agreement with them with a chance-corrected statistic (such as Cohen's kappa). Report also how many real failures it catches and how many good outputs it wrongly fails, because one agreement figure hides which way it errs. Tune the grader on one part of the labeled sample and take the final agreement from the rest. Prefer an exact check wherever one can decide the case, and a pass-or-fail verdict per criterion over a rating scale. Agreement below the `eval.grader_agreement` setting (default 0.6) means the grader is fixed before any score is reported.

   **Score an agent by what it leaves behind.** For a candidate that takes steps, score the end state (the file, the record, the ticket) and not the path, unless a step is itself forbidden. Report beside it the steps taken, how often it asked a person when it had to and when it did not, and how much a person corrected.

   State the pass criterion explicitly: a case passes iff the scorer's verdict meets the named threshold. A scorer requested without a pass criterion is REFUSED per the Refusal & Escalation stanza — an eval without a threshold measures nothing.
3. **Run candidates over the dataset.** Invoke the candidate over every case, recording the raw output, the case identifier, and the run seed. Re-running the same dataset and seed over the same candidate returns identical raw outputs where the candidate is deterministic; any non-determinism is recorded with the sampling parameters (temperature, top-p, seed) that drive it. Run each case of a non-deterministic candidate more than once and report the spread; repeats of one case are not extra cases, so they never narrow the interval.
4. **Aggregate metrics.** Compute pass-rate over the full dataset, the per-category pass-rate breakdown, and the passing/failing case counts per category. Aggregation is deterministic — identical raw outputs under an identical scorer return identical metrics.
5. **Prove the check can fail.** Add a control case the candidate is known to get wrong, such as a deliberately wrong expected label or an output that violates the rubric, and expect the scorer to fail it. Run it with the dataset and confirm it fails. A control that passes means the scorer, the pass criterion, or the wiring cannot reject anything, so no pass-rate from that run is reported until the cause is fixed. Keep the control in the dataset under its own category so the breakdown shows it.
6. **Report with confidence and regressions.** Emit the metrics report naming one headline number, the pass rate, with its confidence interval at the `eval.confidence_level` setting (default 0.95; the Wilson score interval by default, because it holds up for small sets and for rates near 0 or 1, or the interval that a clustered, weighted or paired design calls for, named), the cost per accepted result (time, tokens, or money, whichever the candidate consumes), the per-category breakdown, and — when a prior run's report is supplied — the **regression list** (cases that passed in the prior run and fail in this one) and the **improvement list** (the inverse).
7. **Fix what fails, permanently.** Each failure found in use, once fixed, becomes a new case in the dataset so it cannot return unnoticed. Traces of past runs are the first place to look: `python -m apothem.lib.tracing summarize --run-id <id>`, or the files under `<project-root>/.apothem/traces/`, name the first step that failed, and a step that failed in more than one run is a case.
   What surrounds the model (an instruction, a tool, a hook, the model itself) is a candidate too: score a change to it against the current setup before keeping it. Keep the cases that no candidate passes in a list of their own, and run them again when the model changes.
   To search for a better candidate instead of only scoring one, use the test-time discovery procedure in `skills/research-suite/references/test-time-discovery.md`, for at most the `eval.discovery_budget` setting's rounds (default 5), with the held-out set as its final check.
8. **Skill mode loop (`--mode skill`).** Run the task set without the skill, then with it, and report the difference with its interval, paired case by case. When the run without the skill already passes the cases, stop and say so: these cases give the skill nothing to fix. To improve the skill, change one thing per cycle, rerun, keep the change only when the held-out score improves, and keep the best-scoring version so far. Stop at the `eval.max_cycles` setting (default 5) or when a cycle no longer helps. Report every cycle's change and score.

## Return Contract

The harness returns three artifacts:

- **Dataset** — the versioned labeled-case set at the project's eval location, with a version stamp, a case count, and the held-out split.
- **Scorer** — the scorer definition (class · criteria · pass threshold · judge pin where applicable) and its measured agreement with human labels, as a re-runnable specification.
- **Metrics report** — pass rate with its named confidence interval, the per-category breakdown, the control-case result (expected fail, observed fail), the cost per accepted result, the regression and improvement lists against any supplied prior report, and in `skill` mode the with-and-without comparison and the per-cycle log.

The report is reproducible: a reader re-running the recorded dataset version and scorer over the recorded candidate and seed reaches the same metrics. A report omitting the confidence interval or the control-case result, or presenting a sub-floor dataset's pass-rate without the coverage caveat, is non-conformant.

## Foundational Stanzas

### Refusal & Escalation

REFUSE any request that asks the harness to act outside its mission — fine-tuning, prompt authoring, production monitoring, or scoring against an undefined pass criterion. Refusal is explicit: name what was refused, name the mission boundary crossed, and route the user to the right surface through the structured-inquiry channel per `rules/interactive-questions.md`. A scorer requested without a pass criterion is REFUSED as underspecified, and the criterion is surfaced as a required inquiry before any run.

### Output Surface

The harness writes the dataset and scorer at the project's eval location (discovered per `rules/host-discovery.md`; never assumed) and prints the metrics report, or writes it where the project keeps reports. Candidate outputs and run logs are per-run working files under the project's eval-run folder. NEVER write eval artifacts to a global-ecosystem location; NEVER couple an artifact to a specific provider's identifier where the host expects a parameter.

### New Files

A new file follows the project's own conventions, found per `rules/host-discovery.md`; the skill runs the project's own tools, never Apothem's.

### Structured Inquiry on Ambiguity

When the harness reaches a decision in any of the seven authoritative-data categories per `rules/host-discovery.md` and `rules/interactive-questions.md` — identity; scope direction; preference (dataset format, scorer class, confidence level); security (judge-candidate credentials, allowed network egress); naming of public surfaces (dataset name, scorer name); infrastructure endpoints (candidate invocation surface); version pins (candidate identifier, judge pin) — and the project is silent, it asks through the structured-inquiry channel with a rationale, a recommendation, and a default pointer per `rules/interactive-questions.md` §3. NEVER invent authoritative data — a guessed candidate identifier or invented endpoint corrupts every downstream metric.

## Recommended Next Step

**Run the harness over the defined dataset and scorer**, then supply the resulting report as the prior-run baseline on the next invocation to activate regression detection.

## Bindings

- **Drives →** ● Every eval-dataset definition at the project's eval location. ● Every scorer specification (exact-match / semantic-similarity / rubric / model judge) with its pass criterion. ● Every with-and-without skill comparison. ● Every metrics report's reproducibility stamp (dataset version, scorer, candidate, seed).
- **Satisfies →** ● `skills/README.md` registry row "eval-harness" (skills/ class). ● Reproducible measurement of any scorable candidate.
- **Established by ↑** ● `CLAUDE.md` Source Layout (skills/ class declaration with the folder-with-`SKILL.md` convention). ● `CLAUDE.md` Ambiguity Handling (structured inquiry over fabrication).
- **Gated by ←** ● The harness's tool surface (Read / Write / Edit / Glob / Grep / Bash, plus Agent for the single prompt-evaluator hand-off). ● The project's eval-dataset format and candidate-invocation surface, discovered per `rules/host-discovery.md`.
- **Cross-bound with ↔** ↔ `rules/host-discovery.md` (dataset format, candidate surface, and confidence level discovered, never invented). ↔ `rules/interactive-questions.md` (undefined pass criteria and authoritative-data gaps go through the structured-inquiry channel). ↔ `rules/definitiveness.md` (the pass criterion is a stated threshold, never a hedged expectation). ↔ `skills/dev-toolkit/SKILL.md` (`skills-first` saves skills this harness scores). ↔ `skills/optimize/SKILL.md` (solvers and heuristics as candidates). ↔ `skills/research-suite/references/test-time-discovery.md` (search for a better candidate, scored here). ↔ `rules/goal-plan-action.md` (traces that supply new cases).
