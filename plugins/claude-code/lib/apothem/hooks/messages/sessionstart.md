Session-start conformity posture.

**Pre-emission gate.** Before you write a host-project artifact of meaningful scope yourself, read `rules/pre-emission-gate.md`. Handing a task to a subagent is not an emission, so read the gate when you are about to write, not before you delegate. The gate sets the trivial-vs-non-trivial threshold (a single-file edit within the `review.trivial_max_lines` setting (default 5 lines), with no public-API change and no behavioral shift, is trivial) and the fifteen bars every non-trivial emission passes. The project's own instruction file may override the threshold.

**Usage limits.** If the tool warns that a usage limit is near, stop before the next long step and ask the user whether to go on. Unattended, go on if it resumes by itself.

### With an active plan suite

**Working-trace surface.** The most-recent plan suite's PROGRESS.md Resumption Contract is the authoritative pickup point. Read its Watch Items and Blockers sections before any substantive action. The Critical Files Manifest is the deterministic next-session bootstrap order — read those files first, in that order.

**Unresolved-inquiry enumeration.** Before emitting any artifact of meaningful scope, walk the active suite for unresolved `<USER-CONFIRM:…>` placeholders and any `unresolved-inquiries:` arrays in prior phase reports' fifteen-bar gate attestation blocks. Surface every one — do not silently re-invent the answer. Required-category placeholders (identity / scope / security / public-surface naming) block emission until resolved through the canonical inquiry channel; optional-category placeholders fall back to the recommended option per the option-annotation discipline and record the fallback as a finding.

## Bindings

- **Drives →** The session-start posture: route emissions through the pre-emission gate and, only when a plan suite is active, read its pickup point first and surface every unresolved inquiry before emitting. `hooks/session_start_bootstrap.py` (the handler the dispatcher routes this event to).
- **Established by ↑** The SessionStart registration in `hooks/hooks.json` and the harness settings templates. `rules/context-management.md` (the blind bootstrap this posture opens). `rules/pre-emission-gate.md` (the gate every emission passes).
- **Cross-bound with ↔** `hooks/messages/stop.md` (the session's closing counterpart). `hooks/messages/postcompact.md` (the same bootstrap, re-run after compaction).

## Maintainer notes

Everything from the `## Bindings` heading on is maintainer text: the session-start bootstrap strips it before the posture reaches the model. The text under `### With an active plan suite` reaches the model only when the bootstrap finds an active plan suite; the heading itself never does.

**Fail-disposition.** Fail-open at every layer. The dispatcher at `hooks/dispatch.py` converts any exception in `session_start_bootstrap.main()` to a failure envelope on stdout that carries the exception's message (no stack trace); the session itself proceeds. A bootstrap-script error degrades the session-start summary but never blocks the session — there is no recovery path that would benefit from blocking. If a posture block is missing, run the dispatcher by hand with an empty payload (`python -E -s <hooks>/dispatch.py SessionStart`, stdin `{}`) to see the message.
