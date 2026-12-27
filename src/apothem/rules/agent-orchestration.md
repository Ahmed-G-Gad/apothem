---
name: "agent-orchestration"
description: "When to delegate to agents and how: start with one agent and delegate only for separable parallel work, noisy output, a fresh reviewer, narrowed tools or another model tier; give every agent a mission, scope and return contract; keep scopes apart; separate the planner, approver and executor; cite path:line; hand long side work to a child session through a handoff file; get an independent review at costly decisions. The opt-in independent-critique workflow is specified here too."
pathFilter: "**/agents/**/*.md, **/commands/plan-*.md, **/skills/**/SKILL.md, **/rules/agent-orchestration*.md, **/*multi-agent*.md, **/*workflow*.md"
alwaysApply: false
---

# Rule: Agent Orchestration

## Purpose

Govern when work is delegated to agents and how: delegate only when it pays, give each agent a clear contract, keep scopes apart, and keep the main thread lean. The tool that spawns agents documents its own parameters; this rule states only the decisions that tool cannot make for you.

## Obligations

### 1. Delegation gate: one agent first

Start with one agent: the main thread. Delegate only when at least one of these holds:

- **Separable parallel work.** Independent units, at or above the `orchestration.parallel_threshold` setting (default 3), can run at the same time.
- **Noisy output.** The work produces output the main thread does not need to keep — a broad search, a long log, a large read.
- **A fresh reviewer.** A check needs eyes that did not write the work.
- **Narrowed tools.** The work should run with fewer permissions (read-only, no network).
- **Another tier.** The work's class names a tier other than the main thread's, that tier's model may run here (`rules/model-routing.md` §1D), and the work is large enough to repay the hand-off.

Skip delegation when the work is tightly sequential, when coordinating costs more than it saves, or when the main thread already holds what is needed. The profile's `orchestration.orchestrator` setting (on by default) makes delegation the default where these conditions hold and the host can spawn agents; `orchestration.max_parallel_agents` caps how many run at once (null: as many as the task needs). Where the host cannot spawn agents, the work runs in the main thread. A command or template step that names a team or a subagent says what may be handed over and to whom; this gate still decides whether it is worth it, and doing a small piece in the main thread is a valid choice, stated in the report. Six team patterns — **Research**, **Audit**, **Implementation**, **Generation**, **Quality**, **Documentation** — each pair an agent type with a parallelism shape and a return contract. (Companion Sub-Rule Anchor) See `rules/agent-orchestration-patterns.md` §1–§2 for the catalog and agent-type selection.

### 2. Every agent's brief

Every agent prompt carries: the mission and what done looks like; the scope as exact paths, plus what is out of scope; the constraints and conventions it must follow, each one that matters restated, because an agent may start without this conversation or the project's instruction files; whether it may edit, and which files; the steps with the check that follows each, and the trace run id each step is recorded under (`rules/goal-plan-action.md` §1–§3), where an agent that cannot write returns its trace records and the main thread appends them; and the return contract (§3). Independent agents start together; an agent whose input is another's output waits for it, and the main thread does other work meanwhile. A search brief says how thorough to be. (Companion Sub-Rule Anchor) See `rules/agent-orchestration-patterns.md` §3.

### 3. Return contract

Every agent returns in a stated shape: result first, then evidence, then open risks, its summary within its pattern's entry in the `agents.return_contract_tokens` setting (default 200 to 1,000 tokens), with a fallback shape when it cannot finish. Evidence about code or files cites `path:line`, so the main thread can check a claim without re-reading the whole file. The main thread checks each result against the contract, keeps a short synthesis and releases the raw output. (Companion Sub-Rule Anchor) See `rules/agent-orchestration-patterns.md` §4.

### 4. Scopes, roles and failures

