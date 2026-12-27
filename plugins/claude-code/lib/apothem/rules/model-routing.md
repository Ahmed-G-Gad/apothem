---
name: "model-routing"
description: "Per-task model tier, effort and mode while the profile's orchestration.blender setting is on: classify the task, map it to the fast, balanced, deep or peak tier, an effort level and a mode, choose each subagent's model, follow the newest model, route images and documents, step up on evidence, and keep token cost down without lowering quality."
pathFilter: "**/agents/**/*.md, **/skills/**/SKILL.md, **/rules/model-routing*.md, **/rules/agent-orchestration*.md"
alwaysApply: false
---

<!-- Loading: on demand, by design, although the blender is on by default. The always-on rule index points here for any choice of model tier or effort, agnostic-posture §4 cites this rule, and the managed profile block shows the blender setting, the routing values in force and the harness's own controls; the pathFilter loads it with agent, skill and workflow files. Always-on would add this whole body to every session. -->

# Rule: Model Routing — Tier and Effort per Task

## Purpose

Finish each task with the cheapest model and the least effort that do it well, in the main conversation as much as in subagents, and keep the most capable model for the few decisions that cost most when wrong. This rule applies while the profile's `orchestration.blender` setting is on (the default). It names four generic tiers and never a vendor model: `fast`, `balanced`, `deep` and `peak`, cheapest first. An explicit in-conversation choice of model or effort always wins, per `rules/agnostic-posture.md` §4.

## Obligations

### 1. Classify the task

Before running a task, or handing it to a subagent, the agent MUST place it in one class and start from that class's tier and effort.

| Class | Examples | Tier | Effort |
| ----- | -------- | ---- | ------ |
| Lookup | Find a file, symbol or fact, read a value, trace an import, sort or extract at volume | `fast` | below default |
| Routine edit | One-file change, boilerplate, a test for a known behavior, a short reply or note | `balanced` | below default |
| Multi-file change | A change that crosses modules, a refactor, a migration, a long document | `balanced` | default |
| Research and synthesis | Gather and weigh sources, compare options, write a cited answer | `balanced` (`deep` when the sources conflict) | default |
| Design or judgment | Architecture, security, a race or state-machine bug, a bottleneck, planning, setting a goal, judging work, a choice that is costly to reverse | `deep` | above default |
| Verification | Re-run checks, compare output to a contract, review a diff | `balanced` (`fast` for a mechanical check) | default (below it for a mechanical check) |
| Hardest work | The independent review of a costly choice (`rules/agent-orchestration.md` §4B), a problem that `deep` failed above its default effort, a property that must hold across a whole codebase | `peak` | default |

The effort column names a step, not a level. `default` is the level the vendor sets for the model that does the work, or the starting level it recommends; "below" and "above" are one level lower and one level higher on that model's own scale, and the default itself where the scale ends or the next level is the model's highest setting (§1A). A level name means another depth on another model, so read the class's step on the scale of the model that runs, and never carry an old model's level over. Where the harness exposes no model or effort choice for a task, the class still sets how much context and how many tool calls the task earns.

### 1A. Mode

The class also picks the mode, where the harness offers one. Design or judgment work starts in a read-only planning mode, or with the plan written before any edit; lookup and routine edits never do. A plan file the harness writes for that mode is its own working copy; a plan that must outlive the session is recorded in `<project-root>/.apothem/plans/`. A paired mode, in which one model plans and a cheaper one carries the plan out, already splits the work when the user has it on: do not build the same split by hand. The harness's highest reasoning setting (its top effort level, or the prompt keyword or switch that turns on its longest thinking) runs only when the user asks for it, or agrees to it once §4 has no step left; it is never a standing default, because past a point more thinking costs more and finds no more. A multi-agent or workflow mode, which runs many agents on one request, fits a mission that splits into many independent parts (a wide audit, a large migration, research across many sources); it stays opt-in, so propose it with its reason and expected cost and wait for the user's yes (`rules/agent-orchestration.md` §5). A faster, costlier speed mode is used only when the user asked for speed and accepts the cost. Pick model, effort and speed when the task starts: changing one mid-task can discard the prompt cache (§6).

### 1B. Newest model

Model choice follows the newest release the harness offers. Set a tier to the harness's family alias for that tier (a name the harness resolves to its newest model of the family), never to a pinned or dated model id, unless the harness has no alias or the user pins one to reproduce a result. The tiers default to `null` because no shipped surface names a vendor model (`rules/agnostic-posture.md` §4); §1D says what runs then. When a harness lists a newer model in a tier's family than the one in use, say so once and suggest the alias. When a better model becomes available, retry the past failures that the older model's ability, not the setup, caused: take them from the open items and the run records, give each one attempt under its original check, and record the result.

