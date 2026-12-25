# Research-Suite Directory Structure

Reference surface for the [`research-suite`](../SKILL.md) skill. Houses the
research-suite directory-structure table the `/research` pipeline stages
resolve when they need to know where each artifact lands. Loads selectively,
beside `SKILL.md`, so the router's entry-point stays tight.

Research-suite **working state** reuses the plan-suite scaffold under
`<project-root>/.apothem/plans/{suite}/` per the suite-locality invariant at
`rules/context-management-scratch.md` §2, with research-specific subdirectories.
**Deliverables** — the paper, raw data, figures and tables, code — land at
**host-natural locations** discovered per `rules/host-discovery.md`, never
inside `.apothem/plans/`.

| Surface | Location | Holds |
|---------|----------|-------|
| Ideation | `{suite}/_inputs/ideation.md` | Problem formulation, candidate questions, invalidated-prior-hypothesis scan |
| Mission | `{suite}/_spec/mission.md` | The user's mission, saved verbatim once by `/research-spec`; every stage and subagent re-reads it so a long run keeps its aim |
| Research spec | `{suite}/_spec/research-spec.md` | Question, falsifiable hypotheses, scope, inclusion/exclusion criteria, success metrics, acceptance criteria for the improvement loop, contribution type, glossary |
| Discipline profile | `{suite}/_inputs/discipline-profile.md` | Field, method family, contribution type, evidence norms, reporting standard, comparison protocol, venue shape, notation, ethics, skipped stages — see [`discipline-profile.md`](discipline-profile.md) |
| Hypothesis backlog | `{suite}/_inputs/hypothesis-backlog.md` | Untested hypotheses and candidate questions kept as a first-class list, each with its source and status |
| Theory framework | `{suite}/_inputs/theory.md` | Conceptual, theoretical or formal framework (a logic model, theory of change, formal model, interpretive frame or design rationale), defined constructs and relations (R10) |
| Per-source extractions | `{suite}/sources/<id>.md` | One file per source: extracted claims, provenance, authority/recency/relevance score |
| Source ledger | `{suite}/_inputs/source-ledger.md` | Ranked, screened, deduplicated source index with citation keys, the search record, the report-to-study map with flow counts, and the reviewer-mode disclosure (R2/R9) |
| Synthesis | `{suite}/_inputs/synthesis.md` | SOTA map, literature matrix, explicit gap statement |
| Proposal | `{suite}/_inputs/proposal.md` | Objectives → plan-of-record, aims hierarchy, feasibility, resource/risk plan with contingency records, use and impact path (R10), frozen-plan form (R5), data management and sharing plan (R8), the reporting standard from the discipline profile (R9) |
| Call-requirement matrix | `{suite}/_inputs/call-requirements.md` | Optional: each requirement of a supplied funder call mapped to the proposal section that answers it, its draft location, and its status (`/research-proposal --call`) |
| Study design | `{suite}/_inputs/study-design.md` | Operationalized predictions, variables, control conditions, experimental unit, allocation and masking, sample, instruments, power analysis, threats-to-validity |
| Preregistration | `{suite}/_inputs/preregistration.md` | The frozen plan, fixed before the evidence is seen, in the form the method family calls for (R5) |
| Handoff Manifest | `{suite}/_inputs/handoff-manifest.yml` | Stage-to-stage chain per `src/apothem/schemas/handoff-manifest.yaml` |
| Model | `{suite}/_outputs/model.md` | The model stage of `rules/stage-files.md` §1: a small working model of the riskiest part of the plan (a pilot run, screening slice, simulation or worked example), what it showed, and what the frozen plan changed because of it; written by `/research-design` before the freeze, or skipped with its reason recorded |
| Discovery record | `{suite}/_outputs/discovery-record.md` | Target, sets, baseline, rounds against the `eval.discovery_budget` setting, the winner and its held-out result, per [`test-time-discovery.md`](test-time-discovery.md) |
| Experiment log | `{suite}/_outputs/experiment-log.md` + `{suite}/_outputs/reproducibility-manifest.md` | Run log + env/seed/protocol/version pins (R2) |
| Experiment program | `{suite}/_outputs/<deliverable>-program/` (`setup/` `pilot/` `comparison/` `ablation/` `sensitivity/` `statistics/`) | Per-deliverable empirical-program working records; one program subtree per deliverable — see [`experiment-program-scaffold.md`](experiment-program-scaffold.md). Raw per-run data + figures land host-natural (see the bottom row) |
| Analysis | `{suite}/_outputs/analysis.md` | Preregistered tests, effect sizes + CIs, robustness checks, disclosed deviations |
| Resubmission response | `{suite}/_outputs/resubmission-response.md` | Standalone: the limits rows, revision matrix, and propagation check answering a funder's critique (`/research-proposal --resubmission`) |
| Review report | `{suite}/_outputs/review-report.md` | Reviewer scorecard + severity-triaged required-revision list + the submit / revise / retarget decision |
| Loop record | `{suite}/_outputs/loop-record.md` | One row per improvement-loop round: the acceptance criteria checked, the findings routed back to design or experiment, and the stop reason (`/research`) |
| Rebuttal | `{suite}/_outputs/rebuttal-<round>.md` | Comment triage, the response letter, and the manuscript-matches-letter check (`/research-review --rebuttal`) |
| Recovery memo | `{suite}/_outputs/recovery-memo.md` | Rejection classification, the chosen route, and the next-venue objection check (`/research-review --recover`) |
| Publication record | `{suite}/_outputs/publication-record.md` | Submission package manifest, archival/DOI plan, submission checklist |
| Dissemination plan | `{suite}/_outputs/dissemination-plan.md` | Post-acceptance dissemination and use and impact path, preprint, archival, attention tracking, registered-report stage 2 (R8/R10) |
| Paper · data · figures · code | host-natural (`paper/`, `data/`, `analysis/figures/`, …) | The published deliverables, discovered per host-discovery |

