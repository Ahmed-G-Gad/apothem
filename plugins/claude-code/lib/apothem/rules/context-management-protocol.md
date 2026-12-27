---
name: "context-management-protocol"
description: "Path-filtered companion rule carrying the detailed externalization sub-clauses, compaction-trigger catalog, long-conversation resilience procedures, graceful-degradation priorities, blind-execution protocol full body, and error-classification table declared at the parent `context-management.md` rule's §2/§3/§4/§5/§6/§8 anchors; demand-loaded on plan-workflow entry."
pathFilter: "**/.apothem/plans/**, **/.plans/**, **/PROGRESS.md, **/PLAN-NOTES.md, **/PHASE.md, **/MASTER-PLAN.md, **/REPORT.md, **/PREAMBLE.md, **/commands/**/*.md"
alwaysApply: false
---

# Rule: Context Management Protocol (Companion Sub-Rule)

## Purpose

Carry the operational depth for the parent rule's externalization, compaction, long-conversation resilience, graceful-degradation, blind-execution, and error-classification surfaces. Demand-loads on any plan-suite artifact (PROGRESS.md, PLAN-NOTES.md, PHASE.md, MASTER-PLAN.md, REPORT.md, PREAMBLE.md, or anything under `<project-root>/.apothem/plans/**`). The parent owns the context-health signals, externalization invariant, compaction-trigger summary, blind-execution invariant, and context-budget summary; this companion owns the full operational specifications below.

## Obligations

### 1. Proactive Externalization Protocol — Detailed Sub-Clauses

Externalize critical state to durable files before it can decay:

**1.1 — Externalize-On-Decide:** Every significant decision, resolution, or discovery must be written to a durable file (PLAN-NOTES.md, PROGRESS.md, memory files, or scratch files) within the same turn it is made. Conversation history is never the sole record.

**1.2 — Externalize-On-Accumulate:** When more related facts than the `context.unsaved_facts` setting (default 3) accumulate in conversation without being written to a file, externalize immediately.

**1.3 — Externalize-Before-Compact:** Before any `/compact` or any other context compression:

- Write all unexternalized state to appropriate files.
- Update PROGRESS.md Resumption Contract with current task state.
- Update PLAN-NOTES.md with any pending decisions.
- Verify no critical state exists only in active context.

**1.4 — Externalize-On-Complexity:** When a conversation involves more distinct topics, files or decision threads than the `context.scratch_topics` setting (default 5), create a scratch summary file. Delete when its purpose is complete.

**1.5 — Externalize-On-Phase-Exit:** At the end of every phase, write structured state to PROGRESS.md:

- **Phase Output Registry:** For every declared output, verify existence on disk and record verified status and actual path.
- **Resumption Contract:** Structured fields — phase/task status, next action (precise imperative), active decisions, convention anchors, critical files manifest for next phase, watch items, blockers.
- **Convention Anchors:** Key naming, formatting, and architectural conventions — a full snapshot so the next session adopts them without re-deriving.
- **Critical Files Manifest:** Ordered list of exact file paths the next session must read.

### 2. Compaction Discipline — Detailed Trigger Catalog

Saving state is the agent's job; compacting is the harness's or the user's. Most harnesses compact on their own near a limit of their own, and that setting stays as the user left it: never turn it off, move its threshold, or run a second scheme beside it. A conversation can be compacted at any moment, so each trigger below MUST save state (§1.3). Where the agent can compact on its own, it also compacts there; otherwise it suggests compacting, or a fresh session, only when the trigger falls at a natural break or the harness has no automatic compaction, and then carries on from the saved state. Triggers (scope per the §7 Seriousness Scaling table — EXPLORING applies phase-boundary triggers only; PERSONAL_USE+ applies all detailed triggers):

