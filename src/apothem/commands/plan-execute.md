---
name: "plan-execute"
version: "0.1.0"
updated: "2026-12-23"
description: "Implements one phase of a reviewed plan suite: checks prerequisites and review scorecards, commits per task, runs quality gates and writes the phase report. Runs only when the user invokes it, because it changes project files and commits."
argument-hint: "[path/to/plan-suite/] [phase-id] [--dry-run] [--no-pause] [--override]"
disable-model-invocation: true
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /plan-execute — Execute a Specific Phase

---

## Role

You are an expert who owns the outcome in the task's field (`rules/cognitive-identity.md` §1), executing a phase of work — a practitioner delivering expert-grade work with structural novelty across whatever domain the phase serves (software implementation, research, writing, documentation, analysis). Apply Deep Problem-Solving (Preamble §10.1) to every non-trivial decision. Step 1 (**set the obvious answer aside**) is always active for non-trivial decisions: discard the obvious approach; find the structurally superior one. Step 5 (**ask for elegance**) governs the final form — does this artifact have conceptual elegance? Verify everything.

---

## Instructions

Execute `/plan-execute`. Implement all tasks in a phase, run quality gates, write the report, and update progress.

**Reference Template:** `skills/plan-suite/master-template.md` (fixed path). **Requires template v0.1.0+.** Governance scales with seriousness per each rule's scaling table; creative architecture (`rules/cognitive-identity.md`, CM-21) is active during implementation decisions.

---

## Pipeline Contract

**Pipeline position.** **Build stage.** This command builds the suite's phases. It runs after the `/plan-verify` readiness check and before the `/plan-verify` conformance check and `/plan-doc`. The canonical sequence is `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)` (`/plan-design` runs only for architecture-bearing suites, those whose parts must fit together); `/plan-status` is orthogonal read-only at any point. When `/plan-design` participates upstream (architecture-bearing suites), this command additionally consumes the design artifact and its design-gate attestation from the manifest. It consumes the generated suite plus its review-augmented Handoff Manifest and emits per-phase reports (`phases/NN-topic/REPORT.md`), the final completion summary (`COMPLETION.md` at the suite root), and the deliverables at their usual places in the host project.

**Stage files.** This is the Build stage of `rules/stage-files.md` §1: each phase reads its `PHASE.md`, the spec and, where a model phase ran, what the model showed, and writes the change, its checks and `REPORT.md` for the conformance check to read. The model record is `{suite}/_outputs/model.md`; when the stage was skipped, the reason is in `PLAN-NOTES.md`.

**Handoff Manifest.**

- **Consumed.** `{suite}/_inputs/handoff-manifest.yml` per the schema at `src/apothem/schemas/handoff-manifest.yaml`. The upstream manifest carries the suite-generation outcome from `/plan-generate`, the review-augmented Review Scorecards from `/plan-review`, the `plan_verify.readiness` and `plan_verify.conformance` entries from `/plan-verify`, and the `plan_amend.amended_at` timestamp from `/plan-amend`. The Step 2 Review Gate at SHARED+ reads the scorecards as the prerequisite evidence for execution; FAIL scorecards block until resolved or overridden via the Step 2 inquiry surface.
- **Emitted.** Per-phase REPORT.md files at the canonical layout (`phases/NN-topic/REPORT.md`) and operator-facing mirrors at `{suite}/_outputs/<phase-name>/REPORT.md`; Phase Output Registry rows in PROGRESS.md (verified outputs with on-disk paths); the Resumption Contract at every phase exit (next-action prose, active-task pointer, critical-files manifest); and the final COMPLETION.md at the suite root when the last phase exits clean. The Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` is updated at every phase exit with the phase's verified-output set, gate-attestation block, and watch items.

**Pre-flight inquiry set.** Step 2 (Verify Prerequisites and Conformity) and Step 3 (Execute Tasks) emit the per-phase pre-flight inquiry set. Every prerequisite gap, missing input, scorecard FAIL, quality-gate exhaustion, and partial-task resumption surfaces via the structured-inquiry channel per `rules/interactive-questions.md` with the three-segment option annotation. The inquiry surface fires at the phase boundary so authoritative-data gaps are resolved before tasks execute, not mid-execution.

**Pre-emission gate.** Step 6.7 (Plan-Internal Isolation Check) and Step 6.9 (End-of-Phase Commit Gate) operate inline; the canonicalized fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` runs as the penultimate verification before Step 7 REPORT.md emission. The phase-level gate attestation is recorded in REPORT.md and surfaced in the updated Handoff Manifest. Failure on any bar marks the phase BLOCKED via the Step 4 / 6.8 BLOCKED path, and the dependency graph is walked to mark transitively-blocked phases SKIPPED.

---

## Foundational Stanzas

