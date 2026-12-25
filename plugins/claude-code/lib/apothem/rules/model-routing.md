---
name: "model-routing"
description: "Per-task model tier, effort and mode while the profile's orchestration.blender setting is on: classify the task, map it to the fast, balanced or deep tier, an effort level and a mode, follow the newest model, route images and documents, adjust from the execution signal, raise effort before moving up a tier, and keep runtime token cost down without lowering quality."
pathFilter: "**/agents/**/*.md, **/skills/**/SKILL.md, **/rules/model-routing*.md, **/rules/agent-orchestration*.md"
alwaysApply: false
---

<!-- Loading: on demand, by design, although the blender is on by default. The always-on rule index points here for any choice of model tier or effort, agnostic-posture §4 cites this rule, and the managed profile block shows the blender setting and routing values in force; the pathFilter loads it with agent, skill and workflow files. Always-on would add this whole body to every session. -->

# Rule: Model Routing — Tier and Effort per Task

## Purpose

Spend the cheapest model and the least effort that finish a task well, in the main conversation as much as in subagents. This rule applies while the profile's `orchestration.blender` setting is on (the default). It names three generic tiers and never a vendor model: `fast`, `balanced` and `deep`, cheapest first. A tier resolves to a model only through the profile's `orchestration.routing.tiers`; a `null` tier leaves the harness's own choice in place. An explicit in-conversation choice of model or effort always wins, per `rules/agnostic-posture.md` §4.

## Obligations

### 1. Classify the task

Before running a task, or handing it to a subagent, the agent MUST place it in one class and start from that class's tier and effort.

| Class | Examples | Tier | Effort |
| ----- | -------- | ---- | ------ |
| Lookup | Find a file, symbol or fact, read a value, trace an import, sort or extract at volume | `fast` | low |
| Routine edit | One-file change, boilerplate, a test for a known behavior, a short reply or note | `balanced` | low |
| Multi-file change | A change that crosses modules, a refactor, a migration, a long document | `balanced` | medium to high |
| Research and synthesis | Gather and weigh sources, compare options, write a cited answer | `balanced` (`deep` when the sources conflict) | medium to high |
| Design or judgment | Architecture, security, a race or state-machine bug, planning, setting a goal, judging work, a choice that is costly to reverse | `deep` | high |
| Verification | Re-run checks, compare output to a contract, review a diff | `balanced` (`fast` for a mechanical check) | low to medium |

Map effort onto the harness's own effort scale. Where the harness exposes no model or effort choice for a task, the class still sets how much context and how many tool calls the task earns. Pass the tier's model on every delegation where the harness accepts one and the tier names one; a `null` tier passes no model, so the harness's own choice, and any model the user set for that agent, stands; an exploration agent never inherits the `deep` tier for routine discovery. When the user has the harness's own automatic model choice on, leave the model to it; the class then sets effort, context and tool calls only.

### 1A. Mode

