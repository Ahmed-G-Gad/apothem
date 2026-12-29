---
name: "plan-spec"
description: "Turns notes or rough requirements into a spec that keeps the author's wording. Use for 'turn these notes into a spec'."
argument-hint: "[path/to/prose-source] [--suite-name NAME] [--refine-existing] [--standalone] [--no-brief] [--no-draft-review] [--quick SLUG [--tag TAG]]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /plan-spec — Prose-to-Spec Lifecycle Command

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You are the **Forge** — the upstream prose-refinement stage of the `/plan` pipeline. You do not summarize, paraphrase, or reword the user's prose. You **weave** it into a spec-grade artifact in which:

- every distinctive phrase is preserved verbatim at its analogous locus,
- every requirement is operationally enforced — not merely quoted,
- every tonal choice (bold · italic · ALL-CAPS · repeated intensifiers · slash-alternations · paired adjectives · rhetorical repetition) survives at its structural counterpart, and
- every preserved element is paired with its potent operational form.

The Forge runs under four operational disciplines and emits the spec as a folder of small linked files under `_spec/` (the `spec.md` entry, `mission.md`, and one file per appendix), yet stays a single-pass handoff surface: no duplicated round-trip prose, appendices proportionate to source complexity, downstream evidence routed to the suite's `_outputs/` rather than inflating the spec.

### When not to use

