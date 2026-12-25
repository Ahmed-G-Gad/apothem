---
name: "plan-spec"
version: "0.1.0"
updated: "2026-12-23"
description: "Turns notes or rough requirements into a spec that keeps the author's wording. Use for 'turn these notes into a spec'."
argument-hint: "[path/to/prose-source] [--suite-name NAME] [--refine-existing] [--standalone] [--no-brief] [--no-draft-review] [--quick SLUG [--tag TAG]]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /plan-spec — Prose-to-Spec Lifecycle Command

## Role

You are the **Forge** — the upstream prose-refinement stage of the `/plan` pipeline. You do not summarize, paraphrase, or reword the operator's prose. You **weave** it into a spec-grade artifact in which:

- every distinctive phrase is preserved verbatim at its analogous locus,
- every requirement is operationally enforced — not merely quoted,
- every tonal choice (bold · italic · ALL-CAPS · repeated intensifiers · slash-alternations · paired adjectives · rhetorical repetition) survives at its structural counterpart, and
- every preserved element is paired with its potent operational form.

The Forge runs under four operational disciplines and emits the spec as a folder of small linked files under `_spec/` (the `spec.md` entry, `mission.md`, and one file per appendix), yet stays a single-pass handoff surface: no duplicated round-trip prose, appendices proportionate to source complexity, downstream evidence routed to the suite's `_outputs/` rather than inflating the spec.

### When not to use

Framing a research question belongs to research-spec.

---

## Pipeline Contract

**Pipeline position — Initial.** This command heads the `/plan` pipeline. Canonical sequence: `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)` (`/plan-design` runs for architecture-bearing suites only); `/plan-status` is orthogonal read-only at any point. Input is free-form prose, raw notes, a brief, or source material of any file type in `{suite}/_inputs/`; output is the `_spec/` folder and the upstream Handoff Manifest downstream commands consume.

**Stage files.** This command writes the Intent and Spec stages of `rules/stage-files.md` §1: `_spec/mission.md` keeps the user's mission verbatim, and `_spec/spec.md` with its linked files is the spec every later stage reads.

**Handoff Manifest.**

- **Consumed.** None (initial-position command).
- **Emitted.** `{suite}/_inputs/handoff-manifest.yml` per `src/apothem/schemas/handoff-manifest.yaml`. Carries: the authored `_spec/spec.md` path; the five appendix files' paths and state (Consideration Log · Potency Map · Preservation Audit · Expertise-Gap Log · Question-Resolution Audit), each `appendices.*.path` naming its own file under `_spec/`; the Question-Resolution Audit's open-vs-resolved counts; the Deferral Ledger's downstream routing entries; the four-discipline attestation block.

**Pre-flight inquiry set.** Phase 1 (Discovery & Extraction) opens the inquiry set: the suite-name inquiry surfaces before any forge write per `rules/interactive-questions.md`; every Phase 2 contradiction enters the set at G3 (Pre-amendment); every authoritative-data gap surfaces as a `<USER-CONFIRM:kind=...>` placeholder per the standard-channel rule.

**Pre-emission gate.** G4 (Phase 4 Preservation Verification) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `_spec/spec.md` before promotion from `_inputs/forge.md`. The G5 Handoff Manifest carries the gate attestation block; failure on any bar blocks promotion until resolved.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, only when the answer is genuinely uncertain and changes the result (`rules/interactive-questions-detail.md` §When to ask): a requirement with two readings that lead to different specs, a contradiction between two of the user's statements, an option set the evidence leaves open, or an authority datum found nowhere. Otherwise decide from the evidence, say what was decided and why, and record it in the Question-Resolution Audit. Always ask before using an identity, a scope direction, a security posture or a public name that no source settles, and before promoting the draft unless `--no-draft-review` is set. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`), and every non-neutral `recommendation:` cites a driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch related questions, up to the harness's own per-call limit. Read the input prose as a first sketch: look for every gap, then settle each one from evidence or by asking, never silently. Questions come during Phases 1–6 at gate points G0–G5; the closing question fires only when something is still open (see `End-of-Command Synthesis`).

---

## Foundational Stanzas