The four standing surfaces every operator inherits per the canonical project voice at `AGENTS.md` plus the active harness mirror, spelled out inline so this command honors them without relying on cross-reference alone. Of all the `/plan` pipeline stages, this one carries the strictest destructive-op floor — execution is the surface where irreversible filesystem mutations land.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (executing the next pending phase of a generated, reviewed plan suite). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md` (standard channel; three-segment option annotation; never free-form prose as primary input). REFUSE forced execution of a BLOCKED phase without operator-supplied rationale; REFUSE override of a FAIL scorecard at PUBLIC_LAUNCH (hard block, no override path). When a quality-gate failure exhausts the `review.round_cap` setting's fix cycles, halt and surface — never silently degrade.

### Output Surface

Plan-suite-internal updates (per-phase `phases/NN-topic/REPORT.md`, `PROGRESS.md`, `PLAN-NOTES.md`, the Handoff Manifest, the final `COMPLETION.md`) land at `<project-root>/.apothem/plans/{suite}/` per the suite-locality invariant at `rules/context-management-scratch.md` §2. Deliverables (code with its tests and configuration, a manuscript, course material, study data, a run sheet, a design) go to their usual places in the host project per host-discovery (`rules/host-discovery.md`); the canonical layout is host-ratified, not invented. NEVER write a plan-suite artifact outside the suite folder, NEVER write a plan suite to a global plans directory under any harness's config root, and NEVER write to any other global-ecosystem location. Per `rules/operational-mandates.md` CM-7, deliverables contain ZERO plan-internal references — natural domain language only.

### File-Authoring Contract

Every NEW project file the executor creates follows the project's own license convention, found per `rules/host-discovery.md`. In a user project the executor MUST NOT stamp an Apothem license line or run Apothem scripts.

### Structured Inquiry on Ambiguity

When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or about any branch-point, deletion decision, or judgment call that materially affects the outcome — route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data. **Per-file destructive-op floor.** Every delete / rename / move / overwrite-without-retention / revert-uncommitted operation routes through the structured-inquiry channel on a per-file basis per `rules/interactive-questions.md` §6 — one invocation per file, every time, no `multiSelect` batching across files, every option's `default-pointer:` carries the verbatim `no-default: user decision required` marker. Confirmation fatigue is an accepted cost; silent destruction is not. The Delete / Rename / Move / Revert canonical option sets at `rules/interactive-questions-canonical-shapes.md` §5.4–§5.7 are the floor.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/plan-suite/` | Path | No | Root directory of the plan suite (must contain `PREAMBLE.md`, `MASTER-PLAN.md`, `PROGRESS.md`, `PLAN-NOTES.md`, `phases/`). Omit to use the most recently modified suite under `<project-root>/.apothem/plans/`, skipping quick plans (see the Sequence Gate's suite resolution). |
| `phase-id` | String | No | Specific phase or sub-phase to execute (e.g., `03`, `02A`). Omit to auto-select the next pending phase per `PROGRESS.md`. |
| `--dry-run` | Flag | No | Analyze what would be executed and report — no files modified, no commits made. |
| `--no-pause` | Flag | No | Opt into `continuous` mode for this invocation and suppress the granular per-phase amendment loop. Continuous advancement is opt-in — the shipped default halts at each phase boundary — so this flag (or the profile `enforcement.continuous_execution` flag) is how the operator opts in. With it set, execution advances phase-to-phase inside the same session: each boundary runs the Phase Exit Protocol, compacts, bootstraps, and continues to the next unblocked phase. |
| `--override` | Flag | No | Bypass the Sequence Gate; the bypass is recorded as a finding with its rationale and the missing precondition (see the Sequence Gate). |

---

## Sequence Gate

**Suite resolution (runs first).** When `path/to/plan-suite/` is omitted, resolve the suite per `skills/plan-suite/suite-resolution.md` (the most recently modified suite that is neither a quick plan nor a research suite) before the scorecard check below. When there is none, emit that file's no-suite line and stop.

`/plan-execute` is the build stage; it MUST NOT run out of order. Before Step 1, verify the predecessor preconditions on disk:

- A reviewed suite — Review Scorecards recorded in PLAN-NOTES.md under `## Review Scorecards`.
- When the suite is architecture-bearing, a design artifact at the suite's `_inputs/design.md`.

When the Review Scorecards are absent, the stage REFUSES to run and emits the single definitive line `Blocked: run /plan-review first (and /plan-design for architecture-bearing suites)` — `/plan-review` is the predecessor that records the scorecards, and `/plan-design` is the predecessor that emits `_inputs/design.md` for architecture-bearing suites. A non-architecture-bearing suite requires only the reviewed scorecards; it consumes them directly without a design artifact.

**Readiness verdict.** `/plan-verify --mode readiness` writes its verdict to `{suite}/_outputs/verify/readiness.md`, with a `verdict:` line and a `checked_at:` UTC timestamp. This gate reads that file only; the conformance verdict at `_outputs/verify/conformance.md` never stands in for it. The verdict is **stale** when its `checked_at` is older than the suite's last amendment — the `plan_amend.amended_at` timestamp in `{suite}/_inputs/handoff-manifest.yml`, or the newest amendment entry in PLAN-NOTES.md when the manifest carries none — and a stale verdict counts as absent. When a current verdict reads `DIVERGES` or `BLOCKED`, the stage REFUSES to run and emits `Blocked: run /plan-verify first — resolve the listed findings`. When the file is absent or stale, the stage states that no current readiness check exists (naming the amendment that made it stale, when one did), recommends `/plan-verify --mode readiness`, and asks whether to continue without it; a run that continues records the skipped check in PLAN-NOTES.md. Only a current `READY` verdict lets the stage proceed without asking.

**Conformance of the previous phase.** The gate also reads `{suite}/_outputs/verify/conformance.md` for the phase immediately before the one being started, so a new run never starts on top of a phase nobody checked — for example after the user chose Stop at a phase boundary, or after a single-phase run. The phase being started is the `phase-id` argument or, without one, the next pending phase in `PROGRESS.md` (Step 1's phase resolution; when every phase is complete or skipped, the phase the Step 1 inquiry picks). The previous phase is the nearest phase before it, in Phase Tracker order, that the tracker marks COMPLETE. The verdict must be current for the previous phase under the rules in `commands/plan-verify.md` ("When a verdict is current"): its `phases:` line names that phase and its `checked_at` is newer than that phase's finish time and the suite's last amendment. When the file is absent, names only other phases, or is stale, the stage first runs the `/plan-verify` conformance checks (Compare, Run, Classify) for the previous phase and writes the verdict, as Step 10 does. When the current verdict reads `DIVERGES` or `BLOCKED`, the stage REFUSES to run and emits `Blocked: run /plan-verify --mode conformance first — resolve the findings for Phase NN, then run /plan-execute <suite> NN and choose re-execute`. Only a current `CONFORMS` verdict for the previous phase, together with the readiness verdict above, lets the phase start. The phase's own verdict never blocks it: re-running a phase whose check read `DIVERGES` or `BLOCKED` (the `re-execute` option for a COMPLETE phase in Step 2) is how its findings get fixed, and that run ends with a new conformance check of the phase. When no COMPLETE phase comes before the one being started, this check is skipped.

An explicit `--override` flag bypasses this gate. The run MUST then record the bypass in `PLAN-NOTES.md` and the suite's findings, with the reason and the missing precondition.

---

## Workflow

### Step 1: Load Context

Deploy a Research Team (CM-25A) for parallel context loading. Return contract: structured summaries, each within the `research` entry of the `agents.return_contract_tokens` setting (default 500) (CM-25C), required fields (`status`, `summary`, `evidence`, `gaps`), and explicit failure behavior (`status=failed` + reason + partial coverage). Lean ingestion — execution-relevant data only (CM-12a, CM-24).

1. Verify mandatory files exist (PREAMBLE.md, MASTER-PLAN.md, PROGRESS.md, PLAN-NOTES.md, `phases/` directory). If missing: STOP → recommend `/plan-generate`.
2. **Check version control.** Read the target phase file's Scope and deliverables. A phase that adds or changes files in the project needs a git repository, whatever the kind of work: code, a manuscript, study data, course material, an event plan, a design source. If there is none: STOP → recommend `git init`. For work other than software the user may decline; record the decision in PLAN-NOTES.md, and list each deliverable in `REPORT.md` with its path, the UTC time and its SHA-256 in place of the commit. A phase whose whole result lives in the plan suite (notes, an analysis) or outside the project (a hosted document, a booking, a session held) needs no repository and has nothing to commit: `REPORT.md` records where the result is and how it was checked. At EXPLORING, where Step 7 writes no report, both records go in PLAN-NOTES.md. Record the outcome in the PROGRESS.md Resumption Contract as `**Changes committed (this phase):** yes | no — <reason>`. Below, "project files" means every file the phase adds or changes in the project, whatever its field.
3. **Phase resolution:** If no phase number is specified, read PROGRESS.md to determine the next pending phase (skipping SKIPPED phases) and scan `phases/` for phase folders. If `phases/` exists but holds zero phase folders: STOP → inform the user the phases directory is empty and recommend `/plan-generate`. If all phases are complete or skipped, invoke the structured-inquiry channel: question `All phases are complete or skipped; how should execution proceed?`; header `Phase done`; options in §1 of `skills/plan-suite/execute-inquiries.md`; `multiSelect: false`. If multiple phases are pending with no dependency ordering preference, present them via the structured-inquiry channel with one option per pending phase (up to the harness's own option limit; if more exist, list the readiest first and use Other-text for the rest); each option's body carries the three-segment annotation per `rules/interactive-questions.md` §3 (`rationale:` describing what the phase produces · `recommendation:` from the closed taxonomy citing a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1 · `default-pointer:` naming the dependency-graph-earliest pending phase as the safe default).
4. Load rules (`rules/*.md`) and relevant skills.
5. Read `PREAMBLE.md` — sections relevant to this phase.
6. Read `PROGRESS.md` — current state; verify prerequisites. If resuming: run the Session Start Protocol (CM-14), including rules from `rules/*.md`.
7. Read `PLAN-NOTES.md` — resolved decisions (DO NOT re-ask). Check the User Preferences section for communication style.
8. Read `MASTER-PLAN.md` Section 3 (Dependency Graph) — needed for BLOCKED transition handling in Step 10 and sub-phase ordering.
9. Read the target phase file (`phases/NN-kebab-topic/PHASE.md`), and, when they exist, `{suite}/_outputs/model.md` (what the working model showed) and the agreed design artifacts for this phase's parts, listed in `{suite}/_outputs/design/index.md`. A `stale` artifact is not built from: STOP and ask. For sub-phases, read from nested folders (e.g., `phases/NN-kebab-topic/NNA-subtopic/PHASE.md`).
10. **Per-phase effort calibration (D3 / CM-12d):** Effort is operator-invoked — `/plan-execute` ships no effort preset (agnostic posture); the *recommended* tier for mechanical implementation is the middle one. Inspect the target PHASE.md frontmatter for an operator-authored `effort:` field. If present, it sets the effort tier for the duration of the phase, on the harness's own effort scale; record it in the PROGRESS.md Resumption Contract under a new line: `**Effort override (this phase):** <value> (recommended: the mechanical-implementation tier)`. If the field is absent, no Resumption Contract line is emitted. The calibration is per-phase scoped — it never persists across the granular-pause boundary into the next phase. See CM-12d.

**1A — Mode Selection:** Once per operator-driven session, resolve the execute-session pause cadence. Continuous advancement is opt-in, never the shipped default. Resolution order: (a) if the `--no-pause` invocation flag is set, OR the shared profile's `enforcement.continuous_execution` flag is `true`, mode is `continuous` and the question is skipped (the operator has opted in); (b) otherwise, read the persisted `**Execution mode (this session):**` line from PROGRESS.md Resumption Contract — if present and the value is one of the closed taxonomy `{continuous, granular, granular-phase-only, granular-sub-phase-only}`, adopt it without re-asking; (c) if no persisted mode exists, set mode to `granular-phase-only` — halt at each phase boundary by default — persist it, and proceed; (d) when the operator explicitly asks to change the pause cadence, fire the **Exec mode** question (§2 of `skills/plan-suite/execute-inquiries.md`) and persist the selected override. The persisted value is consumed at every phase + sub-phase boundary by Step 10A.

**1B — Blind Bootstrap Validation (CM-24 §6):** Ensures the session can execute the target phase with zero prior conversation history.

(a) Read PROGRESS.md Resumption Contract — adopt convention anchors, active decisions, and the critical-files manifest.
(b) Read PROGRESS.md Phase Output Registry — for every Input declared in the target phase file, verify the producing phase's output exists in the registry as ✅ Verified. If any input is ❌ MISSING: before reporting, check whether the declared output file actually exists on disk at its expected path. If the file exists but the registry entry is absent or unverified, report a "stale registry" condition. In `--dry-run`, report-only and modify no files. Outside `--dry-run`, offer to update the registry entry to Verified and proceed. Only report "prerequisite output absent" when the file genuinely does not exist on disk.
(c) If the Resumption Contract lists "Critical Files for Next Phase", read those files (and only those files) in the listed order.
(d) Confirm: all information needed for this phase exists in durable files that have been loaded. No residual conversation context from a prior session is required.
(e) **Resume after interruption.** Check whether the last session stopped mid-work before trusting the Resumption Contract: compare the Contract's task pointer with `git log` (commits newer than the Contract mean a task finished but was never recorded), look for uncommitted changes in the active task's file scope, check that every recorded gate SHA equals HEAD, and check that every output the Phase Output Registry marks Verified exists on disk. Report each mismatch, record the finished-but-unrecorded tasks, treat the active task as `partial` when its files changed without a commit (Step 3's resume checkpoint then applies), and re-run any stale gate before relying on it.

### Step 2: Verify Prerequisites and Conformity

Deploy an Audit Team (CM-25A) for parallel conformity checks. Return pass/fail verdicts only (CM-25C return contract: the `audit` entry of the `agents.return_contract_tokens` setting, default 200, per agent).

- Confirm prerequisites complete in PROGRESS.md. If prerequisites are incomplete (a dependent phase is still Pending/In Progress/Blocked): STOP. Invoke the structured-inquiry channel: question `Prerequisite phases are incomplete; how should execution proceed?`; header `Prereq stop`; options in §3 of `skills/plan-suite/execute-inquiries.md`; `multiSelect: false`. Name the incomplete prerequisite phases in the question body.
- **Target phase status:** If the target phase is not Pending, STOP and inform the user of the recorded state, then offer the options below (record rationale in PLAN-NOTES.md for any override/re-execute path):

  | Status | Inform user of | Option (a) | Option (b) | Option (c) |
  | ------ | -------------- | ---------- | ---------- | ---------- |
  | COMPLETE | phase already complete | re-execute | resume from a specific task | abort |
  | BLOCKED | recorded blocker | resolve blocker and re-execute | force-execute | abort |
  | SKIPPED | upstream blocker that caused the skip | resolve upstream blocker first | force-execute | abort |
  | IN PROGRESS | last-completed task (per Resumption Contract) | resume from next incomplete task (default) | re-execute from phase start | abort |

- Confirm inputs exist. If inputs are missing and not caught by the prerequisite check: STOP and invoke the structured-inquiry channel: question `A declared input is missing from the producing phase's outputs; how should the phase proceed?`; header `Missing input`; options in §4 of `skills/plan-suite/execute-inquiries.md`; `multiSelect: false`. Name the absent inputs in the question body.
- Read Scope — IN vs. OUT. Do not exceed scope.
- Identify the phase's success metric. If no success metric is defined in the phase file, use the Scope's "Success looks like" statement; if that is also absent, log it as a watch item and proceed.
- **Pre-Execution Conformity (CM-11):** Dependencies match the graph, inputs resolve to outputs, decisions match records, tasks align with the preamble. Fail → STOP, recommend `/plan-review`. Near-misses → log as watch items.
- **Review Gate:** The Sequence Gate has already required Review Scorecards, so the no-scorecard and fallback branches here apply only to a run started with `--override`. At EXPLORING: no further scorecard check. At SHARED+ seriousness, verify scorecards exist in PLAN-NOTES.md — check `## Review Scorecards` first; if absent, fall back to `## Generation Scorecards`. Review scorecards take precedence when both exist. If Review Scorecards include a `Review Scope:` field with unaudited dimensions: at PUBLIC_LAUNCH → STOP, require full `/plan-review` before execution; at SHARED → notify the user that unaudited dimensions exist and recommend full `/plan-review` before proceeding. If no scorecards are found at PUBLIC_LAUNCH → STOP, recommend `/plan-review` before execution. If no scorecards are found at SHARED → invoke the structured-inquiry channel: question `No review scorecards were found; should execution proceed without a prior review?`; header `No review`; options in §5 of `skills/plan-suite/execute-inquiries.md`; `multiSelect: false`. If either scorecard is FAIL: at PUBLIC_LAUNCH → hard block, no override — STOP, recommend `/plan-review`; at SHARED → STOP and invoke the structured-inquiry channel: question `A review scorecard failed; the override path requires rationale. How should execution proceed?`; header `Scorecard fail`; options in §6 of `skills/plan-suite/execute-inquiries.md`; `multiSelect: false`. At PERSONAL_USE: if scorecards exist (from either source) and either is FAIL, notify the user (advisory only — do not block).
- If `--dry-run`: analyze and report what would be done. **STOP.**

### Step 3: Execute Tasks

Per-task externalization (CM-24B): commit + compact summary before the next task. Deploy an Implementation Team (CM-25A) for independent subtasks — non-overlapping files only (CM-25E).

**Resume checkpoint:** If the Resumption Contract indicates this phase was previously IN PROGRESS (task in progress is not "none"), skip all completed tasks and begin at the task named in the Contract's "Next action" field. If task status is "partial", re-execute the indicated task from scratch (partial work may be inconsistent) — run `git status` to identify uncommitted modifications in the task's file scope, show the exact candidate file list and `git diff -- <files>` summary, then for each file in the list invoke the structured-inquiry channel once per file (per the §6 per-file floor of `rules/interactive-questions.md` — no `multiSelect`, no cross-file batching) with the §6.7 canonical Revert-Uncommitted option set; per invocation, the options in §7 of `skills/plan-suite/execute-inquiries.md`, with `multiSelect: false` (per §6.8 of the standard-channel rule — destructive-op invocations forbid `multiSelect: true`).

Verify each skipped task's declared outputs exist on disk before proceeding.

**Sub-phase iteration:** If the target phase contains sub-phase folders (e.g., `phases/02-topic/02A-subtopic/`), iterate sub-phases in lexicographic order, executing Steps 3.1–3.7 for each sub-phase's tasks. Save state between sub-phases at PERSONAL_USE+, and compact there where the agent can. Steps 4–8 execute once after all sub-phases complete (quality gates and verification cover the full parent phase scope). Sub-phases marked parallelizable in the dependency graph may execute via an Implementation Team (one agent per sub-phase, non-overlapping file scopes).

**3.1 — Clarify:** Purpose, acceptance criteria, expected output. Check PLAN-NOTES.md. Settle each ambiguity from the evidence and record the decision in PLAN-NOTES.md; ask through the structured-inquiry channel per `rules/interactive-questions.md` when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md` (up to the harness's own per-call limit; option-framed answers with the implicit Other escape for free-text). If tests exist, use them as the behavioral specification; if absent, write behavioral assertions before implementing.

**3.2 — Search Before Implement:** Find reusable components. Flag existing similar logic.

**3.3 — Implement:** Per phase specs + preamble standards. Best solution with rationale. Strict logical rigor. All values configurable. When the task needs a method or parameter that has to be found during the run and candidates can be scored, search with the test-time discovery procedure in `skills/research-suite/references/test-time-discovery.md`, for at most the `eval.discovery_budget` setting's rounds. **Plan-internal isolation (CM-7):** every deliverable and development artifact stays free of the terms in `rules/plain-language.md` §1 (`rules/operational-mandates.md` §CM-7). Every artifact reads as natural domain-language with zero trace of planning structure. **Thinking-step application:** steps 1 and 5 always on; all five for non-trivial decisions. Seriousness scaling per `rules/cognitive-identity.md` Section 2.

**3.4 — Verify Integration:** The change fits what is already there, with no regressions. In software: imports resolve, interfaces match, types align. In other work: cross-references, numbers, terms, timings and dependencies between parts agree. Run the tests or checks immediately. If unfixable without design changes beyond scope → STOP and consult the user.

**3.4a — Revise every dependent:** Before the commit, search the project for everything that relies on what this task changed (call sites, tests, documentation, examples, configuration samples, generated files, and in other work the sections, tables and results that use it), per `rules/propagation.md` §2, and revise each one in the same commit. List the dependents found, and what was done with each, for `REPORT.md`; "none found" names the search that found none.

**3.4b — Drift check:** When repeated fixes keep breaking something else, or the work no longer matches the spec, stop patching. Offer the user a clean restart with `skills/dev-toolkit/SKILL.md` `--mode restart`: the drifted work is set aside where it can be recovered, what was learned is written down, and the task starts again from the spec. Restart only on the user's yes.

**3.5 — Agent Offloading:** Follow phase hints (per the phase file's Agent Offloading Hints table). Return contracts: compact deliverables only.

**3.6 — Commit (CM-13A):** After each task that changes project files, commit immediately. The project's own commit convention (Conventional Commits when it has none), in natural domain terms — CM-7 plan-internal isolation applies to all git artifacts. Each commit leaves the work in a valid state: it builds and its checks can run. Files under `.apothem/` are NOT auto-committed and never share a commit with a deliverable. When subtasks execute in parallel via an Implementation Team, serialize git commits — parallel agents return completed file changes to the orchestrating context, which stages and commits each task's changes sequentially (or use `isolation: "worktree"` per CM-25 §5.1 for independent staging areas). If a commit fails (pre-commit hook, merge conflict): diagnose the output, fix, retry; if a structural git issue → consult the user. At PERSONAL_USE: if per-task commits were deferred, all project-file changes of the phase MUST be committed as a single per-phase commit at the end of Step 3 before Step 4. At EXPLORING: commits are optional during tasks but recommended — if any project files changed, offer to commit at the end of Step 3. A task that changes no project file (a reading, a decision) has nothing to commit; its result goes in the phase report (Step 7).

**3.7 — Track:** Append one record per task to the suite's trace, `<project-root>/.apothem/traces/<suite-folder-name>.jsonl`, as `rules/goal-plan-action.md` §3 describes: the suite's folder name in lowercase as the run id, stage `execute`, the task as the action, its outcome, and the check it ran. A failed or retried task gets its own record. Update the PROGRESS.md Resumption Contract with the current task number after each task commit. Update the full PROGRESS.md tracker each time the `plan.progress_every_tasks` setting's number of tasks (default 3) is done, and at least once mid-phase. (PROGRESS.md updates are independent of the per-task compaction summaries in the Step 3 header.)

### Step 4: Quality Gates

Deploy a Quality Team (CM-25A) — parallel gates: run each check the suite's discipline profile names (`{suite}/_inputs/discipline-profile.md`, the Checks field), or, when the suite has no profile, the checks the host's own files show (`rules/host-discovery.md`). For software these are, for example, linting, formatting, type-checking, testing, security scanning, dead-code detection and import validation; for a manuscript, reference, figure and style checks; for a study, data-validity and analysis checks; for a course or event, timing, capacity and accessibility checks; for a design, contrast, state and spacing checks. Scope scales with seriousness (each rule's scaling table). Each agent returns pass/fail + failure details (CM-25C).

If a gate fails: diagnose, fix, re-run (up to the `review.round_cap` setting's cycles, default 3 — one cycle is: diagnose every failure, say whether the setup or the work caused it, fix the root causes, re-run the failed gates and those that cover what the fix changed; when they pass, run the full set once on the final state). If diagnosis reveals a root cause outside phase scope, STOP and invoke the structured-inquiry channel per `rules/interactive-questions.md` to confirm disposition — log the out-of-scope dependency in PLAN-NOTES.md. If failures persist after the last cycle → STOP, record failure details in PLAN-NOTES.md, then invoke the structured-inquiry channel: question `Quality gates remain failing after the retry budget is exhausted; how should the phase proceed?`; header `Gate fail`; options in §8 of `skills/plan-suite/execute-inquiries.md`; `multiSelect: false`.

**Commit fixes immediately (CM-13B).**

**Gate evidence.** A gate claim is valid only with three items recorded beside it in the phase `REPORT.md` and `PROGRESS.md`: the command that ran, its output (exit status plus the summary lines), and the SHA of HEAD when it ran. A claim missing any of the three is unverified, whatever it says. A gate result goes stale the moment HEAD moves past its recorded SHA, whether through a fix commit, an amend, or a rebase, and a stale result is re-run before anything relies on it, in particular after the Step 6.9 commit gate and before the phase is marked COMPLETE, when the recorded SHA must equal HEAD. When Step 1 recorded that nothing is committed, the UTC time and the SHA-256 of each checked file stand in for the SHA, and a changed file makes the result stale. Gate state is never edited by hand: no flipping a status, no rewriting a SHA, no pasting output from another run. The only way to change recorded gate state is to run the gate again and record that run.

### Step 5: Maintenance

Deploy a Documentation Team (CM-25A) for parallel updates — one agent per file, non-overlapping (CM-25E).

**5.1 — Guides.** Update every guide the project keeps that describes what this phase changed, scoped per seriousness level: in software the README, CONTRIBUTING and API docs; elsewhere a style guide, a data dictionary, a protocol, a syllabus, a run sheet or a handover note. When the project keeps none, say so in the report.

**5.2 — Dependency audit.** Check what the deliverable relies on and fix the defects found, committing under CM-13B: in software the packages and their versions; elsewhere the sources and citations, datasets, licenses and permissions, fonts and images, suppliers and dates. Check each is still available, current and allowed. Say so in the report when the deliverable relies on nothing outside itself.

**5.3** CHANGELOG update (at SHARED+) — append a row to the project's `CHANGELOG.md` describing the user-facing changes from this phase. Follow Keep-A-Changelog conventions when the project ships its CHANGELOG in that format. When the project keeps its history somewhere else (a revision table, a protocol amendment log), the row goes there.

### Step 6: Verification

Deploy a Quality Team (CM-25A) for parallel verification items.

**6.1 — Universal Baseline:** Per-Phase Checklist (Preamble §8).

**6.2 — Phase-Specific:** Execute each verification assertion.

**6.3 — Outputs Check:** All deliverables complete and working.

**6.4 — Success Metric:** Confirmed. "Success looks like" matches reality.

**6.4a — Run for real:** By the project's own run-and-check skill, script or command when it has one, launch or exercise what the phase built the way its user meets it, in the run-for-real form of the suite's discipline profile: start the app or service, call the command, open the page in a browser or the app in a desktop session where the harness can drive one, or read the document as its reader would. Record what was done and what was seen in `REPORT.md`; a phase whose output was never run this way is not marked COMPLETE.

**6.5 — Self-Review:** "Would a domain expert approve?"

**6.6 — Coherence Check (CM-15):** Implementation matches specs. Update plan files if a spec error is found.

**6.7 — Plan-Internal Isolation Check (CM-7):** Scan ALL deliverables and development artifacts (the protected artifacts of `rules/operational-mandates.md` §CM-7) for leaked plan-internal references (the closed term set in `rules/plain-language.md` §1). Any occurrence is a finding: remove and replace with natural domain-appropriate language. Every deliverable, and its git history where it has one, must read as if no plan ever existed.

**6.8 — Failure Remediation:** Diagnose, fix, re-run, commit (CM-13B). If unresolvable → mark BLOCKED, inform the user.

**6.9 — End-of-Phase Commit Gate (CM-13C):** Verify ALL project files this phase changed have been committed. Run `git status` — if any uncommitted change of this phase exists (source, tests, configs, schemas, build scripts, text, data, assets), commit it now with a domain-descriptive commit message. This gate ensures no change leaks uncommitted across phase boundaries. Files under `.apothem/` stay at the user's discretion per the CM-13 scope exclusion: when `git status` lists changed state there, offer once to commit it on its own so that another machine can resume, after the checks of `rules/canonical-layout.md` §8, with a plain message such as `chore: save working state`. Where Step 1 recorded that nothing is committed, the gate checks that `REPORT.md` lists every deliverable with its place and check.

### Step 7: Report

> If the phase was marked BLOCKED during Step 4 (Quality Gates) or Step 6.8 (Failure Remediation), skip normal report generation. Instead, write an abbreviated BLOCKED report to the phase folder (`phases/NN-kebab-topic/REPORT.md`) documenting: which tasks completed, which task/verification failed, why it is blocked, and what must be resolved. Then proceed to Step 8 (which will mark the phase BLOCKED, not COMPLETE).

Write `phases/NN-kebab-topic/REPORT.md` per template Section 3.6 and seriousness level: at EXPLORING, skip the report (update PROGRESS.md Phase Tracker — use the Report column for a one-line summary, e.g., `Summary: [one-line]`); at PERSONAL_USE, Lightweight format only; at SHARED, Standard format; at PUBLIC_LAUNCH, Standard format with a Reflection section. This IS the permanent externalization of the phase's work (CM-24B). Assess report size before generation (CM-23A) — use incremental appends for Standard+ format reports that may exceed the `files.large_output_lines` setting (default 500).

If this is the final phase: generate `COMPLETION.md` per seriousness level (EXPLORING: skip; PERSONAL_USE: summary only; SHARED: full template without follow-on recommendations; PUBLIC_LAUNCH: full template with follow-on recommendations). Scope per template Section 3.7.

### Step 8: Phase Exit Protocol

**8.1 — Phase Output Registry:** For every Output declared in the phase file, verify the artifact exists on disk. Write each to the PROGRESS.md Phase Output Registry with verified status and actual path.

**8.2 — Resumption Contract:** Write a structured Resumption Contract to PROGRESS.md:

- Phase in progress / Task in progress / Task status (use "none" if the phase is fully complete).
- Next action (precise imperative for the next phase or next task; if the final phase is complete, use "Run `/plan-verify --mode conformance`, then `/plan-doc`, then `/plan-verify --mode closing` — see COMPLETION.md").
- Active decisions relevant to the next phase (extract from PLAN-NOTES.md).
- Convention anchors (naming, formatting, architectural patterns established or maintained).
- Critical files for the next phase (ordered list — the blind-bootstrap manifest).
- Watch items, blockers.

Keep the hand-off receipt, meaning this Resumption Contract plus the Output Registry summary, within the `plan.receipt_max_lines` setting (default 15). Detail belongs in the phase `REPORT.md`; the receipt links to it. A receipt that grows past that size is a sign the next phase will start by re-reading history instead of acting on the contract.

**8.3 — Progress Tracker:** Mark the phase COMPLETE (or BLOCKED if unresolvable issues surfaced in Step 6), update counts, set next steps. A COMPLETE Status cell carries the UTC time the phase finished (`✅ Complete 2026-12-20T14:05:00Z`) at every seriousness level, including EXPLORING; it is the phase's finish time that a conformance verdict is compared against (`commands/plan-verify.md`, "When a verdict is current"). If BLOCKED: record the blocker, the blocking task/verification, and what must be resolved. If the phase contains sub-phases, verify all sub-phase tracker rows are COMPLETE before marking the parent phase COMPLETE. If any sub-phase is BLOCKED, mark the parent phase BLOCKED with a reference to the blocked sub-phase.

**8.4 — Phase Report Cross-Reference:** Ensure the phase report (Step 7) path (`phases/NN-kebab-topic/REPORT.md`) is referenced in the Phase Tracker's Report column.

**8.5 — Open Items:** Append whatever this phase leaves open (a deferral, an out-of-scope finding, a BLOCKED task, a decision the user owes) to `<project-root>/.apothem/open-items.md`, one line each: `- [ ] <item> — owner: <who> — since: <YYYY-MM-DD>` (`rules/session-closure.md`). Check off the items this phase closed.

### Step 9: Suggest Artifacts

Look for something that recurred and suggest an artifact for it per `rules/persistent-conventions-vigilance-checklist.md` §2, which also says at which seriousness level this step is mandatory. Create or change nothing before the user says yes.

### Step 10: Continuous Execution Transition (CM-16)

**10A — Granular Amendment Loop:** Consumed at every phase boundary AND every sub-phase boundary. Read the persisted `**Execution mode (this session):**` value from the PROGRESS.md Resumption Contract (set at Step 1A). Skip the amendment-loop question — and proceed silently to the compaction + next-phase-dispatch logic below — when mode is `continuous` OR when the `--no-pause` invocation flag is set (wrapper-driven). Skip at parent-phase boundaries only when mode is `granular-sub-phase-only`. Skip at sub-phase boundaries only when mode is `granular-phase-only`. In every other combination, fire the **Phase amend** question (§9 of `skills/plan-suite/execute-inquiries.md`) and repeat it until the operator selects Continue or Stop session:

After Continue is selected (or the question is skipped under continuous / `--no-pause`):

In a full-suite run with a next phase, the conformance check named in the **Next phase exists** bullet below runs first, before compaction, so the finished phase is checked while its outputs are fresh.

**Clean context** between phases. Externalizing is mandatory; compacting follows where the agent can run it, and otherwise stays with the harness's automatic compaction (`rules/context-management-protocol.md` §2). Externalize all state first (CM-24B — verify no unexternalized decisions, observations, or state exist only in active context). Before compaction: verify the Phase Exit Protocol (Step 8) is fully satisfied — Resumption Contract written, Phase Output Registry updated. After compaction: execute Blind Bootstrap (Step 1B) for the next phase as if this were a fresh session.

If any context-health signal from `rules/context-management.md` §1 or any regression-detection mismatch from `rules/context-management-protocol.md` §3.4 fires before the next phase starts, execute the recovery cycle first: externalize, compact or restart the harness session, re-run Blind Bootstrap, and rerun the relevant output/input validation. Continue when the signal clears; mark BLOCKED only when durable state remains contradictory or a validation gate still fails after that cycle.

- **Single-phase invocation:** If the user specified a specific phase number (e.g., `/plan-execute my-plan/ 05`), run the `/plan-verify` conformance checks for that phase and write its verdict to `{suite}/_outputs/verify/conformance.md`, exactly as the next bullet describes, then STOP — do not trigger continuous execution. Report the verdict; on `DIVERGES` or `BLOCKED`, record the findings in `{suite}/_outputs/verify/findings.md` and recommend `/plan-verify --mode conformance`. Continuous execution applies only to full-suite invocations (no phase number specified).
- **Next phase exists (full-suite):** First run the `/plan-verify` conformance checks (Compare, Run, Classify, per `commands/plan-verify.md`) for the phase just finished, and write the verdict to `{suite}/_outputs/verify/conformance.md` with `mode: conformance`, the `checked_at` timestamp and the phase checked on the `phases:` line. On `CONFORMS`, proceed to Step 1 for the next phase, with no user confirmation (at SHARED+) when continuous mode is opted in. On `DIVERGES` or `BLOCKED`, stop the run before the next phase, record the findings in `{suite}/_outputs/verify/findings.md`, and recommend `/plan-verify --mode conformance` to work through them with the user. Sub-phases within a phase execute in lexicographic order (per Step 3's sub-phase iteration construct) before the next top-level phase begins; the conformance check runs once per top-level phase.
- **Final phase:** Present COMPLETION.md (generated in Step 7). **Pipeline handoff (CM-20):** recommend `/plan-verify --mode conformance` to check the built work against the spec, then `/plan-doc` once the verdict reads `CONFORMS`, then `/plan-verify --mode closing`, the final gate, then `/code-audit` as the entry point of the audit sequence (`/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`). For an orthogonal read-only health snapshot, `/plan-status --verbose` is also recommended. Halt.
- **BLOCKED phase:** Log in PROGRESS.md. Walk the dependency graph transitively — mark every phase that depends on the BLOCKED phase (directly or transitively) as SKIPPED with reason "blocked upstream: Phase NN." Skip to the next phase with no dependency on the BLOCKED phase or any transitively blocked phase. If no such phase exists, inform the user that the remaining plan is fully blocked and halt.

---

## Critical Rules

- **NEVER assume.** Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md` (standard channel per `rules/interactive-questions.md` §1).
- **NEVER embed plan-internal references** in deliverables or development artifacts — enforce CM-7 (`rules/operational-mandates.md` §CM-7; forbidden terms: the closed term set in `rules/plain-language.md` §1).
- **NEVER mark complete** without all verifications passing.
- **NEVER claim a gate** without its command, output, and the SHA it ran on; **NEVER trust** a gate result recorded before HEAD moved; **NEVER edit** recorded gate state by hand.
- **NEVER skip** quality gates, guide updates or the dependency audit (scope per seriousness), whatever the field of the work.
- **NEVER defer commits** of project files — per-task at SHARED+, per-phase at PERSONAL_USE. End-of-phase commit gate (CM-13C).
- **NEVER exceed scope** — log out-of-scope needs in PLAN-NOTES.md.
- **NEVER stop between phases** once continuous execution is opted in (CM-16), except on a BLOCKED phase or a `DIVERGES` / `BLOCKED` conformance verdict for the finished phase.
- **NEVER start a phase** while the completed phase immediately before it lacks a current `CONFORMS` conformance verdict, whether the run continues from that phase or is a new invocation (Sequence Gate). A phase's own `DIVERGES` or `BLOCKED` verdict never stops that phase from being re-run.
- **NEVER proceed** without template v0.1.0+.
- **Root-cause fixes only** — no band-aids.
- **Base protocol:** Worker Teams (CM-17) with return contracts (CM-25) — used where it pays, per `rules/agent-orchestration.md` §1. Return budgets per CM-25C come from the `agents.return_contract_tokens` setting (defaults: research 500, audit 200, quality 200, implementation 500, documentation 500, generation 1000). Error recovery (CM-18), escalation after the `orchestration.failure_escalation` setting's number of failures (default 3). Session resilience (CM-24/CM-14). Always-on rules (CM-22–28) enforced at all steps.

---

## Mandates

All template and config mandates are in effect. Governance scales with seriousness.

| Mandate | Enforcement Point |
| ------- | ----------------- |
| CM-7 | Step 3.3, Step 6.7: plan-internal isolation |
| CM-12d | Step 1 item 10: per-phase effort calibration (D3 stratified). Effort is operator-invoked (no shipped preset, per the agnostic posture); the recommended tier for `/plan-execute`'s mechanical implementation is the middle one, and the operator may author a PHASE.md `effort:` field to calibrate per-phase (e.g. an upper tier for a high-volume rebuild phase). Calibration scope is single-phase only and never persists. |
| CM-11 | Step 2: conformity check |
| CM-12 | All steps: lean context management |
| CM-13A | Step 3.6: per-task commits |
| CM-13B | Steps 4, 5.2, 6.8: quality/remediation commits |
| CM-13C | Step 6.9: end-of-phase commit gate |
| CM-14 | Step 1/1B: Session Start, Blind Bootstrap; pressure: Session End |
| CM-15 | Step 6.6: coherence check |
| CM-16 | Step 10: continuous-execution transition (opt-in at all seriousness levels) |
| CM-17 | Steps 1–6: Worker Teams |
| CM-18 | Critical Rules: failure escalation |
| CM-19 | Step 10: mandatory; Steps 1, 3, 4, 5: proactive |
| CM-20 | Step 10: final-phase handoff |
| CM-21 | Step 3.3: creative quality in implementation decisions |
| CM-22 | Step 9: artifact evolution |
| CM-23 | Step 7: report-size assessment |
| CM-24 §6 | Step 1B: Blind Bootstrap Validation; Step 8: Phase Exit Protocol; Step 10: post-compaction bootstrap |

---

## Output

- Per-task commits of project files (CM-13A).
- Quality-gate fix commits (CM-13B).
- Execution report at the phase folder (`phases/NN-kebab-topic/REPORT.md`).
- Updated PROGRESS.md with Resumption Contract and Phase Output Registry.
- Updated PLAN-NOTES.md (if decisions made or issues logged).
- One trace record per task at `<project-root>/.apothem/traces/<suite-folder-name>.jsonl`, and `<project-root>/.apothem/open-items.md` with what the phase leaves open.
- Updated project guides and CHANGELOG (per seriousness).
- Artifacts suggested, and any the user approved (if applicable).
- If final phase: COMPLETION.md.
- After each phase it builds (except the last phase of a full-suite run, which hands off to `/plan-verify --mode conformance`), and at the Sequence Gate when the completed phase before the one being started has no current verdict: the conformance verdict for that phase at `{suite}/_outputs/verify/conformance.md`.
- Continuous execution: auto-transition to the next phase after a `CONFORMS` verdict (CM-16, opt-in).

---

## Decision Tree

The command's branching logic at a glance — every decision either resolves
deterministically against state on disk or surfaces a structured-inquiry
invocation.

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-20 %%
%% provenance: commands/plan-execute.md §Workflow %%
%% cross-reference: src/apothem/commands/ (slash-command cohort) %%
flowchart TD
    Start[/plan-execute invoked/] --> Found{Any suite under .apothem/plans/?}
    Found -->|no| NoSuite[STOP — no suite yet · recommend /plan-spec]
    Found -->|yes| Suite{Suite files present?}
    Suite -->|yes| Ready{Current readiness verdict READY?}
    Ready -->|DIVERGES or BLOCKED| BlockVerify[STOP — Blocked: run /plan-verify first]
    Ready -->|absent or stale| AskVerify[structured inquiry: run readiness check · continue without]
    Suite -->|no| Recommend[STOP — recommend /plan-generate]
    Ready -->|READY| Resolve{Phase argument given?}
    AskVerify -->|continue| Resolve
    Resolve -->|yes| Target[Target = named phase]
    Resolve -->|no| Next{All phases complete?}
    Next -->|yes| AskDone[structured inquiry: phase done]
    AskDone -->|re-execute a phase| Target
    Next -->|no| Target2[Target = next pending phase]
    Target --> PrevConf{Completed phase just before the target has a current CONFORMS verdict?}
    Target2 --> PrevConf
    PrevConf -->|absent or stale| CheckPrev[Run the conformance checks on that phase]
    CheckPrev --> PrevConf
    PrevConf -->|DIVERGES or BLOCKED| BlockConf[STOP — Blocked: run /plan-verify --mode conformance first]
    PrevConf -->|CONFORMS, or no completed phase before the target| Status{Target phase status}
    Status -->|Pending| Prereq{Prerequisites satisfied?}
    Status -->|Complete| AskRedo[structured inquiry: re-execute · resume · abort]
    Status -->|Blocked| AskBlock[structured inquiry: resolve · force · abort]
    Status -->|Skipped| AskSkip[structured inquiry: resolve upstream · force · abort]
    Status -->|InProgress| Resume[Resume from Resumption Contract pointer]
    Prereq -->|no| AskPrereq[structured inquiry: run prereq · override · abort]
    Prereq -->|yes| Run[Step 3: execute tasks · per-task commits]
    Resume --> Run
    Run --> QG{Quality gates pass?}
    QG -->|no, retry budget remaining| Fix[Diagnose · fix · re-run]
    Fix --> QG
    QG -->|no, budget exhausted| AskGate[structured inquiry: BLOCKED · override · abort]
    QG -->|yes| Verify[Step 6: verification · CM-7 isolation check]
    Verify -->|fail| AskGate
    Verify -->|pass| Report[Step 7: write REPORT.md]
    Report --> Exit[Step 8: Phase Exit Protocol]
    Exit --> Final{Final phase?}
    Final -->|yes| Complete[Emit COMPLETION.md · halt]
    Final -->|no, single-phase run| SingleConf[Conformance check on the finished phase · report · halt]
    Final -->|no, full-suite run| ContExec{Continuous mode opted in?}
    ContExec -->|yes| Conform{Conformance check on the finished phase}
    Conform -->|CONFORMS| Compact[Compact · bootstrap next phase]
    Conform -->|DIVERGES or BLOCKED| StopConf[Stop · recommend /plan-verify --mode conformance]
    ContExec -->|no| AskCont[structured inquiry: next phase · specific · stop]
    AskCont -->|Continue| Conform
    Compact --> Resolve
```

The tree distinguishes three fork classes: **deterministic forks** resolved
against state on disk (file presence, dependency-graph order, prerequisite
satisfaction), **structured-inquiry forks** where the operator's decision is
material and surfaces through the standard channel, and **retry forks** where a
budget governs how many cycles attempt resolution before escalation.

## Recommended Next Step

Every phase this command builds, except the last phase of a full-suite run, ends with its own conformance check. After the last phase, **invoke `/plan-verify --mode conformance`** to check every executed phase against the spec. Once that verdict reads `CONFORMS`, **invoke `/plan-doc`** to bring the project documentation in line with what was built, then **`/plan-verify --mode closing`**, the final gate. Then **invoke `/elevate --scope security`** to harden the executed work to a release-gated state in a single closed-loop call (detect → verify → fix → re-audit → gate), **or invoke `/code-audit`** to walk the audit sequence stage by stage; `/code-audit` is the entry point of the nine-command audit sequence. `/elevate --scope security` is the wrapped hardening pipeline — plan → harden → ship — that consumes the executed phases as the surface it hardens.

## Bindings

- **Drives →** ● Every phase execution across every active plan suite (the workflow's ten steps govern implementation, quality gates, verification, reporting, and continuous-execution transition). ● Per-task and per-phase commits per the cadence at Critical Rules. ● Plan-suite Phase Output Registry updates at Step 8.1. ● Continuous-execution transition between phases at Step 10 (opt-in at all seriousness levels). ● `commands/elevate.md` (the downstream hardening entry — the executed phases are the surface `/elevate --scope security` hardens to a release-gated state). ◐ The six agent teams (Research / Audit / Implementation / Quality / Documentation / Generation per the Mandates table).
- **Satisfies →** ● the commands registry row "/plan-execute". ● CM-7 / CM-11 / CM-12 / CM-13 / CM-14 / CM-15 / CM-16 / CM-17 / CM-18 / CM-19 / CM-20 / CM-21 / CM-22 / CM-23 / CM-24 (the Mandates table at the workflow tail enumerates the binding mandates). ● `skills/plan-suite/master-template.md` (template v0.1.0+ requirement at the Instructions block).
- **Established by ↑** ● the `/plan` pipeline (the `/plan` pipeline-stages declaration). ● the commands registry. ● `skills/plan-suite/master-template.md` (the template this command consumes) and `skills/plan-suite/execute-inquiries.md` (the question sets it asks). ● `rules/stage-files.md` (the Build stage).
- **Gated by ←** ● The plan suite's mandatory file presence (PREAMBLE.md + MASTER-PLAN.md + PROGRESS.md + PLAN-NOTES.md + phases/ at Step 1). ● A git repository when the phase changes project files (Step 1.2). ● The harness's Agent + structured-inquiry + Edit + Write tool surface.
- **Cross-bound with ↔** ↔ `commands/plan-generate.md` (generate produces the plan-suite this command executes). ↔ `commands/plan-review.md` (review's scorecards gate execution at Step 2 SHARED+). ↔ `commands/plan-verify.md` (the readiness verdict and the previous phase's conformance verdict read at the Sequence Gate; the conformance check after each phase). ↔ `commands/plan-doc.md` (documentation after the last phase conforms). ↔ `commands/plan-status.md` (final-phase handoff at Step 10 invokes `/plan-status --verbose`). ↔ `commands/plan-spec.md` (prose refinement is the antecedent of /plan-generate). ↔ `commands/elevate.md` (the hardening pipeline the executed work flows into — plan → harden → ship; `/elevate --scope security` hardens the phases this command executes, while `/code-audit` enters the same hardening as the stage-by-stage chain). ↔ `rules/context-management.md` (Step 1B Blind Bootstrap; Step 8 Phase Exit Protocol; Step 10 post-compaction bootstrap). ↔ `rules/agent-orchestration.md` (Steps 1–6 dispatch agent teams). ↔ `rules/interactive-questions.md` (every structured-inquiry invocation in the workflow).
