# Statusline — Working Definition

> **Role.** The single conformity operating-posture statusline, emitted at the top of every harness session. Minimal, glanceable, cross-platform; surfaces the active plan suite's operating posture and documents the input it consumes and its degradation modes.

The renderer is [`render.py`](./render.py). The install copies it, with the [`conformity.json`](./conformity.json) snippet, into the harness's Apothem support folder (`.apothem/support/statuslines/`); the snippet is the `statusLine` value you add to `settings.json` to turn it on (the install never writes that key).

## Input Contract — JSON on stdin

The harness pipes a JSON object the renderer reads from stdin. One field shapes the line. Two more, when present, are saved for Apothem's hooks and never shown. Every other field the harness reports (model, cost, duration, version) is ignored, because the harness shows those itself.

| Field | Type | Description |
|-------|------|-------------|
| `workspace.project_dir` | string | Absolute path to the project root. Joined with `.apothem/plans/` to locate the project-local plans tree. |
| `rate_limits` | object | The five-hour and weekly usage windows, saved for the usage-pause hook. |
| `context_window` | object | The size of the context window, saved for the compaction advice. |

The plans root resolves in this order:

1. `LLM_PLAN_SUITES_DIR` environment variable, when set — the operator override.
2. `<workspace.project_dir>/.apothem/plans/` from the stdin payload — the canonical project-local tree per the plans-locality discipline.
3. `<cwd>/.apothem/plans/` — the interactive fallback when no payload is supplied.

`.apothem/plans/` is the only tree the renderer reads. An operator holding a legacy `.plans/` tree upgrades it with `apothem migrate-workspace`; until then the statusline reports no active suite.

No harness configuration path is ever hardcoded; the renderer privileges no one harness. An absent payload or absent field degrades to the working-directory fallback, never to a harness-specific default.

## Output Contract — One Line on stdout

The renderer emits exactly one line to stdout, composed from the most-recently-touched plan suite under the resolved plans root (a folder that holds `PROGRESS.md`, `MASTER-PLAN.md` or `_spec/spec.md`; a review folder is not one):

```text
[<phase-pointer> | <sprint-goal> | <N> inquir(y|ies)]
```

1. The active phase / sub-phase pointer, read from the suite's `PROGRESS.md`.
2. The active phase's Sprint Goal sentence, read from its `PHASE.md` (truncated to a bounded width).
3. The count of unresolved `<USER-CONFIRM:…>` placeholders across the suite (`inquiry` / `inquiries` pluralized).

Segments that are absent are omitted; the inquiry count is always present. The rendering is plain text — no ANSI color codes, no decorative ASCII, no emojis of its own. A phase or goal written in any language shows as written when the output is UTF-8. On any other code page the line falls back to 7-bit ASCII and drops the other letters, so it never shows broken characters. Dashes, curly quotes and ellipses are always written as their ASCII forms.

### Example Render

```text
[03A-discovery | Ship the signed release. | 2 inquiries]
```

## Degradation Modes

- No plan suite under the resolved plans root → `[no active suite]`.
- Suite present but `PROGRESS.md` unparseable → the phase / goal segments are omitted; the inquiry count still renders.
- Sprint Goal absent in the active phase's `PHASE.md` → the goal segment is omitted.
- Any unexpected internal error → a single degraded marker `[statusline error: <ErrorClass>]`; the renderer never raises to stdout and never exits non-zero, so the harness statusline never breaks.
