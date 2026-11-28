<!-- SPDX-License-Identifier: MIT -->

# Conformity-gate orchestrator (PreToolUse Write/Edit)

> Advisory: this hook reports; it does not block. Mechanical enforcement runs in CI.

The conformity-gate orchestrator at `<harness-root>/apothem/conformity/gate.py`
runs the registered per-Write greps against the Write/Edit tool input before the
tool fires. The orchestrator reads the harness's tool-input JSON from stdin,
extracts the content (Write `content` field, Edit `new_string` field) and the
target path, and dispatches every registered per-Write matcher via `importlib`.
Each grep returns a structured result; the orchestrator aggregates them into a
single report. Run as a hook it answers with the hook envelope: one line per
finding in `hookSpecificOutput.additionalContext`, which the model reads, plus a
one-line `systemMessage` for the operator, and `{}` when nothing is found. The
per-Write surface does not block the tool call (the advisory-by-default
posture); `--json` prints the machine report instead of the envelope. Strict enforcement runs separately in CI and
pre-commit via the corpus gate (`gate --all-perwrite --strict`).

## Per-Write grep coverage

The authoritative full set is `conformity/gate.py` `GREP_MODULES`; the per-Write
dispatch runs **every** registered matcher in that tuple (count derived from the
registry, never hardcoded here). The matchers partition into a small blocking set
(`_BLOCKING_PER_WRITE_GREPS` — deterministic, low-false-positive, green over the
tracked corpus, so a finding fails the strict corpus run) and the remaining
advisory set (`_ADVISORY_PER_WRITE_GREPS` — reported with a named remediation
owner per `_ADVISORY_RATIONALE`, never gating). Representative matchers and their
cited rules:

| Grep | Rule cited | Partition |
|------|------------|-----------|
| user-confirm-grep | authority-inquiry-categories | advisory |
| option-annotation-grep | option-annotation | blocking |
| binding-reciprocity-grep | bidirectional-binding §Notation | blocking |
| completion-claim-grep | session-closure §verifiable close | blocking |
| unpinned-action-grep | production-ready-prs §Supply-chain posture | blocking |
| hedging-grep | definitiveness §Hedging | advisory |
| secret-leak-grep | code-craft-conventions security + production-ready-prs | advisory |
| file-header-grep | SPDX authorship-header policy | blocking |
| always-on-budget-grep | token-budget-discipline §Always-on body budget | advisory |

The blocking-vs-advisory classification is asserted at import time
(`_assert_perwrite_partition`) so every registered matcher is classified.

## Performance budget

Per-grep wall-clock is bounded by `PER_GREP_BUDGET_SECONDS` (0.520 s) in
`gate.py`; `over_budget: true` in the JSON output flags a matcher that exceeded
it. The budget surfaces as a watch item in the report — it does not block the
write (the hook's own ceiling and the fail-open dispatcher govern hard limits).

## Exit / disposition contract

- **Advisory finding (per-Write hook):** the orchestrator answers with the hook
  envelope, one line per finding in `additionalContext` (bounded well inside the
  harness's 10,000-character cap); the Write/Edit proceeds. The operator decides whether to address a finding before
  re-issuing.
- **Strict enforcement (CI / pre-commit corpus):** `gate --all-perwrite . --strict`
  exits non-zero when a **blocking** matcher reports a finding over the tracked
  corpus, or when the run read no file, met an index entry that leaves the
  project, or met a file it failed to read or a text file over its size
  limit; that is where the conformity floor is enforced, not at the tool call.
- **Fail-disposition:** fail-open — an exception inside a matcher is recorded on
  that matcher's entry and the remaining matchers still run, and the hook exits
  zero unless strict mode is on, so a gate error never silently blocks a write.

## Action on a finding

The model and the operator read the findings (one line per finding, named by
its matcher), address the reported violations in the candidate content where
warranted, and re-issue the Write/Edit. Each finding carries its
rule anchor for routing.

## Bindings (§0.j five-direction)

- **Drives →** The reading of the gate's advisory report on every Write and Edit: each finding is surfaced with a next step, and strict enforcement stays in CI and pre-commit. `conformity/gate.py` (the per-write matcher chain the `--hook` entry runs).
- **Established by ↑** The `gate.py --hook` PreToolUse Write and Edit entries in the harness settings templates. `rules/pre-emission-gate.md` (the gate whose mechanical bars the matchers check).
- **Cross-bound with ↔** `hooks/messages/pretooluse-askuserquestion-recommended.md` (the call-time `(Recommended)` check that complements the committed-artifact option-annotation matcher).
