# benchmarks

> **Role.** Per-class performance benchmark drivers. Each script runs an artifact class's representative invocations, measures runtime, compares against the class budget declared in `rules/performance-discipline.md` §1, and exits with a verdict code and a measured-vs-budget line.

## Files

| File | Purpose |
|------|---------|
| `bench_hooks.py` | Hook-chain end-to-end benchmark. Runs every `shell: bash` command `hooks/hooks.json` registers, as written, on a real event payload per event and matcher (a `Write` of `app.py`, an `ls -la`, a two-option question, …), and reports per chain the median total time, the slowest command, and the context characters injected. `--event=<name>` selects one event; `--json` prints a report. |
| `bench_tests.py` | Test-suite runtime benchmark against the per-suite budgets (full suite and per-module). |
| `bench_agents.py` | Agent-spawn budget anchor. Not measured: a spawn needs a host harness and a model call, so it reports `NOT MEASURED` and exits 3. Not part of `make benchmarks`. |
| `bench_install.py` | Install-all resolution-sweep runtime benchmark against the dry-run install-all budget (propagation-rule + capability-projection resolution across every adapter, no filesystem mutation). |
| `bench_validate_ecosystem.py` | Verify-ecosystem-sweep runtime benchmark against the composite and per-check budgets. |
| `__init__.py` | Package marker. |

## Conventions

- Budgets are the maintainer's editorial choice at apply time; the recommended baselines align with the hook-timeout values in the harness configuration and `rules/performance-discipline.md` §1.
- Budget exceedances surface as high-priority Performance-axis findings.

## Operating in this folder

- **Budget constant is the single source.** Each driver declares its class's budget as a module-level `Final` constant; it stays aligned with the budget table in `../rules/performance-discipline.md` §1 and the harness hook-timeout values — a budget change is mirrored in both places in the same change-set.
- **Exit code is the verdict.** `0` pass, `1` over budget, `2` error (the target is missing, or the measured run did not execute: a non-zero exit, a hook command that cannot run as registered, a fail-open diagnostic envelope, or output that is not JSON), `3` not measured (nothing is wired to measure, or no hook is registered for the event). A driver never reports a pass for a run that did not execute the real code.
- **Measure the real path.** `bench_hooks.py` runs the registered commands as a harness does (`bash -c <command>` with `CLAUDE_PLUGIN_ROOT` at the repository root), with a fresh session id, `HOME`, `TMPDIR` and project directory per run. It times the bootstrap, interpreter discovery, the dispatcher, the handler and the emission, not a `--help` start-up.
- **Path resolution is anchored relative to `__file__`** (the drivers sit four parents below the repository root); do not hard-code an absolute path.
- **Adding a driver:** declare the class's budget constant, implement the measurement against the representative invocation, and return the exit-code verdict with a delta line on FAIL. **Revising a budget:** cite a concrete driver (measured workload increase, infrastructure change, dependency upgrade, or rule citation) and update the rule table in the same change-set.
- Validate a change with `python -m ruff check`, `python -m mypy` for the in-scope modules, and `python -m pytest tests/unit/test_benchmarks.py`.

## Performance audit

A full performance audit of a checkout measures every budget class, explains each exceedance and names the one fix that unlocks the most. It is contributor tooling for this repository; a user project profiles its own code with its own profiler.

1. **Inventory.** Confirm each driver exists and exposes the invocation form in the Verifier column of `rules/performance-discipline.md` §1, plus `src/apothem/hooks/lib/bootstrap.sh` (the shell sub-budget) and `src/apothem/conformity/gate.py` (the per-dispatch budget). A driver the budget table names but the folder lacks is a gap, not a pass.
2. **Budgets.** Read the per-class budget table in `rules/performance-discipline.md` §1; it is the only source of budget values. A budget the maintainer amended since the rule's last revision (§4) is confirmed, never adopted silently.
3. **Measure.** Run each class, one class per worker when running them in parallel, and record the measured value, the budget, the delta and the exit code:

   | Class | Verifier | Subjects |
   | ----- | -------- | -------- |
   | Hook handler | `python src/apothem/benchmarks/bench_hooks.py --event=<name>` | PreToolUse · PostToolUse · UserPromptSubmit · Notification (10 s); SessionStart · PreCompact · PostCompact (30 s); Stop (60 s) |
   | Verify-ecosystem | `python src/apothem/benchmarks/bench_validate_ecosystem.py [--check=<name>]` | Composite (30 s); each check (5 s) |
   | Conformity gate | `python -m apothem.conformity.gate <file>` timed | One-file dispatch (1 s); sweep over `rules/**` (30 s) |
   | Test suite | `python src/apothem/benchmarks/bench_tests.py --module=<path>` | Each module (10 s); the full suite (60 s) |
   | Agent spawn | `python src/apothem/benchmarks/bench_agents.py --pattern=<name>` | Reports `NOT MEASURED` (exit 3) without a host harness: record it as a gap, not a failure |
   | Install-all | `python src/apothem/benchmarks/bench_install.py` | Dry-run resolution across every adapter (0.25 s) |
   | Shell | `bash src/apothem/hooks/lib/bootstrap.sh SessionStart` timed | Bootstrap stub (500 ms; 1500 ms under Git Bash on Windows); interpreter locator (200 ms); shellcheck (5 s); ruff check (5 s) |

4. **Explain.** Decompose each exceedance by the USE method: **utilization** (how busy the resource is; hook handlers and shell stubs are dominated by interpreter start-up), **saturation** (queued work it cannot serve; a parallel test run saturates when workers exceed cores), **errors** (retries, timeouts, failed validations). Name the binding constraint: the class whose fix unlocks the most downstream paths, which is rarely the most-exceeded one (shell start-up is the floor under every hook handler). The conformity gate's per-matcher work is a fraction of a millisecond against roughly half a second of interpreter start-up, so start-up, not dispatch, binds there.
5. **Classify** mechanically from the measured exceedance: **HIGH** above 100 % (more than twice the budget; timeouts fire under load), **MEDIUM** from 25 % to 100 % (fix before release), **LOW** up to 25 % (within margin; record for trend tracking).
6. **Report** per class a table `Subject · Budget · Measured · Delta · Severity · USE axis`, then each finding as `PERF-<N>: <subject> <delta>% over budget` with its driver and suggested fix, then the binding constraint. Never invent a budget, guess a driver's invocation form, or classify without the measured percentage.

## Related

- [`rules/performance-discipline.md`](../rules/performance-discipline.md) — the per-class budget table the drivers verify.
- [`hooks/`](../hooks/) — the hook handlers `bench_hooks.py` measures, and `hooks/hooks.json`, the chain it runs.
- [`scripts/dev/collect_metrics.py`](https://github.com/ahmed-g-gad/apothem/blob/main/scripts/dev/collect_metrics.py) — records `bench_hooks.py --json` as `hook_e2e_ms` in the CI metrics artifact.
