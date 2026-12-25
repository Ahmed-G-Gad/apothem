### Step 8: Phase Exit Protocol

**8.1 — Phase Output Registry:** For every Output declared in the phase file, verify the artifact exists on disk. Write each to the PROGRESS.md Phase Output Registry with verified status and actual path.

**8.2 — Resumption Contract:** Write a structured Resumption Contract to PROGRESS.md:

- Phase in progress / Task in progress / Task status (use "none" if the phase is fully complete).
- Next action (precise imperative for the next phase or next task; if the final phase is complete, use "Run `/plan-verify --mode conformance`, then `/plan-doc`, then `/plan-verify --mode closing` — see COMPLETION.md").
- Active decisions relevant to the next phase (extract from PLAN-NOTES.md).
- Convention anchors (naming, formatting, architectural patterns established or maintained).
- Critical files for the next phase (ordered list — the blind-bootstrap manifest).
- Watch items, blockers.

Keep the hand-off receipt, meaning this Resumption Contract plus the Output Registry summary, within the `plan.receipt_max_lines` setting (default 15). Detail belongs in the phase `REPORT.md`; the receipt links to it. A receipt that grows past that size is a sign the next phase will start by re-reading history instead of acting on the contract.

**8.3 — Progress Tracker:** Mark the phase COMPLETE (or BLOCKED if unresolvable issues surfaced in Step 6), update counts, set next steps. A COMPLETE Status cell carries the UTC time the phase finished (`✅ Complete 2026-12-20T14:05:00Z`) at every seriousness level, including EXPLORING; it is the phase's finish time that a conformance verdict is compared against (`commands/plan-verify.md`, "When a verdict is current"). If BLOCKED: record the blocker, the blocking task/verification, and what must be resolved. If the phase contains sub-phases, verify all sub-phase tracker rows are COMPLETE before marking the parent phase COMPLETE. If any sub-phase is BLOCKED, mark the parent phase BLOCKED with a reference to the blocked sub-phase.

**8.4 — Phase Report Cross-Reference:** Ensure the phase report (Step 7) path (`phases/NN-kebab-topic/REPORT.md`) is referenced in the Phase Tracker's Report column.

**8.5 — Open Items:** Append whatever this phase leaves open (a deferral, an out-of-scope finding, a BLOCKED task, a decision the user owes) to `<project-root>/.apothem/open-items.md`, one line each: `- [ ] <item> — owner: <who> — since: <YYYY-MM-DD>` (`rules/session-closure.md`). Check off the items this phase closed.
