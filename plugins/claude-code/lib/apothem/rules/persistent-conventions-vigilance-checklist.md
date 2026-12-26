---
name: "persistent-conventions-vigilance-checklist"
description: "Path-filtered companion sub-rule carrying the Convention Awareness checklist (§1) and the Ecosystem Gap Detection artifact-class triggers (§4) for the parent `persistent-conventions-vigilance.md` rule; demand-loaded on touches of governed-core surfaces."
pathFilter: "**/rules/**/*.md, **/commands/**/*.md, **/skills/**/*.md, **/agents/**/*.md, **/hooks/**/*.md, **/output-styles/**/*.md"
alwaysApply: false
---

# Rule: Persistent Conventions Vigilance — Checklist (Companion Sub-Rule)

## Purpose

Carry the full Convention Awareness checklist and the full Ecosystem Gap Detection artifact-class trigger catalog that the parent rule `rules/persistent-conventions-vigilance.md` declares at its §1 and §4 anchors. This companion is path-filtered: it loads when the assistant edits any governed-core surface (rules/, skills/, commands/, agents/, hooks/, output-styles/) so the parent rule's payload stays lean while preserving full checklist fidelity at the demand-load surface. The parent remains the single home for the standing directives, Proactive Evolution, Ecosystem Coherence, Anti-Patterns, and Seriousness Scaling; this companion carries the §1 checklist and the §4 trigger catalog.

## Obligations

### 1. Convention Awareness — Full Checklist

Before any non-trivial action, verify alignment with the current harness ecosystem on each artifact class:

- **File/folder naming:** kebab-case for rules, skills, commands, plan artifacts. PascalCase or UPPER_SNAKE_CASE only where harness convention requires (e.g., `CLAUDE.md`, `SKILL.md`, `PROGRESS.md`).
- **Directory structure:** `rules/`, `commands/`, `skills/`, `.apothem/plans/`, `projects/` — each carries a defined purpose; never conflate them.
- **Skill:** one folder per skill in `skills/`; entry point is always `SKILL.md` with YAML frontmatter.
- **Rule:** flat `.md` file in `rules/`; self-contained, with the section shape its siblings use (what it enforces, when it applies, required behavior, failure tells, bindings).
- **Command:** flat `.md` file in `commands/`; each defines one slash command (`/command-name`).
- **Hook:** defined where the harness registers hooks, and runs on its events. Timeout values (seconds) bound execution — a hook that exceeds its timeout is cancelled, its output is discarded, and on most events the action it watched proceeds, so a slow guard is no guard unless the harness can block on hook failure and the hook asks for it (*example mapping:* on the claude_code harness, `onFailure: "block"`). Apothem's own timeouts are the `timeout` values in `hooks/hooks.json`; a new synchronous hook takes the value its event already uses there.
- **Agent:** prompts carry mission, deliverable, constraints, context, return contract; deployment patterns per CM-25.
- **Plan:** suites at `<project-root>/.apothem/plans/<YYYY-MM-DD>-<slug>/` with preamble, master plan, progress, notes, and a `phases/` directory of per-phase folders (each holding `PHASE.md` and `REPORT.md`).
- **Other:** the project's always-loaded agent-instruction file (`AGENTS.md`, `CLAUDE.md` or the harness's equivalent), the harness settings file (hooks, permissions, MCP), memory (per CM-26), MCP tools (`mcp__server__tool` naming), narration (GFM; no emojis unless requested).

### 2. Ecosystem Gap Detection — Artifact-Class Triggers

Beyond refining existing artifacts (parent §2 Proactive Evolution), notice when the project or the ecosystem is MISSING something that would add value. This holds for any kind of work: a lab protocol, a monthly report, a translation, a course, a codebase.

**Common trigger:** the same step, correction or lookup comes back in the session, or memory or the open-items file notes it as recurring. One occurrence is not evidence.

**Pick the smallest thing that solves it**, in this order: improve what exists; add a line to the project's instruction file; then the class below that matches.

| Class | Signal | What to propose |
| --- | --- | --- |
| **Rule** | The same correction given again | A standing instruction, scoped to the files it governs, that says when it applies and why |
| **Skill** | A repeatable technique with a clear trigger and a checkable result | A skill (`skills/dev-toolkit/SKILL.md` `--mode skills-first`) |
| **Command** | A fixed sequence the user starts by hand | A command, or a skill where the harness has no commands |
| **Agent** | A role delegated again with the same brief | A sub-agent with only the tools it needs |
| **Hook** | A mandate still missed after it was written down, that a machine can check | A hook on the matching event, advisory first |
| **Connector** | Data copied by hand from the same outside system | An existing connector from a trusted source; only without one, a new one (`agents/mcp-builder.md`) |
| **Tool** | The same calculation, conversion or check redone by hand | A small script in the project, or a program it already has |
| **Extension** | Several of these that belong together, or a published one that fits | Install or package it for the harness in use |
| **Principles file** | Product, design or security decisions explained again, or judged by guesswork | A short file for each that the project's instruction file points to, filled in with the user's own answers |
| **Run-and-check path** | No written way to start the real product and try it end to end, or the steps are worked out anew each time | One skill, script or command, whichever is native, that starts it, exercises it as its user would and shows the outcome; for non-software work, the equivalent trial of the deliverable |
| **Scheduled upkeep** | The same maintenance comes round: documents that drift from the product, unused code or files, outdated dependencies, slow checks | A scheduled job that reports or opens a proposed change, on the project's own scheduler; the user approves its schedule, access and cost. Start with one chore whose result is quick to review; a run that finds nothing says so and opens nothing |
| **Config freshness** | An instruction or settings reference that no longer holds | Update the reference |

