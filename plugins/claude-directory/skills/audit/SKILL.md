---
name: "audit"
description: "Sweeps a whole repo across every review dimension in one multi-agent run. Use for 'audit the whole repo' or 'full audit'."
argument-hint: "[path/to/repo/] [--dimensions all|<list>] [--autonomous] [--verify-panel N]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/` and `skills/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. This is Apothem's text-only edition. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /audit — Every Review Dimension in One Run

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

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

> Full text in `references/pipeline-contract.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Consumed; Emitted; Pre-flight inquiry; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/foundational-stanzas.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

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

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Recommended Next Step

Invoke `/audit path/to/repo/` to sweep all nine dimensions, or `/audit path/to/repo/ --dimensions security-audit,supply-chain-audit,threat-model-audit` for a scoped sweep; review each dimension's verified findings, then route the HIGH findings to remediation through `/elevate` (whole-repository remediation, or `/elevate --scope security` for a hardening loop) or the owning surface. `/audit` is report-only and never edits source. Pass `--autonomous` to dispatch all scoped dimensions in parallel once the dimension plan reads correctly.
