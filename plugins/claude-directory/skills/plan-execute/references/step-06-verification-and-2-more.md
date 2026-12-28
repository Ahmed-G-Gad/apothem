### Step 6: Verification

Deploy a Quality Team (CM-25A) for parallel verification items.

**6.1 — Universal Baseline:** Per-Phase Checklist (Preamble §8).

**6.2 — Phase-Specific:** Execute each verification assertion.

**6.3 — Outputs Check:** All deliverables complete and working.

**6.4 — Success Metric:** Confirmed. "Success looks like" matches reality.

**6.4a — Run for real:** By the project's own run-and-check skill, script or command when it has one, launch or exercise what the phase built the way its user meets it, in the run-for-real form of the suite's discipline profile: start the app or service, call the command, open the page in a browser or the app in a desktop session where the harness can drive one, or read the document as its reader would. Record what was done and what was seen in `REPORT.md`; a phase whose output was never run this way is not marked COMPLETE.

**6.5 — Self-Review:** "Would a domain expert approve?"

**6.6 — Coherence Check (CM-15):** Implementation matches specs. Update plan files if a spec error is found.

**6.7 — Plan-Internal Isolation Check (CM-7):** Scan ALL deliverables and development artifacts (the protected artifacts of `rules/operational-mandates.md` §CM-7) for leaked plan-internal references (the closed term set in `rules/plain-language.md` §1). Any occurrence is a finding: remove and replace with natural domain-appropriate language. Every deliverable, and its git history where it has one, must read as if no plan ever existed.

**6.8 — Failure Remediation:** Diagnose, fix, re-run, commit (CM-13B). If unresolvable → mark BLOCKED, inform the user.

**6.9 — End-of-Phase Commit Gate (CM-13C):** Verify ALL project files this phase changed have been committed. Run `git status` — if any uncommitted change of this phase exists (source, tests, configs, schemas, build scripts, text, data, assets), commit it now with a domain-descriptive commit message. This gate ensures no change leaks uncommitted across phase boundaries. Files under `.apothem/` stay at the user's discretion per the CM-13 scope exclusion: when `git status` lists changed state there, offer once to commit it on its own so that another machine can resume, after the checks of `rules/canonical-layout.md` §8, with a plain message such as `chore: save working state`. Where Step 1 recorded that nothing is committed, the gate checks that `REPORT.md` lists every deliverable with its place and check.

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

### Step 10: Continuous Execution Transition (CM-16)

**10A — Granular Amendment Loop:** Consumed at every phase boundary AND every sub-phase boundary. Read the persisted `**Execution mode (this session):**` value from the PROGRESS.md Resumption Contract (set at Step 1A). Skip the amendment-loop question — and proceed silently to the compaction + next-phase-dispatch logic below — when mode is `continuous` OR when the `--no-pause` invocation flag is set (wrapper-driven). Skip at parent-phase boundaries only when mode is `granular-sub-phase-only`. Skip at sub-phase boundaries only when mode is `granular-phase-only`. In every other combination, fire the **Phase amend** question (§9 of `skills/plan-suite/execute-inquiries.md`) and repeat it until the user selects Continue or Stop session:

After Continue is selected (or the question is skipped under continuous / `--no-pause`):

In a full-suite run with a next phase, the conformance check named in the **Next phase exists** bullet below runs first, before compaction, so the finished phase is checked while its outputs are fresh.

**Clean context** between phases. Externalizing is mandatory; compacting follows where the agent can run it, and otherwise stays with the harness's automatic compaction (`rules/context-management-protocol.md` §2). Externalize all state first (CM-24B — verify no unexternalized decisions, observations, or state exist only in active context). Before compaction: verify the Phase Exit Protocol (Step 8) is fully satisfied — Resumption Contract written, Phase Output Registry updated. After compaction: execute Blind Bootstrap (Step 1B) for the next phase as if this were a fresh session.

If any context-health signal from `rules/context-management.md` §1 or any regression-detection mismatch from `rules/context-management-protocol.md` §3.4 fires before the next phase starts, execute the recovery cycle first: externalize, compact or restart the harness session, re-run Blind Bootstrap, and rerun the relevant output/input validation. Continue when the signal clears; mark BLOCKED only when durable state remains contradictory or a validation gate still fails after that cycle.

- **Single-phase invocation:** If the user specified a specific phase number (e.g., `/plan-execute my-plan/ 05`), run the `/plan-verify` conformance checks for that phase and write its verdict to `{suite}/_outputs/verify/conformance.md`, exactly as the next bullet describes, then STOP — do not trigger continuous execution. Report the verdict; on `DIVERGES` or `BLOCKED`, record the findings in `{suite}/_outputs/verify/findings.md` and recommend `/plan-verify --mode conformance`. Continuous execution applies only to full-suite invocations (no phase number specified).
- **Next phase exists (full-suite):** First run the `/plan-verify` conformance checks (Compare, Run, Classify, per `commands/plan-verify.md`) for the phase just finished, and write the verdict to `{suite}/_outputs/verify/conformance.md` with `mode: conformance`, the `checked_at` timestamp and the phase checked on the `phases:` line. On `CONFORMS`, proceed to Step 1 for the next phase, with no user confirmation (at SHARED+) when continuous mode is opted in. On `DIVERGES` or `BLOCKED`, stop the run before the next phase, record the findings in `{suite}/_outputs/verify/findings.md`, and recommend `/plan-verify --mode conformance` to work through them with the user. Sub-phases within a phase execute in lexicographic order (per Step 3's sub-phase iteration construct) before the next top-level phase begins; the conformance check runs once per top-level phase.
- **Final phase:** Present COMPLETION.md (generated in Step 7). **Pipeline handoff (CM-20):** recommend `/plan-verify --mode conformance` to check the built work against the spec, then `/plan-doc` once the verdict reads `CONFORMS`, then `/plan-verify --mode closing`, the final gate, then `/code-audit` as the entry point of the audit sequence (`/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`). For an orthogonal read-only health snapshot, `/plan-status --verbose` is also recommended. Halt.
- **BLOCKED phase:** Log in PROGRESS.md. Walk the dependency graph transitively — mark every phase that depends on the BLOCKED phase (directly or transitively) as SKIPPED with reason "blocked upstream: Phase NN." Skip to the next phase with no dependency on the BLOCKED phase or any transitively blocked phase. If no such phase exists, inform the user that the remaining plan is fully blocked and halt.
