---
name: "plan-suite"
version: "0.1.0"
updated: "2026-12-23"
description: "Master Plan Suite template that the /plan stages read by path; master-template.md indexes its linked parts. Not invoked directly and not listed; use the /plan commands."
archetype: "workflow-template"
userInvocable: false
disable-model-invocation: true
allowed-tools: "Read"
---

## Purpose

> **Structural Note:** This skill is a *template container*, not a procedural skill, so it omits the Procedure / Detection-Signal structure on purpose: the `/plan` stages read its template files directly.

Houses the Master Plan Suite Template — the canonical specification referenced by all `/plan` pipeline commands (`/plan-spec`, `/plan-generate`, `/plan-review`, `/plan-design`, `/plan-audit`, `/plan-verify`, `/plan-execute`, `/plan-doc`, `/plan-status`, `/plan-amend`).

## Contents

- `master-template.md` — the entry index at the fixed path; its Contents table maps each section (§0 to §10) to the `template-*.md` part that holds it. A stage reads the index, then only the parts named below.
- `discipline-profile.md` — what a suite records about its field, standards, checks and reviewer, in place of fixed field bundles.
- `suite-resolution.md` — which suite a stage uses when no path is given.
- `plan-review-workflow.md` — the per-pass workflow detail of `/plan-review` (Steps 1 to 12), read section by section by that command.
- `execute-inquiries.md` — the question sets `/plan-execute` asks at its stops, read by that command when one fires.
- `templates/concept-brief.md` (outside this folder) — the concept brief `/plan-spec` writes before the spec, and that `/plan` and `/plan-design` can start from.

## Working Policy

Planning starts from what the user already has: a sentence, notes, a brief, mockups or files dropped into `_inputs/`. It brainstorms before it specifies (an interview, two or three approaches, a quick test of the chosen idea, recorded in the concept brief) and drafts before it plans (`/plan-design` turns a brief or notes into a design). The spec is a folder of small linked files under `_spec/`, sized to the task. The build goes piece by piece, each piece checked and, where it can be, run for real. When the build drifts far from the spec, the user and the agent go back to the brief with what they learned rather than patching on. Each stage writes the file the next one reads (`rules/stage-files.md`).

## Auto-Load Contract

When any `/plan-<stage>` command is invoked **cold** — without its predecessor stages' context explicitly loaded into the session — the consuming stage MUST resolve this skill before executing, so the full pipeline context loads uniformly and no stage assumes manually-preloaded state.

**Cold-invocation trigger.** A `/plan-<stage>` invocation is cold when the session carries none of: a resolved `_spec/spec.md`, a loaded plan suite (PREAMBLE.md / MASTER-PLAN.md / PROGRESS.md), or a prior `/plan-<stage>` turn in the same session. On a cold invocation the stage reads this skill first; on a warm invocation (predecessor context already loaded) the read is a no-op refresh.

**Deterministic full-pipeline load order.** Resolving this skill surfaces the pipeline in one fixed order — the same cold invocation always yields the same load:

1. `/plan-spec` — concept brief, then prose → the `_spec/` files with `spec.md` as entry (+ Handoff Manifest)
2. `/plan-generate` — `_spec/` → Master Plan Suite
3. `/plan-review` — forensic audit + scorecards
4. `/plan-design` — design artifact (architecture-bearing suites only: the work has parts that must fit together, in any field)
5. `/plan-audit` — closed-loop remediation to a zero-finding gate
6. `/plan-verify` — readiness check before execution; conformance check against the spec after each executed phase; the closing check after `/plan-doc`, the final gate
7. `/plan-execute` — phase execution against quality gates
8. `/plan-doc` — project documentation brought in line with what was built
9. `/plan-status` — read-only progress report
10. `/plan-amend` — amend an existing suite, re-deriving only affected artifacts

Each stage's template anchor (its Step-0 consumption point in the Invoking Surfaces table below) resolves against this skill's `master-template.md` index by path, then the parts it names. A cold stage that cannot resolve this skill STOPs per the Resolution & Recovery clause instead of proceeding on assumed context.

## Non-Goals

This skill is a template container with a deliberately narrow surface. It is NOT:

- **Not a one-shot codegen tool.** The template defines plan structure; it does not generate code, scaffold projects, or emit codebase artifacts directly. Codebase emission is the consuming `/plan-execute` stage's responsibility, governed by the host's discovered conventions.
- **Not a research synthesis pipeline.** The template consumes authored prose at `_spec/spec.md`; it does not gather, summarize, or triangulate external sources. Prose elicitation and refinement is the upstream `/plan-spec` stage's responsibility.
- **Not a documentation generator.** Plan-suite artifacts are working documents that drive execution, not user-facing documentation; that lands in the host's documentation surfaces.
- **Not a registry.** The template path is declared in the `/plan` pipeline and resolved path-based — no auto-discovery, no fallback registry, no plug-in-style extension.
- **Not stateful across sessions.** The skill carries no runtime state; each `/plan` stage invocation re-reads the template afresh, and durable plan-suite state lives in the per-suite folder under `<project-root>/.apothem/plans/{suite}/`.

