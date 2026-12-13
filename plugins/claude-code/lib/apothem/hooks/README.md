<!-- SPDX-License-Identifier: MIT -->

# hooks

> **Role.** The hook runtime. A unified Python dispatcher handles every
> harness hook event, emits per-event Markdown context, and runs the
> session-start bootstrap.

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-10-02 %%
%% provenance: hooks/README.md — the hook-dispatch runtime flow %%
%% cross-reference: src/apothem/hooks/dispatch.py (router); src/apothem/hooks/lib/bootstrap.sh (stub); src/apothem/hooks/messages/ (per-event context) %%
flowchart TD
    Event["Harness fires a hook event<br/>PreToolUse · PostToolUse · SessionStart · Stop · PreCompact · …"]
    Stub["Entry — plugin: bash lib/bootstrap.sh (locates Python, execs the dispatcher)<br/>engine install: install-resolved interpreter on dispatch.py, exec form"]
    Dispatch["dispatch.py — unified router<br/>routes each event to its handler"]
    Context["Per-event Markdown context<br/>from messages/&lt;event&gt;.md"]
    Bootstrap["session_start_bootstrap.py<br/>(SessionStart only)"]

    Event --> Stub --> Dispatch
    Dispatch -->|most events| Context
    Dispatch -->|SessionStart| Bootstrap
```

## Entry points

| File | Purpose |
|------|---------|
| `hooks.json` | The hook-registration source of truth: which event fires which handler. A handler that is not registered here does not run, whatever its module says. |
| `dispatch.py` | Unified Python entrypoint for all hook events — routes each event to its handler. |
| `emit_hook_context.py` | Emit structured JSON context for hook events. |
| `session_start_bootstrap.py` | Session-start bootstrap hook for the Apothem ecosystem: session metadata, post-compaction recovery, the skill index, the memory and plan summaries, one line when the project's knowledge base has drifted (below), and the standing posture. |
| `askuserquestion_validator.py` | Call-time `PreToolUse` validator for the `AskUserQuestion` tool's option payload — checks live option-marker well-formedness the committed-artifact matchers cannot see. |
| `proactive_compaction_tracker.py` | `PostToolUse` handler for the proactive-compaction triggers: reads the measured context size from the transcript tail (falling back to activity counts) and emits the save-state / compact advisory, at most twice per compaction cycle; runs `async` on Claude Code; `APOTHEM_PROACTIVE_COMPACTION_ENABLED=0` silences it. |
| `session_end_gate.py` | `Stop` handler that rations the session-end protocol to one emission per session. Opt-in through `APOTHEM_SESSION_END_ENABLED`, because a `Stop` hook that returns context makes the assistant take another turn. `Stop` fires at every turn end, so emitting `messages/stop.md` verbatim each time re-asserted the whole mandate on every turn and never converged; the gate supplies the termination condition while the message file keeps owning the text. |
| `__init__.py` | Package marker. |

## `lib/` — dispatcher support

| File | Purpose |
|------|---------|
| `bootstrap.sh` | Shell bootstrap stub that locates an interpreter (via the locators below, cached in the hook state directory as `interpreter-path`) and `exec`s the dispatcher, with `-E -s`, with every message passed to them. The Claude Code plugin's `hooks.json` runs `bootstrap.sh` through `bash`; the engine-installed `settings.json` entries instead invoke an install-resolved absolute interpreter on `dispatch.py` directly. The stub resolves the dispatcher relative to its own location, never from the opened project. |
| `find-python.sh` / `find-python.ps1` | Python interpreter locators. |
| `find-pwsh.sh` / `find-pwsh.ps1` | PowerShell interpreter locators. |
| `events.py` | Single source of truth for the supported hook-event vocabulary. |
| `vendor_contract.py` | The per-vendor hook contracts behind `dispatch.py --contract <id>`: event and tool-name aliases, payload-key fill-in, output shaping, per-vendor delivery, and the per-session SessionStart marker. See the table below. |
| `stdin_json.py` | The one canonical reader for a hook's stdin payload, so the read path cannot drift between handlers. |
| `log.py` | Shared logger factory for the hook scripts. |
| `resolve_root.py` | Project-root resolution for the Apothem ecosystem. |
| `message_text.py` | Strips the maintainer-only parts of a message file (the license comment line and the `## Bindings` section) before the text reaches the assistant, and extracts and fills a guard's short `## Advisory` template. |
| `state_dir.py` | Per-user `0700` state directory and safe per-session file keys for the stateful handlers. |
| `header_check.py` | The authorship-header guards' checker, standard library only: reads the header fixture and the exemption list from the `schemas/` directory beside `hooks/` in the tree it runs from, and decides by comment family from the file extension, by the rules of `scripts/inject-header.py`. |
| `__init__.py` | Package marker. |