### 1C. Images, documents and audio

Route input by what the model must do with it. Read text as text: a document's or page's text, a log, a table, not a screenshot of them. Send an image, a scanned page or audio only to a tier whose model accepts it (the harness's model list says which); judging fine visual detail (a chart's values, a design review, a diagram's logic) is design or judgment work, and reading a screenshot's error text is a lookup. Crop or downscale an image to the region that matters before sending it. When a detail in it decides the answer, pass the picture or page itself to the agent that judges it, never another agent's description of it. When several sources feed one answer, ask for the places where they disagree.

### 1D. From tier to model and effort

A subagent's model is the first of these that applies:

1. **The user's choice.** The model named in the conversation, or set for that agent or for all subagents in the harness's own files or settings. Where a call's model would override that setting, pass none.
2. **The profile.** The model `orchestration.routing.tiers` names for the tier; a `null` `peak` takes the `deep` entry.
3. **The harness's automatic choice**, when the user has it on. Pass no model. A paired mode (§1A) is not one.
4. **The harness's own families.** With a `null` entry: the family its delegation tool or model list offers for that tier's kind of work, when it costs less than the model in use.
5. **None.** Pass no model, so the harness's default applies, which is often the model in use.

Effort follows the same order: the level the user set for that agent, else the class's step, else none. Where a call takes no model or no effort, use an agent whose own file or setting names it, and propose one when such work repeats; with no such agent, take the next item. The managed profile block names this harness's controls, and says which of them a call takes; <https://apothem.ahmedgad.com/docs/reference/model-routing> lists them for every harness, with names to give each tier.

These limits hold in every case:

- **The user decides what costs more.** A model that costs more than the one in use runs only when the user names it, in the conversation or as a tier. An unattended run never starts one that is billed outside the user's plan unless the user allowed it for that run.
- **No agent starts on `deep` or `peak` for a lookup.** An exploration agent can inherit the model in use, so pass it a cheaper one, or use the harness's exploration agent when that runs on a cheaper model. Where neither is possible, hand over only a broad or noisy search, which keeps its output out of this conversation, and do a targeted one directly.
- **A fork runs on the conversation's model.** Start a subagent that inherits the conversation only when the task needs that context.
- **The main conversation keeps its model and effort; they are the user's to change.** When a class needs a stronger model and a tier names one, hand it the hard part, with the context that part needs. Otherwise say once what to change, and carry on.
- **Check what ran.** Where the harness shows which model served an agent, compare it with the one asked for and report a substitution.

### 2. Read the execution signal

The execution signal is what recent tool activity shows: repeated failures of the same step, a check that keeps failing, an agent result marked low confidence, or a task that turns out larger than its class. When one tool fails the `orchestration.routing.failure_streak` setting (default 3) times in a row, `hooks/execution_signals.py` says so once and names the next step of §4; null turns that advice off. A clean run on the first attempt is a signal too: a later task of the same class MAY start one step lower.

### 3. Strategy

`orchestration.routing.strategy` names how the two inputs combine:

- `task-class`: use §1 only.
- `execution`: start every task at `balanced` and adjust from §2 only.
- `composite` (the default): start from §1, then adjust from §2.

### 4. Escalation

Whichever model is running, a result below expectation is answered with more effort before a stronger model (`orchestration.routing.escalation: effort-first`, the default). The steps, one attempt each:

1. The same tier, back at its default effort when it ran below it.
2. The same tier, one level above default.
3. The next tier, at its own default effort; then step 2 on that tier.

With `tier-first`, the next tier comes before more effort. These conditions hold in both orders:

- **A tier move needs evidence.** Move up only when all three hold: the agent had the context the task needs, it clearly tried (a real attempt whose change and error are on record), and that attempt still failed.
- **`peak` comes last.** It follows only a failure on `deep` above its default effort (at the default where that step is skipped), or the hardest-work class.
- **Skip a step that cannot be taken.** Where effort cannot be set for the next attempt (this conversation's own, a harness with no such control, or a next level that is the model's highest setting), improve the brief or the context and take the next step.
- **Stop where no stronger model may run.** When the next tier is the model that just failed, or §1D does not allow it, report the attempts and their evidence, name the model that would be next, and ask.
- **Review before the third try.** After the `orchestration.fix_attempts` setting (default 2) failed attempts at one fix, however small, the review of `rules/agent-orchestration.md` §4B comes before the next step up.

The same order holds for a subagent. A failed or low-confidence result goes one step up, never again at the same level; only an outside failure (a timeout, a tool error) is repeated as it was, within `orchestration.retry_cap`. Each step up is recorded with its reason in the turn's report and serves that task only; the next task starts from its own class.

### 5. Parallel work

One thread at a lower effort often costs no more than handing its work to a cheaper model, and it keeps the context in one place: hand work down when it is routine, noisy or larger than one context, not to save on a small step. Subagents started for one task MUST NOT exceed `orchestration.max_parallel_agents` at once. `null` sets no number: start what the task needs, and get the user's yes, with the count and the expected cost, before a set so large that it is the multi-agent mode of §1A. Each subagent's tier and effort come from its own subtask's class, not from the parent's. Noisy work whose errors are easy to spot (searches, log reading, test runs) goes to the cheapest tier that does it; edits and judgment stay on the tier their class names.

### 6. Runtime token and cost

Judge cost per finished task that was accepted, retries and the user's repair time included, not per token, and never buy a saving with quality: an answer that drops a requirement, its evidence, a needed caveat or plain wording to save tokens costs more than it saves.

- **Keep the cache warm.** A harness re-sends the conversation each turn and the provider re-reads an unchanged prefix at a reduced cached rate. Changing the model, effort or speed mode, adding or removing tools or servers, or compacting mid-task can rebuild that prefix at full cost, and the cache expires after an idle gap. Settle these at the start of a task and compact at a natural break (`rules/context-management-protocol.md` §2.1); right after a compaction is the cheapest moment to change one.
- **Read once.** Do not re-read a file or re-run a search whose result is already in context; locate before reading, read the segment needed, and reuse an agent's result instead of repeating its work.
- **Mind media.** Each image or scanned page costs as much as a large block of text and stays in every later request until it is dropped; send only the ones the task needs (§1C).
- **Run cheap, re-run failures.** For work a check can grade, run the cheaper tier or effort first and re-run only the failures one step up (§4).
- **Compare neighbors.** For work that repeats, test a stronger model below its default effort against a cheaper one at its own before settling the tier: the cost can be the same and the result better.
- **Keep cheap work small.** Some models charge more per token once a request passes a size limit; narrow a sweep, or split it, before it does.
- **Size the caps.** A token or turn cap set below what the task needs ends it half done and costs a second run.
- **Measure.** `apothem routing evaluate` compares a session's routed cost and step success rate with a single-tier baseline, and with a run made on one model when one is given.

Vendor sources (read 2026-12-26), for the claude_code harness: the prompt-caching page (code.claude.com/docs/en/prompt-caching), the model-configuration page (code.claude.com/docs/en/model-config), the subagents page (code.claude.com/docs/en/sub-agents) and its vendor's cost and intelligence guide (platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence).

## Failure tells

A vendor model name in a rule, command, agent or skill. A tier pinned to a dated model id with no reason recorded. Every task run on the `deep` or `peak` tier. A costlier model started without the user's word. A search run by an agent that inherited the strongest model. An effort level carried over from another model. A screenshot sent where the text was readable. Model or effort switched mid-task with no natural break. A tier raised after one failure that had no real attempt behind it, or before effort was raised under `effort-first`. A tier chosen without a class. More subagents running at once than `orchestration.max_parallel_agents` allows.

## Bindings

- **Drives →** ● The tier, effort and mode of every task and subagent while `orchestration.blender` is on. ● The model each subagent runs on (§1D). ● The runtime token and cost practice (§6). ● The escalation order after a failed attempt. ● `rules/context-management-protocol.md` §8.4 (per-task effort calibration).
- **Driven by ←** ● The profile's `orchestration` block (`blender`, `max_parallel_agents`, `fix_attempts`, `routing.strategy`, `routing.escalation`, `routing.tiers`), shown in the managed profile block with the harness's own controls.
- **Gated by ←** ● `rules/agnostic-posture.md` §4 (an explicit in-conversation choice wins; no shipped surface names a model). ● This rule's `pathFilter` and `rules/apothem-rule-index.md`.
- **Satisfies →** ● The default-on blender behavior the profile's `orchestration.blender` setting names.
- **Established by ↑** ● The profile schema's `orchestration` block.
- **Cross-bound with ↔** ↔ `rules/agent-orchestration.md` (when to spawn agents and when to ask for a review; this rule picks each agent's tier and effort, including for the §4B review and the §5 critique workflow, which carries no tier of its own). ↔ `rules/agent-orchestration-patterns.md` (agent classes and briefs). ↔ `rules/tool-use-discipline.md` (bounded retry before escalation). ↔ `rules/context-management-protocol.md` (§2.1 cache-aware compaction timing).