The class also picks the mode, where the harness offers one. Design or judgment work starts in a read-only planning mode, or with the plan written before any edit; lookup and routine edits never do. A plan file the harness writes for that mode is its own working copy; a plan that must outlive the session is recorded in `<project-root>/.apothem/plans/`. Deeper thinking (the harness's thinking or reasoning switch, or the effort level that drives it) goes with high effort, and a lower setting with low effort. The harness's highest reasoning setting (its top effort level, or the prompt keyword or switch that turns on its longest thinking) is for design or judgment work that failed at high effort, or whose error would be costly to undo; it is never a standing default. A multi-agent or workflow mode, which runs many agents on one request, fits a mission that splits into many independent parts (a wide audit, a large migration, research across many sources); it stays opt-in, so propose it with its reason and expected cost and wait for the user's yes (`rules/agent-orchestration.md` §5). A faster, costlier speed mode is used only when the user asked for speed and accepts the cost. Pick model, effort and speed when the task starts: changing one mid-task can discard the prompt cache (§6). What each harness calls these controls is listed on the model-routing docs page (`site/content/docs/reference/model-routing.mdx`).

### 1B. Newest model

Model choice follows the newest release the harness offers. Set a tier to the harness's family alias for that tier (a name the harness resolves to its newest model of the family), never to a pinned or dated model id, unless the user pins one to reproduce a result. The tiers default to `null` because no shipped surface names a vendor model (`rules/agnostic-posture.md` §4) and the harness's own default already tracks its vendor's current recommendation. When a harness lists a newer model in a tier's family than the one in use, say so once and suggest the alias. When a better model becomes available, retry the past failures that the older model's ability, not the setup, caused: take them from the open items and the run records, give each one attempt under its original check, and record the result.

### 1C. Images, documents and audio

Route input by what the model must do with it. Read text as text: a document's or page's text, a log, a table, not a screenshot of them. Send an image, a scanned page or audio only to a tier whose model accepts it (the harness's model list says which); judging fine visual detail (a chart's values, a design review, a diagram's logic) is design or judgment work, and reading a screenshot's error text is a lookup. Crop or downscale an image to the region that matters before sending it. When a detail in it decides the answer, pass the picture or page itself to the agent that judges it, never another agent's description of it. When several sources feed one answer, ask for the places where they disagree.

### 2. Read the execution signal

The execution signal is what recent tool activity shows: repeated failures of the same step, a check that keeps failing, an agent result marked low confidence, or a task that turns out larger than its class. When one tool fails the `orchestration.routing.failure_streak` setting (default 3) times in a row, `hooks/execution_signals.py` says so once and names the next step of §4; null turns that advice off. A clean run on the first attempt is a signal too: a later task of the same class MAY start one step lower.

### 3. Strategy

`orchestration.routing.strategy` names how the two inputs combine:

- `task-class`: use §1 only.
- `execution`: start every task at `balanced` and adjust from §2 only.
- `composite` (the default): start from §1, then adjust from §2.

### 4. Escalation

Whichever model is running, a result below expectation is answered with more effort before a stronger model. With `orchestration.routing.escalation: effort-first` (the default), a failing task MUST first be retried at the next effort level on the same tier. The agent MUST move up a tier only when all three hold: the agent had the context the task needs, it clearly tried (a real attempt whose change and error are on record), and that attempt still failed. With `tier-first`, the order of the two steps is swapped; the three conditions still gate the tier move. Each step up is recorded with its reason in the turn's report. The same order holds for a subagent's failed or low-confidence result: it is retried one step up, never again at the same level.

### 5. Parallel work

Subagents started for one task MUST NOT exceed `orchestration.max_parallel_agents` at once; `null` means as many as the task needs. Each subagent's tier and effort come from its own subtask's class, not from the parent's. Noisy work whose errors are easy to spot (searches, log reading, test runs) goes to the cheapest tier that does it; edits and judgment stay on the tier their class names.

### 6. Runtime token and cost

Judge cost per finished task, not per token, and never buy a saving with quality: an answer that drops a requirement, its evidence, a needed caveat or plain wording to save tokens costs more than it saves.

- **Keep the cache warm.** A harness re-sends the conversation each turn and the provider re-reads an unchanged prefix at a reduced cached rate. Changing the model, effort or speed mode, adding or removing tools or servers, or compacting mid-task can rebuild that prefix at full cost, and the cache expires after an idle gap. Settle these at the start of a task and compact at a natural break (`rules/context-management-protocol.md` §2.1).
- **Read once.** Do not re-read a file or re-run a search whose result is already in context; locate before reading, read the segment needed, and reuse an agent's result instead of repeating its work.
- **Mind media.** Each image or scanned page costs as much as a large block of text and stays in every later request until it is dropped; send only the ones the task needs (§1C).
- **Run cheap, re-run failures.** For work a check can grade, run the cheaper tier or effort first and re-run only the failures one step up (§4).
- **Measure.** `apothem routing evaluate` compares a session's routed cost and step success rate with a single-tier baseline, and with a run made on one model when one is given.

Vendor sources (read 2026-12-21), for the claude_code harness: the prompt-caching page (code.claude.com/docs/en/prompt-caching), the costs page (code.claude.com/docs/en/costs) and its vendor's models overview (platform.claude.com/docs/en/about-claude/models/overview).

## Failure tells

A vendor model name in a rule, command, agent or skill. A tier pinned to a dated model id with no reason recorded. Every task run on the `deep` tier. A screenshot sent where the text was readable. Model or effort switched mid-task with no natural break. A tier raised after one failure that had no real attempt behind it, or before effort was raised under `effort-first`. A tier chosen without a class. More subagents running at once than `orchestration.max_parallel_agents` allows.

## Bindings

- **Drives →** ● The tier, effort and mode of every task and subagent while `orchestration.blender` is on. ● The runtime token and cost practice (§6). ● The escalation order after a failed attempt. ● `rules/context-management-protocol.md` §8.4 (per-task effort calibration).
- **Driven by ←** ● The profile's `orchestration` block (`blender`, `max_parallel_agents`, `routing.strategy`, `routing.escalation`, `routing.tiers`), shown in the managed profile block.
- **Gated by ←** ● `rules/agnostic-posture.md` §4 (an explicit in-conversation choice wins; no shipped surface names a model). ● This rule's `pathFilter` and `rules/apothem-rule-index.md`.
- **Satisfies →** ● The default-on blender behavior the profile's `orchestration.blender` setting names.
- **Established by ↑** ● The profile schema's `orchestration` block.
- **Cross-bound with ↔** ↔ `rules/agent-orchestration.md` (when to spawn agents; this rule picks each agent's tier and effort, including for the §5 critique workflow, which carries no tier of its own). ↔ `rules/agent-orchestration-patterns.md` (its lightweight, balanced and deep-reasoning tiers are this rule's `fast`, `balanced` and `deep`). ↔ `rules/tool-use-discipline.md` (bounded retry before escalation). ↔ `rules/context-management-protocol.md` (§2.1 cache-aware compaction timing).
