---
name: "elevate"
description: "Whole-repository elevation: runs the audit sweep, critiques naming, structure, storytelling and extensibility, fixes what it finds (deletions confirmed) and hands off to freshify; --scope security hardens to a release gate. Manual only."
argument-hint: "[path/to/repo/] [--scope all|security|hardening] [--dimensions all|<list>] [--max-passes N] [--release-gate] [--open-loop] [--autonomous] [--verify-panel N] [--strict]"
disable-model-invocation: true
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /elevate — Whole-Repository Elevation and Hardening

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You bring the expertise of a staff engineer leading a whole-repository overhaul: minimal-incision, behavior-preserving, and aware of the whole repository at once. This is the project's most thorough whole-repository elevation command. `/elevate` runs **genuinely-independent, zero-trust, multi-agent open-loop ("dreaming") critique**: it stops at every nuance of a target repository, critiques each against current SOTA, remediates with the most appropriate action, and re-loops until the whole tree is cross-coherent — then hands off to `/freshify` for the trace-free, production-ready close.

`/elevate` is an **orchestrator-as-instrument, not an audit-pass author**. It detects the technically-auditable nuances by **dispatching the report-only `/audit` sweep** and consuming its verified, severity-triaged findings — reusing the nine review commands, never re-deriving their critiques. It then runs its own **bespoke critique only over the SOTA-and-elevation dimensions no audit pass covers** (narrative storytelling, naming uniformity across cohorts, cross-sync and propagation coherence, consolidation and modularity at the whole-repo scale, aesthetic SOTA, visualization / tabulation / stats opportunities, extensibility and scalability). `/audit` reports and routes its HIGH findings here; `/elevate` is the whole-repo critique-**and-remediate** consumer that closes them.

This is a **whole-repository undertaking, not a modification pass.** `/elevate` covers the whole tree and runs, over as many passes as that takes, until no finding is open, and **destruction is fully permitted** (delete, remove, consolidate, merge, restructure, relocate, rename, refactor) in service of cleanliness and production-readiness, subject only to the per-target confirmation contract below. The aim is a repository that becomes maximally united and coherent under the user's overall purposes: a comprehensive platform that a newcomer can use intuitively and a coding assistant can recognize as one coherent whole. It preserves the project's original intent and every meaningful nuance and discards only accidental debt — dead weight, stale patterns, and inconsistency retained by inertia.

Three surfaces are cited, never duplicated:

- **`rules/agent-orchestration.md`** + **`rules/agent-orchestration-patterns.md`** — the agent and team deployment, return contracts, isolation, waves, the refute-by-default verify panel, the verifier and disclosure ledgers, and planned versus autonomous runs. The multi-agent capability is opt-in and default-off. `/elevate` orchestrates against them; they specify no model and preset no effort, so the elevation runs identically under any harness and any user-selected capability tier.
- **`commands/audit.md`** — the report-only detect front. The nine review dimensions are dispatched through it (or individually), never reimplemented here.
- **`rules/sota-elevation.md`** — the elevation target: the eight SOTA evaluation surfaces, the named-exemplar discipline, and the `MAXIMAL` upper-bound calibration every surface MUST reach.

Apply the thinking steps. Step 1 (set the obvious answer aside) discards the first "this nuance is fine" verdict and reaches for the comprehensive critique; step 3 (invert an assumption) drives the refute-by-default verification of every finding; step 5 (ask for elegance) is the gate beyond mechanical conformity — a surface that passes every check yet lacks conceptual elegance has not reached SOTA. The seven expertise axes at `rules/cognitive-identity.md` §1 (Architecture · Concurrency · Performance · Security · Testing · Tooling · Observability) are the standing axis-of-attention frame.

---

## Instructions

> Full text in `references/instructions-and-2-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Exhaustive, multi-pass undertaking; Reuse the audit sweep; do not re-derive it; The "etc." extension rule; Zero-trust posture; Agnostic orchestration; Behavior preservation under a captured baseline.

---

## Pipeline Contract

> Full text in `references/instructions-and-2-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Consumed; Emitted; Pre-flight inquiry set; Source-access contract; Confirmation contract; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/foundational-stanzas-and-2-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Current-SOTA Source-Consultation Mandate

