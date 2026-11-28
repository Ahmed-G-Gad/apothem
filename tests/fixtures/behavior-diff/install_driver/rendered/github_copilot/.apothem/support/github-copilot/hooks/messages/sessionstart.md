<!-- SPDX-License-Identifier: MIT -->

Session-start conformity posture.

**Working-trace surface.** The most-recent plan suite's PROGRESS.md Resumption Contract is the authoritative pickup point. Read its Watch Items and Blockers sections before any substantive action. The Critical Files Manifest is the deterministic next-session bootstrap order — read those files first, in that order.

**Unresolved-inquiry enumeration.** Before emitting any artifact of meaningful scope, walk the active suite for unresolved `<USER-CONFIRM:…>` placeholders and any `unresolved-inquiries:` arrays in prior phase reports' fifteen-bar gate attestation blocks. Surface every one — do not silently re-invent the answer. Required-category placeholders (identity / scope / security / public-surface naming) block emission until resolved through the canonical inquiry channel; optional-category placeholders fall back to the recommended option per the option-annotation discipline and record the fallback as a finding.

**Host-discovery freshness.** Convention discovery (formatter, linter, test framework, CI provider, branch strategy, commit-message convention) runs on-demand per the host-discovery rule, not at session start. The session-start posture only declares that discovery is the path; the actual walk fires when the first artifact-emission decision needs it.

**Pre-emission gate awareness.** Every host-project artifact emission of meaningful scope passes through the fifteen-bar pre-emission gate (`rules/pre-emission-gate.md`) before it leaves the agent's hands. The gate's mechanical bars (M5, M7, M8, M10, M13) have matchers at `apothem/conformity/*_grep.py`, orchestrated by `apothem/conformity/gate.py`: they run in CI and pre-commit (`gate.py --all`), and, under the engine install, on each Write or Edit to a harness configuration folder, where their findings come back as advisory context; the mechanical-and-reasoned bars (M3, M9, M12, M14, M15) have matchers that cover one named part each, and the agent evaluates the rest; the reasoned bars (M1, M2, M4, M6, M11) are evaluated by the agent and recorded in the attestation block.

**Trivial-vs-non-trivial threshold.** The threshold separating trivial from non-trivial work — non-trivial work triggers the agile sprint apparatus, the per-sub-phase reporting, and the full pre-emission gate — is the line-count + scope hybrid: a change is trivial when it is a single-file edit of ≤ 5 lines AND introduces no public-API surface change AND no behavioral shift. Anything else is non-trivial. Project-scope CLAUDE.md may override per host discipline.

## Bindings (§0.j five-direction)

- **Drives →** The session-start posture: read the active suite's pickup point first, surface every unresolved inquiry before emitting, and route emissions through the pre-emission gate. `hooks/session_start_bootstrap.py` (the handler the dispatcher routes this event to).
- **Established by ↑** The SessionStart registration in `hooks/hooks.json` and the harness settings templates. `rules/context-management.md` (the blind bootstrap this posture opens). `rules/pre-emission-gate.md` (the gate every emission passes).
- **Cross-bound with ↔** `hooks/messages/stop.md` (the session's closing counterpart). `hooks/messages/postcompact.md` (the same bootstrap, re-run after compaction).

## Maintainer notes

Everything from the `## Bindings` heading on is maintainer text: the session-start bootstrap strips it before the posture reaches the model.

**Fail-disposition.** Fail-open at every layer. The dispatcher at `hooks/dispatch.py` converts any exception in `session_start_bootstrap.main()` to a failure envelope on stdout that carries the exception's message (no stack trace); the session itself proceeds. A bootstrap-script error degrades the session-start summary but never blocks the session — there is no recovery path that would benefit from blocking. If a posture block is missing, run the dispatcher by hand with an empty payload (`python -E -s <hooks>/dispatch.py SessionStart`, stdin `{}`) to see the message.
