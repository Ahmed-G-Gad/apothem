## Foundational Stanzas

The standing surfaces every user inherits per the project voice at `AGENTS.md` plus the active harness mirror.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's mission (elevating a target repository and handing off to `/freshify`). Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE to reimplement an audit/review pass — dispatch the first-class command through `/audit` and consume its findings. REFUSE to publish, tag, or push — `/elevate` elevates a working tree, it does not release. REFUSE any destructive remediation that has not cleared its per-target confirmation. REFUSE an unbounded open loop — every run stops at convergence, at a pass with no new finding, or at the pass cap (`--max-passes`, or its default), whichever comes first, and a capped run reports what remains (`rules/planning-techniques.md` §1). REFUSE silent reconciliation of contradictory verification verdicts — surface both with evidence. REFUSE to preset a model or effort in any emitted artifact — the agnostic boundary is non-negotiable.

### Output Surface

The elevated tree is modified in place by default. The elevation report lands at the consuming suite's `_outputs/elevate-report.md` per the suite-locality invariant at `rules/canonical-layout.md` §2.2; an optional nuance inventory lands at `_inputs/elevate-inventory.md`. With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write the report outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

When the command edits a host source file in place, it preserves the host's adopted idioms per `rules/host-discovery.md` and lands the change as a minimal, anchor-bounded diff through the `surgical-guard` skill per `rules/surgical-manipulation.md` — never a blunt whole-file overwrite where a scoped edit suffices. A rewrite-from-scratch re-derives the surface clean-room from its extracted intent per `rules/clean-room-generation.md` §3, preserving behavior (green-before / green-after per `rules/refactoring-discipline.md`). Every remediation cites the surface it touches (`file:line`) and the authoritative source backing the change; a removed surface is named before elimination. The command emits no sign of automated authorship, no backward or placeholder narrative, and no reference to obsolete, legacy, or retired artifacts. No host surface is edited before it is read in full context.

### Structured Inquiry on Ambiguity

When uncertain about the dimension scope, the SOTA exemplar for a surface, whether a nuance is load-bearing or eliminable, the most appropriate remediation action, or any destructive-remediation target, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Free-form prose questions as primary input are forbidden. NEVER fabricate a remediation — every change cites a concrete `file:line`, an authoritative source, and the elevation rationale, and every destructive change clears its per-target confirmation first.

## Per-Nuance Stop Inventory

The loop stops at each single nuance across the whole project. The stop classes — a seed to extend comprehensively per the "etc." extension rule:

- **Files** — every source, narrative, configuration, and root file.
- **Folders** — every directory and its organization, naming, and placement.
- **Packages** — every source package, sub-package, and module boundary.
- **Root files** — the README files, `AGENTS.md`, `CLAUDE.md`, the license, the manifests, the CHANGELOG, and every top-of-tree singleton.
- **README presentation** — the primary README's presentational header (title, project mark / logo / icon, hero banner, status badges, and the one-line value proposition) and every README's interfacing, branding, comprehensiveness, expressiveness, and structure as the project's front door for both a newcomer and a coding assistant.
- **Website / portal** — the documentation site, its landing page, its blog / changelog-narrative surface, its theme, its UI/UX, its navigation, and its source.
- **Documentation** — the developer guide, the user guide, the tutorials, the runbooks, the guidelines, the quick-start, and the reference pages.
- **Docstrings & comments** — every public docstring and every "why-not-what" inline comment per the code-craft rules.
- **Examples & demos** — every runnable example, snippet, and demo surface.
- **Tests** — every test, fixture, and behavioral assertion, and the coverage of every critical path.
- **Tools & scripts** — every user-facing, developer, build, and release script, generator, and utility, critiqued as a first-class deliverable (correctness, docstrings, naming, necessity).
- **Figures** — every diagram, chart, and illustration.
- **Tables** — every tabular surface and its column / row coherence.
- **Audio · Video · Images** — every audio asset, every video asset and animated demo, every raster and vector image.
- **Styles & designs** — every stylesheet, theme token, layout, component design, and visual composition.
- **Narratives** — every prose surface, description, tagline, and copy line.
- **Assets & logos** — every static asset, fixture, bundled resource, logo, and brand mark across the README, the website, and the asset tree.
- **Presentations** — every slide deck, demo, and presentation surface.
- **Implementations** — every code path, function, contract, and interface.
- **Forge workflows & metadata** — every source-forge automation workflow, issue / pull-request / contribution template, project-metadata file, and continuous-integration surface, critiqued for expressiveness, comprehensiveness, and completeness.
- **… (extend)** — every acronym and term, and every other navigable nuance the project carries.

## Mandates

