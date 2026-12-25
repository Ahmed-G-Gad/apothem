---
name: "performance-discipline"
description: "Per-class performance budgets with quantitative pass/fail gates — each performance-sensitive class of the host project's work carries a budget read from its own configuration, a measurement boundary, and a verifier that exits zero on compliance; exceedances surface as findings. Closes the Performance axis of the seven expertise axes."
pathFilter: "**/hooks/**, **/tools/**, **/tests/**, **/agents/**"
alwaysApply: false
---

# Rule: Performance Discipline

## Purpose

Give every performance-sensitive part of a project a measured budget and a gate that checks it; close the Performance axis of the seven expertise axes at `rules/cognitive-identity.md` §1. The budgets are the host project's own: they come from its configuration, never from numbers written into this rule.

## Obligations

### 1. Per-Class Performance Budgets

Group the project's performance-sensitive work into classes (request handlers, hooks, batch jobs, test runs, builds, start-up, analysis pipelines, model training runs — whatever the project has). For each class, record four things in the project's configuration or contributor documentation:

| Field | Meaning |
|---|---|
| Budget | The ceiling (time, memory, cost or size), read from the project's settings or performance configuration |
| Measurement boundary | Exactly where the measurement starts and stops |
| Verifier | The command that measures it and exits 0 within budget, non-zero over it |
| Reason | The measured baseline or external limit (a host timeout, a service-level target) the budget derives from |

Where the project has no budgets yet, measure first and propose them as a question per `rules/authority-inquiry.md`; never invent one.

### 1.1 Shell-Execution Sub-Budgets

Short-lived scripts on a hot path (start-up stubs, hook wrappers, interpreter locators) get their own sub-budget inside their parent class, so the parent's budget is left for the real work. Platforms with different process start-up costs get separate rows rather than one budget that is wrong on one of them. A linter's verifier exits non-zero on a finding as well as on a timeout; the per-linter exit behavior is in `rules/code-craft-shell.md` §7.

### 2. Quantitative Gates

Every change touching a class runs its verifier; exit 0 attests budget compliance. A budget exceedance surfaces as a high-priority finding under the Performance axis and is recorded for closure tracking.

### 3. Benchmark Suite

Each class has a benchmark entry point that runs its representative workload, measures runtime (optionally peak memory), compares the result against the budget from configuration, and prints a measured-versus-budget line. A benchmark that could not run reports "not measured", never a pass.

### 4. Budget Changes

The user MAY change a budget; each change cites a concrete driver (a measured workload increase, an infrastructure change, a dependency upgrade, or a rule citation) and is recorded with the new measurement.

## Seriousness Scaling

| Level | Performance Discipline |
|-------|------------------------|
| EXPLORING | Measurements logged in `memory/expertise-gap-log.md`; budgets advisory only |
| PERSONAL_USE, SHARED | Per-class budgets enforced at the verifier level; budget exceedances surface as high-priority findings |
| PUBLIC_LAUNCH | Full enforcement + benchmark-suite gating in the CI pipeline |

## Anti-Patterns

- **DON'T** measure runtime without a budget — **BECAUSE** observation without a gate doesn't prevent regression.
- **DON'T** set budgets without measurement — **BECAUSE** speculative budgets either over-approve or block valid work.
- **DON'T** suppress budget exceedances without a recorded rationale — **BECAUSE** silent suppression compounds technical debt invisibly.

## Enforcement

Path-filtered (the four glob entries in this rule's `pathFilter` field), scaling per the table above. The single home for per-class performance budgets and quantitative gates across the Performance axis of the seven expertise axes.

## Bindings

- **Drives →** ● Every artifact-class touch under the path-filter — the per-class budgets of §1, read from the host's configuration, set a quantitative ceiling. ● Every benchmark-suite invocation (the §3 verifier specification). ● Every budget-exceedance routing to `memory/expertise-gap-log.md` for closure tracking. ◐ The CI pipeline's release-tier benchmark gating.
- **Satisfies →** ● The Performance axis declared in `rules/cognitive-identity.md` §1's seven expertise axes. ● The host's external limits (host timeouts and service-level targets the §1 budgets derive from).
- **Established by ↑** ● `rules/cognitive-identity.md` §1 (the seven expertise axes declare the Performance axis this rule operationalizes). ● The host project's performance configuration (where its budgets live).
- **Gated by ←** ● The path-filter (the four glob entries: hooks/, tools/, tests/, agents/) — this rule activates only on matching artifact touches. ● `rules/cognitive-identity.md` owning-expert role declaration.
- **Cross-bound with ↔** ↔ `rules/cognitive-identity.md` (the seven-expertise-axes declaration this rule closes). ↔ `memory/expertise-gap-log.md` (per-axis amendment ledger; budget exceedances route here per §2). ↔ `rules/code-craft-python.md` (the per-class performance budgets apply to Python artifacts under this rule's path-filter). ↔ `rules/code-craft-shell.md` (§7 linter exit behavior; the shell sub-budgets of §1.1 govern its runtime). ↔ `rules/token-budget-discipline.md` (the budget methodology).