The underscore-prefixed directories (`_spec/`, `_inputs/`, `_outputs/`) carry
the closed-purpose semantics of `rules/context-management-scratch.md`;
`sources/` is a research-specific working subdirectory holding per-source
extraction state. Working state can be committed, except what a `private/` folder holds (`rules/canonical-layout.md` §8); deliverables follow the host's tracking conventions.

## Finding the Suite Folder

The suite's first stage creates one dated folder,
`<project-root>/.apothem/plans/<YYYY-MM-DD>-<slug>/`. Every later stage finds
that folder from its `--suite-name <slug>`:

- Use the one folder whose name is a date followed by `-<slug>`. Never create another.
- When more than one matches, ask via the structured-inquiry channel.
- When `--suite-name` is omitted, resolve the suite from the active suite context, and ask via the structured-inquiry channel when that is ambiguous.

## Bindings

- **Drives →** ● Every `/research` stage's artifact placement decision (the table is the layout map).
- **Satisfies →** ● The [`research-suite`](../SKILL.md) skill's reference-surface obligation (the directory map loads selectively, beside the router).
- **Established by ↑** ● [`research-suite/SKILL.md`](../SKILL.md) (the knowledge surface this reference extends).
- **Cross-bound with ↔** ↔ `rules/context-management-scratch.md` §2 (suite-locality invariant). ↔ `rules/context-management-scratch.md` (closed-purpose `_spec/` / `_inputs/` / `_outputs/` semantics). ↔ `rules/host-discovery.md` (host-natural deliverable locations). ↔ [`experiment-program-scaffold.md`](experiment-program-scaffold.md) + [`compute-utilization.md`](compute-utilization.md) (the experiment-program subtree and its execution plan). ↔ `rules/stage-files.md` §1 (the model stage the `model.md` row records).