## `messages/` — per-event context

Markdown context files emitted into the conversation for each hook event:

| File | Event |
|------|-------|
| `sessionstart.md` | SessionStart. |
| `skill-index.md` | SessionStart on Claude Code. Generated by `scripts/dev/generate_skill_index.py`: the shipped skills grouped by task, with manual ones marked, so discovery survives skill-listing truncation. `session_start_bootstrap.py` injects it when the file exists; do not edit by hand. |
| `stop.md` | Stop (session-end). Routed through `session_end_gate.py`, which emits this body at most once per session rather than on every turn end, and only when `APOTHEM_SESSION_END_ENABLED` is set. |
| `precompact.md` / `postcompact.md` | PreCompact / PostCompact on Codex and Qwen Code. Claude Code discards the output of both events, so there `session_start_bootstrap.py` delivers `postcompact.md` on the SessionStart event whose source is `compact`. |
| `pretooluse-write.md` / `pretooluse-write-header-guard.md` / `pretooluse-write-plan-guard.md` | PreToolUse Write / apply_patch — base context plus the authorship-header and plans-discipline guards. |
| `pretooluse-edit.md` / `pretooluse-edit-header-guard.md` | PreToolUse Edit — base context plus the authorship-header guard. |
| `pretooluse-notebookedit.md` | PreToolUse NotebookEdit. |
| `pretooluse-bash.md` / `pretooluse-bash-plan-guard.md` | PreToolUse shell tools (Bash, PowerShell, Qwen Code `run_shell_command`) — base context plus the plans-discipline redirection guard. |
| `pretooluse-conformity.md` | PreToolUse conformity-gate context. |
| `pretooluse-dependency-guard.md` | PreToolUse Write / Edit — advisory flag on unpinned or untrusted dependency additions; emitted only when the write targets a manifest or lockfile. |
| `pretooluse-eval-guard.md` | PreToolUse Write / Edit / shell — advisory flag on dynamic evaluation of untrusted or model-derived input; emitted only when the content or command contains an evaluation or unsafe-deserialization primitive. |
| `pretooluse-askuserquestion-recommended.md` | PreToolUse AskUserQuestion — advisory `(Recommended)`-marker guard on rendered option sets. |
| `posttooluse-proactive-compaction.md` | PostToolUse — proactive-compaction tracker context. |

## Conventions

