---
name: "session-closure-scaling"
description: "Path-filtered companion sub-rule to session-closure.md — carries the universality-and-scaling clause (the close binds every session; depth scales to session weight), the single-close no-repetition discipline (emit once, report only the delta on re-engagement), the plan-touching residual detail (plan open items zeroed or explained-or-waived on every plan-touching close), and the clause for outputs whose contract fixes their last element. Demand-loaded on plan-suite / context-management / recommend-next-step touches."
pathFilter: "**/.apothem/plans/**, **/context-management*.md, **/recommend-next-step.md, **/session-closure.md"
alwaysApply: false
---

# Rule: Session Closure — Scaling & Single Close (Companion Sub-Rule)

## Purpose

Carry the operational depth of the session-closure discipline the parent rule `rules/session-closure.md` anchors. Path-filtered: loads when the assistant works a plan suite, the context-management externalization surface, the recommend-next-step artifact, or the parent rule itself. The parent retains the always-on directive core (the three closure elements — Recommended Next Step, done/deferred ledger, verification attestation); this companion carries the universality-and-scaling clause (§1), the single-close no-repetition discipline (§2), the carry-forward, unreviewed-label and plan-touching residual detail (§3), and the clause for outputs with a fixed last element (§4).

## Obligations

### 1. Universality and Scaling

The close binds **every** session, not only plan-suite work. The phase-exit and Stop-hook externalization at `rules/context-management.md` §2 / §3 is the plan-suite materialization; the parent rule extends it to ad-hoc sessions the hook does not reach. Closure **depth** scales to session weight — a trivial exchange emits one line per element, a multi-step mission a full ledger and multi-gate attestation. Depth flexes; **presence does not**. A session emitting zero elements has not closed — it has trailed off.

The scaling clause is what keeps the discipline proportionate: it forbids both the under-close (a heavyweight mission trailing off with no ledger) and the over-close (a one-line exchange dragged through a multi-gate attestation apparatus). The depth dial is set by the session's weight, never picked to minimize effort.

### 2. Single Close — No Repetition

The three elements are emitted **once**, as one close — never duplicated in the turn, never re-printed unchanged across turns; on a Stop / goal / loop re-engagement, report only the **delta**. Element (a) IS the terminal `## Recommended Next Step` block, not a second copy; the Stop-hook externalization is file-side, not re-narrated.

A re-engagement that re-prints the prior close verbatim is a repetition failure: the user reads the same three elements twice and cannot tell what changed. The delta-only rule preserves signal — each successive close reports only what moved since the last one, so the closing surface stays a live ledger rather than a growing transcript.

### 3. Carry-Forward and Plan-Touching Residual Detail (Parent §1(b) Detail)

**Every open item carries forward.** Each open item — a deferral, a known defect, an unanswered question, a follow-up noticed in passing, not only a plan task — is written to the progress file (the plan's `PROGRESS.md`, or `<project-root>/.apothem/open-items.md` when there is no plan; line format in `rules/canonical-layout.md` §8) and stays there until it is done or dropped. A dropped item states why it was dropped (out of scope, superseded, declined by the user). A close lists what it carried forward and where.

**Every requested item is accounted for.** Before closing, list the items the request carried — each separate ask, constraint, named file, number and stated preference, including those buried mid-sentence — and mark each done (with its evidence), deferred (with its tracking location) or declined (with the reason). The list scales with the request: a one-line ask needs one line; a multi-part request or spec needs a numbered list whose count matches the items in the request. An item the close does not mention counts as dropped, which is non-conformant.

**Work nobody watched opens with what needs a person.** After an unattended run or a large change-set, the close answers five questions before its item list: which change is hardest to undo; what was run for each change, and its result; what was never checked, and why; which decisions were made without asking, and what each costs if it is wrong; and which one check is worth repeating by hand. The pull request for such work answers them too, inside the host's own template.

**Unreviewed work is labelled.** A run whose result no independent reviewer checked — no second agent, no human, no external gate beyond the author's own checks — labels its result UNREVIEWED in the close, so nobody downstream mistakes self-checked work for reviewed work.

When the session touched a plan, the done/deferred ledger's completed-and-deferred account carries a further condition: plan open items MUST be zero or each residual explained-or-waived per `rules/planning-techniques.md` §9. This condition binds **every** plan-touching close, not only a `/plan-audit` run: a session that edits a plan phase, ticks off a task, or leaves a plan artifact mid-transition does the accounting inline in its close and never defers it to a later audit.

### 4. Outputs With a Fixed Last Element

Some skills the user runs by name return a document whose contract fixes its last element: a referee report that ends on its verdict, a slide chunk that ends on its continue prompt, a prompt artifact that ends on its input block. While such a skill's reply is the deliverable, that contract holds: nothing is added after the last element, no closing block is printed inside the document, and what the skill owes the reader about gaps goes in the place its contract gives them. The three closure elements belong to the session, not to that document, so they appear when the session itself closes: on the turn the user ends the work, or on a turn that does other work beside the skill's output. An open item noticed on the way is still written to its tracking file under §3.

This clause moves the close and never removes it, and it covers only a skill whose own contract names the last element.

## Enforcement

Path-filtered (the four glob patterns in this rule's `pathFilter` field — `**/.apothem/plans/**`, `**/context-management*.md`, `**/recommend-next-step.md`, `**/session-closure.md`), demand-loaded companion to `rules/session-closure.md`. The parent carries the always-on directive core (the three closure elements); this companion carries the universality-and-scaling clause (§1), the single-close no-repetition discipline (§2), the carry-forward, unreviewed-label and plan-touching residual detail (§3), and the clause for outputs with a fixed last element (§4). Together the parent and companion constitute the specification for the session-closure discipline.

## Bindings

- **Drives →** Every session's depth-calibrated close (the scaling dial set by session weight). Every re-engagement's delta-only report (no verbatim re-print of a prior close). The plan-suite phase-exit externalization's extension to ad-hoc sessions. Every plan-touching close's zero-open-or-explained-or-waived accounting (the §3 residual condition applied inline at the session-close scale). Every reply of a skill whose contract fixes its last element (§4).
- **Satisfies →** `rules/session-closure.md` §1(b) + §2 + §3 anchors (the parent rule's pointers to this companion's plan-touching residual detail, universality-and-scaling clause, and no-repetition discipline). The airtight-session-close end state at the correct depth for the session's weight.
- **Established by ↑** `rules/session-closure.md` (parent-rule anchor). `rules/context-management-protocol.md` §1.5 (the phase-exit externalization this companion's §1 generalizes to ad-hoc sessions). `rules/planning-techniques.md` §9 (the plan-open-items explain-or-waive obligation this companion's §3 applies at the session-close scale).
- **Gated by ←** The path-filter (the four glob patterns) — this rule demand-loads only on plan-suite / context-management / recommend-next-step / parent-rule touches. `rules/session-closure.md` always-on baseline (parent rule must be live for the anchors to surface).
- **Cross-bound with ↔** `rules/session-closure.md` (parent rule; §1(b) / §2 / §3 anchors bind this companion — the sole self-reciprocal edge; the parent cites this companion back under its own `↔` line). `rules/planning-techniques.md` (§9 — the plan-open-items explain-or-waive obligation the §3 plan-touching residual detail applies at the session-close scale; the parent binds it under its own `↔` line as the source of element (b)'s plan-touching condition). The context-management materialization (↑ above) and the recommend-next-step forward-move element (→ above) are directional, not self-reciprocal, so they sit in those buckets rather than here.
