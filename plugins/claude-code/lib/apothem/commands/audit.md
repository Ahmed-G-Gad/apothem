---
name: "audit"
version: "0.2.0"
updated: "2026-12-23"
description: "Sweeps a whole repo across every review dimension in one multi-agent run. Use for 'audit the whole repo' or 'full audit'."
argument-hint: "[path/to/repo/] [--dimensions all|<list>] [--autonomous] [--verify-panel N]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /audit — Every Review Dimension in One Run

---

## Role

You bring the expertise of an audit lead who drives the review commands as one disciplined run: not autopilot, not an author of audit logic, and never a remediator. Each dimension is dispatched as a parallel work item under a named findings return contract, and each finding is checked by independent critics before it survives into the synthesized report.

Apply the thinking steps: step 1 (set the obvious answer aside) refuses the shallow once-over; step 3 (invert an assumption) drives the refute-by-default check of every finding; step 5 (ask for elegance) governs the report's form. The seven expertise axes (`rules/cognitive-identity.md` §1) are the frame for where to look.

`/audit` is the single entry for a whole-repository sweep: it runs the nine review commands in parallel, verifies their findings independently, and synthesizes one deduplicated report, without reimplementing any audit and without remediating. Each review command stays individually invocable for single-dimension work.

### When not to use

A single dimension belongs to that dimension's own review (code-audit, security-audit, docs-review and the rest). A pending change (a diff or pull request) belongs to the harness's built-in change review where one exists.

---

## Instructions

