Post-compaction Blind Bootstrap. Restore working state from durable files; conversation context is now compressed.

Read sequence — execute IN ORDER:

1. MEMORY.md (project tier, then global), unless the harness has already loaded it, and the shared `.apothem/memory/MEMORY.md` when it exists. Open a topic file only when the task needs it.
2. `.apothem/open-items.md` when it exists: every item still open there is carried forward.
3. With an active plan suite: PROGRESS.md Resumption Contract — phase/task status, next action, convention anchors, blockers, watch items, critical-files manifest.
4. Each file in the critical-files manifest, in the listed order. Skip any path already covered by a Resumption Contract snapshot to avoid redundant context spend.
5. The active phase file (`phases/NN-topic/PHASE.md`) — scope, tasks, inputs, outputs, verification criteria.
6. Adopt the convention anchors verbatim from the Resumption Contract; do NOT re-derive them from the preamble.
7. Verify alignment. The user's most recent request must be fully addressable from the loaded state. If it references files, decisions, or context NOT in the loaded set, read those files BEFORE proceeding. If the request contradicts loaded state, surface the contradiction to the user — never silently override durable state.

No active suite: steps 1 and 2, then re-read any files referenced in the user's most recent request, then step 7.

## Bindings

- **Drives →** The post-compaction blind bootstrap: reload memory, the pickup point, and the critical files in order, then verify the latest request against the loaded state.
- **Established by ↑** The PostCompact registration on Kiro (`harnesses/kiro/templates/apothem-hooks.json`), which adds this message to the conversation. Claude Code, Codex and Qwen Code do not pass PostCompact output to the model, so `hooks/hooks.json` and those two adapters each registers no PostCompact hook; the SessionStart bootstrap injects this text on a `source: compact` start instead.
- **Cross-bound with ↔** `rules/context-management.md` + `rules/context-management-protocol.md` (the blind-bootstrap procedure this context runs). `hooks/messages/precompact.md` (externalizes what this context restores). `hooks/messages/sessionstart.md` (the same bootstrap at session start).
