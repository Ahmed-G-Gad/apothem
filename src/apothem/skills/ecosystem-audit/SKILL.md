---
name: "ecosystem-audit"
version: "0.2.0"
updated: "2026-12-26"
description: "Audits your agent setup: stale, conflicting or dangling rules, unused tools. Use for 'audit my agent config'."
archetype: "audit-template"
userInvocable: true
argument-hint: "[--mode config|apothem] [--focus area] [--fix]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, Agent, TodoWrite, TaskCreate, TaskGet, TaskList, TaskUpdate"
---

## Purpose

Audit the user's own agent setup: the instruction files, rules, skills, commands, sub-agents, hooks, tool and server configuration, and memory files that shape how AI coding tools behave in this project and in the user's account. The audit is blind: every sweep reads the files as they are on disk now, never a previous sweep's conclusions, so gaps an earlier pass talked itself past show up fresh. Findings are classified, and only mechanical defects are applied under `--fix`.

The default mode is `config`. The `apothem` mode audits an Apothem source checkout itself and is for Apothem's own maintainers.

## Detection Signal

The user asks to audit, clean up, or check their agent setup: "check my instruction files for conflicts", "which of my rules are stale", "audit my agent config", "why does the assistant keep ignoring this rule", "find unused tools in my setup", or names an instruction or settings file and asks whether it still holds together.

**Falsifiable counter-signal.** A review of the project's source code, documentation, security, or dependencies is NOT a match; a sweep across every review area is `/audit`, and the per-area reviews are their own commands. A question about what configuration drift means is answered directly.

## Non-Goals

- **Not a fix tool beyond the FIX class.** Only mechanically checkable defects (a false claim, a broken reference, a missing file, invalid frontmatter) are applied under `--fix`. ENHANCE, CONSIDER, and DEFER findings are never applied automatically; each goes to the user through the structured-inquiry channel.
- **Not a reorganizer.** Renames, moves, and restructures are reported, not done.
- **Not a content generator.** A missing rule or skill is reported as DEFER; writing it is a separate piece of work.
- **Not a secret scanner.** A credential found in a config file is flagged for the user and routed to `/secret-rotation`; full secret scanning is the project's own scanner's job.
- **Not a test runner.** The audit reads files; it runs no build, test, or lint.
- **When not to use.** Checking only a few changed files belongs to the convention-auditor agent.

## Modes

| Mode | Scope | Where it applies |
|------|-------|------------------|
| `config` (default) | The agent setup of this project and the user's account, for every AI tool present | Any project |
| `apothem` | Apothem's own source tree: registries, counts, cross-references, frontmatter, hooks, and memory, per [`references/procedure.md`](references/procedure.md) | Only an Apothem source checkout; elsewhere the mode stops and says why |

## Procedure: `config` mode

1. **Inventory.** Discover, per `rules/host-discovery.md`, which AI tools the project and account use and where each keeps its instruction files, rules, skills, commands, sub-agents, hooks, tool and server configuration, and memory. Record each path with the evidence that located it; assume no tool and no path.
2. **Sweep** each finding class below. With the Agent tool available, run the structure and memory sweeps through the `convention-auditor` and `memory-auditor` sub-agents, one per sweep, and use their reports; when the Agent tool or a sub-agent is unavailable, run the sweep inline and say so in the report.
3. **Classify** each finding as FIX, ENHANCE, CONSIDER, or DEFER (definitions in [`references/procedure.md`](references/procedure.md) "Improvement Classification").
4. **Report**, then **apply FIX findings** under `--fix` only.

| Finding class | What it means |
|---------------|---------------|
| Stale | A rule names a file, command, tool, version, or person that no longer exists or no longer holds |
| Contradictory | Two instructions, in one file or across tools, require incompatible behaviour |
| Duplicated | The same instruction appears in several places, or repeats a tool's own built-in behaviour, or what the project's files already show (a folder tour, a dependency list) |
| Dangling | A reference to a rule, skill, agent, or path that does not resolve |
| Unused tool | A configured tool, server, or permission that nothing in the setup or recent work uses |
| Preference-only hook | A hook that enforces a matter of taste rather than a check that prevents a defect; it may belong in instruction text instead |
| Unenforced must-hold | A rule whose breach cannot be undone, or that was broken after it was written down, held by text alone; propose the firmest form the harness has, on the terms of `rules/persistent-conventions-vigilance-checklist.md` §2 |
| Rule without a reason | An `always` or `never` that does not say when it applies and why, or that leans on capitals for weight; propose the missing reason, and ask the user whether a rule nobody can explain still holds |
| Outgrown workaround | An instruction written for what an earlier model did badly; propose the test in `skills/prompt-engineering/SKILL.md` "When the model changes", which never removes a safety, privacy or governance rule |
| Repeated correction | A correction the user has had to give twice (in memory files, notes, or the request itself); propose a permanent rule so it does not need a third time |
| Missing helper | A step done by hand again and again, or an outside system whose data is copied in by hand, that a rule, skill, hook, connector, tool or extension would cover; classify it CONSIDER and propose it on the terms of `rules/persistent-conventions-vigilance-checklist.md` §2 |
| Bloat | An always-loaded file so long that its rules compete for attention; propose moving detail to files read on demand |

## Procedure: `apothem` mode