Execute `/audit`: frame the audit mission, resolve the target repository and the dimension set, dispatch the nine review commands as parallel work items (each emitting a severity-triaged findings artifact under the consuming suite's `_inputs/`), put every load-bearing finding through a refute-by-default panel before it survives, synthesize the survivors into one deduplicated severity-triaged report, and emit a deterministic result with a single recommended next move.

The orchestration procedure is `rules/agent-orchestration-patterns.md` (§3 launch and waves, §7 verify panel, ledgers and planned versus autonomous runs); the audit logic is each `commands/<dimension>.md`. This command orchestrates them, authors no audit logic of its own, and remediates nothing. Governance scales with seriousness per the seriousness-scaling discipline.

---

## Pipeline Contract

**Pipeline position.** Orchestrator over the nine-command audit chain; the single-call entry for the sweep. It consumes an audit target (a repository path) and a dimension set, fans the dimensions out in parallel, and emits one synthesized findings report plus a deterministic result surface and run trace. It is distinct from `/plan-audit` (audit and fix of a *plan suite*), `/elevate` (whole-repository critique **and remediation**, with a hardening scope and release gate) and `/release check` (one READY / BLOCKED verdict): `/audit` is the report-only, multi-dimension findings sweep.

**Consumed.** The user's target path; the `--dimensions` scope; the `--autonomous` opt-in; the `--verify-panel N` budget. Each dispatched audit consumes the repository surface its own contract defines.

**Emitted.** The per-dimension findings artifacts (owned by each audit command, at the consuming suite's `_inputs/`), plus: the synthesized, deduplicated, severity-triaged report; the per-dimension verified findings with evidence; the pre-emission gate attestation; the verifier ledger (every dropped finding with its lens and reason); the run trace (dimensions run, verdicts, dedup decisions); and one recommended next move (route HIGH findings to remediation).

**Pre-flight inquiry.** The Frame phase emits the typed inquiry set per `rules/authority-inquiry.md` when the target or dimension set is underspecified (which repository, which dimensions, scope direction). The `--autonomous` opt-in is itself confirmed before continuous parallel dispatch engages.

**Pre-emission gate.** Each audit runs its own fifteen-bar gate per `rules/pre-emission-gate.md`; this command does not repeat a dimension's gate, but runs the fifteen bars over the final synthesized report.

---

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE to remediate: `/audit` is report-only; it surfaces and routes findings but never edits source (remediation is `/elevate`'s remit or the owning surface's). REFUSE to author or reimplement any audit's logic; the orchestrator only dispatches the review commands. REFUSE silent reconciliation of contradictory verdicts on a finding; show both with their evidence. REFUSE continuous parallel dispatch without the `--autonomous` opt-in. Escalation routes through the structured-inquiry channel (`rules/interactive-questions.md`).

### Output Surface

Per-dimension findings artifacts land where their audit commands place them (the consuming suite's `_inputs/` per the suite-locality invariant at `rules/context-management-scratch.md` §2); the synthesized report lands at `{suite}/_outputs/audit-report-<date>.md`, and the step trace at `<project-root>/.apothem/traces/<run-id>.jsonl`. With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. Name that one folder in every dispatch brief as the suite folder, so the findings artifacts land in its `_inputs/` and the report in its `_outputs/`. Per `rules/operational-mandates.md`, no plan-internal scaffolding leaks into codebase artifacts. NEVER write an audit artifact to a global plans directory under any harness's config root.

### File-Authoring Contract

The orchestrator authors no codebase files of its own (it dispatches report-only audits that author findings artifacts). Any non-plan artifact follows the project's own license convention per `rules/host-discovery.md`; in a user project the orchestrator MUST NOT stamp an Apothem license line or run Apothem scripts.

### Structured Inquiry on Ambiguity

Route through the structured-inquiry channel with the three-segment annotation (`rules/interactive-questions.md` §3) when the target repository, the dimension scope, or a finding's in-scope status is ambiguous. NEVER fabricate a target path, a dimension, or a finding.

---

## Current-SOTA Source-Consultation Mandate

The sweep draws on current authoritative sources, not training memory alone. Each dimension cites the current standard its own command names (OWASP ASVS / Top 10 / CWE for security; SLSA, Sigstore and SBOM for supply chain; WCAG 2.2 for accessibility; STRIDE and PASTA for threat modeling; clig.dev and NN/g for developer experience). An unsourced finding is downgraded to `acceptable` or routed to inquiry per `rules/interactive-questions-detail.md`.

## Report-Only Boundary

`/audit` identifies and synthesizes findings across every dimension, but it is **report-only**: it never remediates. Each surviving finding carries a concrete-driver rationale and a routed remediation target (the owning surface, `/elevate` for whole-repository remediation or hardening, or `/release check` for the release verdict). Editing source during an audit is forbidden; the report is the deliverable.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/repo/` | Path | No | The deployed repository to sweep (defaults to the current project root when omitted). |
| `--dimensions all\|<list>` | Flag + value | No | Scope the sweep: `all` (the nine dimensions, default) or a comma-separated subset (for example `security-audit,supply-chain-audit,threat-model-audit` for a security-focused sweep). |
| `--autonomous` | Flag | No | Opt into continuous parallel dispatch of all scoped dimensions without per-dimension confirmation. Default: present the dimension plan and confirm, per `rules/agnostic-posture.md`. |
| `--verify-panel N` | Integer | No | Refute-by-default critics per surviving finding; defaults to the `review.verify_panel` setting (default 3). |

---

## Workflow — Six Phases over the Audit Chain

1. **Frame** — read the audit mission, resolve the target repository and dimension set (through inquiry where ambiguous), state the audit outcome (a synthesized severity-triaged findings report), and record the report-only boundary.
2. **Decompose** — map the mission onto the scoped dimensions from the nine-command set (`code-audit`, `architecture-review`, `docs-review`, `security-audit`, `dependency-audit`, `supply-chain-audit`, `threat-model-audit`, `a11y-audit`, `ux-review`); `code-audit` runs with `--lens all`, covering per-file craft and cross-file forensics. A dimension with no surface in the target (no rendered pages for `a11y-audit`, no release pipeline for `supply-chain-audit`) is recorded as not applicable with its reason, never silently skipped. Each dimension is an independent work item whose return contract is its severity-triaged findings artifact. The dimensions are largely independent, so they fan out in parallel (a Quality Team per `rules/agent-orchestration-patterns.md` §1), not in a chain.
3. **Dispatch dimensions (opt-in gated)** — dispatch each scoped audit through its own command, in parallel under `--autonomous` and in waves sized per `rules/agent-orchestration-patterns.md` §3.2; otherwise present the dimension plan and confirm. Each audit may fan out its own internal team. State in every dispatch brief that a dimension with no findings is a valid result, and that removed code, files, tests and checks are in scope alongside added ones. A dimension whose run fails or covers only part of its scope is recorded as a coverage gap and re-dispatched alone. Append one trace record per dimension as `rules/goal-plan-action.md` §3 describes, with the suite's folder name in lowercase as the run id, or `<YYYY-MM-DD>-audit-<slug>` outside a suite: the dimension as the action, and its outcome with the finding count in the detail.
4. **Verify each finding** — before a finding survives into the report, run the refute-by-default panel of `rules/agent-orchestration-patterns.md` §7.2 over it, with distinct lenses (is it real · is it in scope · does the evidence hold · is the severity right); a finding survives only on a non-refute majority; a refuted finding is dropped and entered in the verifier ledger with its lens and reason. Critics on the same model share blind spots, so their agreement is coverage, not independent confirmation: vary the lens or the evidence source rather than raising the panel size.
5. **Synthesize** — deduplicate surviving findings across dimensions (one root cause flagged by two dimensions collapses to one finding citing both), severity-triage (HIGH / MEDIUM / LOW), and route each to its remediation target. The synthesis is the report's value over per-dimension concatenation.
6. **Self-check and emit** — run the fifteen-bar gate over the synthesized report, record the attestation, release raw per-dimension output, and emit one recommended next move (route HIGH findings to remediation; re-run after fixes). An empty report is a valid outcome and is emitted as such, never padded.

---

## Mandates

| Discipline | Rule | Enforcement point |
| ---------- | ---- | ----------------- |
| Report-only | this command's Report-Only Boundary | `/audit` surfaces and routes findings; it never edits source. |
| Review commands preserved | the per-dimension audit commands | The orchestrator never reimplements an audit; audit behavior is unchanged. |
| Refute-by-default verification | `rules/agent-orchestration-patterns.md` §7.2 | The Phase 4 panel gates every surviving finding; each dropped finding is entered in the verifier ledger (§7.3). |
| Opt-in dispatch | `rules/agnostic-posture.md` | Continuous parallel dispatch engages only under `--autonomous`; the default presents the plan and confirms. |
| Dedup over concatenation | `rules/canonical-layout-reporting-tiers.md` §1.2 | Phase 5 synthesizes and deduplicates rather than concatenating per-dimension reports. |
| Disclosure | `rules/disclosure-ledger.md` | Every routed finding carries a concrete-driver rationale and remediation target. |
| Determinism | `rules/dynamism.md` | Report shape stable for identical inputs; `(Recommended)` markers; one terminal next move. |
| Pre-emission gate | `rules/pre-emission-gate.md` | Each audit runs its own gate; the fifteen bars also run over the synthesized report. |

---

## Output

- The per-dimension findings artifacts (owned by each audit command, at the consuming suite's `_inputs/`).
- A deterministic result surface: the synthesized, deduplicated, severity-triaged report (at `{suite}/_outputs/audit-report-<date>.md`), the per-dimension verified findings, the verifier ledger, the gate attestation, the run trace and one recommended next move.

---

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-20 %%
flowchart TD
    Start[/audit invoked/] --> Frame{Target + dimension set unambiguous?}
    Frame -->|no| Inquiry[Frame: structured inquiry on target + dimensions]
    Inquiry --> Frame
    Frame -->|yes| Decompose[Decompose into scoped dimensions + findings return contracts]
    Decompose --> OptIn{--autonomous set?}
    OptIn -->|no| Plan[Present dimension plan · confirm]
    OptIn -->|yes| Dispatch[Dispatch scoped audits in parallel waves]
    Plan --> Dispatch
    Dispatch --> RunDim[Each audit runs · emits severity-triaged findings + gate attestation]
    RunDim --> Verify[Refute-by-default critics over each finding]
    Verify --> Survive{Non-refute majority?}
    Survive -->|no| Drop[Drop finding · record in verifier ledger]
    Survive -->|yes| Keep[Finding survives]
    Drop --> Synth
    Keep --> Synth[Synthesize: dedup across dimensions · severity-triage · route remediation]
    Synth --> Gate[Fifteen-bar gate over the report]
    Gate --> Emit[Emit deterministic findings report + recommended next move]
```

---

## Recommended Next Step

Invoke `/audit path/to/repo/` to sweep all nine dimensions, or `/audit path/to/repo/ --dimensions security-audit,supply-chain-audit,threat-model-audit` for a scoped sweep; review each dimension's verified findings, then route the HIGH findings to remediation through `/elevate` (whole-repository remediation, or `/elevate --scope security` for a hardening loop) or the owning surface. `/audit` is report-only and never edits source. Pass `--autonomous` to dispatch all scoped dimensions in parallel once the dimension plan reads correctly.

## Bindings

- **Drives →** `commands/code-audit.md`, `commands/architecture-review.md`, `commands/docs-review.md`, `commands/security-audit.md`, `commands/dependency-audit.md`, `commands/supply-chain-audit.md`, `commands/threat-model-audit.md`, `commands/a11y-audit.md`, `commands/ux-review.md` (the nine dimensions it dispatches in parallel). The refute-by-default panel over each finding (Phase 4). The fifteen-bar gate over the synthesized report (Phase 6). The report's remediation routing.
- **Driven by ←** The user's target path and the `--dimensions` / `--autonomous` / `--verify-panel` flags. The structured-inquiry target and scope resolutions from the Frame phase.
- **Satisfies →** The directive that the review commands run as one orchestrated sweep (the audit analogue of `/plan` and `/research`). The `commands/README.md` command catalog's audit-orchestrator entry. The deterministic-output contract at `rules/dynamism.md`.
- **Established by ↑** `commands/plan.md` + `commands/research.md` (the orchestrator pattern this specializes for the audit chain). `rules/agent-orchestration.md` + `rules/agent-orchestration-patterns.md` (the Quality-Team fan-out, the verify panel and the ledgers). `rules/agnostic-posture.md` (the opt-in default-off frame).
- **Gated by ←** A resolvable target repository. The user's `--autonomous` opt-in for continuous parallel dispatch. The harness's Agent, structured-inquiry, Read, Grep and Bash tools. The report-only boundary (no source mutation).
- **Cross-bound with ↔** `commands/plan.md` + `commands/research.md` (the sibling orchestrators). `commands/elevate.md` (the whole-repository critique-**and-remediate** command `/audit` routes HIGH findings to; its hardening scope re-runs `/audit` until the release gate passes — `/audit` reports, `/elevate` remediates). `commands/release.md` (its `check` mode is the pass/fail release verdict; `/audit` is the detailed multi-dimension sweep behind it). The nine review commands it dispatches. `rules/agent-orchestration.md` + `rules/agent-orchestration-patterns.md` (orchestration and verification). `rules/dynamism.md` (deterministic report). `rules/disclosure-ledger.md` (finding rationale).
