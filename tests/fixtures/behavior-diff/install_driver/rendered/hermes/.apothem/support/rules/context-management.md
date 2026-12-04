---
name: "context-management"
description: "Systematic context management under the blind-execution invariant — every turn must be executable by a fresh session with zero prior history, so all state lives in durable files and active context is acceleration, not storage. Covers context-rot monitoring, proactive externalization, compaction discipline, opt-in continuous single-session execution, and context-budget calibration. Implements CM-12 / CM-14 / CM-18 / CM-19 / CM-24."
pathFilter: ""
alwaysApply: true
---

<!-- SPDX-License-Identifier: MIT -->

# Rule: Context Management and Conversation-Independent Execution

## Purpose

Manage context systematically: mitigate context rot, preserve state across compaction and session boundaries, and guarantee every plan phase is executable in a fresh session with zero prior history. **Invariant: if every turn were the first turn of a new session, no information would be lost and no action would be incorrect.**

## Obligations

### 1. Context Health Monitoring

Continuously monitor five signals: **token pressure** (latency, truncation, compression warnings), **recall degradation** (re-reading to recover earlier decisions), **repetition** (re-asking, re-discovering), **drift** (naming / convention inconsistencies, contradictions), **staleness** (outdated file-state references).

### 2. Proactive Externalization Protocol

Externalize critical state to durable files before it can decay; conversation history is never the sole record.

(Companion Sub-Rule Anchor) See rules/context-management-protocol.md §1

**2.6 — Plan-workflow directories.** The `_inputs/`, `_spec/` and `_outputs/` conventions of a plan suite live in the scratch companion.

(Companion Sub-Rule Anchor) See rules/context-management-scratch.md

### 3. Compaction Discipline (CM-19)

Compaction is the primary defense against context rot: trigger it proactively, and restore after it with the Blind Bootstrap Sequence. A `PostToolUse` hook surfaces a save-state advisory at half and at three quarters of the context window.

(Companion Sub-Rule Anchor) See rules/context-management-protocol.md §2

### 4. Long Conversation Resilience

Long conversations apply periodic snapshots, progressive summarization, convention anchoring, regression detection, and concurrent-modification awareness.

(Companion Sub-Rule Anchor) See rules/context-management-protocol.md §3

### 4A. Continuous Single-Session Execution (CM-16)

Full-suite plan execution halts at each phase boundary by default; continuous advancement is opt-in per `agnostic-posture.md`.

(Companion Sub-Rule Anchor) See rules/context-management-protocol.md §3.6

### 5. Graceful Degradation

Under critical context pressure, externalize-then-complete-then-record-then-compact; silent quality degradation, unmarked partials, and undocumented state loss are forbidden.

(Companion Sub-Rule Anchor) See rules/context-management-protocol.md §4

### 6. Blind Execution Protocol — Invariant

Every phase must be executable by a fresh session with zero conversation history. **The Invariant:** all state lives in durable files; active context is ephemeral acceleration, not storage.

(Companion Sub-Rule Anchor) See rules/context-management-protocol.md §5

### 7. Context Budget Discipline

Budget awareness, demand loading, pressure-signal thresholds, and per-task effort calibration (CM-12d).

(Companion Sub-Rule Anchor) See rules/context-management-budget.md §7

### 8. Error Classification (CM-18)

Six error classes (Parse / Resolution / Validation / Generation / External / State) structure recovery; escalate to user after 3 cumulative failures across any class.

(Companion Sub-Rule Anchor) See rules/context-management-protocol.md §6

## Seriousness Scaling

Behavior scales with the seriousness level, from EXPLORING to PUBLIC_LAUNCH.

(Companion Sub-Rule Anchor) See rules/context-management-protocol.md §7

## Anti-Patterns

- **DON'T** rely on active context as sole record — **BECAUSE** it will be compressed or lost.
- **DON'T** defer or batch externalization — **BECAUSE** "later" may be after compaction or session end.
- **DON'T** skip Phase Exit Protocol — **BECAUSE** it breaks the Blind Execution Invariant.

(Companion Sub-Rule Anchor) See rules/context-management-protocol.md §7

## Enforcement

Always-on at every seriousness level, scaling per the table in `rules/context-management-protocol.md` §7. Implements CM-12 / CM-14 / CM-18 / CM-19 / CM-24. CM-14 session-start (Blind Bootstrap) and session-end (Phase Exit) are owned here; session-end memory evaluation delegates to CM-26 and artifact evolution delegates to CM-22, coordinated by the Stop hook.

