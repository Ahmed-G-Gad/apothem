# Ecosystem-Audit Procedure, Classification, Recovery & Cadence

Reference for the [`ecosystem-audit`](../SKILL.md) skill. The improvement
classification and the cadence guidance apply to both modes; the five-phase
procedure, the harness-component alignment checks, and the failure-recovery
table are the `apothem` mode, which audits an Apothem source checkout.

## Procedure (`apothem` mode)

A fixed five-phase cadence: sequential at the phase level, parallelizable at the
dimensional level when an audit team is deployed. The self-check of step 6 is not
a sixth phase: it runs before the report goes out and before any fix is applied.

### 1. Inventory

Glob all ecosystem files. Count rules, commands, skills, agents, hooks. Verify counts match the registry tables in each folder's `README.md` (`rules/README.md`, `skills/README.md`, `commands/`, `agents/`, `hooks/`) and `MEMORY.md` claims.

### 2. Cross-Reference Audit (parallel)

Deploy one agent per dimension below, in parallel, with no more running at once than the `orchestration.max_parallel_agents` setting allows (unset by default, which means no cap); a dimension past the cap waits for a free slot. Use the persistent agent definitions from `agents/` where available: `convention-auditor.md` for Agent A, `memory-auditor.md` for Agent C. A dimension the audit adds gets its own agent the same way:

- **Agent A (Structure)** — Verify the per-folder `README.md` registries: every listed file exists, every file on disk is listed. Check scope labels against actual frontmatter. Check that every rule code or section a file cites resolves to the rule that defines it.
- **Agent B (Artifacts)** — Verify commands, skills, agents, hooks: frontmatter validity, internal cross-references, pipeline-ordering consistency, and each hook's alignment with the rule it enforces. Apply the Harness-Component Alignment Dimension below to every shipped harness component (skill, command, agent, hook, MCP surface).
- **Agent C (Memory + Quality)** — Verify `MEMORY.md` accuracy against filesystem state. Spot-check rules for required sections. Identify stale references. Brainstorm improvement opportunities classified FIX / ENHANCE / CONSIDER / DEFER.

### 3. Synthesis

Collect agent results. Verify mutual consistency. Resolve contradictions per the result-conflict clause in Failure Recovery.

### 4. Report

Emit the structured audit report:

- pass / fail per check with evidence;
- fixes needed (exact file, location, old / new text);
- enhancement opportunities with classification.

### 5. Apply (if `--fix`)

Apply FIX-classified items **only**. Report changes with before / after line counts. ENHANCE / CONSIDER / DEFER are reported but never auto-applied — each requires the user's judgment, asked for via the structured-inquiry channel per `rules/interactive-questions.md`.

### 6. Pre-Emission Self-Check

Before emitting the report (and before applying any `--fix` change), run the pre-emission gate per `rules/pre-emission-gate.md` against the audit's own outputs. Each bar is marked `pass` or `n/a` with a reason, and the result is recorded in the report's closing section. Bars that a matcher under `conformity/*_grep.py` checks run that matcher; bars that need judgment are evaluated inline. A failing bar blocks emission until the defect is corrected: the audit holds its own output to the standard it checks.

## Improvement Classification

Every improvement opportunity surfaced by Agent C is assigned exactly one of four classes:

- **FIX** — Defect: a claim is false, a cross-reference is broken, a file is missing, a frontmatter field is invalid. Mechanically applicable; auto-applied under `--fix`.
- **ENHANCE** — Missing-but-valuable addition: a rule lacks a section other rules carry; an agent lacks a token-budget override note. Requires the user's approval through the structured-inquiry channel; small change, high value.
- **CONSIDER** — Trade-off pending: two valid designs exist (e.g., split a 200-line topic file vs. keep it). Present the trade-off; the user decides.
- **DEFER** — Out of current scope: requires a separate workstream (new skill, new rule, ecosystem restructure). Logged for the future, not actioned now.

## Harness-Component Alignment Dimension

Every shipped harness component — skill, command, agent, hook, MCP surface —
is audited against this dimension during Step 2 (Agent B). The dimension owns
no rule content of its own; it verifies the component against the rules that
already govern it, and routes each finding through the FIX / ENHANCE /
CONSIDER / DEFER classification. Four facets, each anchored to its governing
rule:

- **Per-harness contemporary alignment.** Each component stays aligned with its
  per-harness latest official documentation and best-practices, surfaced
  through the adapter's `STANDARD-CONVENTION-PIN.md` discovery walk per
  `rules/harness-adapter-shape.md`. A pin whose snapshot has gone stale, or a
  component built against a superseded vendor surface, is a finding.
  Re-verification sweeps each vendor's FULL current doc surface
  vendor-by-vendor — not only the single page the pin cited — because a pin
  commonly under-documents surfaces the vendor has since added (e.g. a
  rules-only pin that frames the vendor's skill / sub-agent / command surface as
  "absent" when the vendor documents it); a pin that frames a present vendor
  surface as absent is a staleness finding distinct from date-staleness, and the
  correction reframes the adapter's narrow delivery as a deliberate posture
  rather than an absence-of-surface claim. Pins authored in one batch from a
  shared doc-reading tend to share the same staleness, so re-verification groups
  pins by authoring batch and re-checks the cohort-batch together. Per-harness
  agentic-capability coverage (MCP support, sub-agent dispatch, tool-surface
  restriction, hooks pipeline, skills directory) is verified against the
  matrix per `rules/agent-capability-discipline.md`; an advertised capability
  with no covering evidence is a finding.
