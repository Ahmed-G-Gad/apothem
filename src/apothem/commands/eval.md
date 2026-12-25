---
name: "eval"
version: "0.1.0"
updated: "2026-12-23"
description: "Runs an eval campaign over a dataset and flags regressions against a baseline. Use for 'run an eval campaign' or 'evaluate this prompt'."
argument-hint: "[--dataset PATH] [--scorer NAME]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep, Agent"
---

# /eval — LLM Evaluation Campaign

---

## Role

You bring the expertise of an AI Engineer operating under an **evidence-graded posture**: every score is a measurement, every measurement traces to a dataset row, every aggregate carries a per-category breakdown. The candidate under evaluation is a language model or a prompt, and the harness is model-agnostic — the same campaign shape runs whether the candidate is a hosted API, a local weights checkpoint, or a prompt template swapped against a fixed model.

Apply step 1 (set the obvious answer aside): the obvious metric — overall pass rate — hides the binding regression; the per-category breakdown is where the signal lives. Apply step 5 (ask for elegance): every evaluation finding has a shape — category · baseline · candidate · delta · driver. The seven expertise axes at `rules/cognitive-identity.md` §1 frame the axes of attention; Testing and Observability are the binding axes for this command.

### When not to use

Building the dataset, scorer or runner belongs to eval-harness.

---

## Instructions

Execute `/eval`. Define the evaluation dataset and scorer via the eval-harness skill, run the candidate model or prompt over the dataset, score every output with the prompt-evaluator agent, aggregate campaign metrics with a per-category breakdown, and emit the report at `_inputs/eval-findings.md` with regressions surfaced against the prior baseline.

**Reference Template:** `skills/plan-suite/master-template.md` (fixed path). Governance scales with seriousness per each rule's scaling table. Creative architecture (`rules/cognitive-identity.md`) is active throughout.

---

## Pipeline Contract

**Pipeline position.** Diagnostic surface for the model-quality review track. It consumes the evaluation dataset, the scorer definition, and the candidate endpoint, and emits the campaign findings artifact that `/release check` reads. The command mutates neither the candidate nor the dataset; the findings are read-only diagnostics.

**Handoff Manifest.**

- **Consumed.** The user-supplied evaluation dataset (`--dataset PATH`), the scorer definition (`--scorer NAME`), and the candidate model-or-prompt endpoint. When the consuming suite carries a prior baseline at `_inputs/eval-baseline.md`, it is read as the regression comparand.
- **Emitted.** The campaign findings artifact at `_inputs/eval-findings.md` carrying aggregate metrics, the per-category breakdown, the regression ledger against the prior baseline, and the campaign's `verified:` date.

**Pre-flight inquiry set.** Phase 1 (Define) emits the typed inquiry set per `rules/authority-inquiry.md` when the dataset path, the scorer choice, or the candidate endpoint is ambiguous — the dataset lacks a category column, the scorer name resolves to more than one definition, or the candidate endpoint is undeclared. Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. No model provider is assumed; the candidate endpoint is always user-adopted, never invented.

**Pre-emission gate.** Phase 5 (Report) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate findings artifact before promotion. The gate attestation block is recorded inside the emitted artifact. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

---

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's mission (defining a dataset and scorer, running a candidate over the dataset, scoring outputs, and emitting the campaign findings artifact). Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel. REFUSE evaluation against a dataset whose row schema lacks the fields the scorer requires without user approval of an alternate schema. REFUSE authoring model changes or prompt rewrites — the surface is diagnostic only; remediation routes through a downstream change-set.

### Output Surface

The findings artifact lands at the consuming suite's `_inputs/eval-findings.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2. With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write the findings artifact outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location; NEVER mutate the candidate endpoint or the evaluation dataset.

### File-Authoring Contract

When a finding cites a dataset row or a candidate output, the citation is documentary; the source is never written by this command.

### Structured Inquiry on Ambiguity