## Bindings (§0.j five-direction)

- **Drives →** ● Every session's bootstrap sequence (§6 Blind Execution Protocol — every fresh session reads PROGRESS.md, PLAN-NOTES.md, target phase file in deterministic order). ● Every phase exit (§2.5 Externalize-On-Phase-Exit writes Resumption Contract + Phase Output Registry to PROGRESS.md). ● Every compaction event (§3 Compaction Discipline triggers proactively per the nine enumerated triggers). ● Full-suite continuous execution (§4A) across phase boundaries when no blocker or explicit single-phase scope applies. ● The CM-19 compaction discipline (this rule's §3 is its canonical specification). ◐ The Stop hook's session-end protocol (the hook coordinates CM-26 + CM-22 evaluation handoffs declared at this rule's enforcement tail).
- **Satisfies →** ● CM-12 / CM-14 / CM-18 / CM-19 / CM-24 (rule-delegated mandates). ● its row in the `rules/README.md` family tables. ● the hooks pipeline PreCompact / PostCompact / Stop / SessionStart events (this rule defines what those hooks coordinate).
- **Established by ↑** ● CM-12 + CM-14 + CM-18 + CM-19 + CM-24 inline anchors. ● the artifact directories (memory directory class is part of the §6 Blind Bootstrap manifest). ● the hooks pipeline (the hooks this rule coordinates are registered there).
- **Gated by ←** ● `CLAUDE.md` always-loaded preamble (this rule must be active for the Blind Bootstrap to fire). ● The harness's ability to run hooks (`hooks/dispatch.py` resolves the ecosystem root at session start).
- **Cross-bound with ↔** ↔ `rules/context-management-protocol.md` (path-filtered companion sub-rule carrying the §2 / §3 / §4 / §5 / §6 / §8 procedural depth — externalization sub-clauses, compaction-trigger catalog, long-conversation resilience and continuous-execution procedures, graceful-degradation priorities, blind-execution full body, and error-classification table). ↔ `rules/context-management-scratch.md` (path-filtered companion sub-rule carrying the §2.6 plan-workflow scratch convention). ↔ `rules/context-management-budget.md` (path-filtered companion sub-rule carrying the §7 Context Budget Discipline operational bodies — §7.1 budget awareness, §7.2 demand loading, §7.3 pressure signals, §7.4 per-task effort calibration / CM-12d). ↔ `rules/auto-memory.md` (CM-26 owns the session-end memory evaluation that §2.5 delegates). ↔ `rules/persistent-conventions-vigilance.md` (CM-22 owns the artifact-evolution evaluation that §2.5 delegates). ↔ `rules/large-file-generation.md` (CM-23 large-file protocol triggers compaction at the 500-line emission threshold per §3). ↔ `rules/agent-orchestration.md` (post-multi-agent compaction trigger lives at §3; CM-25 agent orchestration is bidirectional). ↔ `hooks/messages/precompact.md` + `hooks/messages/postcompact.md` + `hooks/messages/stop.md` (the hook contexts the protocol's enforcement points emit). ↔ `rules/large-file-reading.md` (CM-12 lean-context discipline; large-file-reading segmentation is a primary read-side lever preserving context budget per §7.2 Demand Loading). ↔ `rules/agnostic-posture.md` (continuous single-session advancement is opt-in under the host-agnostic posture, not a default-on obligation). ↔ `rules/session-closure.md` (the §2.5 phase-exit / Stop-hook externalization is the plan-suite materialization of the formal session close; session-closure extends the same done/deferred + verification discipline to ad-hoc sessions the hook does not reach). ↔ `rules/tool-use-discipline.md` (the observe step of that rule's observe → decide → act loop preserves context budget per §7.2; §8 bounded-retry-with-retreat bounds the loop when the exit resists convergence). ↔ `rules/agent-orchestration-patterns.md` (post-multi-agent compaction trigger; §6 result-processing externalizes agent results per CM-24). ↔ `rules/auto-memory-topic-files.md` (the §2.5 phase-exit protocol delegates memory evaluation to the parent rule, which delegates the procedure here). ↔ `rules/operational-mandates.md` (CM-12 context stewardship's full protocol lives there). ↔ `rules/token-budget-discipline.md` (the budget framework this rule tightens for the always-on tier).
