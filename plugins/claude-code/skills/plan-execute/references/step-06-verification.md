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
