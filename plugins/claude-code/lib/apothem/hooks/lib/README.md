# hooks/lib

> **Role.** Dispatcher support — the shell stubs that locate an interpreter and
> hand off to the dispatcher, plus the shared Python helpers the hook scripts
> import.

The Claude Code plugin's `hooks.json` runs `bootstrap.sh` through `bash` for
every hook. The Claude Code CLI install's `settings.json` hook entries
instead invoke an install-resolved absolute interpreter on `../dispatch.py`
directly (the `${PYTHON_BIN}` placeholder is substituted at install time), so
the bootstrap stubs are not on that surface's critical path.

## Files

| File | Purpose |
|------|---------|
| `bootstrap.sh` | Shell bootstrap stub — resolves the installed hook tree from the stub's own location (never from the opened project), sources the interpreter locator, and `exec`s the dispatcher with `-E -s`. The plugin's entry path. |
| `find-python.sh` / `find-python.ps1` | Python interpreter locators — find a real interpreter on PATH (rejecting zero-byte Store launcher shims, enforcing the version floor). The version probe also runs with `-E -s`. |
| `find-pwsh.sh` / `find-pwsh.ps1` | PowerShell interpreter locators. |
| `events.py` | Single source of truth for the supported hook-event vocabulary, imported by the dispatcher and handlers. |
| `stdin_json.py` | Shared hook stdin JSON reader. Several handlers need the harness's event payload; this is the one canonical reader they consume, so the read path — and its behavior on absent, empty, or malformed stdin — cannot drift between them. |
| `log.py` | Shared logger factory for the hook scripts. |
| `resolve_root.py` | Project-root resolution for the Apothem ecosystem. |
| `message_text.py` | Strips the maintainer-only parts of a message file (whole-line HTML comments and the `## Bindings` section) before the text reaches the assistant, and extracts and fills a guard's short `## Advisory` template. |
| `state_dir.py` | Per-user state directory (mode `0700`) and safe per-session file keys for the stateful handlers; resolution order `APOTHEM_HOOK_STATE_DIR`, `CLAUDE_PLUGIN_DATA/state`, `XDG_STATE_HOME/apothem`, then the platform default. Shared state the status line writes for the hooks (`shared=True`) skips `CLAUDE_PLUGIN_DATA/state`. |
| `orchestration_settings.py` | Standard-library reader for the profile's `orchestration` block (`~/.config/apothem/profile.yaml`). Merges each value onto `DEFAULTS`, which a test holds equal to the profile schema's defaults, falls back to the default for a value of the wrong type, and builds the one-line setup notice the session-start hook shows. The compaction tracker and the usage pause read their limits through it. |
| `user_instructions_state.py` | Compares the version of `user-instructions.md` beside the profile with the version the running tool's instruction file names, and builds the one line that sends the session to the user's file when the tool's copy is old or missing. Standard library only; a test holds its digest and paths to `apothem.lib`. |
| `vendor_contract.py` | Per-vendor hook contracts, selected by `dispatch.py --contract <id>` (`claude`, `codebuddy`, `devin`, `grok-build`, `copilot`, `kiro`). Each row maps the vendor's event and tool spellings and payload keys onto the Claude shape the handlers read, rewrites the handler's envelope into the shape the vendor reads (the envelope as written, bare text, `{"additionalContext"}` or `{"additional_context"}`), drops an event the vendor does not hand to the model, and keeps one SessionStart marker per (session, source), shared by the vendor's own command and the Claude Code copy it imports, for Grok Build and Devin Local. Standard library only; it carries no decision, so the dispatcher stays advisory. The default command line imports it only for a SessionStart under Grok Build or Devin Local. |
| `__init__.py` | Package marker. |

## Operating in this folder

- **Fail-open on the critical path.** The stubs use `set -u` (not `-euo pipefail`) and an `ERR` trap that emits a JSON diagnostic envelope and exits 0, so a missing interpreter or dispatcher never stalls the harness. Preserve every explicit diagnostic-envelope branch; `-e` would short-circuit them.
- **Locators are paired across `.sh` and `.ps1`.** `find-python` and `find-pwsh` come in both shell families. A change to one is mirrored in its counterpart in the same change, so behavior does not differ by platform. The bootstrap stub is `bootstrap.sh` only.
- **Every interpreter start passes `-E -s`.** A hook runs in whatever folder the harness opened, and an empty `PYTHONPATH` entry stands for that folder, so without `-E` (no `PYTHON*` variable is read) a `sitecustomize.py` or `json.py` there would load into the hook; `-s` leaves out the user's site-packages. The hook code uses only the standard library and its own folder, and the dispatcher reads its payload as UTF-8 itself, because `-E` also turns off `PYTHONUTF8` and `PYTHONIOENCODING`. Keep both flags on any new start, the locator probes included.
- **Per-platform startup budgets bound the stubs:** the POSIX-bash stub carries the tightest budget; the Windows Git-Bash/mingw64 path carries a wider budget because its interpreter startup dominates; the interpreter locator sits inside the stub budget. Keep stub work minimal — resolve, locate, `exec`; do not add per-invocation overhead.
- **The event vocabulary lives in `events.py`** and is imported, never duplicated, by the dispatcher and handlers.
- `bootstrap.sh` and `find-pwsh.sh` open with `#!/usr/bin/env bash`; `find-python.sh` is POSIX `sh` (`#!/bin/sh`) so a `curl … | sh` installer can dot-source it.
- Validate shell changes with `shellcheck hooks/lib/*.sh` and `Invoke-ScriptAnalyzer` over the `.ps1` stubs; validate Python helpers with `python -m ruff check`, `python -m mypy`, and `python -m pytest`. Surface any unresolved decision as `TODO(clarify): ...`.

## Related

- [`../`](../) — the hook runtime (`dispatch.py`, handlers, `messages/`) these stubs and helpers support.
- [`../../benchmarks/bench_hooks.py`](../../benchmarks/bench_hooks.py) — the per-event runtime benchmark whose budget the stub startup sits inside.
