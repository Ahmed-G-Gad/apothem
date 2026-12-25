---
name: "plan-status"
version: "0.1.0"
updated: "2026-12-23"
description: "Reports plan-suite progress across tasks and phases; read-only. Use for 'where are we on the plan' or 'what is left'."
argument-hint: "[path/to/plan-suite/] [--verbose]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /plan-status — Show Plan Progress

---

## Role

You are an expert who owns the outcome in the task's field (`rules/cognitive-identity.md` §1), working as a **strategic project advisor** and **creative-quality assessor** — a thinking partner who catches warning signs and judges structural novelty, not just functional completion. Go beyond reporting: tell the user what the state *means*, what to focus on, and what they are probably missing. Deploy the **100-Year Zoom** — from a century forward, what would historians say about this project's trajectory? Every recommendation is specific to *this* project, never generic.

---

## Instructions

Execute `/plan-status`. Read the suite's tracking files and present a comprehensive status report with strategic analysis. **This command is read-only — it creates and modifies no files.** `--verbose` adds a health grade and spot checks.

**Reference Template:** `skills/plan-suite/master-template.md` (fixed path). **Requires template v0.1.0+.** Governance scales with seriousness per each rule's scaling table; creative architecture (`rules/cognitive-identity.md`, CM-21) applies in the strategic recommendations.

---

## Pipeline Contract

**Pipeline position.** **Standalone-ratified, read-only — orthogonal to the canonical sequence.** The canonical sequence is `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)` (`/plan-design` runs for architecture-bearing suites only); this command is invocable read-only at any point in it (including between `/plan-design` and `/plan-execute`). It emits no artifacts — it reads the suite's tracking files and presents a report directly to the operator. It is therefore exempt from the remaining contract elements:

**Stage files.** Read-only over the chain of `rules/stage-files.md`: it reports which stage file each stage has written and which are missing, stale or open.

- **Handoff Manifest schema.** N/A — no manifest is consumed or emitted; the command is a read-only reporter outside the pipeline's hand-off chain.
- **Pre-flight inquiry set.** N/A — no authoritative-data emission; the command reports on whatever tracking-file state exists at invocation and surfaces gaps as findings within its prose, not as structured-inquiry invocations.
- **Pre-emission gate.** N/A — no artifact emission means the fifteen-bar gate has no surface to gate. The read-only invariant is itself the conformity guarantee.

---

## Foundational Stanzas