- **Durable structure, cross-linking, reusability.** Each component carries
  intact reciprocal cross-references (no half-edge bindings, no dead paths),
  belongs to the reference graph with a consumer and an index entry (no orphan),
  and is shaped for reuse rather than duplicated across the cohort — verified
  against `rules/systemic-participation.md` and `rules/propagation.md`. Recurring
  near-duplicate logic across three or more components is a consolidation finding.
- **MAXIMAL agnosticism.** No shipped component presets a model tier, an effort
  level, or a permission mode, and none privileges a single harness by tailored
  default, brand phrasing, or assumed runtime — verified against
  `rules/agnostic-posture.md`. A component that renders differently across the
  registered cohort without a declared, justified divergence is a finding.
- **Determinism across all harnesses.** Each component's output / message
  structure is expected and stable across any session, and that stability
  generalizes across the whole registered harness cohort rather than being
  specific to one tool — verified against `rules/dynamism.md`. A
  signature that drifts between identical reads, or a structure that holds for
  one harness but not its siblings, is a finding.

This dimension is the single home for the harness-component-alignment audit;
`/elevate` and `/freshify` reference it rather than re-derive it.

## Failure Recovery

- **Agent failure** (a Step-2 dimension agent cannot complete): record which dimensions are unaudited; proceed to Step 3 with partial coverage flagged in the report. Before a public release, a single-agent failure blocks `--fix` (auto-application requires complete coverage); otherwise, report the gap and continue.
- **MEMORY.md missing or corrupt** (Agent C cannot start): treat as a FIX-classified finding. Reconstruct `MEMORY.md` as a minimal index of any topic files found on disk; if none exist, create an empty index. Notify the user explicitly — Agent C's audit is reduced to "MEMORY.md was missing; reconstructed empty".
- **CLAUDE.md missing or corrupt** (Agents A and B both depend on it): STOP. Without `CLAUDE.md` the registry has no source of truth; auto-recovery is unsafe. Recommend version-control restoration via the structured-inquiry channel.
- **Result conflict** (two agents produce contradictory findings on the same dimension): report BOTH findings to the user with evidence; never silently pick one. This is a Critical finding by definition.

## Cadence Guidance

Sequential sweeps exhibit diminishing returns as the ecosystem converges. The project's own maintenance schedule comes first. Where it has none, these defaults keep sweeps from costing more than they find: signal maturity when findings drop below 3 actionable fixes per sweep for 2+ consecutive sweeps. Once mature:

- **Event-triggered sweeps** after significant changes (new rules, template refinements, command additions, hook restructuring).
- **Periodic sweeps** at most monthly, or when `MEMORY.md`'s last-sweep date exceeds 30 days.
- **Focus sweeps** (via `--focus`) for targeted verification after localized edits, in place of a full-ecosystem re-audit.

Each sweep introduces at least one novel audit dimension (a new agent prompt angle, a different cross-reference path, an unexplored edge case) to avoid pattern-blindness from repeated identical audits.

## Phase Thread

The audit's internal execution thread proceeds as a fixed cadence — inventory, cross-reference audit, synthesis, report, and fix application (when `--fix` is set). The thread is sequential at the phase level and parallelizable at the dimensional level when an audit team is deployed.

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-23 %%
%% cross-reference: rules/agent-orchestration.md §1 (Audit Team pattern) %%
flowchart TD
    Start[Audit invoked · optional --focus or --fix] --> Discover[Phase 1 · Inventory]
    Discover --> Scope{--focus narrowing?}
    Scope -->|yes| Narrow[Restrict to focus dimensions]
    Scope -->|no| Full[Full ecosystem in scope]
    Narrow --> Dims[Phase 2 · Cross-reference audit]
    Full --> Dims
    Dims --> Naming[Naming and frontmatter]
    Dims --> CrossRef[Cross-references and registries]
    Dims --> Coherence[Conventions and coherence]
    Dims --> Drift[Staleness and drift]
    Naming --> Findings[Phase 3 · Synthesis]
    CrossRef --> Findings
    Coherence --> Findings
    Drift --> Findings
    Findings --> Check[Self-check · pre-emission gate]
    Check --> Report[Phase 4 · Emit structured report]
    Report --> Fix{--fix flag set?}
    Fix -->|yes| Apply[Phase 5 · Apply FIX findings · report the edits]
    Fix -->|no| Mat
    Apply --> Mat{Maturity threshold met?}
    Mat -->|yes · 2+ sweeps under 3 actionable fixes| Cadence[Switch to event-triggered or periodic cadence]
    Mat -->|no| Continue[Sequential sweeps continue]
```

## Bindings

- **Drives →** ● Every blind-audit execution's five-phase cadence + classification + recovery routing (this reference is the operational procedure).
- **Satisfies →** ● The [`ecosystem-audit`](../SKILL.md) skill's reference-surface obligation (the procedure loads selectively, beside the router).
- **Established by ↑** ● [`ecosystem-audit/SKILL.md`](../SKILL.md) (the audit skill this reference extends).
- **Cross-bound with ↔** ↔ `rules/agent-orchestration.md` §1 (the Audit Team pattern the Step-2 parallel agents dispatch under). ↔ `rules/pre-emission-gate.md` (the gate the Step-6 self-check runs). ↔ `agents/convention-auditor.md` + `agents/memory-auditor.md` (the persistent agents Step-2 dispatches). ↔ `rules/harness-adapter-shape.md` + `rules/agent-capability-discipline.md` + `rules/agnostic-posture.md` + `rules/dynamism.md` (the four disciplines the Harness-Component Alignment Dimension verifies against, never re-derives). ↔ `rules/systemic-participation.md` + `rules/propagation.md` (the cross-linking / reusability / anti-orphanism surface the dimension's second facet checks). ↔ `commands/elevate.md` + `commands/freshify.md` (the two surfaces that reference this dimension rather than re-derive it).