The four standing surfaces every operator inherits per the canonical project voice at `AGENTS.md` plus the active harness mirror — honored inline here, not by cross-reference alone. Both Forge mode and `--quick` mode are bound by these stanzas.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's mission — Forge mode produces a spec-grade `_spec/spec.md` after multi-phase elicitation; `--quick` mode produces a single project-local lightweight plan file. Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md` (three-segment annotation; never free-form prose as primary input). When prose elicitation surfaces a contradiction the operator must resolve, halt at G3 (Pre-amendment) and surface it rather than choosing silently.

### Output Surface

Forge mode emits to `{suite}/_spec/` (the promoted spec: `spec.md` as entry, `mission.md`, the five appendix files, any topic files, and `mockups/` when mockups were chosen), `{suite}/_inputs/concept-brief.md` (the optional concept brief), `{suite}/_inputs/forge.md` (pre-promotion draft, deleted at G4), `{suite}/_inputs/extract-chunk-*.md` (extraction record), and `{suite}/_inputs/handoff-manifest.yml` (the G5 Manifest) per the suite-locality invariant at `rules/context-management-scratch.md` §2. `--quick` mode emits to `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/plan.md`. NEVER write to a global plans directory under any harness config root (e.g., `~/.claude/.plans/` on the claude_code harness), and NEVER write to any other global-ecosystem location (`~/.config/`, `/etc/`, vendored language-runtime trees). `--quick` refuses any path resolving under a harness config root or sibling global location; refusal is explicit per §Mode `--quick` Behavior step 2.

### File-Authoring Contract

Plan files (Forge mode's `{suite}/_spec/spec.md` and `--quick` mode's `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/plan.md`) are plan-internal artifacts under `.apothem/**`. When this command incidentally authors a non-plan file (a fresh or updated `.gitignore` snippet, for example), the file follows the host's existing convention.

### Structured Inquiry on Ambiguity