- **After every phase completion** (mandatory — execute Phase Exit Protocol first).
- **Between phases** during continuous execution (mandatory at PERSONAL_USE+).
- **Between sub-phases** within a parent phase (mandatory at PERSONAL_USE+ — lighter externalization: update Resumption Contract task pointer only, skip full Phase Exit Protocol).
- **After heavy reads** (several medium-band files per `rules/large-files.md` §1 read in sequence, or cumulative reads past the `files.large_output_lines` setting, default 500 lines, without externalization).
- **After substantial output** (generating more than the `files.large_output_lines` setting, default 500 lines, of content).
- **After error recovery** (failed attempts consume context without producing value).
- **After many tool calls** — the `context.advisory_tool_calls` setting (default 18): tool results accumulate faster than their value persists.
- **When the measured context passes `orchestration.limits.save_state_at_percent`** of the window, externalize state; **past `orchestration.limits.compact_at_percent`**, tell the user the session is long and suggest compacting at the next break (both are profile settings; the managed profile block shows the values in force).
- **After multi-agent results** (any wave at or above the `orchestration.parallel_threshold` setting, default 3 agents; OR cumulative agent results past the `context.agent_result_tokens` setting, default 2,000 tokens, across waves without compaction). Synthesize the results and save the synthesis before anything else.
- **When recall degrades** (unable to reference earlier content without re-reading).

**Post-compaction restoration** — execute Blind Bootstrap Sequence (§5.2 below).

**Compaction advisory hook.** A `PostToolUse` hook (`hooks/proactive_compaction_tracker.py`, wired for every tool, and run in the background where the harness supports it) watches the size-based triggers above. It never blocks, stays silent below threshold, reads only the transcript tail, and fails open.

- **With a known context window**, it raises the first advisory at `orchestration.limits.save_state_at_percent` of the window and the second at `orchestration.limits.compact_at_percent` (`null` turns a point off). The window comes from `APOTHEM_CONTEXT_WINDOW_TOKENS`, the harness's own auto-compact window variable, or the window Apothem's status line records for the session, which on a 1M-token model is the smaller auto-compact window. The size comes from the newest usage record in the session transcript.
- **Without a known window**, the two points are the sizes in the `context.unknown_window_tokens` setting (default 120,000 and 250,000 tokens).
- **Without a transcript**, it falls back to the activity triggers: the `context.advisory_tool_calls` setting (default 18 calls) and the `context.advisory_output_bytes` setting (default 20,000 bytes of output).
- **What an advisory asks for.** Both ask for the externalization this section mandates; the second also tells the user the session is long, since compacting is the user's action. A sharp drop in the measured size marks a compaction and restarts the advisory budget, the `context.advisory_limit` setting (default 2).
- **Overrides for one machine.** `APOTHEM_PROACTIVE_COMPACTION_TOOL_THRESHOLD` and `APOTHEM_PROACTIVE_COMPACTION_OUTPUT_THRESHOLD` replace the two activity thresholds; a non-positive or unparseable value falls back to the setting, so a typo never disables the hook. `APOTHEM_PROACTIVE_COMPACTION_ENABLED=0` disables it.
- **State** lives in a per-user `0700` state directory, never in the repository tree.

The hook advises *before* context fills; `PreCompact` and `PostCompact` fire only once compaction is underway. Where a harness discards their output, the recovery context arrives with the post-compaction SessionStart event instead.

### 2.1 Limit-Aware Timing

Act on limits before they bite, so no finished work is lost to a cut-off:

- **Plan around real limits.** When the harness or the user shows a time, token, usage or money limit, read it before a long step and plan the work to fit. Say early when it will not fit, what will, and what would be left. Do not cut work short on a guess: with no measured limit in sight, carry on and save state as usual.
- **Compact while the cache is warm.** Compact at a natural break (between tasks or phases) rather than when an automatic compaction would fire mid-task, and while the provider's prompt cache is still warm: the summary request then re-reads the conversation at the cached rate. The cache expires after an idle gap (five minutes by default on the API; some harnesses request one hour), after which compacting re-reads the whole history at full cost; after a long idle gap, prefer a fresh session that starts from the Resumption Contract or a handoff file (`rules/agent-orchestration.md` §4A). Before compacting, save what must survive, with a stated focus for the summary.
- **Hold new agents near a limit.** Once the measured context passes `orchestration.limits.save_state_at_percent`, or the harness's usage passes `orchestration.limits.pause_at_usage_percent`, start no new agent or wave: let running agents finish, take in their results, externalize, then decide.
- **Defer what can wait.** Full test suites, CI runs, broad sweeps and other long work that can run later go to the background, a child session or the next session, never as the last step before a limit; run the narrow check the current change needs now.
- **Ask before crossing.** When the next step is expected to cross the usage pause point, ask the user whether to continue, pause after saving, or stop, and wait for the answer; a harness hook that asks the same question takes its place. Some harnesses wait for the reset and continue the task on their own; in an unattended run on one of those, save state and go on instead of asking.

