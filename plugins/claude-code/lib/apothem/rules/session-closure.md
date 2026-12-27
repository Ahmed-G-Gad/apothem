---
name: "session-closure"
description: "Every session — ad-hoc conversational sessions included, not only plan phases — ends with a formal, verifiable close: a terminal Recommended Next Step, a done/deferred ledger, and a verification attestation. A session that trails off mid-thread, claims done without a checked outcome, or buries deferred work silently is a structural failure. Harness-agnostic; the close is rules text every harness honors."
pathFilter: ""
alwaysApply: true
---

# Rule: Session Closure — Every Session Ends With a Formal, Verifiable Close

## Purpose

A session is finished not when the last edit lands but when it is **closed**. Every session — an ad-hoc exchange as much as a plan phase or multi-step mission — MUST end with a formal, verifiable close. The user never inherits a trailing-off thread, an unstated "done", or silently dropped work.

## Obligations

### 1. The Three Closure Elements

Every closing turn MUST carry all three, in order:

- **(a) Recommended Next Step.** A terminal, imperative-verb-led, identifier-referenced forward move per `rules/recommend-next-step.md` — the single best action for the session's end state, never a hedge, a question, or a silent stop. On commands / skills / phase artifacts this is the standard `## Recommended Next Step` block; in conversational prose, one definitive named action.
- **(b) Done / Deferred ledger.** A two-column account: what was **completed** and what was **deferred** — each deferral naming a tracking location per the `[Deferral — …]` marker at `rules/disclosure-ledger.md`. It covers every item the request named — each ask, constraint and detail — as done, deferred or declined, scaled to the request: one line for a short ask, a numbered item list for a long one. Touched-but-unfinished adjacent work is deferred-with-tracking, never elided. Silent over-completion ("said done, left a gap") and silent over-reach are both non-conformant. Every open item carries forward in the plan's `PROGRESS.md`, or `.apothem/open-items.md` without a plan, until none remain, and a plan's open items are zero or each explained-or-waived.
- **(c) Verification attestation.** A statement of **what machine-checkable condition was checked and its outcome** — a gate, test, build, or read a third party reproduces, with pass / fail / n-a-with-reason. Self-assessment ("looks correct") is not a verdict; the attestation cites the objective check behind the completed column. A "done" resting on self-assessment, or on nothing checked, is non-conformant.

(Companion Sub-Rule Anchor) See `rules/session-closure-scaling.md` §3 (carry-forward and plan-residual detail).

### 2. Universality and Scaling

The close binds **every** session, not only plan-suite work; the plan-suite Stop-hook externalization at `rules/context-management.md` §2 / §3 extends to ad-hoc sessions the hook does not reach. Closure **depth** scales to session weight, but **presence does not** — a session emitting zero elements has trailed off, not closed.

(Companion Sub-Rule Anchor) See `rules/session-closure-scaling.md` §1

### 3. Single Close — No Repetition

The three elements are emitted **once**; on a Stop / goal / loop re-engagement, report only the **delta**, never a verbatim re-print. Element (a) IS the terminal `## Recommended Next Step` block, not a second copy.

(Companion Sub-Rule Anchor) See `rules/session-closure-scaling.md` §2, and §4 for a skill whose contract fixes the last element of its reply.

## Failure tells

A reply ending mid-thought with no forward move. A "done" resting on self-assessment or nothing checked. Deferred work mentioned in passing without a tracking location, or not mentioned. A completed-claim an unchecked gate contradicts. A plan phase running the Stop-hook externalization while an ad-hoc session beside it closes on none of the three elements. A close with next steps but no ledger, or a ledger but no attestation. The same close re-printed unchanged across turns.

## Bindings

- **Drives →** ● Every session's terminal turn (the three-element close is the closing-turn floor). ● Every ad-hoc conversational exchange's formal close, extending the plan-suite Stop-hook externalization to sessions the hook does not reach. ● The done/deferred ledger every close emits. ● The verification attestation every "done" claim carries.
- **Satisfies →** ● The airtight-session-close end state (no trailing-off thread, no unverified "done", no silently-dropped work). ● The advisory-posture invariant that every interaction closes with the single best next action.
- **Established by ↑** ● The user's mandate that any session — ad-hoc included — ends with a formal, verifiable close. ● `rules/recommend-next-step.md` (the terminal forward-move element). ● `rules/context-management-protocol.md` §1.5 (the phase-exit externalization this rule generalizes to ad-hoc sessions).
- **Gated by ←** ● Always-on classification (this rule loads in every session). ● The §2 scaling clause (a trivial session scales the close down, never away).
- **Cross-bound with ↔** ↔ `rules/session-closure-scaling.md` (path-filtered companion sub-rule carrying the §1 universality-and-scaling clause, the §2 single-close no-repetition discipline, the §3 plan-touching residual detail, and the §4 clause for outputs with a fixed last element; the parent §1(b) / §2 / §3 anchors bind this companion). ↔ `rules/recommend-next-step.md` (element (a) — the terminal Recommended Next Step the close opens with; this rule binds it as one of three closure elements for every session, not only path-filtered terminal artifacts). ↔ `rules/context-management.md` (element (b)+(c) — the Stop-hook / §2 phase-exit externalization is the plan-suite materialization of this close; this rule extends it to ad-hoc sessions). ↔ `rules/disclosure-ledger.md` (M2 — the done/deferred ledger's deferral entries use the `[Deferral — …]` marker; the completed column is the change's disclosure surface). ↔ `rules/pre-emission-gate.md` (M4 — the verification attestation element mirrors the gate's per-bar attestation at the session scale; a close's "checked" column is the session-level analog of the gate's bar attestation). ↔ `rules/planning-techniques.md` (§9 — element (b)'s plan-open-items condition binds every session close that touched a plan; the residual explain-or-waive obligation is sourced there, not re-specified here). ↔ `rules/production-ready-prs-surfaces.md` (§5 — a documented residual lint / type-check warning is recorded in the session's verification attestation). ↔ `rules/logic-vigilance.md` (↔ reciprocal of the peer's Cross-bound citation). ↔ `rules/stage-files.md` (↔ reciprocal of the peer's Cross-bound citation).