- **Non-overlapping scopes.** Agents that would edit the same file run one after another or in separate working copies. The same goes for anything else they would share, such as a database, a port, a browser session or an account. A record that several agents read (a progress file, a results table) has one writer; the others return the change they propose. The main thread does not repeat work an agent is doing. Parallel outputs are checked against each other before they are merged.
- **The join, decided first.** Before parallel work starts, state how the results come together: whether every branch must succeed or some may be missing, how long to wait for one that never returns, and what is reported then. A missing branch is named in the result, never passed over. Work sent back names the item, the verdict and its reason, the evidence, what may change, and what already passed and must stay as it is. When the cause lies in an earlier result, fix it there, and treat everything built on that result as unchecked until it passes again. After a fix to one part, check the assembled result again, not only that part.
- **Depth.** An agent starts further agents only when its own task splits into independent parts, and never deeper than the `orchestration.max_agent_depth` setting (null, the default, is the harness's own limit; 1 means only the main thread starts agents). An agent that needs more depth, or a stronger tier, returns the blocker and what it recommends, and its parent decides.
- **Separate roles.** The agent that plans a change, the one that approves it and the one that carries it out are different agents or different turns. An executor never approves its own work, and an approver never edits what it reviews. A hard-to-undo step keeps its human sign-off per `rules/human-sign-off.md`.
- **Failures.** A timed-out agent's partial result is recorded as partial. An agent stopped by an outside failure (a timeout, a tool error) is retried up to the `orchestration.retry_cap` setting (default 1), then recorded as a gap and reported; one that returns a wrong or low-confidence result goes one step up instead (`rules/model-routing.md` §4); a team whose failures reach the `orchestration.team_failure_threshold` setting (default 2) reports a degraded result; contradictions go back to the main thread and are shown, never reconciled silently. (Companion Sub-Rule Anchor) See `rules/agent-orchestration-patterns.md` §5–§6 and the Decision Tree and Anti-Patterns sections.

### 4A. Child sessions and handoff files

Where the harness can start a separate session (a forked, nested or background session, or a new session the user opens), work that is long, independent of the current thread and not needed back in full moves there instead of filling the main thread: a side task the user raised mid-task, a long investigation, a build that will outlast the current context. Before handing off, the parent writes a handoff file at `.apothem/handoffs/<slug>.md` (`<slug>` a short kebab-case name for the task) holding the goal and what done looks like, the remaining plan, the exact paths and branch, the decisions already made, the approaches already rejected with the reason, what is unfinished or unchecked, and how to verify the result. The child reads it first and records its outcome there; the parent reads only that outcome. Uncommitted changes stay with the parent unless they are committed first. Without such a surface, the same file lets the user start the work in a new session.

### 4B. An independent review at costly decisions

Get an independent review, on the `peak` tier of `rules/model-routing.md`, at four points: before the first edit of a change that is costly to reverse (a public interface, a data schema, an authentication flow, more than three interdependent modules, or a design that much else rests on), once the affected material has been read; after the same fix has failed the `orchestration.fix_attempts` setting (default 2) times, with no further attempt until the review is in; before abandoning a plan partway; and before declaring complex or security-sensitive work done, with the work saved and its checks run. When the main thread itself runs on the `peak` tier's model, the last point covers security-sensitive work only. Outside these four points, and a publication at PUBLIC_LAUNCH, skip it: a reviewer on every step costs more than it finds. Only the main thread asks for it; a delegated agent returns the question and its evidence to its parent.

The reviewer is a read-only agent that starts fresh and wrote none of the work; a second model that reads this conversation inherits its assumptions and does not count. Choose it by its model first: where the harness's read-only agent runs on a cheaper model, use a general agent and say in the brief that it must not edit. The brief gives the paths, the decision, the options, the evidence (after failed attempts, each one's change and exact error), the deciding constraint and the exact question, not the verdict the main thread expects. It returns a recommendation, the main risks, one check to run, and every finding with a severity; the main thread filters them. Ask once per event, and again only on new evidence. Follow the advice unless a primary source or a failed step contradicts a specific claim; a passing test of one's own does not. A conflict gets one more exchange, then the report states it and the path chosen. Where no reviewer can run, check the work again against primary sources and say that it had no independent review.

### 5. The independent-critique workflow (opt-in)

Apothem specifies an independent-critique, open-loop multi-agent workflow so it is discoverable and reachable. It ships **default-off**: a clean install MUST NOT start it. The `orchestration.orchestrator` setting only hands bounded work to subagents; it never starts this workflow. The workflow starts on the user's explicit request or an `enforcement` opt-in flag, as `rules/agnostic-posture.md` §1 governs every default-off behavior; on any conflict, that posture wins. Once started, it has four properties:

- **Independent agents** — no shared context; each reaches its finding without inheriting another's conclusion.
- **Refuting critique** — each finding is checked by an agent asked to disprove it, so a claim earns its place against the strongest counter-evidence.
- **Open-loop rounds** — rounds continue until a verifiable convergence or exhaustion condition holds, never a fixed count.
- **Paced depth** — depth follows the work and the user's stated budget.

