---
name: "stage-files"
description: "Work moves through stages — intent, spec, design, plan, model, build, verify, review, release, signal — and each stage writes one small file that reads the previous one, so the chain is an audit trail and can resume from files alone. A production signal starts new intent. Stages that do not fit the task are skipped with a recorded reason."
pathFilter: "**/.apothem/**, **/specs/**, **/spec/**, **/design/**, **/adr/**, **/incidents/**, **/postmortems/**, **/CHANGELOG.md"
alwaysApply: false
---

# Rule: Stage Files — Each Stage Writes the File the Next One Reads

## Purpose

Keep a piece of work moving through files rather than through conversation memory. Each stage leaves one small file; the next stage starts by reading it. The chain of files is the audit trail, survives any session ending, and lets any agent or person resume from where it stopped.

## Obligations

### 1. The stages

| Stage | Writes | Reads |
|---|---|---|
| **Intent** | The goal in the user's words, kept verbatim | — |
| **Spec** | What done means: requirements, what must stay unchanged, acceptance criteria; working assumptions listed apart | Intent |
| **Design** | The chosen approach and the options set aside, with reasons | Spec |
| **Plan** | Ordered steps, each with its check | Spec, design |
| **Model** | A small working model of the riskiest part (a prototype, mockup, simulation, worked example or pilot) and what it showed; a suite keeps it in `_outputs/model.md` | Plan, spec |
| **Build** | The change itself (code, document, study material) and its tests or checks | Plan, model |
| **Verify** | What was checked, how, and the result | Build, spec |
| **Review** | An independent reviewer's findings and the decision | Verify, build |
| **Release** | What was shipped, where, and how to undo it | Review |
| **Signal** | What happened after release (incidents, feedback, measurements) | Release |

A signal is new intent: it opens the next cycle without waiting for anyone to restart it. Signals are appended, dated, to one file, `<project-root>/.apothem/signals.md`, each with its source and whether it has been taken up. `/plan` and `/goal` read that file when they start and offer each open signal as new intent; the stage that takes one up marks it taken and names the file it opened. One signal is one line, `- [ ] <signal> — source: <where it came from> — since: <YYYY-MM-DD>`; taking it up checks the box and adds `— taken: <file>`. The session-start hook lists the open ones, at most the `context.open_items_shown` setting (default 5). An unattended run the user has opted into taking signals takes them up itself (`rules/agent-orchestration-patterns.md` §7.5.1). The stages are the same for software, research, writing, design or operations; what each file contains follows the task. A stage that does not fit the task (a design stage for a one-line fix, a model stage when nothing in the plan is uncertain) is skipped, and the skip and its reason are recorded in the next stage's file.

### 2. One small file per stage

Each stage writes one file with one job (`rules/large-files.md` §4), names the file it read, and is dated, so the chain records who decided what and when. What a stage delivers into the project is committed where the host uses version control: the change itself with its tests, decision records (an ADR), the changelog entry and the release record. The working files under `<project-root>/.apothem/` are state to resume from, not deliverables: when the user wants them committed they go in a commit of their own, without the private ones (`rules/canonical-layout.md` §8); a decision that must outlive them is promoted to a decision record. A stage never edits an earlier stage's file to change a decision; it records the change in its own file and, where approvals are involved, voids the approvals downstream of the change (`rules/propagation.md`).

### 3. Resume from files alone

Any stage can start in a fresh session with no conversation history: it reads its input files and the intent file, and nothing else is assumed. The intent file is re-read at every stage so the work keeps its original aim. Working notes that are not a stage output live in scratch files under the workspace (`rules/context-management-scratch.md`); the layout of the workspace follows `rules/canonical-layout.md`. Planning suites (`/plan`), research suites (`/research`) and goal folders (`/goal`) are this chain with their own templates; their files follow those templates, and every `/plan-*` command and `/goal` cites this rule for the stage it writes. The step trace (`rules/goal-plan-action.md` §3) sits beside the chain in `.apothem/traces/`: it shows which step ran and how it ended, while the stage files hold the work, so a resumed run trusts the files over the trace when the two differ.

### 4. Judgment stays human where it matters

Security, governance and the review of critical changes keep a human decision at the stage where the consequence is highest (`rules/human-sign-off.md`). The chain records that decision like any other stage output.

## Failure tells

A build with no spec it can be checked against. A decision that exists only in the conversation. A review written by the same agent that did the build, with no independent reviewer. A stage that silently changed an earlier stage's decision. A skipped stage with no reason recorded. A chain that cannot resume because a stage's output was never written.

## Bindings

- **Drives →** ● The stage file each step of a piece of work writes and the next one reads. ● Resumption from files alone. ● The audit trail of decisions and approvals. ● The signal file `.apothem/signals.md` that `/plan` and `/goal` read on start and `hooks/session_start_bootstrap.py` lists.
- **Satisfies →** ● The user's direction that each stage leave a file the next stage reads. ● The citations from `commands/plan.md`, every `commands/plan-*.md` and `commands/goal.md`, held by `tests/unit/test_stage_file_citations.py`.
- **Established by ↑** ● `rules/context-management.md` (the blind-execution invariant: all state lives in durable files). ● `rules/canonical-layout.md` (where workspace files live).
- **Gated by ←** ● This rule's `pathFilter` (the workspace tree, spec, design, decision-record, incident and postmortem folders, and `CHANGELOG.md`) and `rules/apothem-rule-index.md`. ● The host's version control (commits record what each stage delivered into the project).
- **Cross-bound with ↔** ↔ `rules/context-management-scratch.md` (working notes that are not stage outputs). ↔ `rules/canonical-layout.md` (the workspace layout the files live in). ↔ `rules/large-files.md` (one small file per job). ↔ `rules/propagation.md` (a changed decision voids downstream approvals). ↔ `rules/human-sign-off.md` (the human decision at the highest-consequence stage). ↔ `rules/session-closure.md` (open items carry forward in the chain). ↔ `rules/goal-plan-action.md` (the step trace kept beside the chain). ↔ `rules/agent-orchestration-patterns.md` (§7.5.1 — an opted-in unattended run takes up open signals). ↔ `rules/auto-memory.md` (memory holds what outlives the work; stage files hold the work).
