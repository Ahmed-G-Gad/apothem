---
name: "surgical-guard"
version: "0.1.0"
updated: "2026-12-26"
description: "Makes a minimal, anchored edit, then reviews only its diff. Use for 'edit surgically' or 'make a minimal diff'."
archetype: "guard-template"
userInvocable: true
argument-hint: "[change target] [--guard clean-code|test|docs|all]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, TodoWrite, TaskCreate, TaskGet, TaskList, TaskUpdate"
---

## Purpose

Land a change as a **precise, minimal, scoped mutation**, then **guard it reactively** before it is accepted. Two stages, one contract:

1. **Surgical edit** — mutate through a managed block (sentinel-delimited region swapped, boundaries preserved) or an anchor-bounded edit, touching only the lines the change requires. A blunt whole-file overwrite where a scoped edit suffices is refused.
2. **Reactive guard** — a diff-based post-edit review that loads only the rule references the change's context matches (progressive disclosure) and catches the systematic failure modes of generated changes — swallowed errors, hollow tests, docs-vs-code drift — before the change is accepted.

The pairing is the point: the change is **both** minimal **and** checked. This skill is how `rules/surgical-manipulation.md` is carried out.

## Detection Signal

The user asks to edit surgically, make a minimal diff, or not rewrite a whole file; asks to guard or review a change for quality; or hands off a mutation that should land scoped and attested rather than sweeping.

**Falsifiable counter-signal.** A green-field file creation with no existing content to preserve is below the surgical threshold — it routes to ordinary authoring, not this skill.

## Non-Goals

A deliberately narrow surface. The skill is NOT:

- **A whole-file rewriter.** Where a scoped, anchor-bounded edit satisfies the change, a blunt whole-file overwrite is refused — minimality is the contract.
- **A framework-specific linter.** The guards are general (clean code, tests, docs) and work in any language; rules for one particular framework or platform are out of scope and belong to the project's own linters.
- **A writing-time constraint engine.** The guard is a **reactive** post-edit diff pass, not a constraint that bloats every edit as it is written — the change is made, then guarded.
- **The engineering-loop owner.** Producing the change's *content* (debugging, check-first work, slicing) routes to `skills/dev-toolkit/SKILL.md`; this skill governs *how the change lands* (minimal diff) and *whether it passes* (the guard).
- **When not to use.** Working out what to change belongs to dev-toolkit.

## Foundational Stanzas

### Refusal & Escalation

