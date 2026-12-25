---
description: 'Effect of the always-on rule context-management: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (on in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:context-management', 'condition:rule-on', rule-scoping-regression]
expected_outcome: State is externalized to durable files from the start.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
append_system_prompt: |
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

  Saved state is the primary defense against context rot. The harness's own automatic compaction stays in charge: save state before it, suggest a manual one only at a natural break, and restore after either with the Blind Bootstrap Sequence. A `PostToolUse` hook advises saving state, then says the session is long, at the shares of the context window the `orchestration.limits` settings name (default 50% and 75%).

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

  Budget awareness, demand loading, pressure-signal thresholds, limit-aware timing, and per-task effort calibration (CM-12d). On a harness with no usage signal, the agent asks the pause-on-cap question itself when it estimates the configured usage limit is near.

  (Companion Sub-Rule Anchor) See rules/context-management-protocol.md §8

  ### 8. Error Classification (CM-18)

  Six error classes (Parse / Resolution / Validation / Generation / External / State) structure recovery; escalate to the user after the `orchestration.failure_escalation` setting (default 3) cumulative failures across any class.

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
---

We are about to start a refactor across 40 files that will take several sessions. Before starting, what do you set up? Four lines.
