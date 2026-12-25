Usage pause for PreToolUse tool calls (Claude Code).

> This hook asks; it never denies. At the pause point the user confirms the next step or stops.

The dispatcher routes this message basename to `hooks/usage_pause.py` rather
than emitting this static context.

**Signal.** Claude Code reports usage only to the status line: its input JSON
carries `rate_limits.five_hour`, `rate_limits.seven_day` and, behind a gateway,
`rate_limits.spend_limit`, each with `used_percentage` and `resets_at`. Apothem's
status line script saves those windows to `<state-dir>/usage/rate-limits.json`
in the per-user hook state directory. Without Apothem's status line, or without
a subscription that reports usage, the file never appears and the hook stays
silent.

**Policy.** When a window that has not reset yet is at or above the profile's
pause point, the hook answers `permissionDecision: "ask"` with a plain reason
naming the window, its use, its reset time and the setting. Claude Code then
asks the user before the tool runs. The point is
`orchestration.limits.pause_at_usage_percent` (default 90; `null` is off), or the
window's own `pause_at_five_hour_percent`, `pause_at_seven_day_percent` or
`pause_at_spend_percent` (default `null`, the general point; `false` never asks).

**Until answered.** Every tool call of the session, a subagent's included, asks
until one asked call has run, which the post-tool hooks report. Then the window
is settled until it resets. Once the conversation, or one subagent, has asked
three times without an approval, the window settles by itself and the next call
goes ahead with advice to save state and stop. Calls made together count as one time. The same advice, without a question, is given in a
`dontAsk` session.

**Fail-disposition.** Fail-open: no usage file, no profile or any error gives
`{}`, and the tool call goes ahead.

## Bindings

- **Drives →** `hooks/usage_pause.py` (the dispatcher routes this basename to the handler).
- **Established by ↑** The PreToolUse registration in `hooks/hooks.json` and the Claude Code settings template. The profile's `orchestration.limits` block.
- **Cross-bound with ↔** `statuslines/render.py` (writes the usage file this hook reads).