The fixed five-phase procedure (Inventory, Cross-Reference Audit, Synthesis, Report, Apply under `--fix`), the failure-recovery table, the cadence guidance, and the harness-component alignment checks are in [`references/procedure.md`](references/procedure.md). The structure and memory sweeps go to the `convention-auditor` and `memory-auditor` sub-agents by default, as in `config` mode.

## Arguments

- `--mode config|apothem` — what to audit (default `config`).
- `--focus [area]` — narrow the sweep: `instructions`, `rules`, `skills`, `commands`, `agents`, `hooks`, `tools`, or `memory`.
- `--fix` — apply FIX-class findings (default: report only).

## Audit-Fortress Phase Skeleton

The decision-tree skeleton shared by the review commands (`/code-audit`, `/security-audit`, `/architecture-review`, `/ux-review`, `/a11y-audit`, `/docs-review`, `/dependency-audit`, `/supply-chain-audit`, `/threat-model-audit`) is the flowchart plus per-command parameter table at [`references/audit-fortress.md`](references/audit-fortress.md). Each command's `## Decision Tree` section cites that skeleton and supplies its row (`tools-probed`, `borderline-classes`, `focus-semantics`, `pipeline-tail-handoff`). The reference loads only when a command resolves it.

## Foundational Stanzas

### Refusal & Escalation

REFUSE work outside the audit: restructuring, writing new rules or skills, full secret scanning, running builds or tests, and applying ENHANCE, CONSIDER, or DEFER findings automatically. Name what was refused and the boundary crossed, then offer a way forward through the structured-inquiry channel per `rules/interactive-questions.md`. With `--fix` set and no FIX findings, report the empty set instead of a no-op. When two sweeps contradict each other on the same item, report both with their evidence; never pick one silently. REFUSE `apothem` mode outside an Apothem source checkout.

### Output Surface

The report prints in the conversation; when `/plan-execute` dispatches the audit, it lands in the phase folder as `AUDIT.md`. Under `--fix`, edits land in the audited files in place. Working state (intermediate lists, scratch tables) stays in the `_inputs/` folder of the suite in use or, with none, of the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/`. In a git project, first run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8 and tell the user. Never write into another project's `.apothem/plans/`.

### New Files

A new file follows the project's own conventions, found per `rules/host-discovery.md`; the skill runs the project's own tools, never Apothem's.

### Structured Inquiry on Ambiguity

A decision in any of the authoritative-data categories of `rules/authority-inquiry.md` (identity, scope, preference, security, public naming, infrastructure, version pins) that the files leave open goes to the structured-inquiry channel with a rationale, a recommendation, and a default pointer per `rules/interactive-questions.md` §3. Every ENHANCE or CONSIDER finding is put to the user the same way.

**Per-file destructive-change floor.** Every delete, rename, move, or overwrite the audit performs under `--fix` is confirmed per file through the structured-inquiry channel per `rules/interactive-questions.md` §6: one question per file, never batched, each option's default pointer carrying `no-default: user decision required`, using the Delete, Rename, and Move option sets at `rules/interactive-questions-canonical-shapes.md` §5.4 to §5.6. In-place edits with no path change follow the normal FIX flow.

## Return Contract

A markdown report within the `agents.return_contract_tokens.ecosystem-audit` setting (default 2,000 tokens) without `--fix`, unbounded with it.

**Required fields.** The mode and the inventory with its evidence; pass or fail per check with evidence; each finding with its class and its FIX, ENHANCE, CONSIDER, or DEFER label; under `--fix`, a confirmation per edit. A check without locatable evidence becomes a watch item, never a claim.

**Failure behavior.** A sweep that fails or covers only part of its scope is recorded as a coverage gap; the dimension is never dropped silently.

## Recommended Next Step

**Re-run with `--fix`** to apply the FIX findings the report lists, then answer the ENHANCE, CONSIDER, and DEFER questions one by one.

## Bindings

- **Drives →** ● Every audit of a user's agent setup, and every `apothem`-mode audit of an Apothem checkout. ● Every `--fix` run's confirmed edits. ● Every `/plan-execute` discovery pass that uses the audit.
- **Satisfies →** ● `skills/README.md` registry row "ecosystem-audit". ● `rules/persistent-conventions-vigilance.md` §3 (the coherence check across the setup).
- **Established by ↑** ● `CLAUDE.md` Source Layout (skills/ folder-with-`SKILL.md` class). ● `rules/host-discovery.md` (the setup is discovered, not assumed).
- **Gated by ←** ● The harness's Skill tool and the user's explicit invocation. ● Per-file confirmation for any destructive change under `--fix`.
- **Cross-bound with ↔** ↔ `skills/ecosystem-audit/references/procedure.md` (classification, the `apothem`-mode procedure, recovery, cadence). ↔ `skills/ecosystem-audit/references/audit-fortress.md` (the review commands' shared skeleton). ↔ `rules/persistent-conventions-vigilance.md` (the coherence rule this audit checks). ↔ `scripts/dev/validate_ecosystem.py` (the checks `apothem` mode cross-references). ↔ `agents/convention-auditor.md` + `agents/memory-auditor.md` (the sub-agents for the structure and memory sweeps). ↔ `commands/audit.md` (the sweep across every review area of a project). ↔ `commands/code-audit.md` + `commands/security-audit.md` + `commands/architecture-review.md` + `commands/ux-review.md` + `commands/a11y-audit.md` + `commands/docs-review.md` + `commands/dependency-audit.md` + `commands/supply-chain-audit.md` + `commands/threat-model-audit.md` (the review commands whose Decision Tree sections cite the shared skeleton).