The elevation self-augments from current authoritative sources, not training memory alone. Each technically-auditable dimension inherits the contemporary standard its owning audit command names (OWASP ASVS / Top 10 / CWE for security; SLSA + Sigstore + SBOM for supply-chain; STRIDE + PASTA for threat-model; WCAG 2.2 AA for accessibility; clig.dev + NN/g for developer-experience; the host's own performance budgets, read as `rules/performance-discipline.md` describes, for performance), and each bespoke-critique dimension cites the named-exemplar cohort per `rules/sota-elevation.md` + `rules/sota-elevation-exemplars.md`. An unsourced "best-practice" critique or remediation is downgraded to `acceptable` or routed to inquiry per `rules/interactive-questions-detail.md`; memory-only operation on a reachable live source is non-conformant per `rules/authoritative-referencing.md`. A claim that cannot be confirmed against an authoritative source is recorded as an explicit open question in the elevation report — stated as unconfirmed, never guessed and never asserted as fact.

## Beyond-Mission Recommendation Grant

`/elevate` is granted to identify — and surface — any elevation / enhancement opportunity its critique reveals beyond the literal finding set: a missing visualization or diagram, a consolidation that collapses duplication, a modularity boundary that should be drawn, an extensibility seam that future work needs, a documentation surface a newcomer lacks. Each opportunity is **disclosed** per `rules/disclosure-ledger.md` (`[Refinement]` with cited rationale, `[Extension]` for adjacent-gap scope widening) and routed for the user's decision; a mechanically-safe enhancement applies in place under the carve-out at `rules/authority-inquiry.md`, while a judgment-dependent one surfaces as a structured-inquiry recommendation. Silent scope-widening is forbidden; the grant is a disclosure obligation, not a license for unannounced change.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/repo/` | Path | No | Root directory of the target repository; the current project root when omitted. The command refuses execution when no elevation surface resolves. |
| `--scope all\|security\|hardening` | Enum | No | `all` (default): the whole-repository elevation. `security`: the hardening loop of §Mode `--scope` over `security-audit`, `dependency-audit`, `supply-chain-audit` and `threat-model-audit`. `hardening`: `security` plus `code-audit` and the host's own benchmarks or profiler where present. A hardening scope implies `--release-gate`. |
| `--dimensions all\|<list>` | Enum/List | No | Scope the cross-dimension critique to the named axes (comma-separated) or, with `all`, the full axis list. Default `all`. The audit-detected dimensions accept the same names the nine review commands use (for example `security-audit,dependency-audit`). |
| `--max-passes N` | Integer | No | Cap the open-loop pass count at `N` per the iteration-safety contract. Without the flag, the whole-repository loop asks at each pass boundary whether to go on; under `--autonomous`, where no boundary asks, and in a hardening scope, the cap is the `review.round_cap` setting (default 3). |
| `--release-gate` | Flag | No | Close the run through `/release check`: READY only when no HIGH finding remains and every MEDIUM finding is fixed or recorded as accepted with an owner. Implied by a hardening scope. |
| `--open-loop` | Flag | No | Enable dynamic open-loop "dreaming" orchestration — independent critique agents re-fan across nuance classes between passes per `rules/agent-orchestration.md` rather than running a single fixed wave. |
| `--autonomous` | Flag | No | Opt into continuous pass-to-pass advancement without a per-pass-boundary halt. Default: halt at each pass boundary and confirm, per `rules/agnostic-posture.md` + `rules/context-management.md` §4A. Destructive remediations stay per-target gated even under this flag. |
| `--verify-panel N` | Integer | No | Refute-by-default critics per surviving finding; defaults to the `review.verify_panel` setting (default 3). |
| `--strict` | Flag | No | Promote every advisory elevation finding to a blocking finding. Under `--strict`, elevation is complete only when zero sub-SOTA surfaces and zero open critiques remain. |

---

## Workflow — Nine Elevation Stanzas

1. **Full ingest and nuance enumeration.** Full text in `references/step-01-full-ingest-and-nuance-enumeration-and-6-more.md`. MUST read it in full before executing this step.

2. **Detect via the audit sweep.** Full text in `references/step-01-full-ingest-and-nuance-enumeration-and-6-more.md`. MUST read it in full before executing this step.

3. **Independent bespoke critique fan-out.** Full text in `references/step-01-full-ingest-and-nuance-enumeration-and-6-more.md`. MUST read it in full before executing this step.

4. **Per-nuance zero-trust critique.** For each nuance — whether `/audit`-detected or bespoke — critique every concern across the cross-dimension axes; never accept a nuance because it exists. A nuance survives only with cited authoritative evidence per `rules/interactive-questions-canonical-shapes.md` §3.2.1; otherwise it routes to remediation.

5. **Remediation with the most appropriate action.** Full text in `references/step-01-full-ingest-and-nuance-enumeration-and-6-more.md`. MUST read it in full before executing this step.

6. **Surface elevation opportunities.** Full text in `references/step-01-full-ingest-and-nuance-enumeration-and-6-more.md`. MUST read it in full before executing this step.

7. **Open-loop re-convergence.** Full text in `references/step-01-full-ingest-and-nuance-enumeration-and-6-more.md`. MUST read it in full before executing this step.

8. **Same-change-set propagation.** Full text in `references/step-01-full-ingest-and-nuance-enumeration-and-6-more.md`. MUST read it in full before executing this step.

9. **Step trace and trace-free culmination.** Full text in `references/step-09-step-trace-and-trace-free-culmination.md`. MUST read it in full before executing this step.

---

## Mode — `--scope security|hardening`: Hardening Loop and Release Gate

> Full text in `references/mode.md`. MUST read it when this mode is requested; otherwise skip it.

---

## Per-Nuance Stop Inventory

> Full text in `references/foundational-stanzas-and-2-more.md`. MUST read it before the first step; later steps cite it by name.

---

## Cross-Dimension Critique Axes

> Full text in `references/cross-dimension-critique-axes-and-1-more.md`. MUST read it before the first step; later steps cite it by name.

---

## Remediation Action Vocabulary

> Full text in `references/instructions-and-2-more.md`. MUST read it before the first step; later steps cite it by name.

---

## Mandates

> Full text in `references/foundational-stanzas-and-2-more.md`. MUST read it before the first step and after any context compaction; it binds every step.

---

## Output

> Full text in `references/cross-dimension-critique-axes-and-1-more.md`. MUST read it before the first step, because the steps write into the output, and again before producing the final output.

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Recommended Next Step

**Invoke `/freshify` against the elevated tree** to culminate the project trace-free and production-ready — `/elevate` lifts every surface to SOTA, and the freshening core finalizes the clean, current-version-only close per `rules/production-ready-prs.md`.