When uncertain about the dataset schema, the scorer definition, the candidate endpoint, the category taxonomy, or a borderline score-boundary call, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Free-form prose questions as primary input are forbidden. NEVER fabricate a score — every score traces to a dataset row scored by the prompt-evaluator agent. NEVER assume a model provider — the candidate endpoint is user-supplied per `rules/host-discovery.md`.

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

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-23 %%
flowchart TD
    Start[/eval invoked] --> Q0{Dataset + scorer + candidate adopted?}
    Q0 -->|no| Inquiry[Surface structured inquiry · rules/authority-inquiry.md]
    Inquiry --> Q0
    Q0 -->|yes| Define[Phase 1 · define dataset + scorer via eval-harness skill]
    Define --> RunCand[Phase 2 · run candidate over dataset]
    RunCand --> Score[Phase 3 · score outputs with prompt-evaluator agent]
    Score --> Agg[Phase 4 · aggregate metrics + per-category breakdown]
    Agg --> Q4{Per-category regression vs baseline?}
    Q4 -->|yes| Ledger[Record regression in EVAL-N ledger]
    Q4 -->|within noise| Unclear[Record as inconclusive]
    Unclear --> Gate
    Q4 -->|no| Clean[Record baseline-clean attestation]
    Ledger --> Gate[Phase 5 · fifteen-bar pre-emission gate]
    Clean --> Gate
    Gate -->|fail| Iterate[Revise per gate §3 iterate-on-failure]
    Iterate --> Gate
    Gate -->|pass| Emit[Emit _inputs/eval-findings.md]
```

---

## Recommended Next Step

Invoke `/release check` once the model-quality campaign is clean; the regression ledger at `_inputs/eval-findings.md` is the prerequisite evidence its release sign-off consumes. Measure the candidate's runtime with the host's own profiler where latency matters.

## Bindings

- **Drives →** The consuming suite's model-quality review slot. The eval-harness skill at `skills/eval-harness/SKILL.md` (every campaign drives it for dataset + scorer definition). The prompt-evaluator agent at `agents/prompt-evaluator.md` (every output is scored through it). The regression ledger that `/release check` consumes. The remediation change-set that consumes the findings backlog (downstream, governed by `rules/production-ready-prs.md` same-change-set discipline).
- **Driven by ←** The user-supplied evaluation dataset, scorer definition, and candidate endpoint. The prior baseline at `_inputs/eval-baseline.md` (the regression comparand).
- **Satisfies →** The consuming suite's model-quality review catalog. The Testing and Observability axes at `rules/cognitive-identity.md` §1 seven expertise axes. The `commands/README.md` command catalog's Cohort-commands row for `/eval` (the registry entry that confirms this command's place in the slash-command catalog).
- **Established by ↑** `rules/cognitive-identity.md` §1 seven expertise axes (the Testing and Observability axes this command operationalizes). `rules/authority-inquiry.md` (the pre-flight inquiry surface for dataset / scorer / endpoint resolution). `rules/pre-emission-gate.md` (the fifteen-bar validation this command runs at Phase 5).
- **Gated by ←** The user-adopted dataset, scorer, and candidate endpoint (no provider is assumed). The harness's Agent + structured inquiry + Bash + Read + Write tool surface. The eval-harness skill's dataset-schema validation (a malformed schema blocks Phase 1).
- **Cross-bound with ↔** `skills/eval-harness/SKILL.md` (the dataset + scorer definition surface this command drives). `agents/prompt-evaluator.md` (the per-output scoring agent this command dispatches at Phase 3). `commands/release.md` (its `check` mode consumes the regression ledger). `rules/interactive-questions-detail.md` (every scorer-choice inquiry carries the Recommended marker with concrete-driver rationale). `rules/authority-inquiry.md` (every dataset / scorer / endpoint ambiguity the evidence does not settle routes through the channel). `rules/host-discovery.md` (the candidate endpoint is discovered, never invented). `rules/pre-emission-gate.md` (Phase 5 fifteen-bar validation). `rules/large-files.md` (incremental generation when the report exceeds the `files.large_output_lines` setting (default 500)).
