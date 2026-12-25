---
name: "incident-runbook"
version: "0.1.0"
updated: "2026-12-23"
description: "Writes or runs an incident runbook with a rollback per action. Use for 'write a runbook'. Not post-mortems."
archetype: "runbook-template"
userInvocable: true
argument-hint: "[--system NAME]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

## Purpose

Author and execute operational runbooks for a named system or process: a software service, a data pipeline, a lab instrument run, a production line, a publishing workflow, or any operation that can fail and must be recovered. Every runbook follows the five-stage structure **Trigger · Diagnosis · Action · Verification · Rollback**, and every Action carries an explicit rollback path the person on call can execute under pressure.

The product is a document the person on call reaches for at 3 a.m. and trusts without hesitation: each step is concrete (names the exact command), ordered (the sequence is the procedure), and reversible (every Action has a tested inverse, or is named irreversible behind a confirmation gate).

## Detection Signal

Triggers when the user asks to "write a runbook", define an "on-call procedure", author "incident response steps", document a "recovery procedure", or capture the response sequence for a failing or compromised system or process. Any phrasing that asks for the ordered steps the person on call follows during an incident matches.

## Non-Goals

This skill carries a deliberately narrow surface. It is NOT:

- **Not a monitoring or alerting configurator.** The runbook names the trigger the user observes; it does not provision dashboards, alert rules, or telemetry pipelines.
- **Not an incident-management platform.** It authors the procedure document; it does not page on-call rotations, open incident channels, or track timelines in a tracker.
- **Not a post-mortem writer.** The runbook is the forward-acting recovery procedure, not the retrospective. Post-incident analysis lands in a separate document.
- **Not a remediation auto-runner.** When executing a runbook, the skill performs each Action against live infrastructure only after the user confirms via the structured-inquiry channel; it never batch-executes destructive steps unattended.
- **When not to use.** Not for post-mortems.

## Workflow — Authoring

1. **Discover the system.** Read the project's own files per `rules/host-discovery.md` to identify the named system or process (from `--system NAME` or inquiry), its deployment topology, health-check endpoints, log locations, and existing runbook conventions. Record each discovery with provenance.
2. **Author the Trigger stage.** State the observable condition that opens the incident — the alert name, the error-rate threshold, the failed health check, the security signal. The Trigger is a falsifiable observation, never a feeling.
3. **Author the Diagnosis stage.** Enumerate the ordered diagnostic steps that localize the root cause: the log queries to run, the metrics to read, the dependency checks to perform. Each step names the command and the expected signal that confirms or rules out a cause. State when to stop diagnosing and escalate, and to whom. For a security incident, add a step that saves logs, memory and other volatile evidence before any Action that would destroy it.
4. **Author the Action stage.** Enumerate the ordered remediation steps. Each Action step names the exact command or operation, the expected post-condition, and a one-line precondition that must hold before it runs.
5. **Author the Rollback stage — paired to every Action.** For each Action step, author the inverse operation that returns the system to its pre-Action state. An Action whose rollback cannot be executed because the operation is irreversible is named explicitly as irreversible, and that Action carries a `no-default: user decision required` confirmation gate per `rules/interactive-questions.md` §6. **Action–Rollback parity is the central invariant: no Action ships without a paired Rollback or an explicit irreversibility declaration.**
6. **Author the Verification stage.** State the ordered checks that confirm recovery: the health endpoint returns healthy, the error rate falls below threshold, the security signal clears. Each check names the command and the pass condition.
7. **Gate each Action by whether it can be undone.** An Action with a tested Rollback may run after one confirmation; an Action that cannot be undone, or whose Rollback is untested, needs its own explicit confirmation and a recorded reason every time it runs.
8. **Emit the runbook file.** Write the runbook where the project keeps its runbooks, following the project's own conventions per `rules/host-discovery.md`, and confirm every Action step has a paired Rollback step (or a declared irreversibility gate) before the file is considered complete.

## Workflow — Execution

When the user asks to run an authored runbook, advance **Diagnosis → Action → Verification** in order:

