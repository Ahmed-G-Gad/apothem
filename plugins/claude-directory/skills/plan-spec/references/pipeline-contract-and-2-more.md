## Pipeline Contract

**Pipeline position — Initial.** This command heads the `/plan` pipeline. Canonical sequence: `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)` (`/plan-design` runs for architecture-bearing suites only); `/plan-status` is orthogonal read-only at any point. Input is free-form prose, raw notes, a brief, or source material of any file type in `{suite}/_inputs/`; output is the `_spec/` folder and the upstream Handoff Manifest downstream commands consume.

**Stage files.** This command writes the Intent and Spec stages of `rules/stage-files.md` §1: `_spec/mission.md` keeps the user's mission verbatim, and `_spec/spec.md` with its linked files is the spec every later stage reads.

**Handoff Manifest.**

- **Consumed.** None (initial-position command).
- **Emitted.** `{suite}/_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml`. Carries: the authored `_spec/spec.md` path; the five appendix files' paths and state (Consideration Log · Potency Map · Preservation Audit · Expertise-Gap Log · Question-Resolution Audit), each `appendices.*.path` naming its own file under `_spec/`; the Question-Resolution Audit's open-vs-resolved counts; the Deferral Ledger's downstream routing entries; the four-discipline attestation block.

**Pre-flight inquiry set.** Phase 1 (Discovery & Extraction) opens the inquiry set: the suite-name inquiry surfaces before any forge write per `rules/interactive-questions.md`; every Phase 2 contradiction enters the set at G3 (Pre-amendment); every authoritative-data gap surfaces as a `<USER-CONFIRM:kind=...>` placeholder per the standard-channel rule.

**Pre-emission gate.** G4 (Phase 4 Preservation Verification) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `_spec/spec.md` before promotion from `_inputs/forge.md`. The G5 Handoff Manifest carries the gate attestation block; failure on any bar blocks promotion until resolved.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, only when the answer is genuinely uncertain and changes the result (`rules/interactive-questions-detail.md` §When to ask): a requirement with two readings that lead to different specs, a contradiction between two of the user's statements, an option set the evidence leaves open, or an authority datum found nowhere. Otherwise decide from the evidence, say what was decided and why, and record it in the Question-Resolution Audit. Always ask before using an identity, a scope direction, a security posture or a public name that no source settles, and before promoting the draft unless `--no-draft-review` is set. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`), and every non-neutral `recommendation:` cites a driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch related questions, up to the harness's own per-call limit. Read the input prose as a first sketch: look for every gap, then settle each one from evidence or by asking, never silently. Questions come during Phases 1–6 at gate points G0–G5; the closing question fires only when something is still open (see `End-of-Command Synthesis`).

## Foundational Stanzas

The four standing surfaces every user inherits per the canonical project voice at `AGENTS.md` plus the active harness mirror — honored inline here, not by cross-reference alone. Both Forge mode and `--quick` mode are bound by these stanzas.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's mission — Forge mode produces a spec-grade `_spec/spec.md` after multi-phase elicitation; `--quick` mode produces a single project-local lightweight plan file. Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md` (three-segment annotation; never free-form prose as primary input). When prose elicitation surfaces a contradiction the user must resolve, halt at G3 (Pre-amendment) and surface it rather than choosing silently.

### Output Surface

Forge mode emits to `{suite}/_spec/` (the promoted spec: `spec.md` as entry, `mission.md`, the five appendix files, any topic files, and `mockups/` when mockups were chosen), `{suite}/_inputs/concept-brief.md` (the optional concept brief), `{suite}/_inputs/forge.md` (pre-promotion draft, deleted at G4), `{suite}/_inputs/extract-chunk-*.md` (extraction record), and `{suite}/_inputs/handoff-manifest.yml` (the G5 Manifest) per the suite-locality invariant at `rules/context-management-scratch.md` §2. `--quick` mode emits to `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/plan.md`. NEVER write to a global plans directory under any harness config root (e.g., `~/.claude/.apothem/plans/` on the claude_code harness), and NEVER write to any other global-ecosystem location (`~/.config/`, `/etc/`, vendored language-runtime trees). `--quick` refuses any path resolving under a harness config root or sibling global location; refusal is explicit per §Mode `--quick` Behavior step 2.

### File-Authoring Contract

Plan files (Forge mode's `{suite}/_spec/spec.md` and `--quick` mode's `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/plan.md`) are plan-internal artifacts under `.apothem/**`. When this command incidentally authors a non-plan file (a fresh or updated `.gitignore` snippet, for example), the file follows the host's existing convention.

### Structured Inquiry on Ambiguity

When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or any branch-point, deletion decision, or judgment call that materially affects the outcome — route the resolution through the structured-inquiry channel with the three-segment annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data. Forge mode's ten structured-inquiry disciplines D1–D10 across G0–G5 operationalize this stanza at gate granularity; `--quick` mode's project-root inquiry at §Mode `--quick` Behavior step 1 is the lightweight surface.

## Output

| Artifact | Path | Purpose |
| -------- | ---- | ------- |
| Spec entry | `{suite}/_spec/spec.md` | The promoted spec ready for `/plan-generate`: requirements, acceptance criteria, and a table naming every other `_spec/` file with one line on what it holds. |
| Mission | `{suite}/_spec/mission.md` | The user's mission, verbatim, re-read by every later stage. |
| Appendix files | `{suite}/_spec/consideration-log.md`, `potency-map.md`, `preservation-audit.md`, `expertise-gap-log.md`, `question-resolution-audit.md` | The five appendices, one file each, from the templates of the same name under `templates/`. |
| Topic files and mockups | `{suite}/_spec/<topic>.md`, `{suite}/_spec/mockups/` | Optional: a section that outgrows `spec.md` (interfaces, data model, flows), and the chosen mockups. |
| Discipline profile | `{suite}/_inputs/discipline-profile.md` | The field, toolchain, standards, checks, reviewer and run-for-real form (`skills/plan-suite/discipline-profile.md`). |
| Concept brief | `{suite}/_inputs/concept-brief.md` | The interview answers, the two or three approaches explored, the chosen one and why. Absent under `--no-brief`, `--refine-existing` and `--quick`. |
| Forge scratch | `{suite}/_inputs/forge.md` | Pre-promotion draft (deleted at G4 after promotion per the forge → spec lifecycle in `rules/context-management-scratch.md` §2). |
| Extraction record | `{suite}/_inputs/extract-chunk-*.md` | Per-chunk extraction files for prose split in Phase 1; preserved as authoritative signal-source anchors. |
| Handoff Manifest | `{suite}/_inputs/handoff-manifest.yml` | Emitted unconditionally at G5 with `p0-unresolved: 0` and `p1-unresolved: 0` attestations. |

**Five appendix files** beside `{suite}/_spec/spec.md`, each named in its file table: Consideration Log (A) · Potency Map (B) · Preservation Audit (C) · Expertise-Gap Log (D) · Question-Resolution Audit (E). The Handoff Manifest's `appendices` block records each file's path. Appendices are proportionate — enough evidence to verify preservation and downstream generation, never repeated full-source transcripts or duplicate review reports.