Vendor sources (read 2026-12-21), for the claude_code harness: the prompt-caching page (code.claude.com/docs/en/prompt-caching, cache lifetime and compaction) and the costs page (code.claude.com/docs/en/costs). Compaction, cache, concurrency and depth facts for every other harness, each with its source and date, are on the model-routing docs page (`site/content/docs/reference/model-routing.mdx`).

### 3. Long Conversation Resilience

For conversations past the `context.long_session_calls` setting (default 50 tool calls) or the `context.long_session_minutes` setting (default 30 minutes):

**3.1 — Periodic State Snapshots:** Every `context.snapshot_interval_calls` tool calls (setting, default 20; at PUBLIC_LAUNCH the `context.public_snapshot_interval_calls` setting, default 15), verify: actions aligned with original request, conventions not drifted, cross-references accurate. When a periodic snapshot coincides with a compaction trigger, execute the snapshot first, then proceed with pre-compaction externalization and compaction.

**3.2 — Progressive Summarization:** Replace detailed recollections with pointers to externalized files. Summarize completed work into compact status lines. Release processed content after verification and externalization.

**3.3 — Convention Anchoring:** Establish conventions at session start and write them to PROGRESS.md Resumption Contract (not just held in conversation). Re-read them at each periodic snapshot to prevent drift.

**3.4 — Regression Detection:** Before significant outputs, verify consistency with earlier outputs in naming, formatting, and style. Correct immediately if drift detected.

**3.5 — Concurrent Modification Awareness:** When subagents write to shared files (PROGRESS.md, PLAN-NOTES.md, memory files), sequence these writes — never dispatch parallel agents that modify the same file. If a file was modified externally since last read, re-read before editing.

**3.6 — Continuous Single-Session Execution:** Full-suite plan execution halts at each phase boundary by default; continuous advancement is opt-in per `agnostic-posture.md` (the user sets the profile `enforcement.continuous_execution` flag, passes `--no-pause`, or requests it). Once opted in, a full-suite `/plan-execute` invocation advances phase-to-phase inside the same execution session. Boundary sequence: finish verification → write the Phase Exit Protocol → commit codebase changes → compact, where the agent can → run the Blind Bootstrap Sequence → start the next unblocked phase. Granular pause modes remain explicit opt-ins through the persisted `Execution mode` line.

Stop conditions are limited and concrete: explicit single-phase invocation; final phase complete; current phase BLOCKED; no unblocked next phase in the dependency graph; or a §1 context-health signal that persists after one recovery cycle. The recovery cycle is mandatory before stopping — externalize all observations and decisions, compact or start a fresh session, re-read the Resumption Contract and target phase, rerun the relevant output/input validation, then continue if the contradiction or degradation is gone. Silent quality degradation is forbidden.

### 4. Graceful Degradation

When context pressure becomes critical despite all mitigation:

- **Priority 1:** Externalize ALL remaining unwritten state to durable files.
- **Priority 2:** Complete the current atomic task (do not leave partial state).
- **Priority 3:** Write Resumption Contract with exact pickup point, remaining work, and critical context.
- **Priority 4:** Leave compaction to the harness, ask the user for one where it has none, or run the session end protocol.
- **Never:** Silently degrade quality. Never produce partial outputs without marking them partial. Never lose state without documenting what was lost.

### 5. Blind Execution Protocol

The foundational inter-session protocol. Every phase must be executable by a fresh session with zero conversation history.

