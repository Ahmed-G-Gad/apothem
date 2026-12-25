Execution-signal recorder for failed tool calls (PostToolUseFailure).

> Advisory: this hook records and, when one tool keeps failing, adds one line of advice. It never blocks: a failed tool call has already ended.

Claude Code fires `PostToolUse` only after a tool call that succeeded and
reports a failed call on the separate `PostToolUseFailure` event. The
dispatcher routes this message basename to `hooks/execution_signals.py`, which
writes the same records the proactive-compaction tracker writes for a
successful call, so failures are not lost. This body is the route's
documentation and is never emitted.

**Execution signal.** While `orchestration.blender` is on and the project has a
workspace (`.apothem/`, or the folder the profile's `workspace` block names),
one line is appended to its `routing/signals.jsonl` with the tool,
`duration_ms`, the model that made the call, and `outcome` set to `error`, or
`interrupted` when the payload's `is_interrupt` is true.

**Learning capture.** While `enforcement.learning_loop` is on, the failure is
also recorded as one observation in the workspace's learning store; an
interrupted call is not. Loading the
learning code can take seconds, so the hook starts it as a separate background
process and returns at once.

**Repeated failures.** When one tool fails `orchestration.routing.failure_streak`
times in a row (default 3, null for off), the answer carries one line: find the
cause, then the next step up in the order `orchestration.routing.escalation`
names. It comes once per streak, and only with `orchestration.blender` on and a
routing strategy of `execution` or `composite`.

**Fail-disposition.** Fail-open. Otherwise the handler answers `{}`; any error is
swallowed.

## Bindings

- **Drives →** `hooks/execution_signals.py` (the dispatcher routes this basename to its `main`).
- **Established by ↑** The PostToolUseFailure registration in `hooks/hooks.json` and the Claude Code settings template.
- **Cross-bound with ↔** `hooks/messages/posttooluse-proactive-compaction.md` (the tracker records the signal for a successful call).