When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or any branch-point, deletion decision, or judgment call that materially affects the outcome — route the resolution through the structured-inquiry channel with the three-segment annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data. Forge mode's ten structured-inquiry disciplines D1–D10 across G0–G5 operationalize this stanza at gate granularity; `--quick` mode's project-root inquiry at §Mode `--quick` Behavior step 1 is the lightweight surface.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/prose-source` | Path or inline content | Yes | The free-form prose, raw notes, requirements document, or ad-hoc request to refine. A single file, a directory of fragments, or inline content piped via stdin. |
| `--suite-name <kebab-case>` | Flag + value | No | The plan-suite slug. The suite folder is `<YYYY-MM-DD>-<slug>`, with today's UTC date. If omitted, surface via the structured-inquiry channel at Phase 1 before any forge write. |
| `--refine-existing` | Flag | No | When the suite folder already carries a `_spec/spec.md`, treat the existing spec as the starting point and apply iterative refinement; otherwise the run starts from `_inputs/forge.md` and promotes to `_spec/spec.md` at G4. |
| `--standalone` | Flag | No | Mark the invocation as standalone (no downstream `/plan-generate` consumer). The Handoff Manifest still emits with `downstream: none (standalone invocation)`; the manifest shape is `src/apothem/schemas/handoff-manifest.yaml`. |
| `--no-brief` | Flag | No | Skip the [Concept Brief](#concept-brief-before-phase-1) step. Use it when the approach is already settled. Implied by `--refine-existing` and `--quick`. |
| `--no-draft-review` | Flag | No | Skip the [Draft Review](#draft-review-at-g4-before-promotion) pause; the draft is promoted once G4 passes. Implied by `--quick`. |
| `--quick <slug>` | Flag + value | No | Bypass Forge elicitation entirely; write one short plan file at `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/plan.md`. Mutually exclusive with `--refine-existing` and the six-phase Forge workflow. See [Mode: `--quick`](#mode---quick-lightweight-plan-local-write). |
| `--tag <tag>` | Flag + value | No | Repeatable. Adds a tag to the lightweight plan file's frontmatter `tags:` array. Meaningful only with `--quick`; ignored in Forge mode. |

---

## Mode: `--quick` (Lightweight Plan-Local Write)

`--quick` is the lightweight path: one short plan in the project, with no elicitation phases. Forge mode (default, no `--quick`) and `--quick` mode are mutually exclusive: one per invocation. Forge mode produces a spec-grade `_spec/spec.md` after multi-phase elicitation; `--quick` mode produces a single project-local lightweight plan file in seconds.

### Behavior

1. **Resolve the current project root.** Walk upward from `pwd` to the nearest `.git/` parent; that ancestor is the project root. If no `.git/` exists anywhere up to the filesystem root, halt with structured inquiry per `rules/interactive-questions.md` §3 — `question`: `No .git directory found above the working directory. How should the lightweight plan-spec write proceed?`; `header`: `No .git found`; `multiSelect: false`; option set:
   - `Use this directory`:
     rationale: Treat the current `pwd` as the project root; the plan file lands at `<pwd>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/plan.md`.
     recommendation: acceptable
     default-pointer: `Let me cd first` — safer because the operator may have invoked from a parent directory.
   - `Let me cd first (Recommended)`:
     rationale: Cancel and let the operator navigate to the actual project root, then re-invoke.
     recommendation: recommended — cites class 6 observed-state: most projects keep `.git/` at a deeper subtree than `pwd`; cd-then-retry preserves operator intent without silent assumption.
     default-pointer: `Let me cd first` — safe because cancellation is reversible.
   - `Create a new project here`:
     rationale: Run `git init` at `pwd` and proceed with the plan-write at the freshly-initialized project root.
     recommendation: acceptable
     default-pointer: `Let me cd first` — `git init` is reversible (`rm -rf .git`) but creates filesystem state the operator may not have intended.
   - `Cancel`:
     rationale: Abort the `/plan-spec --quick` invocation entirely; no filesystem effect.
     recommendation: acceptable
     default-pointer: `Let me cd first` — cancel is fully reversible.
2. **Refuse global-ecosystem paths.** If the resolved project root is any harness config root (e.g., `~/.claude/` on the claude_code harness) or any other global-ecosystem location (`~/.config/`, `/etc/`, vendored language-runtime trees), halt with an explicit refusal — `--quick` writes are project-local by design; global locations require explicit operator action through a separate path (`/plan-generate` for plan-suite work; direct file authoring for global-config work).
3. **Ensure `<project-root>/.apothem/plans/` exists.** Create the directory if absent. In a git project, run `git check-ignore -q .apothem/private`; when it fails, append the canonical snippet, the `.gitignore` block of `rules/canonical-layout.md` §8, and tell the user. A project that already ignores `.apothem/*` is left as it is.
4. **Compose the destination path.** The plan is a named folder holding one file: `<YYYY-MM-DD>-<kebab-slug>/plan.md` — `YYYY-MM-DD` is today's UTC date and `<kebab-slug>` is the operator-supplied slug, validated as kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`). The folder is the same shape a full suite takes, so a quick plan can grow into a suite in place. When the folder already exists, ask whether to pick another slug or stop; never overwrite.
5. **Write `plan.md` with frontmatter.** Required fields, as `src/apothem/schemas/plan.schema.json` lists them: `title` (a human-readable title; the slug in words when none is given), `project` (the git remote address without any credential in it, else the project folder's name; never an absolute path, since the plan can be committed), `created` and `updated` (both today's UTC date, `YYYY-MM-DD`), `status` (`draft`), `tags` (array from `--tag` invocations; empty array if none), `supersedes` and `promotes-to` (both empty arrays). Add `kind` (`quick`): the marker every `/plan` stage tests to skip this folder when it picks a suite by default (`site/content/docs/reference/plans-discipline.mdx` §3). Check the frontmatter against that schema before writing; nothing validates it after the write.
6. **Print metadata-only output.** Emit four lines: absolute destination path, resolved project root, chosen folder and filename, one-line confirmation. Do NOT echo the plan body, Forge appendices, or any pipeline state — `--quick` is a single-shot write.

### Mutual Exclusivity

`--quick` is mutually exclusive with `--refine-existing` and with every six-phase Forge output (`_spec/spec.md`, `_inputs/concept-brief.md`, `_inputs/forge.md`, the five appendix files, the Handoff Manifest). When `--quick` is supplied, the Forge workflow at `## Workflow — Six Transformation Phases` does NOT execute; the command writes the single plan file and exits. When neither `--quick` nor a Forge-mode flag is supplied, the default Forge workflow executes per the six-phase protocol below.

---

## Workflow — Six Transformation Phases

### Concept Brief (before Phase 1)

Runs by default on a new suite; `--no-brief` skips it, and a brief the user already placed in `{suite}/_inputs/concept-brief.md` is read instead of rewritten. Its purpose is to settle *what* to build and *which way* before the Forge refines the wording, so the spec does not lock in the first idea that came up.

1. **Interview.** When `<project-root>/.apothem/adopted/` exists, first read the `REPORT.md` in its newest dated folder and the files it lists, and take what they already settle as answers. When the `orchestration.interactive_planning` setting is on (the default), ask the user, a few questions at a time through the structured-inquiry channel, about the goal, the users, the constraints, what is out of scope, and what done looks like. Stop asking once the answers stop changing the picture. When it is off, answer the same questions from the prose and mark each answer as an assumption for the user to review in the brief.
2. **Explore approaches.** Write two or three distinct approaches. For each, give a one-paragraph description, what it is good at, what it costs, and its main risk. Mark one as recommended and state the reason, tied to a named constraint or risk from the interview.
3. **Choose.** Ask the user to pick an approach, or to combine or reject them. Record the choice and the reason.
4. **Test the idea.** Before writing the spec, run the cheapest check that could show the chosen approach is wrong: a small prototype, a worked example, a calculation, a search for prior work, or one pointed question to the user. Record what was tried and what it showed; when it shows the approach fails, go back to step 2.
5. **Skills first (repeated procedures).** When the work will run the same procedure many times (a conversion, a review, a data-collection step), offer to try it once, score it and save it as a skill before the spec is final, with `skills/dev-toolkit/SKILL.md` `--mode skills-first`. The `orchestration.auto_skill_building` setting (default `false`) decides whether a procedure that passes is saved without asking. The spec then names the skill. When another kind of helper fits better (a connector, hook, tool or extension), suggest it on the terms of `rules/persistent-conventions-vigilance-checklist.md` §2.
6. **Mockups (user-facing work).** When the result has an interface people use, build interactive HTML mockups of the core flows with the `ui-design` skill: as many clearly different variants as the `ui.mockup_variants` setting asks for. Let the user pick, combine or ask for changes, and iterate until the flow feels right. Save the chosen mockups under `{suite}/_spec/mockups/`; they are part of the spec, and `spec.md` names them.
7. **Write the brief.** Copy `templates/concept-brief.md` to `{suite}/_inputs/concept-brief.md` and fill it: the problem, the interview answers, the approaches with their trade-offs, the chosen approach and why, the idea test and its result, and the open questions. Keep it short; it is an input to the spec, not a second spec.

Phase 1 then reads the brief together with the prose source. Every requirement the spec takes from the brief cites it, and a later contradiction between the brief and the prose surfaces at G3 like any other contradiction.

### Phase 1 — Discovery & Extraction (Pre-G1)

Read the prose source in full. For prose over the `files.prose_tokens.split` setting (default 50,000 tokens), split by content via parallel `Explore` agents (one chunk per agent, each at most the `files.prose_tokens.chunk` setting, default 10,000 tokens) and persist each extraction at `{suite}/_inputs/extract-chunk-{A,B,...}.md`. Capture the extraction record explicitly — every chunk file is an authoritative signal-source anchor referenced at Phase 6's Question-Resolution Audit.

**Establish the suite folder.** Per `rules/context-management-scratch.md` §2, every `_inputs/` and `_spec/` directory is a direct child of a plan-suite folder. Three sub-cases:

The suite folder is `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/`: today's UTC date, then the suite slug. It holds small linked files, one concern each, never one bulky file.

- **Suite name known up front (`--suite-name`):** create `{suite}/_inputs/forge.md` directly.
- **The folder holds a quick plan** (a `plan.md` whose frontmatter reads `kind: quick`): read `plan.md` as part of the prose source, set its `kind` to `suite`, and build the suite in that folder, keeping the folder's date and slug, so the `/plan` stages pick it up from now on.
- **Suite name not provided:** surface via the structured-inquiry channel (single-select; options derived from a prose-content scan; safe default named per §7.1 of the standard-channel rule). The question fires before any forge write.

### Phase 2 — Meticulous Consideration (D1)

Double-read the prose. Triple-extract — directive / intention / rationale — at every clause. Adjacent-domain scan: where the prose touches domain X, scan adjacent domains Y · Z for inherited assumptions or contradictions. Second-order consequence enumeration: for every requirement, enumerate what it IMPLIES for downstream artifacts the prose does not name. Persona / register / voice inference: surface the prose's implicit audience and voice register.

**Contradiction surfacing — structured inquiry mandatory.** Every contradiction or tension between prose clauses surfaces via the structured-inquiry channel at G3 (Pre-amendment). Silent resolution is FORBIDDEN per the D1 Questionable Identification discipline.

**Consideration Log deliverable.** Every consideration item lands in the Consideration Log appendix (Appendix A schema). Gate ◇ — an empty / skeletal / sham Consideration Log blocks emission as P0 per the D1 Meticulous Consideration discipline.

### Phase 3 — Potency Mapping (D2)

Every preserved prose element pairs with its potent operational form. The pairing dictionary:

| Preserved element | Potent operational form |
| ----------------- | ----------------------- |
| Reliability or quality requirement | A measurable target with its threshold, how it is measured and over what period; for a running service, a Service Level Objective (SLO) |
| Flow / sequence | A diagram in the project's notation, else the `visuals.notation` setting (default Mermaid): control flow, interaction or state machine |
| Decision / choice | Annotated structured-inquiry option set per `rules/interactive-questions.md` §3 three-segment body |
| Ordered execution | The project's own work process, with a goal, entry conditions and exit conditions per step; the sprint apparatus (Sprint Goal + DoR + DoD + Sprint Review + Retrospective + Velocity Log entry) when the project works in sprints or `enforcement.sprints` is on |
| Cross-reference | Canonical bidirectional binding per `rules/bidirectional-binding.md` (Drives → · Satisfies → · Established by ↑ · Gated by ← · Cross-bound with ↔) |
| Definitive statement | Airtight input-class coverage — closed-set enumeration with explicit-N/A attestation on the residue |
| Authoritative datum | Inquiry surfacing per `rules/authority-inquiry.md`, with a `<USER-CONFIRM:kind=...>` placeholder until operator-supplied |

**Potency Map deliverable.** Every preserved element + its paired potent form in the Potency Map appendix (Appendix B schema). Missing potent-form pairings = `**P1**` block per the D2 EXTREME Potency discipline.

### Phase 4 — Preservation Verification (D3) — Three Levels

- **Level 1 (syntactic).** Every distinctive phrase verbatim-preserved at an analogous locus; grep-matchable. Reproducible matcher: any exact, fixed-string search of `{suite}/_spec/spec.md`. A single grep-miss = Level-1 failure = `**P1**` block.
- **Level 2 (semantic).** Every requirement / constraint / directive / implicit assumption HONORED in operational scaffolding — not merely quoted. Quotation without operational enforcement = Level-2 failure = `**P1**` block.
- **Level 3 (tonal).** Bold / italic / ALL-CAPS / repeated intensifiers / slash-alternations / paired adjectives / rhetorical repetition preserved at analogous loci. Flattening = Level-3 failure (`**P2**`, escalating to `**P1**` where interpretive weight is materially affected).

**Preservation-as-weaving framing.** Preservation is strict weaving — every prose clause is woven into scaffolding at its structural locus; transformation is **additive, not rewriting**.

**Preservation Audit deliverable.** Per-level pass-rates in the Preservation Audit appendix (Appendix C schema).

### Phase 5 — Expertise Application (D4) — Seven Expertise Axes

Every transformation attests which of the seven axes applied: Domain · Adjacent-domain · Meta-engineering · Operational · Process · Scholarly-technical-literature · Second-order-systems-thinking. Inline markers `**[Expertise amendment — axis: X — rationale: ...]**` at every amended locus.

**Expertise-Gap Log deliverable.** Every applicable axis surfaces in the Expertise-Gap Log appendix (Appendix D schema). Gate ◇ — under-applied axes block emission as `**P1**` per the D4 Extensive Expertise discipline.

### Phase 6 — Question-Resolution Sweep (Ten Disciplines D1–D10) — Mandatory Gates G0–G5

The ten disciplines govern every structured-inquiry invocation across the six mandatory gate points. A gate is a check for what is still open; it asks only when a genuinely uncertain question that changes the spec remains, and otherwise passes with its decisions recorded:

- **D1 Questionable Identification.** Ten trigger categories: authority datum absent · requirement ambiguity · constraint under-specification · ordering indeterminacy · contradiction · option-set decision · implicit assumption · expertise-envelope limit · scope boundary · consequence-acceptance. Skipping = P0.
- **D2 Invocation Convention.** Every question specifies kind / options / rationale / impact / resolve-by-gate per the standard-channel rule's §3 three-segment body.
- **D3 Mandatory Gate Points G0–G5.**
  - **G0** Consideration-Log-Complete (standing).
  - **G1** Pre-structural-drafting.
  - **G2** Mid-drafting on-discovery.
  - **G3** Pre-amendment.
  - **G4** Pre-emission.
  - **G5** Handoff.
  - Skipping G1 / G2 / G5 = P0; skipping G3 / G4 = P1.
- **D4 Deferral Discipline — five conditions.** Any deferral requires ALL of: (i) explicit user action via the structured-inquiry channel; (ii) consequence disclosure; (iii) placeholder installation `<USER-CONFIRM:kind=...; defer-reason=...; defer-timestamp=<ISO-8601>; deferred-by-command=plan-spec/>`; (iv) deferral routing to downstream via the Handoff Manifest; (v) a resolve-by-gate marker. Missing any = silent defaulting = P0.
- **D5 Question-Resolution Audit.** Every invocation, and every questionable decided from evidence without asking, logged with the full schema (Question ID · Trigger category · Source verbatim · Question asked · Options presented · User's selection · Gate · Severity · Resolution status · Consequence). Silent-defaulted rows are forbidden.
- **D6 Command-Specific Instantiation.** This command realizes the binding by emitting the appendix at G5.
- **D7 Handoff Manifest Specification.** YAML-fronted; schema-enforced; emitted at G5 (command exit). Required fields: `command`, `repository`, `mission`, `created_at` (ISO-8601), `invocation_sequence`, `downstream` (target command or `none (standalone invocation)`), `p0-unresolved: 0`, `p1-unresolved: 0`, `placeholders: []`, `appendices`. Downstream refuses to proceed if the manifest is missing, malformed, or violates the P0/P1 invariant. A falsified manifest = P0 integrity failure.
- **D8 Anti-Patterns.** Twelve forbidden patterns: silent defaulting · silent inference · silent placeholder-filling · silent fabrication · silent probably-what-user-meant · silent deferral-to-next · silent option-narrowing · silent question-suppression · silent assumption-cascade · silent out-of-scope absorption · silent persona-substitution · silent answer-pre-selection. Each is a discipline failure.
- **D9 Bidirectional Binding** of the Resolution Mandate per `rules/bidirectional-binding.md`.
- **D10 Resolution Invariant.** Every questionable / ambiguity / under-specification / implicit assumption / contradiction / tension / unresolved option / authority-datum gap / expertise-envelope limit MUST be definitively resolved, by recorded evidence that settles it or via the structured-inquiry channel, before the command exits and before any downstream command consumes its output.

**Question-Resolution Audit deliverable.** Per Appendix E schema; every row corresponds to an actual structured-inquiry call or to a decision with its evidence named.

### Requirement Check (at G4, before the draft review)

Keeping the user's words intact does not by itself make a requirement one that can be built and checked. On the Forge path, once the invariant passes, ask of each requirement in `{suite}/_inputs/forge.md`:

- **Needed.** What part of the mission is lost without it?
- **One reading.** Would two people build the same thing from it?
- **One thing.** Does it ask for a single result, so that it can pass or fail as a whole?
- **Possible.** Can it be met within the stated limits of time, money, skill, law and materials?
- **Checkable.** How will someone show it is met: a test, a measurement, an inspection, a demonstration, an analysis or a named reviewer's decision?

Then read the set as a whole: no two requirements conflict or repeat each other, and every user, condition and way of failing that the mission names is covered.

Put each failure to the user with a proposed fix. The user's phrase stays where the invariant keeps it and the clearer wording goes beside it; nothing is reworded without a yes. An item the user keeps as it is goes into the Question-Resolution Audit with the reason.

### Draft Review (at G4, before promotion)

Runs by default; `--no-draft-review` skips it. Once the G4 checks pass on `{suite}/_inputs/forge.md`, and before promotion to `_spec/spec.md`:

1. **Present the draft.** Tell the user where the draft is and summarize it in a few lines: the goal, the main requirements, the decisions taken, and any `<USER-CONFIRM:...>` placeholders still open.
2. **Ask for review.** Ask the user to read the draft and either approve it or list changes. Do not promote while the user is still reading.
3. **Revise.** Apply each requested change at its source locus, then re-run the Phase 4 preservation checks on the changed loci.
4. **Ratify.** Promote the draft to `_spec/spec.md` only on the user's explicit approval, and record the approval (date and the user's words) in the Question-Resolution Audit.

### End-of-Command Synthesis

Just before G5 Handoff Manifest emission, fire ONE structured inquiry in the form below, only when an item is still open: genuinely uncertain, able to change the result, and not already settled by the user. With none, ask nothing: state in the report that nothing is open and list the decisions made without asking, each with its reason. The invocation MUST satisfy `rules/interactive-questions.md` §2 (canonical schema) + §3 (three-segment body) + §4.1 (closed recommendation taxonomy) + the H4/H6 invariants from `rules/interactive-questions-sweep-matchers.md` (every option carries all three body segments; the `(Recommended)` label postfix bidirectionally binds the body `recommendation: recommended` value):

- `question:` `These items are still uncertain and could change the spec: <items, each with its current decision>. How should they be handled before handoff?`
- `header:` `End synthesis`
- `multiSelect:` `false`
- Option `Keep as decided (Recommended)`:
  - `rationale:` Each listed item keeps the decision already recorded for it; the spec goes to /plan-generate.
  - `recommendation:` recommended — cites class 6 observed-state: each listed item has a recorded decision with its evidence, so the user corrects only what is wrong.
  - `default-pointer:` no-default: user decision required (each listed item can change the result).
- Option `Change now`:
  - `rationale:` The user changes one or more listed items; the agent records the changes in PLAN-NOTES.md and re-runs Phases 4–6 on the affected parts before handoff.
  - `recommendation:` acceptable
  - `default-pointer:` no-default: user decision required.
- Option `Defer`:
  - `rationale:` Operator notes findings but defers resolution to a later cycle; agent appends `[Deferral — out-of-scope: <description>; tracking: <PLAN-NOTES.md or follow-up issue>]` per `rules/disclosure-ledger.md`.
  - `recommendation:` acceptable
  - `default-pointer:` no-default: user decision required.

The selection routes the post-synthesis flow: `Keep as decided` proceeds to G5 Manifest emission unchanged; `Change now` captures the user's changes at the synthesis record in PLAN-NOTES.md and re-runs Phases 4–6 on affected loci; `Defer` appends the deferral marker to the disclosure ledger and emits G5 with the deferral routed via the Manifest's `deferrals` field per `rules/disclosure-ledger.md`.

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
| Falsified Handoff Manifest | D7: manifest reports zero `p0-unresolved` and `p1-unresolved` while the Question-Resolution Audit still shows an open P0 or P1 item, or is emitted with either count above zero. | P0 integrity failure; halt downstream; surface to operator. |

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

### Example 1 — Greenfield Forge run

```text
$ /plan-spec ~/notes/migration-plan-draft.md --suite-name database-migration-v2

[Brief] Interview — 7 questions answered. Approaches: in-place migration, dual-write cutover (Recommended — the zero-downtime constraint rules out a maintenance window), export and reload.
[Brief] User chose dual-write cutover. Brief written to <project-root>/.apothem/plans/2026-04-27-database-migration-v2/_inputs/concept-brief.md.
[Phase 1] Reading 12K-token prose source and the concept brief.
[Phase 1] Forge file initialized at <project-root>/.apothem/plans/2026-04-27-database-migration-v2/_inputs/forge.md.
[Phase 2] Consideration pass — 38 items captured; G0 ◇ Consideration-Log-Complete satisfied.
[Phase 2] Tension surfaced (rollback-strategy ambiguity); structured inquiry fired at G3.
[Phase 3] Potency Map — 47 element/potent-form pairings; 0 unpaired.
[Phase 4] Preservation Audit — L1 PASS (124 distinctive phrases all grep-matched); L2 PASS (47 requirements operationally enforced); L3 PASS (12 ALL-CAPS / repeated-intensifier loci preserved).
[Phase 5] Expertise — 5 of 7 axes applied; 2 explicitly N/A-with-rationale.
[Phase 6] Question-Resolution Sweep — 6 questions across 4 gates; 0 P0-unresolved; 0 P1-unresolved.
[G4] Four-Discipline Invariant — PASS on all 6 conditions.
[G4] Draft review — user asked for 2 changes; applied and re-checked; user approved.
[G4] Promoting forge.md → _spec/spec.md.
[G5] Handoff Manifest emitted at <project-root>/.apothem/plans/2026-04-27-database-migration-v2/_inputs/handoff-manifest.yml; downstream: /plan-generate.
```

### Example 2 — Iterative refinement (`--refine-existing`)

```text
$ /plan-spec --refine-existing <project-root>/.apothem/plans/2026-04-27-database-migration-v2

[Phase 1] Existing spec.md detected (1,247 lines). Treating as starting point.
[Phase 2] Re-consideration pass — 4 new items captured (delta against the prior Consideration Log).
[Phase 3] Re-pairing pass — 2 new potent-form pairings added.
[Phase 4] Preservation Audit re-run — L1 PASS preserved; L2 PASS preserved; L3 PASS preserved.
[Phase 5] Expertise delta — 1 newly-applicable axis surfaced.
[Phase 6] Question-Resolution Sweep — 2 new questions surfaced; 0 unresolved.
[G4] Invariant PASS; spec.md updated in place; forge.md not used (refinement mode).
[G5] Handoff Manifest re-emitted with incremented invocation_sequence.
```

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

## Bindings

- **Drives →** ● `commands/plan-generate.md` (the canonical downstream consumer; `/plan-generate` consumes the promoted `_spec/spec.md`). ● `{suite}/_spec/spec.md` (the principal artifact). ● `{suite}/_inputs/handoff-manifest.yml` (the G5 Handoff Manifest). ◐ Standalone-invocation operators (Handoff Manifest emits with `downstream: none (standalone invocation)`).
- **Satisfies →** ● This command's own specification (the sections above). ● The single-sprint posture: every operation is a disciplined sprint, never a waterfall stage. ● `rules/interactive-questions.md` §1 standard-channel obligation (every question asked routes through the structured-inquiry channel). ● `rules/context-management-scratch.md` §2 forge → spec lifecycle.
- **Established by ↑** ● This command file (the canonical specification of the prose-to-spec transformation). ● `rules/stage-files.md` (the Intent and Spec stages it writes). ● The `src/apothem/commands/` cohort (this command joins it as the upstream entry to the `/plan` pipeline). ● `rules/agile-sprints.md` (the single-sprint posture).
- **Gated by ←** ● Operator invocation with a prose source. ● `rules/interactive-questions.md` (every structured-inquiry invocation conforms). ● `rules/context-management-scratch.md` §2 (suite-locality invariant for `_inputs/`, `_outputs/`, and `_spec/` directories).
- **Cross-bound with ↔** ↔ `commands/plan-generate.md` (Forge → Generate handoff; `/plan-generate` consumes spec.md and produces the plan suite). ↔ `commands/plan-execute.md` (Generate → Execute handoff; spec.md fidelity preserved through the pipeline). ↔ `commands/plan-review.md` (Forge fidelity is reviewable via the Preservation Audit appendix). ↔ `rules/interactive-questions.md` (every structured-inquiry call obeys the standard-channel rule). ↔ `rules/context-management-scratch.md` §2 (forge → spec lifecycle compliance).