**5.1 — The Invariant:** All state must exist in durable files; active context is ephemeral acceleration, not storage. Loss of active context at any point must cause zero information loss.

**5.2 — Blind Bootstrap Sequence:** Deterministic file-read order for cold-start or post-compaction recovery. The memory index (MEMORY.md) comes first, regardless of plan-suite presence: read it unless the harness has already loaded it, read the shared `<project-root>/.apothem/memory/MEMORY.md` as well when it exists, and open a topic file only when the task needs it.

**Plan-suite sessions:**

0. **Memory index** — as above.
1. **PROGRESS.md Resumption Contract** → phase/task status, next action, convention anchors, active decisions, critical files manifest, watch items, blockers, **execution mode** (the persisted `**Execution mode (this session):**` line — closed taxonomy `{continuous, granular, granular-phase-only, granular-sub-phase-only}`; consumed by `/plan-execute` Step 1A to adopt the persisted mode on resume, and by Step 10A to drive the per-boundary amendment-loop pause cadence).
2. **PLAN-NOTES.md § Resolved Decisions** → what's been decided (never re-ask). Skip if Active Decisions snapshot in Resumption Contract is sufficient.
3. **Target phase file** (`phases/NN-topic/PHASE.md`) → what needs to be done (scope, tasks, inputs, outputs, verification).
4. **PREAMBLE.md** → project conventions, standards, architecture. Skip if convention anchors in Resumption Contract are sufficient.
5. **Prior phase report** (if exists) → what just happened, deviations, watch items.
6. **Rules** — the core rules and the rule index (`rules/apothem-rule-index.md`) reload on their own; re-read any path-scoped rule still in force → behavioral directives.

**Ad-hoc sessions (no plan suite):**

1. **Memory index** — as above.
2. **Active files** referenced in the user's request or prior conversation.
3. **Rules** — as step 6 above.

**5.3 — Output Validation Gate:** Before executing any phase, verify every declared Input from the phase file exists in the Phase Output Registry as verified. Missing inputs = STOP. Inform user which prerequisite outputs are absent.

**5.4 — Convention Recovery:** If convention anchors exist in Resumption Contract, adopt them immediately. If absent (first session or incomplete contract), derive from preamble and externalize to Resumption Contract immediately.

**5.5 — State File Validation:** When reading PROGRESS.md during Blind Bootstrap, validate structural integrity: Resumption Contract fields present and non-empty, Phase Tracker rows parseable, Phase Output Registry columns intact. If malformed (truncated, garbled, missing required sections): (a) attempt reconstruction from the last known-good state — phase reports, git log, and on-disk file existence; (b) log the corruption in PLAN-NOTES.md Recovery Log; (c) notify the user of the reconstruction and any unrecoverable fields.

**5.6 — Re-check Before the Next Action:** A saved state describes the moment it was written. Before the next action, check again only what that action depends on: the branch or file it touches, the access it needs, the source or criterion it relies on, any approval it carries. When an outward action (a message, a publication, a payment, a merge, a deployment) may already have happened, look at the target first; repeat it only when it clearly did not happen, and ask the user when you cannot tell.

### 6. Error Classification (CM-18)

Six error classes for structured recovery. Escalate to the user after the `orchestration.failure_escalation` setting (default 3) cumulative failures across any class.

| Class | Trigger | Recovery Strategy |
| ----- | ------- | ----------------- |
| **Parse** | Malformed input, invalid YAML/JSON, syntax failures | Re-read source, validate format, retry with corrected input |
| **Resolution** | Missing files, broken cross-references, unresolvable paths | Search for moved/renamed artifacts, check Phase Output Registry, ask user if unresolvable |
| **Validation** | Constraint violations, scorecard failures, spec mismatches | Identify violated constraint, fix root cause, re-validate — never suppress |
| **Generation** | Output doesn't meet specification, incomplete generation | Re-derive from specification (clean-room), verify against all declared outputs |
| **External** | Tool failures, API errors, timeout | Before retrying a write, check whether it already took effect; retry up to the `orchestration.retry_cap` setting (default 1), with adjusted parameters where they caused the failure, then try another approach, then escalate. A deliberate refusal (a denied permission, a guard, a protected file) is not retried or worked around until the user lifts it: take the route it names, or leave it and report it |
| **State** | Stale context, contradictions between artifacts, convention drift | Re-read authoritative source, externalize corrected state, trigger compaction if context-induced |