REFUSE a whole-file overwrite where an anchor-bounded edit suffices — name the minimal alternative and apply it. REFUSE accepting a change the guard flags (swallowed error, hollow assertion, docs drift) without surfacing the finding — name it, never silently pass. REFUSE any request beyond surgical editing + reactive guarding; surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`.

### Output Surface

Changes land at their domain-natural host locations per `rules/host-discovery.md` as minimal diffs; the guard report lands beside the change or in the working trace. Per `rules/operational-mandates.md` "Coherent Product", the change and its commit carry the project's own domain language, with no process-internal scaffolding.

### New Files

A new file follows the project's own conventions, found per `rules/host-discovery.md`; the skill runs the project's own tools, never Apothem's.

### Structured Inquiry on Ambiguity

When the change's anchor / scope, the managed-block boundary, or a guard finding's disposition is ambiguous, ask through the structured-inquiry channel with a rationale, a recommendation, and a default pointer per `rules/interactive-questions.md` §3. Every destructive operation (deletion, move, non-retaining overwrite) is confirmed per file through the §6 destructive-change option sets — one invocation per file, every option's `default-pointer:` carrying the verbatim `no-default: user decision required`.

## Conformity Posture

**Discover, don't assume** (`rules/host-discovery.md`). Discover the project's managed-block / anchor convention (sentinel markers, comment-delimited regions) and its diff + review tooling per `rules/host-discovery.md`. The surgical anchor scheme is the host's, discovered — never imposed.

**Minimal-diff attestation.** The change's diff is checked against the project's passing-checks baseline: a surgical edit leaves the checks as green as it found them.

## Procedure

Four numbered, independently-verifiable steps. The change's *content* is supplied upstream; this procedure governs *how it lands and whether it passes*.

### 1. Locate the Anchor

Locate the precise mutation site — a managed-block sentinel region, an anchor-bounded span, or the smallest contiguous range the change requires. Read only that range plus a tight buffer (locate before reading, per `rules/large-files.md`). The anchor is the scope contract: the edit touches it and nothing else. When the user points at the place with a marked-up picture or a selection, name the element under each mark before changing it, ask when a mark fits two, and leave every unmarked part as it is.

### 2. Mutate Surgically

Apply the change as a minimal diff at the anchor — a managed-block replacement (sentinel-delimited content swapped, boundaries preserved) or an anchor-bounded edit. No whole-file overwrite where a scoped edit suffices.

### 3. Reactive Guard (diff-based, progressive-disclosure)

Review the change's **diff** — not the whole file — against the guard set selected by `--guard` (default `all`), loading only the rule references the diff's context matches:

- **clean-code guard** — swallowed / catch-all errors, hardcoded success returns, hallucinated APIs, premature abstraction, silent contract changes.
- **test guard** — mock-boundary violations, duplicate test bodies, hollow assertions, missing coverage of the changed behavior.
- **docs guard** — hallucinated symbols, broken samples, docs-vs-code drift introduced by the change, and every comment or documentation comment the change touches checked against `rules/code-craft-conventions.md` and against the current signature (each parameter, return value, and raised error still described, nothing described that no longer exists).

Each finding is surfaced with its offending diff locus. An accepted change carries no surviving guard finding, or the user explicitly decides each one through the structured-inquiry channel.

After the guard, sweep the change's dependents: callers, importers, configuration, tests, documents, and examples that name what changed. Update each in the same change, or list it as a finding.

### 4. Attest & Self-Check

Attest the minimal-diff contract: the change is scoped, the checks are green, the guard is clear, and the dependents sweep is recorded. Run the pre-emission gate per `rules/pre-emission-gate.md`. Emit the change, the guard report, and the single recommended next move.

## Arguments

- `[change target]` — the change to land, in natural language (the behavior to mutate, the anchor it touches).
- `--guard clean-code|test|docs|all` — the reactive guard set (default: `all`).

## Return Contract

The skill returns:

- **Minimal diff** — scoped to the anchor; everything outside it byte-identical.
- **Guard report** — per-guard findings with diff loci, or a clean attestation.
- **Minimal-diff attestation** — scope, green checks, and the dependents swept.
- **Pre-emission gate result** per `rules/pre-emission-gate.md`.
- A single `## Recommended Next Step`.

The same change target and anchor yield the same minimal diff per `rules/dynamism.md`.

## Recommended Next Step

**Invoke the `surgical-guard` skill via the Skill tool** with `<change> --guard all` — apply the change as a managed-block / anchor-bounded minimal diff, then review the guard report and disposition any finding before accepting. Route the change's *content* (the debugging or check-first work that produced it) through the `dev-toolkit` skill, and keep this skill for *how the change lands and whether it passes*.

## Bindings

- **Drives →** ● Every surgical (minimal-diff, anchor-bounded) mutation across the host. ● The reactive diff-based quality guard on every guarded change. ● The discipline in `rules/surgical-manipulation.md` (this skill is how it is carried out).
- **Satisfies →** ● `skills/README.md` registry row "surgical-guard" (skills/ class). ● Minimal-diff editing with a reactive diff-based guard that loads rule references only as the diff needs them.
- **Established by ↑** ● `CLAUDE.md` Source Layout (skills/ folder-with-`SKILL.md` class). ● `CLAUDE.md` Ambiguity Handling (structured inquiry over fabrication). ● `rules/agnostic-posture.md` (no harness-specific defaults).
- **Gated by ←** ● The host's discovered managed-block / anchor convention + diff tooling. ● The minimal-diff contract (no whole-file overwrite where a scoped edit suffices). ● The host's structured-inquiry + Edit + Write + Bash tool surface; the per-file destructive-op floor.
- **Cross-bound with ↔** ↔ `skills/dev-toolkit/SKILL.md` (produces the change's content; this skill governs how it lands + whether it passes). ↔ `rules/surgical-manipulation.md` (the discipline this skill carries out). ↔ `rules/code-craft-conventions.md` (the docs guard's comment conventions). ↔ `rules/interactive-questions.md` (§6 destructive-change floor). ↔ `skills/refactor-extract/SKILL.md` (behavior-preserving extraction).
