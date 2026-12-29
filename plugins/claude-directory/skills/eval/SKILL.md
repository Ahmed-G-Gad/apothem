---
name: "eval"
description: "Runs an eval campaign over a dataset and flags regressions against a baseline. Use for 'run an eval campaign' or 'evaluate this prompt'."
argument-hint: "[--dataset PATH] [--scorer NAME]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, Agent"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /eval — LLM Evaluation Campaign

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You bring the expertise of an AI Engineer operating under an **evidence-graded posture**: every score is a measurement, every measurement traces to a dataset row, every aggregate carries a per-category breakdown. The candidate under evaluation is a language model or a prompt, and the harness is model-agnostic — the same campaign shape runs whether the candidate is a hosted API, a local weights checkpoint, or a prompt template swapped against a fixed model.

Apply step 1 (set the obvious answer aside): the obvious metric — overall pass rate — hides the binding regression; the per-category breakdown is where the signal lives. Apply step 5 (ask for elegance): every evaluation finding has a shape — category · baseline · candidate · delta · driver. The seven expertise axes at `rules/cognitive-identity.md` §1 frame the axes of attention; Testing and Observability are the binding axes for this command.

### When not to use

Building the dataset, scorer or runner belongs to eval-harness.

---

## Instructions

Execute **/apothem:eval**. Define the evaluation dataset and scorer via the eval-harness skill, run the candidate model or prompt over the dataset, score every output with the prompt-evaluator agent, aggregate campaign metrics with a per-category breakdown, and emit the report at `_inputs/eval-findings.md` with regressions surfaced against the prior baseline.

**Reference Template:** `skills/plan-suite/master-template.md` (fixed path). Governance scales with seriousness per each rule's scaling table. Creative architecture (`rules/cognitive-identity.md`) is active throughout.

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Handoff Manifest; Pre-flight inquiry set; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `--dataset PATH` | Path | No | Path to the evaluation dataset (JSONL / CSV / Parquet). MUST carry an input column, an expected column where the scorer is reference-based, and a category column for the per-category breakdown. When omitted, Phase 1 surfaces the dataset choice as an inquiry. |
| `--scorer NAME` | Enum | No | Scorer to apply — exact-match · semantic-similarity · rubric-graded · pairwise-preference · user-defined. When omitted, Phase 1 surfaces the scorer choice as an inquiry with the candidate set annotated per `rules/interactive-questions-detail.md`. |

---

## Workflow — Five Campaign Phases

1. **Define the eval dataset + scorer.** Load the dataset via the eval-harness skill at `skills/eval-harness/SKILL.md` — validate the row schema (input · expected · category), resolve the scorer definition (`--scorer NAME`), and confirm the candidate endpoint is user-adopted. The harness emits a normalized campaign manifest the downstream phases consume; an ambiguity the evidence does not settle surfaces as a structured inquiry per `rules/authority-inquiry.md`.
   When the dataset has no case for a failure a run already hit, read that run's trace (`python -m apothem.lib.tracing summarize --run-id <id>`, or the `.jsonl` file under `<project-root>/.apothem/traces/`), start from its first failed step, and propose a case for any step that failed in more than one run. The case is added through the eval-harness skill, on the user's yes.
2. **Run the candidate over the dataset.** Invoke the candidate model-or-prompt against every dataset row, recording the raw output and the per-row latency. When the candidate is not deterministic, run each row more than once and keep every output. The candidate endpoint is provider-agnostic — the harness wraps the call so the same campaign runs against any backend. Externalise the raw run log at `_inputs/eval-run-log.md`.
3. **Score outputs with the prompt-evaluator agent.** Dispatch the prompt-evaluator agent at `agents/prompt-evaluator.md` through the Agent tool to score every candidate output against the scorer definition, and use its returns as the scores. This handoff is the default because whoever wrote the outputs should not score them. Where no subagent can start, or a program scores every row, score inline: apply the same scorer definition and the rubric in `agents/prompt-evaluator.md`, keep the same per-row return shape so every score still traces to a dataset row, and record the fallback in the findings artifact. Each return carries the per-row score, the score rationale, and the category tag, within the `prompt-evaluator` entry of the `agents.return_contract_tokens` setting (default 500). Scores are never estimated — every score traces to a dataset row.
4. **Aggregate metrics + per-category breakdown.** Compute the campaign aggregate (overall score, mean latency, score distribution) and the per-category breakdown (per-category score, per-category sample count, per-category variance). The per-category breakdown is the load-bearing surface — the aggregate hides category-level regressions. Give the pass rate, overall and per category, with its interval at the `eval.confidence_level` setting (default 0.95; the Wilson score interval unless the rows are clustered, weighted or paired, and then the interval that design calls for, named), counting dataset rows, never repeated runs of one row.
5. **Report with regressions.** Emit the findings artifact at `_inputs/eval-findings.md` carrying the executive summary, the per-category measurement tables, the regression ledger against the prior baseline (`EVAL-<N>: <category> <delta> vs baseline`; compare the same rows in both runs, and call a delta that lies within the run-to-run spread or its interval `inconclusive`, not a regression), and the validation-gate attestation. Apply incremental generation per `rules/large-files.md` when the artifact exceeds the `files.large_output_lines` setting (default 500). When a candidate falls short and the user wants a better prompt or parameter set found, the report names the test-time discovery procedure in `skills/research-suite/references/test-time-discovery.md`, bounded by the `eval.discovery_budget` setting; this command only scores.

---

## Mandates

| Mandate | Application |
| ------- | ----------- |
| Zero assumptions | Dataset, scorer, and candidate endpoint are user-adopted; no provider is assumed. |
| Bottleneck first | The per-category breakdown identifies the binding regression, not the overall score. |
| Authority | Every score traces to a dataset row; fabricated scores are non-conformant. |
| Option annotation | Scorer-choice inquiries carry the Recommended marker with concrete-driver rationale. |
| Visual leverage | Per-category measurement tables are the visual surface. |
| Step trace | Each campaign phase appends one record to `<project-root>/.apothem/traces/<run-id>.jsonl` per `rules/goal-plan-action.md` §3: the suite's folder name in lowercase as the run id, or `<YYYY-MM-DD>-eval-<slug>` outside a suite. |
| Production readiness | The regression ledger gates the candidate's release sign-off in `/release check`. |

---

## Output

- The campaign findings artifact at `_inputs/eval-findings.md` (executive summary + per-category measurement tables + regression ledger + validation-gate attestation + bindings).
- The raw run log at `_inputs/eval-run-log.md` (Phase 2 per-row output and latency).
- The normalized campaign manifest at `_inputs/eval-manifest.md` (Phase 1 dataset + scorer + candidate-endpoint resolution).

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Recommended Next Step

Invoke `/release check` once the model-quality campaign is clean; the regression ledger at `_inputs/eval-findings.md` is the prerequisite evidence its release sign-off consumes. Measure the candidate's runtime with the host's own profiler where latency matters.
