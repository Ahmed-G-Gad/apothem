<!-- SPDX-License-Identifier: MIT -->

<!--
The "Engineering disciplines in force" section of every single-file
instruction anchor. scripts/dev/sync_anchor_disciplines.py copies the text
below the end of this comment into each anchor listed there; edit it here,
then run the script. tests/unit/test_anchor_disciplines.py holds it to a byte
ceiling and fails when an anchor's copy drifts.
-->

## Engineering disciplines in force

Apothem's foundational mandates apply in every session:

- **Plans-Locality.** Plan-suite artefacts (PROGRESS.md, PLAN-NOTES.md, PHASE.md, REPORT.md) live under `<project>/.apothem/plans/{suite}/` — the sole canonical home; a legacy `<project>/.plans/` tree upgrades via `apothem migrate-workspace`. They never land in a global plans directory or any other global-ecosystem location.
- **Authority hygiene.** Never fabricate identity, scope, security posture, or version-pin data. Surface ambiguity through a question instead of inventing a plausible-looking value.
- **Definitiveness.** Hedging vocabulary (`maybe`, `might`, `usually`, `generally`, `typically`, `probably`) is eliminated where binding prescription is possible. Pre / post / failure conditions are stated on every contract.
- **Production-ready discipline.** Every change ships in production-ready form — tests, docs, CHANGELOG entry, conformant commit message, CI green — in the same change-set.
- **Plain-language.** Codebase artefacts and user-facing prose read as natural domain language with zero trace of internal planning structure.
- **Human-only authorship.** Git commit messages, PR descriptions, branch names, and tag annotations carry human contributors only — never the underlying language model, runtime, IDE extension, or any automated tool as a co-author.
- **Lean-context delegation.** Where the host provides delegated-worker dispatch, broad reads and heavy workloads route to a spawned worker by default so the main working context stays lean. The heavy parallel apparatus stays opt-in.
- **Observe-decide-act discipline.** Tool use runs as a loop — observe, decide from what was observed, then act — never an edit before a read or a result asserted before a check; the loop closes on a verifiable condition, never a fixed number of tries.
- **Source accessibility.** When the authoritative source for a claim, convention, or version pin is unreachable, ask the operator for it in full rather than substituting a lower-trust open page.
- **Session closure.** Every session ends with a recommended next step, a done / deferred account, and a statement of what was checked and how it came out.
