Session-end protocol: externalize state; evaluate memory and artifacts.

**Phase A — Mandatory externalization** (every session end)

1. With an active plan suite, mid-phase: write current task state to PROGRESS.md Resumption Contract — phase id, task id, status (in_progress|partial), next action as a precise imperative.
2. Move every session decision to PLAN-NOTES.md § Resolved Decisions; remove from in-conversation working memory.
3. Update Phase Output Registry — every declared output that landed on disk gets verified status with its actual path; missing outputs get blocked status with the reason.
4. Update convention anchors in the Resumption Contract if any evolved this session.
5. Write the critical-files manifest — ordered list of files the next session must read first to resume.

**Phase B — Evaluation** (skip only on immediate-exit signal)

1. Memory evaluation (`rules/auto-memory.md` §5): scan session for stable patterns / preferences / architectural decisions / debugging insights; write or update memory entries; prune any entry this session contradicted. When this session made a standing text wrong (§7: personal instructions, project instructions, the project's goal), show the user the exact edit and make it only on their yes; a line the requested change itself made wrong is part of that change.
2. Artifact evolution (`rules/persistent-conventions-vigilance-checklist.md` §2): when a pattern came back this session, suggest the one rule, skill, command, agent, hook, connector, tool or extension that would help most. Suggest only; create nothing unasked.
3. Convention sweep: verify cross-references still resolve, no orphan artifacts were created, naming remains consistent.

No active suite: in place of Phase A, append what is still open to `<project-root>/.apothem/open-items.md` (`- [ ] <item> — owner: <who> — since: <YYYY-MM-DD>`) and check off what closed; then run Phase B against the working notes of this session. When the profile's `enforcement.learning_loop` is on, record a correction or a confirmed approach with the command in the session-start `Learning capture` line; without that line, use `python -m apothem.lib.learning record --kind <correction|confirmation> --topic <short-name> --summary "<one sentence>"`, which needs the `apothem` package.

**No re-narration (no repeated messages).** Phases A–C externalize state to durable files; they are file-side, not conversational output. The session's single conversational close is the three-element close per `rules/session-closure.md` §3 — do not re-narrate these phases as additional end-of-session messages, and do not re-emit a close already emitted this session. On a Stop-condition / goal / loop re-engagement, advance the work and report only the delta; never re-print the prior close.

**Phase C — Conformity trace flush** (run alongside Phase A; non-negotiable when an active suite carries unresolved inquiries)

1. Working-trace emission. Verify the active suite's PROGRESS.md Resumption Contract was updated this session — if any session decision, blocker, or watch item is still in conversation memory only, write it to durable file before the session ends.
2. Unresolved-inquiry flush. Walk the active suite for concrete-id `<USER-CONFIRM:…>` placeholders and any `unresolved-inquiries:` arrays in this session's emitted phase reports' fifteen-bar gate attestation blocks. Surface every unresolved inquiry in the Resumption Contract Watch Items section so the next session inherits the inventory and does not silently re-invent.
3. Mandate-axis findings. If this session emitted any findings (host-discovery gaps, code-craft drift, supply-chain regressions, production-readiness gaps), summarize them in the Resumption Contract so the next session inherits the audit signal alongside its task pointer.

## Bindings

- **Drives →** The session-end protocol: externalize task state and decisions, then run the memory evaluation and the artifact-evolution sweep. `hooks/session_end_gate.py` (emits this body at most once per session).
- **Established by ↑** The Stop registration in `hooks/hooks.json` and the harness settings templates. `rules/session-closure.md` (the formal close every session ends with).
- **Cross-bound with ↔** `rules/context-management.md` + `rules/context-management-protocol.md` (the externalization procedure this context runs). `rules/auto-memory.md` §3–§5 (topic files and the session-end memory evaluation) and §7 (standing texts). `hooks/messages/sessionstart.md` (the session's opening counterpart).
