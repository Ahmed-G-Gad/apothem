# cli

> **Role.** The `apothem` command-line surface — the host-agnostic AI harness configuration manager. Reached via the module surface `python -m apothem`; `pyproject.toml` intentionally declares no console script. A bare `apothem` command exists only where an install path provides a launcher (the npm shim's `bin/apothem.mjs`, or the one-shot installers).

## Files

| File | Purpose |
|------|---------|
| `__init__.py` | Thin assembly layer: defines the `main` group, re-exports the patchable helper seam (the shared helpers the test suite patches through `apothem.cli.NAME`), and imports the `_cmd_*` modules for their registration side effects. |
| `_helpers.py` | Shared constants, the structured CLI-error type, the adapter protocol + load helpers, profile read/write, lifecycle-envelope builders, harness selection, project-root resolution, `AliasedGroup`, and the drift/plan helpers. |
| `_epilogs.py` | The per-subcommand `--help` epilog strings. |
| `_materialize.py` | The shared install/update materialization orchestrators (`_materialize`, `_dry_run_materialization`). |
| `_presence_gate.py` | The tool-presence check of `install`, `quickstart` and `update`: resolves the override (`--include-absent`, then `APOTHEM_INCLUDE_ABSENT`, then the profile's `install` block), skips a batch's harnesses whose tool is not found and reports them, refuses a named one with `harness.tool_absent`, and raises `harness.none_present` when a batch finds no tool; `update` keeps an installed harness. Probes the machine; writes nothing. |
| `_clean_slate_phase.py` | The `install --clean` phase: the clean-slate removal, then the profile and the standing instructions beside it written back only when that removal took them, through the same link check as every other profile write; a restore that cannot be written names the copy that holds the file, and a removal that stops partway writes the profile back before it names the backup folder. |
| `_ledger_state.py` | The check that stops `install`, `update`, `diff` and `rollback`, and fails `verify` and `uninstall` for the harness, when its install ledger is damaged or cannot be opened, for writing too where the command adds a record: the error names the file and the fix. Writes nothing. |
| `_user_level_report.py` | What the shared user-home folders mean for CLI output: the folders a project-scope install writes outside `--project` (the install note and the batch preview), which installs use a folder now and its owner of record, what an uninstall keeps because another install still uses it, and why `verify` failed for a user-home folder. Reads the install ledger and the manifest; writes nothing. |
| `_missing_block_report.py` | What a file that lost Apothem's managed block means for `verify` and `doctor` output: the files of a harness's install that must hold the block and do not, and the phrase that names each. Reads files and the install ledger; writes nothing. |
| `_stray_begin_report.py` | What Apothem markers left to fix by hand mean for `verify` and `doctor` output: the files of a harness's install that hold a BEGIN marker with no END marker, two or more whole blocks, or marker pairs Apothem cannot tell from the operator's text, and the note that names each file with each block or pair, its lines and the fix (for a BEGIN marker with no END marker, delete that line and the old Apothem text below it). Reads files and the install ledger; writes nothing. |
| `_group.py` | Group plumbing that loads without the materialization stack: the root group that imports each command module on first use (with the static command summaries the root `--help` renders), the usage-error contract (exit 64, JSON error envelope), context settings, and UTF-8 stdio setup. |
| `_common_flags.py` | Shared Click options plus the console factory used across CLI commands. |
| `_json_formatter.py` | JSON-output helper for the CLI (machine-readable command output). |
| `_cmd_install.py` | The `install` **and `quickstart`** commands. `quickstart` is the guided profile → preview → install path and shares this module's materialization machinery, so it lives beside `install` rather than in a module of its own. |
| `_cmd_uninstall.py` | The `uninstall` command. |
| `_cmd_update.py` | The `update` **and `rollback`** commands. `rollback` restores a harness to the state before an install pass recorded in the install ledger, from that pass's backups, so it shares this module's ledger and backup handling. |
| `_cmd_verify.py` | The `verify` command. |
| `_cmd_status.py` | The `status` command. |
| `_cmd_diff.py` | The `diff` command. |
| `_cmd_harnesses.py` | The `harnesses` command group. |
| `_cmd_profile.py` | The `profile` command group. |
| `_instructions_report.py` | The work of `profile instructions`: saves the user's standing instructions, reports which tools have the current text, and finds a paragraph that also stands outside Apothem's block. |
| `_cmd_doctor.py` | The `doctor` command. |
| `_doctor_hooks.py` | Harness-neutral hook probe for `doctor`. It reads the files the install at the root doctor checks wrote (that root's install ledger record, under any spelling of that folder: the harness folder, or the `--project` root) and takes each hook command from the keys the tool itself reads (`command`; GitHub Copilot's `powershell` or `bash` first; Codex's `commandWindows` on Windows; an `args` list for Claude Code only), dropping a leading PowerShell `&` on Windows only. A user-scope harness's files are read as they are. A project hook command is started only when it runs known code: the interpreter the install recorded (`python_bin`, outside the project) or the running Python, options that run no code, the recorded dispatcher in a folder that matches the recorded checksums and holds no link and no other Python file, and Apothem's `--contract` names. Any other project command is reported as `hook.unchecked`, and a trusted interpreter or dispatcher that is gone as `hook.start_failed`, with nothing started. A trusted path that cannot be looked up is reported as `hook.unchecked` too. Each interpreter, options and script is started once with a no-op payload. |
| `_doctor_hook_text.py` | Text and JSON helpers for the `doctor` hook probe: path spellings, control-character spelling, the per-tool command and `args` keys that decide whether a handler is Apothem's, the places a project hook file holds handlers, a user-scope walk that keeps its own stack (so a deeply nested file cannot exhaust the call depth), a hook-folder walk that never follows a link, a block-wise checksum, and a hook-file read capped at 4 MB. It starts no program. |
| `_cmd_migrate_workspace.py` | The `migrate-workspace` command. |
| `_cmd_completion.py` | The `completion` command (shell-completion script emission). |
| `_cmd_routing.py` | The `routing` command group (`routing evaluate`: token use and relative cost by model tier from session transcripts). |
| `_cmd_learning.py` | The `learning` command group (`learning review`: turns the signals the opt-in learning loop captured into lessons files and draft skills). |
| `_cmd_backups.py` | The `backups` command group (`backups prune`: on-demand retention of the install backups and ledger). |
| `reference_export.py` | Deterministic JSON exporter for source-generated documentation reference — introspects the CLI command tree, the conformity validator modules and the harness registry. Runnable via `python -m apothem.cli.reference_export <kind>`; spawned by `site/scripts/update-reference-inventory.mjs` and the docs-drift CI gate. |
| `completions/` | Shell completion scripts: `apothem.bash`, `apothem.zsh`, `apothem.fish`, `apothem.ps1`. |

## Conventions

- The propagation domain model (`propagation.py` loader + `propagation-manifest.yaml` contract) lives in the shared [`lib/`](../lib/) package, not here — harness adapters consume it without importing the presentation-layer cli package.

## Operating in this folder

- **Layer boundary.** The CLI consumes the propagation domain and the harness registry; it does not host them. New presentation-only helpers belong here; new domain logic belongs in the shared [`lib/`](../lib/) or per-harness packages.
- **Strict-typed surface.** This package sits inside the `mypy --strict` scope (`src/apothem/cli/`). Keep modern typing — `list[T]` / `dict[K, V]` / `X | None`, `typing.Protocol` for structural typing, `typing.cast()` to narrow `Any`.
- Snake_case modules; private/shared helpers use a leading underscore (the `_common_flags`, `_json_formatter` pattern). Ambiguity the evidence does not settle is surfaced through structured inquiry or a `TODO(clarify)` marker — never invented.
- **Adding a command/helper:** author it as a `.py` module under this package, wiring it into the command tree rather than as a free-standing script. Preserve the JSON-output path for any machine-readable command.
- **A documented public CLI surface change** (a command, a flag, an environment variable) updates its `site/content/docs/` page in the same change-set.
- Validate with `python -m ruff check` and `python -m ruff format`, `python -m mypy` (bare — naming a path overrides the `[tool.mypy] files` key and drops the sibling packages from strict checking), then `python -m pytest`, then `python -m apothem.conformity.gate --all .`.

## Related

- [`lib/`](../lib/) — the shared package hosting the propagation domain model + manifest.
- [`harnesses/`](../harnesses/) — the per-harness adapters that consume the propagation manifest via the shared install driver.