| Mandate | Application |
| ------- | ----------- |
| **Audit reuse** | The technically-auditable dimensions are detected by dispatching `/audit` (and its nine review commands), never re-critiqued inline. `/elevate` consumes verified findings; reimplementing an audit's logic is a redundancy defect. Cited, not duplicated. |
| **Agent Orchestration** | The multi-agent, open-loop, zero-trust critique fan-out is dispatched per `rules/agent-orchestration.md` and `rules/agent-orchestration-patterns.md` — genuinely-independent agents, explicit return contracts, non-overlapping scope, isolation, adversarial refute-by-default verification, and open-loop re-convergence. Opt-in and default-off per `rules/agnostic-posture.md`. Cited, not duplicated. |
| **SOTA Elevation** | Every surface is lifted to the upper bound per `rules/sota-elevation.md` + `rules/sota-elevation-exemplars.md` — the eight SOTA evaluation surfaces, the named-exemplar discipline, and the `MAXIMAL` upper-bound calibration. Cited, not duplicated. |
| **Visual leverage** | Structural subject matter draws a current-reality diagram and dense data draws a table per `rules/visual-leverage.md`, authored through the `diagram-authoring` skill. |
| **Authoritative referencing** | Every surviving nuance and every remediation cites an authoritative / official / current source per `rules/authoritative-referencing.md`, `rules/authoritative-referencing-access.md`, and `rules/interactive-questions-canonical-shapes.md` §3.2.1; folklore is non-conformant. |
| **Host Agnosticism** | Every host convention is discovered per `rules/host-discovery.md`, never assumed; the command presets no model and no effort, so elevation runs identically under any harness and capability tier. |
| **Authority** | Every ambiguity the evidence does not settle routes through `rules/authority-inquiry.md`; every claim cites an authoritative source; every destructive remediation clears a per-target confirmation per `rules/interactive-questions.md` §6. |
| **Disclosure & plain-language** | Every amendment / extension / refinement and every surfaced opportunity is disclosed per `rules/disclosure-ledger.md`; removed process-narration is restored to natural product voice per `rules/plain-language.md`. |
| **Propagation** | Every remediation propagates in the same change-set to every dependent reference across the whole reference graph per `rules/propagation.md`; an emerging or existing merit / feature / change is highlighted everywhere applicable (README, `AGENTS.md`, `CLAUDE.md`, docs, website, tests, examples, CHANGELOG, harness-rendered templates, registry, plugin manifests, source-generated reference pages, cross-rule bindings) so both coding assistants and newcomers understand the whole project. Cited, not duplicated. |
| **Surgical manipulation & clean-room** | Every in-place edit is a minimal anchor-bounded diff through `surgical-guard` per `rules/surgical-manipulation.md`; every rewrite re-derives clean-room per `rules/clean-room-generation.md` §3. |
| **Refactoring discipline** | Every behavior-preserving restructure is test-gated (green-before / green-after) and one-concern-at-a-time per `rules/refactoring-discipline.md`; a behavior change disguised as a refactor is a defect. |
| **Living docs** | Every documented public-surface change updates its docs page in the same change-set per `rules/living-docs.md`. |
| **Expertise & ten dimensions** | Each nuance is read for intent and amended proactively per `rules/expertise-posture.md`; each surface passes the ten quality dimensions per `rules/ten-dimension-check.md`. |
| **Iteration safety** | The open-loop re-convergence carries the `--max-passes` cap and a bounded retreat per `rules/planning-techniques.md` §1; an unbounded loop is a finding. |
| **Self-application** | The elevated tree and the elevation report pass the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` before the report is finalized and before the `/freshify` hand-off; the cohorts verify through `/test-suite`, **/apothem:eval**, and `/release check` as applicable. |
| **Behavior preservation & baseline** | The regression baseline captured at ingest is the reference every remediation verifies against; observable behavior is preserved by default (green-before / green-after per `rules/refactoring-discipline.md`), a deliberate behavior change is disclosed and proven by a new test, and the culmination shows zero regression, coverage at or above baseline, and a clean fresh-checkout build. |
| **Root cause & class sweep** | Every remediation fixes the root cause, not the symptom, per `rules/operational-mandates.md`; a discovered defect class is swept repo-wide and every sibling instance is remediated in the same pass. |
| **Derived context & constraints** | The Derived Project Context, Derived Debt Inventory, and Derived Constraints blocks are autonomously derived per `rules/host-discovery.md`, surfaced for user correction, and honored — the debt inventory is cataloged from the stanza-2 `/audit` detection (not re-derived), do-not-touch surfaces are constraint-preserved, and on scope ambiguity the default is to preserve and record the call. |