- The Claude Code `settings.json` hook entries invoke an install-resolved absolute CPython interpreter on `dispatch.py` directly — the `${PYTHON_BIN}` placeholder is substituted at install time (per `apothem.lib.python_resolver`) so no entry runs a bare `python`. The plugin's `hooks.json` registers one entry per event and matcher, as `bash "<plugin-root>/…/hooks/lib/bootstrap.sh" <event> [<message> ...]`, so every guard for a matcher shares one process and no entry depends on a file's executable bit or on a per-platform shell field. A firing guard injects only its message's `## Advisory` section, filled with its findings, plus a pointer to the full message.
- The authorship-header guards run under a plugin install, where the `apothem` package is not importable: `lib/header_check.py` imports only the standard library, so the guard never pays for that import. It judges only a git project that carries the header fixture (`src/apothem/schemas/authorship-header.txt`), since the SPDX line is Apothem's own convention; a project without it and a directory with no `.git` stay silent. In such a project it judges files inside the project (the git root above the tool call's working directory) against the exemption globs as project-relative paths, and stays silent for an exempt path, an unknown extension, a path outside the project, or a fixture it cannot read. The Write guard checks the content written; the Edit guard fires only when an edit creates a file without the header (an empty `old_string` on a missing file) or strips it from a file that has it.
- The session-start knowledge-base check (`read_knowledge_base_drift` in `session_start_bootstrap.py`) flags a base the `knowledge-wiki` skill made when its fingerprint (page count plus newest log entry) no longer matches the newest `baseline` line in the base's `log.md`. It stats `log.md` at four fixed paths under the project root (`knowledge-base/`, `wiki/`, `docs/knowledge-base/`, `docs/wiki/`), so a project without a base pays a fraction of a millisecond; with a base it reads at most the last 256 KiB of `log.md` and lists three flat directories, and it never walks the tree. It writes nothing (the skill's drift mode records the baseline, so the line repeats each session until that mode has run), emits one line holding only a fixed path, a date and two numbers (never text from the base), and stays silent for no base, no baseline, an unchanged fingerprint, or any file it cannot read. The fingerprint and the paths are defined in `skills/knowledge-wiki/references/drift-and-hubs.md`; the tests are `tests/hooks/test_session_start_kb_drift.py`.
- Every registered command meets the runtime contract in `tests/hooks/test_hook_contract.py`: exit 0, empty or single-JSON-object output, registered once, bounded output, delivered on a channel the harness reads, and no code taken from the opened project.
- Every hook command starts Python with `-E -s`: no `PYTHON*` environment variable is read (an empty `PYTHONPATH` entry would put the opened project's folder ahead of the standard library) and the user's site-packages is left out. The hooks use only the standard library and their own files, and the dispatcher and the conformity gate read their payload as UTF-8 themselves, since `-E` also turns off `PYTHONUTF8` and `PYTHONIOENCODING`.
- A harness that is not Claude Code runs the same dispatcher with `--contract <id>` after the interpreter and script, for example `"<python>" -E -s "<support>/hooks/dispatch.py" --contract codebuddy SessionStart`. The contract translates the vendor's event and tool spellings in and reshapes the envelope out; without the flag nothing is translated and the output is the Claude envelope. Hooks are registered only on an event whose output the vendor hands to the model, because a hook elsewhere costs a process start and delivers nothing. The contract table is `lib/vendor_contract.py`, and each row's sources are in its docstring and in the harness's `STANDARD-CONVENTION-PIN.md`.

  | Contract | Reads | Output shape | Delivered events |
  |---|---|---|---|
  | `codebuddy` | Claude's stdin | the Claude envelope | SessionStart, UserPromptSubmit, PostToolUse |
  | `devin` | Claude's stdin, lowercase tool names, the project root from `DEVIN_PROJECT_DIR` | the Claude envelope | SessionStart, UserPromptSubmit, PostToolUse |
  | `cursor` | camelCase events, `conversation_id`, `workspace_roots` | `{"additional_context": ...}` | SessionStart |
  | `copilot` | camelCase `sessionId`, `toolName`, `toolArgs`, or the PascalCase snake_case form | `{"additionalContext": ...}` | SessionStart, PostToolUse, Notification |
  | `kiro` | Claude-like stdin, Kiro tool ids | bare text | SessionStart, UserPromptSubmit, PostCompact |
  | `claude` | Claude's stdin | the Claude envelope | every event (used to prove the default line is unchanged) |

  The dispatcher still only emits advisory context: no shape carries a permission, a decision or a rewritten input. Cursor and Devin Local also run the Claude Code copy of the SessionStart command (the default command line, which they import from `~/.claude/settings.json`). The `cursor` and `devin` contracts, and the default command line when the process environment names one of those hosts (`CURSOR_PROJECT_DIR`, `CURSOR_VERSION`, `DEVIN_PROJECT_DIR`), share one marker per (session, source) in the hook state directory, so whichever copy runs second is silent and the bootstrap reaches the model once. The marker binds for ten seconds only, so a later start of the same session (a second compaction, a resume, a clear) delivers. Under Claude Code, Codex and Qwen Code the default command line never reads the marker.

  Adapters that register a contract today: `codebuddy` (the `hooks` key of `.codebuddy/settings.local.json`: SessionStart, PostToolUse), `kiro` (the Apothem-owned `.kiro/hooks/apothem.json`: SessionStart and PostCompact), `copilot` (the Apothem-owned `.github/hooks/apothem.json`: `sessionStart` and `postToolUse`, each with a `bash` and a `powershell` command), `devin` (the Windsurf adapter, the `hooks` key of `.devin/config.local.json`: SessionStart, PostToolUse, no matcher) and `cursor` (an entry merged into the operator's `.cursor/hooks.json`: `sessionStart`, with a `& ` call operator before the interpreter on a Windows host, where Cursor runs hook commands through PowerShell). Each keeps its dispatcher in a support tree under `<project>/.apothem/support/`. Cursor and Devin Local also load the Claude Code hooks, so the install prints the vendor's switch for the import; the shared SessionStart marker covers the bootstrap, and no PostToolUse counter is de-duplicated. An entry in these files is Apothem's when its command runs `.apothem/support/[<harness>/]hooks/dispatch.py` with `--contract <id>`, whichever project path it was written under; an operator's own `hooks/dispatch.py` or `python -m apothem.conformity.gate` hook is never touched. A project path holding `$`, a backtick, a double quote or a backslash is refused at install, because the quoted command would run a different file.
- `APOTHEM_HOOKS_DISABLE=1` silences every dispatcher-routed hook, and `conformity/gate.py --hook` honors the same switch.

## Operating in this folder

- **Fail-open is the dispatcher contract.** `dispatch.py::main` always exits 0; any uncaught exception is converted to a valid JSON failure envelope on stdout so the host harness never sees a raw traceback and never stalls. A handler that can raise past `main` is a contract violation — preserve the `# noqa: BLE001` intent-marker on the outermost boundary, and never widen the dispatcher's fail-open boundary.
- **The event vocabulary has one source of truth:** `lib/events.py` (`SUPPORTED_EVENTS`, `HOOK_SPECIFIC_OUTPUT_EVENTS`). Never hard-code an event-name list elsewhere; import from `events`.
- **Per-event timeout budgets bound runtime for synchronous hooks** (PreToolUse / PostToolUse / UserPromptSubmit / Notification tighter; SessionStart / PreCompact / PostCompact wider; Stop widest). A synchronous handler exceeding its event's budget is cancelled by the runtime and its output discarded — keep handler work inside the budget; the per-event runtime benchmark is [`../benchmarks/bench_hooks.py`](../benchmarks/bench_hooks.py). Claude Code does not enforce a timeout on a command hook that runs with `async: true`, so the plugin `hooks.json` writes no `timeout` on its async entry (the PostToolUse compaction tracker); that handler must stay cheap on its own. The engine `settings.json` template keeps `"timeout": 10` on that entry, because Cursor and Devin Local import the file and run the hook synchronously (pinned by `test_engine_template_async_entry_keeps_its_timeout`).
- **A failure never continues the conversation.** A hook failure is reported in `hookSpecificOutput.additionalContext` only on an event where that text does not make the model take another turn; on `Stop` (`CONTINUING_CONTEXT_EVENTS` in `lib/events.py`) and on every event outside `HOOK_SPECIFIC_OUTPUT_EVENTS` (PreCompact, PostCompact, Notification) it goes in the top-level `systemMessage`. `events.failure_envelope` is the one builder every Python failure writer uses (`dispatch.py`, `emit_hook_context.py`, `vendor_contract.py`); the shell bootstrap `lib/bootstrap.sh` always writes a top-level `systemMessage`.
- **Adding an event:** extend `lib/events.py` first, then the dispatcher routing, then a `messages/<event>.md` context file, then register the event in `hooks.json`. The registration is the step that makes it fire — an event correctly routed and documented but absent from `hooks.json` is dead code the harness never invokes. A new `messages/<event>.md` carries the markdown SPDX comment line and is registered in the table above in the same change.
- Validate a change with `python -m ruff check`, `python -m mypy` (bare — it reads the `[tool.mypy] files` key: `cli`, `harnesses`, `lib`, `conformity`), and `python -m pytest`. Surface any unresolved decision as `TODO(clarify): ...` rather than guessing.

## Related

- [`conformity/gate.py`](../conformity/gate.py) — the conformity gate the PreToolUse Write/Edit hooks invoke.
- [`benchmarks/bench_hooks.py`](../benchmarks/bench_hooks.py) — the per-event hook-handler runtime benchmark.