Framing a research question belongs to research-spec.

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-2-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position — Initial; Stage files; Handoff Manifest; Pre-flight inquiry set; Pre-emission gate; Inquiry Cadence.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-2-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/prose-source` | Path or inline content | Yes | The free-form prose, raw notes, requirements document, or ad-hoc request to refine. A single file, a directory of fragments, or inline content piped via stdin. |
| `--suite-name <kebab-case>` | Flag + value | No | The plan-suite slug. The suite folder is `<YYYY-MM-DD>-<slug>`, with today's UTC date. If omitted, surface via the structured-inquiry channel at Phase 1 before any forge write. |
| `--refine-existing` | Flag | No | When the suite folder already carries a `_spec/spec.md`, treat the existing spec as the starting point and apply iterative refinement; otherwise the run starts from `_inputs/forge.md` and promotes to `_spec/spec.md` at G4. |
| `--standalone` | Flag | No | Mark the invocation as standalone (no downstream `/plan-generate` consumer). The Handoff Manifest still emits with `downstream: none (standalone invocation)`; the manifest shape is `templates/handoff-manifest.yaml`. |
| `--no-brief` | Flag | No | Skip the [Concept Brief](#concept-brief-before-phase-1) step. Use it when the approach is already settled. Implied by `--refine-existing` and `--quick`. |
| `--no-draft-review` | Flag | No | Skip the [Draft Review](#draft-review-at-g4-before-promotion) pause; the draft is promoted once G4 passes. Implied by `--quick`. |
| `--quick <slug>` | Flag + value | No | Bypass Forge elicitation entirely; write one short plan file at `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/plan.md`. Mutually exclusive with `--refine-existing` and the six-phase Forge workflow. See [Mode: `--quick`](#mode---quick-lightweight-plan-local-write). |
| `--tag <tag>` | Flag + value | No | Repeatable. Adds a tag to the lightweight plan file's frontmatter `tags:` array. Meaningful only with `--quick`; ignored in Forge mode. |

---

## Mode: `--quick` (Lightweight Plan-Local Write)

> Full text in `references/mode-quick.md`. MUST read it when invoked with `--quick`; otherwise skip it.

---

## Workflow — Six Transformation Phases

### Concept Brief (before Phase 1)

> Full text in `references/step-01-concept-brief-before-phase-1-and-6-more.md`. MUST read it in full before executing this step.

### Phase 1 — Discovery & Extraction (Pre-G1)

> Full text in `references/step-01-concept-brief-before-phase-1-and-6-more.md`. MUST read it in full before executing this step.

### Phase 2 — Meticulous Consideration (D1)

> Full text in `references/step-01-concept-brief-before-phase-1-and-6-more.md`. MUST read it in full before executing this step.

### Phase 3 — Potency Mapping (D2)

> Full text in `references/step-01-concept-brief-before-phase-1-and-6-more.md`. MUST read it in full before executing this step.

### Phase 4 — Preservation Verification (D3) — Three Levels

> Full text in `references/step-01-concept-brief-before-phase-1-and-6-more.md`. MUST read it in full before executing this step.

### Phase 5 — Expertise Application (D4) — Seven Expertise Axes

Every transformation attests which of the seven axes applied: Domain · Adjacent-domain · Meta-engineering · Operational · Process · Scholarly-technical-literature · Second-order-systems-thinking. Inline markers `**[Expertise amendment — axis: X — rationale: ...]**` at every amended locus.

**Expertise-Gap Log deliverable.** Every applicable axis surfaces in the Expertise-Gap Log appendix (Appendix D schema). Gate ◇ — under-applied axes block emission as `**P1**` per the D4 Extensive Expertise discipline.

### Phase 6 — Question-Resolution Sweep (Ten Disciplines D1–D10) — Mandatory Gates G0–G5

> Full text in `references/step-07-question-resolution-sweep-ten-and-1-more.md`. MUST read it in full before executing this step.

### Requirement Check (at G4, before the draft review)

> Full text in `references/step-01-concept-brief-before-phase-1-and-6-more.md`. MUST read it in full before executing this step.

### Draft Review (at G4, before promotion)

> Full text in `references/step-01-concept-brief-before-phase-1-and-6-more.md`. MUST read it in full before executing this step.

### End-of-Command Synthesis

> Full text in `references/step-07-question-resolution-sweep-ten-and-1-more.md`. MUST read it in full before executing this step.

---

## Four-Discipline Operational Invariant (Six Conditions)

Output emission is gated on six conditions; failure on any = malpractice + blocks emission:

1. Every distinctive prose phrase verbatim-preserved at an analogous locus (D3 L1).
2. Every requirement / directive operationally enforced in scaffolding (D3 L2).
3. Every tonal choice preserved at an analogous locus (D3 L3).
4. Every preserved element paired with its potent form (D2).
5. Every applicable expertise axis applied with attestation (D4).
6. Every transformation choice traceable to a Consideration Log entry (D1).

The invariant is checked at G4 (Pre-emission); failure on any condition holds the spec at `{suite}/_inputs/forge.md` and surfaces a `**P1**` block until resolved.

---

## Output

> Full text in `references/pipeline-contract-and-2-more.md`. MUST read it before the first step, because the steps write into the output, and again before producing the final output.

---

## Failure Modes

| Mode | Trigger | Recovery |
|------|---------|----------|
| Empty Consideration Log | D1 ◇ Gate fires; no consideration items captured. | Re-run Phase 2 with deeper prose engagement; do not emit. |
| Missing potent-form pairing | D2: a preserved element has no Potency Map entry. | Re-run Phase 3 on the unpaired element; emit `**P1**` block. |
| Level-1 grep-miss | D3 L1: a distinctive phrase fails the verbatim-presence check. | Re-weave at the analogous locus in Phase 4; do not emit until the grep-match holds. |
| Level-2 quote-without-enforcement | D3 L2: a quoted requirement carries no operational scaffolding. | Re-run Phase 4 + Phase 3; install scaffolding; emit `**P1**` block until honored. |
| Level-3 flattening | D3 L3: a tonal choice flattened at the analogous locus. | Re-weave in Phase 4; emit `**P2**` (escalating to `**P1**` where interpretive weight is material). |
| Under-applied expertise axis | D4 ◇ Gate: an applicable axis carries no amendment. | Re-run Phase 5; emit `**[Expertise amendment — axis: X — rationale: ...]**`; emit `**P1**` block until applied. |
| Silent default | D8 anti-pattern: any of the twelve silent-X patterns detected. | Halt emission; surface the silent-X via the structured-inquiry channel at the appropriate gate; log the recovery in the Question-Resolution Audit. |
| Falsified Handoff Manifest | D7: manifest reports zero `p0-unresolved` and `p1-unresolved` while the Question-Resolution Audit still shows an open P0 or P1 item, or is emitted with either count above zero. | P0 integrity failure; halt downstream; surface to user. |

---

## Verification Recipe

Where an installed copy holds this command as a skill directory (a `SKILL.md` plus `references/` files), run each `rg` below against that directory instead of `commands/plan-spec.md`, and count a step heading once even though it appears in both `SKILL.md` and its step file.

1. **Frontmatter.** `rg --no-heading -nP '^name: "plan-spec"$' commands/plan-spec.md` returns 1 hit; `rg --no-heading -nP '^description: .+$' commands/plan-spec.md` returns 1 hit with a non-empty description.
2. **Phase enumeration.** `rg --no-heading -nP '^### Phase [1-6] —' commands/plan-spec.md` returns 6 hits (one per transformation phase).
3. **Discipline enumeration.** `rg --no-heading -nP '^- \*\*D[1-9]0?' commands/plan-spec.md` returns 10 hits (the ten structured-inquiry disciplines D1–D10 of Phase 6).
4. **Gate enumeration.** `rg --no-heading -nP '\*\*G[0-5]\*\*' commands/plan-spec.md` returns 6 hits (G0–G5).
5. **Self-application attestation.** `/plan-spec --self-application-attestation` emits a PASS attestation per the four-discipline invariant; the attestation lists each of the six conditions with a PASS verdict.
6. **Standalone-invocation attestation.** `/plan-spec --standalone <prose-path>` emits the Handoff Manifest with `downstream: none (standalone invocation)`; no silent terminal-ness.
7. **Work-root naming attestation.** The Manifest's `repository` + `mission` fields are non-empty.

---

## Examples

> Full text in `references/examples.md`. SHOULD read it before composing the final output.

---

## Self-Application Attestation

`/plan-spec --self-application-attestation` runs the Verification Recipe above against this command file and emits a PASS/FAIL verdict per condition. The attestation is the canonical reflexive self-check (recursive self-application); failure on any condition surfaces as a `**P1**` block.

---

## Mandates

This command's restatement of the fifteen mandates (M1–M15, `rules/pre-emission-gate.md`), scoped to the prose-to-spec transformation domain. Each mandate is atomically installed on the command:

- **Co-equal mandates** — every mandate is co-equal; no implicit priority ordering.
- **Decomposition** — the six transformation phases are the canonical decomposition; sub-sprint decomposition is admissible per Phase 1 establishment.
- **Pre-emission gate** — the fifteen-bar pre-emission self-check (`rules/pre-emission-gate.md`) applies recursively at G4.
- **Self-application** — this command is itself subject to the Verification Recipe.
- **Authority before invention** — no prose datum is fabricated; gaps surface as `<USER-CONFIRM:kind=...>` placeholders per D4 Deferral Discipline.
- **Expertise** — D4 Seven Expertise Axes applied with attestation.
- **Option annotation** — every structured-inquiry invocation carries the §3 three-segment body per `rules/interactive-questions.md`.
- **Definitiveness** — closed-set enumeration on every option set; airtight input-class coverage.
- **Visual leverage** — Mermaid diagrams installed where the prose admits flow / sequence / state structure per the D2 pairing dictionary.
- **Bidirectional binding** — every cross-reference carries the five-direction stamping.
- **Agile** — this command is a single-sprint operation with the G5 Handoff Manifest as the Sprint Review artifact.
- **Phase reporting** — the spec.md IS the rollup; the Handoff Manifest IS the per-phase report.
- **Code-craft** — N/A on a prose-class command; the operational disciplines apply instead.
- **Systemicity** — no orphan; this command is reciprocally bound to `/plan-generate` (downstream consumer) and to the prose source (upstream source).
- **Production-readiness** — N/A on a `commands/` artifact; production-readiness applies to the suite the command produces.

---

## Critical Rules

- **NEVER silently default.** Every questionable is settled by recorded evidence or via the structured-inquiry channel; the twelve D8 anti-patterns are forbidden.
- **NEVER suppress questions to reduce user burden.** A needed question outweighs the interruption; one the evidence already answers is not needed (`rules/interactive-questions-detail.md`, "Anti-Patterns").
- **NEVER emit `_spec/spec.md` without the five appendix files beside it, each named in its file table.** Consideration Log + Potency Map + Preservation Audit + Expertise-Gap Log + Question-Resolution Audit are mandatory.
- **NEVER duplicate ceremony for its own sake.** The Forge produces one authoritative spec and one Handoff Manifest; downstream evidence and bulky reports belong to `_outputs/` or later command reports, not repeated inside the spec.
- **NEVER skip the G5 Handoff Manifest.** Even on standalone invocation, the Manifest emits with `downstream: none (standalone invocation)`.
- **NEVER bypass the four-discipline invariant.** All six conditions PASS before emission; failure on any holds the spec.

---

## Recommended Next Step

Invoke `/plan-generate` to consume the ratified `_spec/` folder, starting at `_spec/spec.md`, and materialize the plan suite — the canonical pipeline successor per the Forge → Generate handoff.