**In a `/plan` stage that ends with this evaluation,** it is mandatory at SHARED and above, runs after a correction at PERSONAL_USE, and is optional at EXPLORING.

**Before adding a rule after a mistake,** also try it on cases that already went well. A rule that would have spoiled one is narrowed or dropped. Remove a rule whose reason no longer holds.

**Ask what was missing.** When a correction comes back, ask what the work needed to see to be right the first time. Where that is a fact, a file or an example, supply it instead of a rule.

**Hold a rule as firmly as its breach costs.** Ask first: if this goes wrong once, can it be undone?

- **No:** hold it outside the agent's judgment, by an access the agent does not have, a permission rule or hook that blocks, or a required check on the shared branch.
- **Yes, and a machine can decide it:** a test, a linter or a CI check. The text then shrinks to a pointer or goes.
- **Yes, and it takes judgment:** an instruction that says when it applies and why, or a question the reviewer answers.

A review remark that comes back in a second change moves up to a check. Loosening what decides a pass (an existing test, check settings, permissions, review instructions) needs the user's approval, because whoever edits the check can pass it. A hook sees only the calls it is registered for, and a shell command can make the same change, so a must-hold also has a check outside the session.

**A hook that keeps work going until a check passes** starts from a passing state, runs the quick part of the checks, counts its own attempts, and after a few gives up with a report. The harness's own limit does not replace that count (*example mapping:* on the claude_code harness, a `Stop` hook sends the work back with exit code 2, exit code 1 lets the turn end, and the built-in limit of eight continuations in a row starts again after every tool call).

**Use the harness's own form.** Find its format, location and creation command per `rules/host-discovery.md`. Where the harness saves skills by itself and that is on, propose no second copy. Where it lacks a class, propose the nearest one it has.

**Suggest; do not act.**

- At most one suggestion per session, at a natural close, in one or two sentences: what recurred and how often, what to add, where it goes, and what it would touch.
- Create, install, enable or change nothing before the user says yes. A hook, connector, tool or extension, and any change to permissions, is asked for each time, whatever the settings say. The `orchestration.auto_skill_building` setting covers only a skill that passed its metric.
- For a connector or extension, name its source, the access it needs and what data leaves the machine. Ask for the least access that works. Never ask for a password or key in the conversation.
- When the user declines, record it as dropped, with the reason, in `<project-root>/.apothem/open-items.md`, and do not raise it again unless the evidence changes. When the user asks for no suggestions, stop.
- In a run with no one watching, write the suggestion to the open-items file and carry on.

## Enforcement

Path-filtered (the six glob patterns in this rule's `pathFilter` field), always-on at every seriousness level when in scope. Demand-loaded companion to `rules/persistent-conventions-vigilance.md` §1 and §4. The parent rule carries the standing directive, Proactive Evolution (§2), Ecosystem Coherence (§3), Anti-Patterns, and Seriousness Scaling; this companion carries the §1 Convention Awareness checklist and the §4 Ecosystem Gap Detection trigger catalog.

## Bindings

- **Drives →** ● Every governed-core surface touch's pre-flight convention check (§1 checklist applied per artifact class). ● Every gap-detection sweep's artifact-class routing (§2 trigger catalog maps recurrence patterns to rule / skill / command / agent / hook / connector / tool / extension / config classes). ● Every suggestion of a missing artifact, on the §2 terms.
- **Satisfies →** ● CM-22 (rule-delegated companion sub-rule). ● `rules/persistent-conventions-vigilance.md` §1 + §4 anchors (the parent rule's pointers to this companion's full checklist and trigger catalog).
- **Established by ↑** ● `rules/persistent-conventions-vigilance.md` §1 + §4 (parent-rule anchors). ● CM-22.
- **Gated by ←** ● The path-filter (the six glob patterns) — this rule demand-loads only on governed-core surface touches. ● `rules/persistent-conventions-vigilance.md` baseline (parent rule's §1 + §4 anchors must be live for the companion to demand-load coherently).
- **Cross-bound with ↔** ↔ `rules/persistent-conventions-vigilance.md` (parent rule; §1 + §4 anchors bind this companion). ↔ `skills/dev-toolkit/SKILL.md` (its `skills-first` mode builds a skill §2 proposed). ↔ `rules/auto-memory.md` (memory feeds gap-detection; gap-detection writes to memory per the parent's §2 evolution cycle). ↔ `rules/operational-mandates.md` (CM-6 self-improvement triggers gap-detection routing through §2 here).