### 7. Seriousness Scaling and Further Anti-Patterns

The parent rule's behavior scales with the seriousness level (bare § numbers are this file's sections):

| Level | Context Management Behavior |
| ----- | --------------------------- |
| EXPLORING | Basic externalize-on-decide; compact between phases (§2 detailed triggers from PERSONAL_USE+); Blind Bootstrap at session start; budget awareness (§8.1); no periodic snapshots |
| PERSONAL_USE | Full externalization (§1); compact per §2; budget discipline (§8); periodic snapshots at the snapshot interval; Blind Bootstrap + Phase Exit Protocol active |
| SHARED | Add long-conversation resilience (§3); Resumption-Contract convention anchoring; regression detection; graceful degradation (§4); full Blind Execution Protocol (§5) including Output Validation Gate; budget discipline enforced |
| PUBLIC_LAUNCH | State saved at every §2 trigger; snapshots at the PUBLIC_LAUNCH interval; externalization failures block continuation; Output Validation Gate failures block execution (no override); budget discipline strictly enforced |

Alongside the parent rule's anti-patterns:

- **DON'T** hold more active threads than the `context.scratch_topics` setting (default 5) without externalization — **BECAUSE** overflow is structural.
- **DON'T** re-read full sources when Resumption Contract snapshots suffice — **BECAUSE** it inflates context.
- **DON'T** redispatch a full-suite execution merely because a phase boundary was reached — **BECAUSE** continuous mode already externalizes, compacts, bootstraps, and proceeds.

### 8. Context Budget Discipline

**8.1 — Budget Awareness:** the core rules, the instruction files and the system prompt take a fixed baseline; track what is loaded and avoid redundant reads.

**8.2 — Demand Loading:** load only what the phase needs; release after extraction; never hold two large files at once when one-after-the-other suffices (`rules/large-files.md` §1 sets the bands); prefer Resumption Contract snapshots over re-reading full sources.

**8.3 — Pressure Signals:** the §2 triggers for heavy reads, large output and degraded recall; act on them as §2 says.

**8.4 — Per-Task Effort Calibration:** effort is calibrated per task to how many decisions the work carries. Per `rules/agnostic-posture.md` §4, no shipped command presets an effort: an explicit choice in the conversation wins, and with the profile's `orchestration.blender` on (the default) the agent picks effort per task per `rules/model-routing.md`. In that rule's terms: decision-dense work (eliciting a spec, decomposing a design, a forensic audit, closed-loop remediation — `/plan-spec`, `/plan-generate`, `/plan-review`, `/plan-audit`) starts one level above the model's default; mechanical implementation (`/plan-execute`) at the default; read-only reporting (`/plan-status`) one level below it. The user MAY set a per-phase `effort:` in `phases/NN-topic/PHASE.md` frontmatter — scoped to that phase and recorded in the PROGRESS.md Resumption Contract (`**Effort override (this phase):** <value>`). Effort sizing and always-on rule-body sizing (`rules/token-budget-discipline.md`) are the two levers of the same token budget.

**8.5 — Tool-Call Budget:** the number of read, search and fetch calls scales with the shape of the question, apart from the effort tier:

- **A single fact** (a value at a known path, one symbol, one setting) — one targeted call; `rules/large-files.md` §2.1 locate-before-read is the floor.
- **Bounded research** (a handful of related facts, one subsystem) — a few calls, each result released after extraction per §8.2.
- **Deep or unmapped research** — many calls; past a high point the work moves to a dedicated research surface (`/research`) rather than an ever-growing in-conversation sweep.