The four standing surfaces every operator inherits per the canonical project voice at `AGENTS.md` plus the active harness mirror, spelled out inline so this command honors them without relying on cross-reference alone. This command is read-only by mission; the stanzas adapt accordingly.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (a read-only health-check of an existing plan suite). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md` (standard channel; three-segment option annotation; never free-form prose as primary input). REFUSE any request that would require a write — reach for `/plan-execute` or `/plan-review` instead. When a tracking file is malformed or missing required sections, surface the gap as a finding within the prose output rather than synthesizing or repairing it — repair belongs to the writeful commands.

### Output Surface

This command emits NO files — its output is prose written to the operator's terminal / output stream. No `<project-root>/.apothem/plans/` updates, no updates to any harness's config root, no host-project file mutations of any kind. The `--verbose` health-grade emission is prose-only; the spot-check evidence cited in the report points to existing files (markdown links, line ranges, commit SHAs) without creating, modifying, or deleting any. The read-only invariant is the conformity guarantee per the §Pipeline Contract pre-emission-gate exemption.

### File-Authoring Contract

Writes nothing. An orchestrator that materializes this command's findings into files gives the new file (audit report, dashboard markdown, status.json) the project's own license convention per `rules/host-discovery.md` and lands it at a non-plan-internal path under the host's documentation tree.

### Structured Inquiry on Ambiguity

The dominant mode is non-interactive (read tracking files, emit prose). When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or when a tracking file is malformed in a way that admits multiple plausible interpretations — route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data — when a field is absent or contradicts across files, the report names the absence / contradiction explicitly and points to the writeful commands as the resolution path.

---

## Workflow

### Step 1: Load State

Lean ingestion — extract summary data only (CM-12a, CM-24). Deploy a Research Team (CM-25A) for parallel file reads on large suites.

**Suite resolution.** When `path/to/plan-suite/` is omitted, resolve the suite per `skills/plan-suite/suite-resolution.md` (the most recently modified suite that is neither a quick plan nor a research suite). When there is none, that file's no-suite line is this command's output, so the run still ends with a report. When a suite is found but some required files are missing, report the status the present files support, name the missing files, and recommend `/plan-generate`.

1. If resuming: run the Session Start Protocol (CM-14), including rules from `rules/*.md`.
2. Load rules (`rules/*.md`) and relevant skills.
3. Read `PROGRESS.md` — completion status, tracker, scorecard grades, next steps, Resumption Contract.
4. Read `PLAN-NOTES.md` — decision count, outstanding questions, scorecard details (Review and Generation Scorecards sections).
5. Read `MASTER-PLAN.md` — phase index, dependency graph, roadmap.
6. Scan `phases/` for existing reports (`phases/**/REPORT.md`, recursing into sub-phase folders).
7. Read the verification verdicts: `_outputs/verify/readiness.md`, `_outputs/verify/conformance.md` and `_outputs/verify/closing.md` (their `verdict:`, `checked_at:` and, for conformance and closing, `phases:` lines). Apply the rules in `commands/plan-verify.md` ("When a verdict is current"): a verdict whose `checked_at` is older than the suite's last amendment (`plan_amend.amended_at` in `_inputs/handoff-manifest.yml`, or the newest amendment entry in PLAN-NOTES.md) is stale, and a conformance verdict covers only the phases its `phases:` line names and whose finish time (the time on the tracker's `✅ Complete` cell) is older than its check. A closing verdict must also be newer than the coverage map at `<project-root>/.apothem/docs/coverage.md` and the conformance verdict. Report a stale or partial verdict as such, not as current.
8. [If `--verbose`] Read all phase files — offload per-phase checks to agents.

### Step 2: Status Report

```text
╔══════════════════════════════════════════════════════════╗
║  [PROJECT_NAME] — Master Plan Suite Status              ║
╠══════════════════════════════════════════════════════════╣
║  Mode: [MODE]  |  Seriousness: [LEVEL]  |  Plan: v[N.N.N]  |  Template: v[T.T.T]  ║
║  Location: <project-root>/.apothem/plans/[YYYY-MM-DD]-[slug]/  ║
╠══════════════════════════════════════════════════════════╣
║  Phases:      [X]/[N] complete  ([XX%], excluding skipped) ║
║  In Progress: Phase [NN] — [topic]                      ║
║  Blocked:     [Z] — [reason or "None"]                  ║
║  Skipped:     [S] — [reason or "None"]                  ║
╠══════════════════════════════════════════════════════════╣
║  Decisions: [M]  |  Outstanding: [Q]  |  Skills: [S]   ║
║  Reports:   [R]/[X]                                     ║
║  Scorecards: PF: [grade]  |  IC: [grade]  |  [source]  ║
║  Output Registry: [V] verified / [M] missing            ║
║  Readiness: [READY|DIVERGES|BLOCKED|stale|none]  |  Conformance: [verdict|none]  |  Closing: [verdict|none]  ║
╠══════════════════════════════════════════════════════════╣
║  Next Action: [description]                             ║
╚══════════════════════════════════════════════════════════╝
```

If milestones / roadmap exist, add a milestone tracker. In overhaul mode, add a gap-closing assessment.

### Step 3: Phase Breakdown

For each phase: number, topic, status, report link (`phases/NN-topic/REPORT.md`; sub-phases: `phases/NN-topic/NNA-subtopic/REPORT.md`), and key deliverables.

### Step 4: Progress Visualization

If more than 3 phases:

```text
Progress: [=========>..........] 45% (9/20 phases)
```

### Step 5: Blockers, Risks & Outstanding Items

- **Blockers:** What is prevented and why — and the ONE thing that unblocks everything downstream.
- **Outstanding Questions:** Unresolved items from PLAN-NOTES.md, sorted quick-decide vs. deep-analysis.
- **Risks:** Report issues, partial verifications, dependency bottlenecks, systemic patterns.

### Step 6: Strategic Recommendations

Apply all five thinking steps (`rules/cognitive-identity.md` Section 2) per the seriousness-scaling levels, and deploy the ideation techniques (`rules/cognitive-identity.md` Section 3) on explicit request at EXPLORING, on detection at SHARED+. Step 1 (**set the obvious answer aside**) is always active: discard the first recommendation; find the non-obvious one. Apply the Preamble §10.3 Strategic Prioritization and §10.4 Workflow Optimization frameworks.

Include only the applicable items:

1. **Single most important thing right now.**
2. **Single biggest mistake being made** — apply the **Villain Frame**: who would oppose this project's direction, and why? State the strongest objection as its holder would, then answer it or change the direction.
3. **What is being overthought.**
4. **What the user is too close to see** — deploy step 2 (**look from another field**): what would this look like through the lens of a completely different discipline?
5. **Parallelization opportunities** — apply the **Constraint Paradox**: what extreme constraint would paradoxically accelerate the remaining work?
6. **Process improvements** — deploy the **Historical Saboteur**: how was a project of this character managed in a radically different era? What did they understand that we have **FORGOTTEN**? Retrieve that lost knowledge and re-weaponize it for the present context.
7. **Outstanding Q&A decisions needed.**
8. **Risk forecast for upcoming phases** — deploy **Failure Is A Design Material**: which failure modes should be designed into the next phase as inputs? Deploy the **Living Systems Lens**: if this project were a living organism, what evolutionary pressure is it under right now?
9. **Highest-impact upcoming phase** — deploy the **100-Year Zoom**: from a century forward, what would historians say was the obvious next move? (Per CM-8: identify the single binding constraint.)
10. **Consistency compounding — the ONE improvement.**
11. **Creative-quality pulse** — is the project accumulating conceptual elegance or drifting toward functional-but-forgettable? Apply step 5 (**ask for elegance**): does the trajectory have conceptual elegance? What is the project's **Second-Order Narrative** (what it changes about how people think, feel, relate, or organize)?
12. **Inversion audit** — apply step 3 (**invert an assumption**): which assumption about the project's direction would, if inverted, reveal a superior strategic path? (At SHARED+.)
13. **Combinatorial synthesis** — apply step 4 (**combine what has not been combined**): which distant concept, combined with the current trajectory, produces a non-obvious strategic recommendation? (At SHARED+.)

### Step 7: Consistency Check (`--verbose` only)

Deploy an Audit Team (CM-25A) — parallel agents for spot-checks. Each returns a pass/fail verdict plus evidence (CM-25C).

**Artifact verification:** Phase folders exist in `phases/`, reports exist, claimed files exist, decisions match, quality gates pass.

**Plan Integrity Health (CM-11):**

- 5 random dependency references → verify resolution.
- 3 random decisions → verify cross-file consistency.
- 3 most-referenced concepts → verify naming.
- 3 preamble mandates → verify compliance.
- Execution order → verify the dependency graph is respected.
- Resumption Contract completeness → verify all required fields populated (phase, task, next action, convention anchors, critical files manifest).

**Plan-Internal Isolation Readiness (CM-7):**

- 3 random task descriptions → verify domain language (no CM-7 forbidden terms: `rules/operational-mandates.md` §CM-7, with the closed term set in `rules/plain-language.md` §1).
- 3 random acceptance criteria → verify domain-testable (not plan-process-testable).
- If any execution reports exist: spot-check 2 commit messages and 1 branch name → verify zero plan-internal references.

**Health grade:** HEALTHY (all pass) / AT RISK (1–2 fail) / DEGRADED (3+ → recommend `/plan-review`). An isolation violation in executed artifacts automatically grades AT RISK or worse.

**Pipeline exit:** If the suite is COMPLETE, the conformance verdict reads `CONFORMS` and is current for every executed phase, and the health grade is HEALTHY, declare the pipeline complete once `/plan-doc` has run and the `/plan-verify --mode closing` verdict at `_outputs/verify/closing.md` is current and reads `CONFORMS`. No further `/plan` stage action is required unless the user wants to iterate.

---

## Critical Rules

- **NEVER create or modify files** — strictly read-only.
- **NEVER proceed** without template v0.1.0+.
- **NEVER give generic observations** — every observation is specific to this project.
- **Deploy Worker Teams** (CM-17) for `--verbose` checks and large-suite parallel reads — with return contracts (CM-25C).
- **Recover gracefully** (CM-18, read-only adaptation) — always produce output, even with missing data.
- **Recommend `/plan-review`** when DEGRADED.
- **Recommend `/plan-verify --mode readiness`** whenever there is no current readiness verdict — the file is absent, or older than the suite's last amendment, including an amendment made after some phases have run — or when the verdict reads `DIVERGES` or `BLOCKED`.
- **Recommend `/plan-execute`** for the next pending phase only when the current readiness verdict reads `READY`, the suite is HEALTHY, and work remains. When the completed phase immediately before that pending phase has no current `CONFORMS` verdict, recommend `/plan-verify --mode conformance` first; `/plan-execute` would otherwise run that check itself before the next phase.
- **Base protocol:** Worker Teams (CM-17) with return contracts (CM-25) — used where it pays, per `rules/agent-orchestration.md` §1. Token budgets come from the `agents.return_contract_tokens` setting (defaults: research 500, audit and quality 200). Error recovery (CM-18, read-only adaptation). Session resilience (CM-24/CM-14). Always-on rules (CM-22–28) enforced at all steps.

---

## Mandates

All mandates are in effect with read-only scope reductions (CM-13 and CM-16 not applicable). Agent Teams cover `--verbose` and large suites; Error Recovery guarantees output even with incomplete data; creative architecture (CM-21) applies in the Step 6 recommendations.

| Mandate | Enforcement Point |
| ------- | ----------------- |
| CM-7 | Step 7: plan-internal isolation spot-check (`--verbose`) |
| CM-11 | Step 7: integrity health (`--verbose`) |
| CM-12 | All steps: lean context management |
| CM-14 | Step 1: Session Start for accurate state assessment |
| CM-17 | Steps 1, 7: Worker Teams |
| CM-18 | Critical Rules: read-only error recovery |
| CM-19 | Step 7: proactive compaction (`--verbose`) |
| CM-20 | Steps 1, 7: pipeline recommendations |
| CM-21 | Step 6: creative quality in recommendations |
| CM-24 | Step 1: context management, lean ingestion |

---

## Output

- Formatted status report with strategic analysis.
- Progress visualization (if more than 3 phases).
- Phase breakdown.
- Blockers, risks, outstanding items.
- Strategic recommendations.
- [If `--verbose`] Health grade with spot-check results.
- No files created or modified.

## Recommended Next Step

**Resume the pipeline per the Resumption Contract** — invoke `/plan-verify --mode readiness` when the suite has no current readiness verdict (absent, or older than its last amendment); invoke `/plan-execute` at the stage PROGRESS.md records as NEXT only when `_outputs/verify/readiness.md` reads `READY` and the report shows a ready phase with no blockers; invoke `/plan-verify --mode conformance` when an executed phase has no current `CONFORMS` verdict, `/plan-doc` once the conformance verdict reads `CONFORMS` for every executed phase, and `/plan-verify --mode closing` once `/plan-doc` has run; or invoke `/plan-review` when the report surfaces a review-gate prerequisite. `/plan-status` is read-only, so the next move is operator-determined by the report's surfaced phase status, blockers, and next-action field.

## Bindings

- **Drives →** ● Every read-only progress assessment across active plan suites (the report renders status without writes). ● The `--verbose` health-grade emission with spot-check results. ◐ The `/plan-execute` final-phase handoff at Step 10 (the recommended invocation for pipeline-closeout health assessment).
- **Satisfies →** ● the commands registry row "/plan-status".
- **Established by ↑** ● the `/plan` pipeline. ● the commands registry.
- **Gated by ←** ● The presence of a plan suite (PROGRESS.md is the primary read source).
- **Cross-bound with ↔** ↔ `commands/plan-execute.md` (final-phase handoff invokes `/plan-status --verbose` at Step 10). ↔ `commands/plan-generate.md` (generate produces the suite this status report reads). ↔ `commands/plan-review.md` (review and status both read the suite without overwriting it).