## Invoking Surfaces

The ten `/plan` pipeline stages consume this skill by direct path resolution; every stage but `/plan-doc` reads sections of its template:

| Command | Consumption point | What the command reads |
|---------|-------------------|------------------------|
| `/plan-spec` | Step 0 (template anchor) | TM-1 / TM-7 / TM-10 / TM-11 in `template-mandates.md`; the `_spec/` layout in `template-protocol.md` §2.1; `discipline-profile.md` |
| `/plan-generate` | Step 0 (template anchor) | `template-mandates.md` and `template-execution.md` (TM-N / CP-N) + the skeleton parts: `template-preamble.md`, `template-plan-files.md`, `template-tracking-files.md` |
| `/plan-review` | Step 0 (template anchor) | TM-N / CP-N IDs for forensic-audit cross-references; `plan-review-workflow.md`; the scorecard rubric in `template-tracking-files.md` |
| `/plan-design` | Step 0 (template anchor) | Architecture-bearing TM-N / CP-N mandates in `template-mandates.md` and `template-execution.md`, for the six-phase design transformation (between `/plan-review` and the `/plan-verify` readiness check, or from a brief or notes alone) |
| `/plan-audit` | Step 0 (template anchor) | TM-19 orchestration in `template-mandates.md`, the zero-finding gate, `_outputs/`, and `*-maintenance` routing |
| `/plan-verify` | Step 0 (template anchor) | Task shape and Verification-section conventions in `template-plan-files.md` §3.3, the spec-to-task trace, and the reviewer and checks in the suite's discipline profile |
| `/plan-execute` | Step 0 (template anchor) | Verification section (`template-plan-files.md` §3.3), Phase Output Registry and Resumption Contract (`template-tracking-files.md` §3.4), reports (`template-reports.md`), `execute-inquiries.md` |
| `/plan-doc` | Cold-invocation load only | No template part; it reads the suite's `_spec/` files and decision records when a suite with a `CONFORMS` verdict exists |
| `/plan-status` | Step 0 (template anchor) | Phase Tracker + Phase Output Registry shape in `template-tracking-files.md` (read-only) |
| `/plan-amend` | Step 0 (template anchor) | TM-N / CP-N IDs governing decision-preserving amendment + the plan-suite artifact set it re-derives |

No agent invokes the skill directly; the `/plan` pipeline commands are the canonical consumption surface.

## Foundational Stanzas

The four standing surfaces of `AGENTS.md` and its harness mirror, adapted to a passive template container; every consuming `/plan` stage inherits them.

### Refusal & Escalation

REFUSE any consumer request that asks the skill to act outside its template-container mission — generation, edits, research, codegen, fixes. Refusal is explicit: name what was refused, name the mission boundary crossed, and route the consumer back to the appropriate `/plan` stage via the structured-inquiry channel per `rules/interactive-questions.md` (standard channel; three-segment option annotation; free-form prose as primary input is forbidden). When the template file is missing, malformed, or unreachable, the skill STOPs and surfaces the recovery options in the Resolution & Recovery section below — it does NOT regenerate the template from training-time memory or scaffold a partial replacement.

### Output Surface

The skill emits **no artifacts of its own**; it is a passive template read by consuming commands. Plan-suite artifacts that the consumers emit while resolving this template land at `<project-root>/.apothem/plans/{suite}/` per the suite-locality invariant at `rules/context-management-scratch.md` §2 — committable, with private notes in a `private/` folder that git ignores (`rules/canonical-layout.md` §8), lifecycle draft → in-progress → converged → abandoned / superseded. NEVER write a plan-suite artifact outside the suite folder, to a global plans directory under any harness config root, or to any other global location. The lightweight plan-write surface is `/plan-spec --quick` — a `<YYYY-MM-DD>-<kebab-slug>/` folder holding one short `plan.md` at the resolved project's `.apothem/plans/` directory. Codebase artifacts that consuming commands emit during plan execution go to their domain-natural locations under the host project per `rules/host-discovery.md`; per `rules/operational-mandates.md` CM-7, codebase artifacts contain ZERO plan-internal references — natural domain language only.

### File-Authoring Contract

The skill is a passive template read by path; it authors no files itself. The contract applies to consuming `/plan` pipeline stages: every NEW codebase file the consumer creates follows the project's own license convention, found per `rules/host-discovery.md`. In a user project the consumer MUST NOT stamp an Apothem license line or run Apothem scripts.

### Structured Inquiry on Ambiguity