A sweep that crosses the §8.3 signals without converging means the question was deeper than assumed: escalate to the research surface. The same bound applies to agent waves: spawn cost and per-task amortization (`rules/agent-orchestration-patterns.md` §2) decide whether a thread earns an agent; a single read does not. This calibration is recommended, not enforced; no shipped command presets a call ceiling, and the user's direction overrides it.

## Enforcement

Path-filtered (the glob patterns in this rule's `pathFilter` field — the plan-suite tree, its state files, and every command file, where the §8 budget, effort and tool-call calibration applies), always-on at every seriousness level when in scope. Demand-loaded companion to `rules/context-management.md` §2 / §3 / §4 / §4A / §5 / §6 / §8: the parent owns the context-health signals (§1), externalization-invariant summary (§2), compaction summary (§3), blind-execution invariant (§6), context-budget summary (§7), and §2.6 scratch-convention anchor (delegated to `context-management-scratch.md`); this companion owns the operational depth, the seriousness-scaling table and further anti-patterns (§7), and the budget, effort and tool-call calibration (§8).

## Bindings

- **Drives →** ● Every phase-exit externalization sequence (§1.5 Externalize-On-Phase-Exit operationalizes the parent's §2 anchor). ● Every compaction trigger evaluation (§2's trigger catalog operationalizes the parent's §3 summary). ● Every continuous full-suite phase transition (§3.6 operationalizes the parent's §4A anchor). ● Every Blind Bootstrap sequence (§5.2 plan-suite + ad-hoc orderings operationalize the parent's §6 invariant). ● Every error-recovery routing decision (§6's six-class table operationalizes the parent's §8 anchor). ● Every effort, demand-loading and tool-call calibration (§8 operationalizes the parent's §7 budget summary, and each per-phase `effort:` is recorded in the Resumption Contract).
- **Satisfies →** ● CM-12 / CM-14 / CM-18 / CM-19 / CM-24 (rule-delegated mandates; this companion is the path-filtered procedural depth). ● `rules/context-management.md` §2 / §3 / §4 / §5 / §6 / §8 anchors (the parent rule's pointers to this companion's full specifications).
- **Established by ↑** ● `rules/context-management.md` §2 / §3 / §4 / §5 / §6 / §8 (parent-rule anchors). ● CM-12 + CM-14 + CM-18 + CM-19 + CM-24 inline definitions. ● the hooks pipeline PreCompact / PostCompact / Stop / SessionStart events. ● `rules/model-routing.md` (per-task tier and effort; the §8.4 calibration applies within it).
- **Gated by ←** ● The path-filter (the globs in `pathFilter`) — this rule demand-loads only on plan-workflow artifact touches. ● `rules/context-management.md` always-on baseline (parent rule's §2 / §3 / §4 / §5 / §6 / §8 anchors must be live for the companion to demand-load coherently).
- **Cross-bound with ↔** ↔ `rules/context-management.md` (parent rule; §2 / §3 / §4 / §4A / §5 / §6 / §8 anchors bind this companion). ↔ `rules/context-management-scratch.md` (sibling companion carrying the §2.6 plan-workflow scratch convention; both companions demand-load on overlapping plan-suite paths). ↔ `rules/token-budget-discipline.md` (always-on rule-body sizing — the rule-body lever; §8.4 governs the command-invocation lever). ↔ `rules/large-files.md` (the size bands §8.2 and §8.5 use). ↔ `rules/agent-orchestration.md` (the delegation threshold the post-wave trigger uses, and the §4A handoff files a fresh session starts from). ↔ `rules/auto-memory.md` (CM-26 owns the session-end memory evaluation that §1.5 phase-exit externalization delegates). ↔ `rules/persistent-conventions-vigilance.md` (CM-22 owns the artifact-evolution evaluation that §1.5 delegates). ↔ `hooks/messages/precompact.md` + `hooks/messages/postcompact.md` + `hooks/messages/stop.md` (the hook contexts the protocol's enforcement points emit). ↔ `rules/tool-use-discipline.md` (↔ reciprocal of the peer's Cross-bound citation). ↔ `rules/model-routing.md` (§6 runtime token and cost practice; §2.1 here times compaction to the prompt cache it describes).