- Run the Diagnosis steps and report which causes are confirmed or ruled out.
- For each Action step, confirm via the structured-inquiry channel before executing against live infrastructure; never batch live Actions.
- STOP at the first Verification failure and surface the paired Rollback path for the failed Action — do not advance past a failed verification.
- Record the run as a signal per `rules/stage-files.md` §1: append one dated entry to `<project-root>/.apothem/signals.md`, which can be committed (a weakness not yet fixed and disclosed goes in `.apothem/private/`, and the entry says only that a private note exists), with the trigger, causes confirmed, actions taken, verification results, its source (this runbook) and its state, `open`. `/plan` and `/goal` offer open entries as new work; the one that takes it up marks it `taken` and names the file it opened.
- After recovery, turn the incident into a check that would have caught it: a new eval case, test, or monitoring condition the project's check suite runs, so the same failure cannot return unnoticed. Propose it to the user with where it goes.

## Return Contract

Maximum response: the `agents.return_contract_tokens` setting for `incident-runbook` (default 800) for authoring; unlimited when executing a runbook against live infrastructure. Structure:

- **Summary** — one sentence naming the system and the runbook's incident scope.
- **Stages emitted** — the Trigger / Diagnosis / Action / Verification / Rollback sections with their step counts.
- **Action–Rollback parity** — confirmation that every Action step carries a paired Rollback step, with any irreversible Actions named.
- **Surfaced gaps** — discovery gaps, missing endpoints, or unverifiable rollback paths (empty when none).
- **File path** — where the runbook was written.
- **New check** — after an executed incident, the proposed eval case, test, or monitoring condition.

## Foundational Stanzas

### Refusal & Escalation

REFUSE any request that asks the skill to act outside its mission — provisioning monitoring, paging rotations, writing post-mortems, or batch-executing destructive remediation unattended. Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. When an Action step has no executable Rollback and the user has not confirmed the irreversibility gate, STOP — do not emit a runbook with an unguarded irreversible Action.

### Output Surface

The skill emits one runbook document per invocation where the project keeps its runbooks, discovered per `rules/host-discovery.md`. Planning artifacts go to `<project-root>/.apothem/plans/{suite}/`; NEVER write a plan-suite artifact to any global-ecosystem location. Runbook prose carries natural domain language per `rules/operational-mandates.md` "Coherent Product", with no plan-internal references.

### New Files

A new file follows the project's own conventions, found per `rules/host-discovery.md`; the skill runs the project's own tools, never Apothem's.

### Structured Inquiry on Ambiguity

When the skill reaches a decision in any of the seven authoritative-data categories per `rules/host-discovery.md` and the host is silent — the system name, the deployment or run target, the health endpoint, the log location, the rollback mechanism — it asks through the structured-inquiry channel with a rationale, a recommendation, and a default pointer per `rules/interactive-questions.md` §3. NEVER invent authoritative data. Every Action step that deletes, restarts, scales down, or revokes against live infrastructure routes through the per-file destructive-op floor per `rules/interactive-questions.md` §6 — one invocation per operation, every option's `default-pointer:` carrying the verbatim `no-default: user decision required` marker.

## Recommended Next Step

**Invoke the `incident-runbook` skill via the Skill tool** with `--system NAME` to author the runbook for a named system or process, then execute its Verification stage against a test or staging setup to confirm every step is orderable before the runbook reaches on-call.

## Bindings

- **Drives →** ● Every authored runbook's Trigger / Diagnosis / Action / Verification / Rollback structure. ● The Action–Rollback parity invariant at every emitted runbook. ● Every live-infrastructure Action step's destructive-op confirmation gate.
- **Satisfies →** ● The need for tested, reversible operational procedures for any system or process. ● `skills/README.md` registry row "incident-runbook" (skills/ class).
- **Established by ↑** ● `CLAUDE.md` Source Layout (skills/ folder-with-`SKILL.md` class). ● `CLAUDE.md` Ambiguity Handling (structured inquiry over fabrication).
- **Gated by ←** ● The harness's Write / Edit / Bash tool surface. ● The host's discovered runbook conventions per `rules/host-discovery.md`.
- **Cross-bound with ↔** ↔ `rules/interactive-questions.md` (structured-inquiry channel; per-file destructive-op floor for live Actions). ↔ `rules/host-discovery.md` (system discovery). ↔ `skills/eval-harness/SKILL.md` (fixed incidents become new cases). ↔ `skills/dev-toolkit/SKILL.md` (root-cause diagnosis).