When a consuming `/plan` stage reaches a decision in any of the seven authoritative-data categories per `rules/authority-inquiry.md` — identity (suite owner, contributors), scope direction (which subtree, which target), preference (CI provider, branch strategy, formatter, linter, test framework), security (deny rules, secret rotation, allowed shells, allowed network egress), naming of public surfaces (suite name, phase identifiers), infrastructure endpoints, version pins (template version, downstream-tooling pins) — and the host is silent, the consumer routes the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data. Required-category inquiries (identity, scope direction, security posture, naming of public surfaces) block emission until answered; optional inquiries fall back to the recommended option and record the fallback in PLAN-NOTES.md as a finding. **Per-file destructive-op floor.** Every delete / rename / move / overwrite-without-retention / revert-uncommitted operation the consumer performs against an existing plan-suite artifact routes through the structured-inquiry channel on a per-file basis per `rules/interactive-questions.md` §6 — one invocation per file, every time, no `multiSelect` batching across files, every option's `default-pointer:` carrying the verbatim `no-default: user decision required` marker.

## Conformity Posture

These three obligations apply to **consumers** of this template: every `/plan` stage invocation that resolves it inherits them.

**Discover-don't-assume preamble (M1).** Before any `/plan` stage invocation populates a plan-suite artifact from this template, the consuming command walks the host's ratified source-of-truth files for the host's planning conventions per `rules/host-discovery.md` — phase-folder naming, sub-phase-folder naming, report-filename convention, frontmatter requirements on per-phase artifacts, host-discovered TM-N / CP-N analogs. Honor discoveries; never silently install a planning convention where the host has its own.

**Authority inquiry surface (M5).** Per the Structured Inquiry on Ambiguity stanza above; this anchor binds the M5 discipline to the seven-category inquiry catalog at `rules/authority-inquiry-categories.md` §1.

**Pre-emission self-check (M4).** Every plan-suite artifact emitted from this template — `PREAMBLE.md`, `MASTER-PLAN.md`, `PROGRESS.md`, `PLAN-NOTES.md`, every `phases/NN-topic/PHASE.md`, every `phases/NN-topic/REPORT.md` — passes the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` before the consuming `/plan` stage considers the artifact complete. The gate's attestation lands in the artifact's working trace (specifically, the corresponding REPORT.md's "Pre-Emission Gate Attestation" section per the established reporting convention). Mechanical-fraction bars run via the per-bar matchers at `conformity/*_grep.py`; reasoned bars are evaluated inline by the consuming command.

## Resolution & Recovery

Not directly invocable. The `/plan` pipeline stages resolve this template by its fixed path `skills/plan-suite/master-template.md`, the entry index, and follow its links to the parts. Resolution is path-based, not registry-based — there is no fallback registry and no auto-discovery; the paths must match exactly.

**Fallback handling.** If the index or a part it links is missing, malformed (corrupted YAML/markdown that prevents parsing of the TM-N / CP-N sections), or unreachable: STOP and inform the user. Do NOT regenerate the template from training-time memory or scaffold a partial replacement — `/plan` pipeline stages depend on the canonical TM-N / CP-N IDs, and any divergence silently corrupts every cross-reference downstream. Recovery options surfaced via the structured-inquiry channel: (a) re-clone or re-install the Apothem ecosystem from version control (Recommended); (b) restore the template file from a backup; (c) point commands at a known-good template via an explicit override path.

**Version compatibility.** Commands declare `Requires template v0.1.0+`. Bump the template's version field when changes alter TM-N / CP-N semantics; consumers refuse to operate against an older major version than they expect.

## Recommended Next Step

Invoke `/plan` (or `/plan-spec` for the first stage alone) to start from a brief or notes, or `/plan-generate` to materialize a plan suite from an existing `_spec/` folder through this skill's `master-template.md` index.

## Bindings

- **Drives →** ● Every `/plan` stage's resolution of the master template at `skills/plan-suite/master-template.md`. ● Every TM-N / CP-N cross-reference resolution across the ten `/plan` pipeline stages. ● Every plan-suite emission's structural conformity (the template is the canonical schema). ◐ The version-compatibility gate (`Requires template v0.1.0+`).
- **Satisfies →** ● `skills/README.md` registry row "plan-suite". ● `CLAUDE.md` Project Purpose (the ten `/plan` pipeline stages consume this skill's template).
- **Established by ↑** ● `CLAUDE.md` Source Layout (skills/ class declaration with the folder-with-`SKILL.md` convention). ● `skills/plan-suite/master-template.md` (the fixed template path).
- **Gated by ←** ● The harness's Read tool surface (commands resolve the template by reading the canonical path). ● The presence of the template file at the canonical path (path-based resolution per the Resolution & Recovery clause).
- **Cross-bound with ↔** ↔ `commands/plan-spec.md` + `commands/plan-generate.md` + `commands/plan-review.md` + `commands/plan-audit.md` + `commands/plan-design.md` + `commands/plan-verify.md` + `commands/plan-execute.md` + `commands/plan-doc.md` + `commands/plan-status.md` + `commands/plan-amend.md` (the ten consumer commands). ↔ `skills/ecosystem-audit/SKILL.md` (sibling skill under the same registry section).