It carries no model tier, effort or verbosity of its own: those resolve per `rules/agnostic-posture.md` §4 (the user's explicit choice first; with `orchestration.blender` on, the per-task tier and effort of `rules/model-routing.md`). The main thread stays lean: raw agent output is released after a single-pass synthesis, load-bearing decisions rest on current authoritative sources, and work beyond the mission is disclosed. The node, panel and ledger mechanics are in `rules/agent-orchestration-patterns.md`.

### 6. Parallel attempts at one task (opt-in)

Most agent work splits a task or checks it. This pattern gives the *same* task to several agents and keeps the best answer. It suits work with many good answers and a costly wrong turn: a design, a plan, a hard fault, a title, a proof strategy. A task with one clear answer gets one agent and a check. Run it when the user asks for it, or agrees after you name the number of attempts and that the cost grows with each. A harness that offers its own way to run competing attempts is used instead of a hand-built one.

1. **Prompt.** Refine one prompt, and fix how the answers will be judged before any attempt starts.
2. **Parallel paths.** Start the attempts together, each isolated and each told to take a different approach. None sees another's work. The count stays within `orchestration.max_parallel_agents`.
3. **Sub-agents.** An attempt uses helpers of its own only for parts that separate cleanly and only where the harness allows it; they count toward the same limit.
4. **Review.** A reviewer who wrote none of the attempts judges them against the fixed criteria, by running or checking them where that is possible. It may reject them all. Keep the best one whole; take a part from another only when the combined result passes the same check again.
5. **Ship.** The result passes the usual checks, and anything that publishes, merges or deletes still waits for the user. Report which attempt won, why, and what the others got wrong.

Attempts that agree are not proof: agents on one model share the same mistakes. A follow-up change to approved work lists exactly what changes, says that everything else stays as it is, and keeps the earlier acceptance checks.

## Seriousness Scaling

Two columns scale independently: whether to use agents, and how capable an agent to prefer. With `orchestration.blender` on (the default), the second column yields to `rules/model-routing.md`; it guides only when the user turns the blender off.

| Level | Delegation | Agent capability | Critique workflow (once opted in) |
| ----- | ---------- | ---------------- | --------------------------------- |
| EXPLORING | Optional | `fast` tier | Rarely warranted |
| PERSONAL_USE | Encouraged for separable work | `balanced` tier | Encouraged for parallel critique |
| SHARED | Encouraged at the parallel threshold; strict return contracts | `deep` tier for critical decisions, `balanced` otherwise | The path for independent multi-dimension checks |
| PUBLIC_LAUNCH | Encouraged for separable work; the §4B review also before anything is published; isolation verified after parallel runs | `deep` tier for agents touching public artifacts | Recommended for refuting checks of public artifacts — still never auto-started |

## Failure tells

An agent spawned for a single direct read. A team where one agent would do. An agent with no return contract, or a result held raw in the main thread. A claim about code with no `path:line`. An executor approving its own change. The critique workflow started on a clean install with no opt-in, or carrying a fixed model tier or effort. A fixed agent count or retry count written into a brief instead of the setting. Parallel branches started with no word on what happens when one fails. A long side task run in the main thread where a child session was available, or handed off with no handoff file.

## Bindings

- **Drives →** ● Every delegation decision (§1). ● Every agent brief and return contract (§2–§3). ● The planner, approver and executor split (§4). ● The discoverability and opt-in shape of the independent-critique workflow (§5). ● Every `/plan-<stage>` command's team specification. ● Every child-session handoff and its file under `.apothem/handoffs/` (§4A). ● The independent review at costly decisions (§4B).
- **Satisfies →** ● The agents registry (every persistent definition under `agents/` follows these patterns). ● The end state where the critique workflow is specified and reachable without being imposed on a clean install.
- **Established by ↑** ● `rules/operational-mandates.md` (the worker-team and worker-orchestration mandates point here). ● The user's direction that multi-agent critique stay available and opt-in.
- **Gated by ←** ● This rule's `pathFilter` and `rules/apothem-rule-index.md` (the loading surfaces). ● The host's ability to spawn agents. ● The `orchestration.*` profile settings. ● `rules/agnostic-posture.md` §1 and §4 (default-off precedence; user-chosen model and effort).
- **Cross-bound with ↔** ↔ `rules/agent-orchestration-patterns.md` (companion carrying the team catalog, launch protocol, return contracts, isolation, error handling, decision tree and anti-patterns). ↔ `agents/convention-auditor.md` + `agents/quality-gate.md` + `agents/memory-auditor.md` (agent definitions the team patterns dispatch to). ↔ `rules/context-management.md` (post-wave compaction and externalized agent results). ↔ `rules/context-management-protocol.md` (the tool-call and spawn-cost calibration). ↔ `rules/operational-mandates.md` (the worker mandates). ↔ `rules/agent-capability-discipline.md` (the per-harness agent capabilities). ↔ `rules/agnostic-posture.md` (delegation and the critique workflow are governed by its default-off precedence). ↔ `rules/refactoring-discipline.md` (separate working copies isolate one refactor at a time). ↔ `rules/tool-use-discipline.md` (the same batch-independent-work discipline at the ordinary-tool tier; the open-loop exit stated there). ↔ `rules/tool-use-discipline-failure-tells.md` (sequential-where-parallel and fixed-count-stop tells). ↔ `rules/model-routing.md` (picks each agent's tier and effort). ↔ `rules/human-sign-off.md` (the approver role and the human gate). ↔ `rules/goal-plan-action.md` (the order of work, step checks and trace every brief carries). ↔ `rules/logic-vigilance.md` (a reviewer agent argues against the result).
