## Pipeline Contract

**Pipeline position.** **Standalone-ratified, read-only — orthogonal to the canonical sequence.** The canonical sequence is `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)` (`/plan-design` runs for architecture-bearing suites only); this command is invocable read-only at any point in it (including between `/plan-design` and `/plan-execute`). It emits no artifacts — it reads the suite's tracking files and presents a report directly to the user. It is therefore exempt from the remaining contract elements:

**Stage files.** Read-only over the chain of `rules/stage-files.md`: it reports which stage file each stage has written and which are missing, stale or open.

- **Handoff Manifest schema.** N/A — no manifest is consumed or emitted; the command is a read-only reporter outside the pipeline's hand-off chain.
- **Pre-flight inquiry set.** N/A — no authoritative-data emission; the command reports on whatever tracking-file state exists at invocation and surfaces gaps as findings within its prose, not as structured-inquiry invocations.
- **Pre-emission gate.** N/A — no artifact emission means the fifteen-bar gate has no surface to gate. The read-only invariant is itself the conformity guarantee.

## Foundational Stanzas

The four standing surfaces every user inherits per the canonical project voice at `AGENTS.md` plus the active harness mirror, spelled out inline so this command honors them without relying on cross-reference alone. This command is read-only by mission; the stanzas adapt accordingly.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (a read-only health-check of an existing plan suite). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md` (standard channel; three-segment option annotation; never free-form prose as primary input). REFUSE any request that would require a write — reach for `/plan-execute` or `/plan-review` instead. When a tracking file is malformed or missing required sections, surface the gap as a finding within the prose output rather than synthesizing or repairing it — repair belongs to the writeful commands.

### Output Surface

This command emits NO files — its output is prose written to the user's terminal / output stream. No `<project-root>/.apothem/plans/` updates, no updates to any harness's config root, no host-project file mutations of any kind. The `--verbose` health-grade emission is prose-only; the spot-check evidence cited in the report points to existing files (markdown links, line ranges, commit SHAs) without creating, modifying, or deleting any. The read-only invariant is the conformity guarantee per the §Pipeline Contract pre-emission-gate exemption.

### File-Authoring Contract

Writes nothing. An orchestrator that materializes this command's findings into files gives the new file (audit report, dashboard markdown, status.json) the project's own license convention per `rules/host-discovery.md` and lands it at a non-plan-internal path under the host's documentation tree.

### Structured Inquiry on Ambiguity

The dominant mode is non-interactive (read tracking files, emit prose). When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or when a tracking file is malformed in a way that admits multiple plausible interpretations — route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data — when a field is absent or contradicts across files, the report names the absence / contradiction explicitly and points to the writeful commands as the resolution path.
