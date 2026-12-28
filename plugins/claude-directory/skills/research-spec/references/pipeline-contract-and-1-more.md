## Pipeline Contract

**Pipeline position.** **Stage 2 of 13.** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This command consumes the ideation that `/research-ideate` produced, accepts a free-form question, raw notes, or an ad-hoc research idea as input, and emits the Handoff Manifest the downstream stages consume.

**Handoff Manifest.**

- **Consumed.** `{suite}/_inputs/ideation.md` (the ideation from `/research-ideate`) when present, otherwise the research question or notes source the user supplies (see the Sequence Gate). When `/research-ideate` ran, the Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml` is read for its attestation block.
- **Emitted.** `{suite}/_inputs/handoff-manifest.yml` per the schema at `templates/handoff-manifest.yaml`. The manifest carries the authored `_spec/research-spec.md` path, the spec's section completeness (question · contribution type and acceptance criteria · hypotheses · scope · inclusion/exclusion criteria · success metrics · glossary), the Question-Resolution Audit's open-vs-resolved counts, the Deferral Ledger's downstream routing entries, the rigor-mandate attestation block (R1–R10 applicability per §Mandates), and the `contribution-type`, `discipline-profile` and `skipped-stages` fields (each skipped stage with its reason). Also emitted: `{suite}/_spec/mission.md` and `{suite}/_inputs/discipline-profile.md`.

**Pre-flight inquiry set.** The suite-name inquiry surfaces before any spec write per `rules/interactive-questions.md`. Every implicit hypothesis form, every unstated scope boundary, every undefined success threshold enters the inquiry set; every authoritative-data gap surfaces as a `USER-CONFIRM` placeholder (the `kind=`-tagged form) per the channel rule.

**Pre-emission gate.** The fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` runs against the candidate `_spec/research-spec.md` before promotion. The Handoff Manifest carries the gate attestation block; failure on any bar blocks promotion until resolved.

## Foundational Stanzas

The four standing surfaces every run inherits from `AGENTS.md` and the active harness mirror, scoped to the research-spec domain. Both default mode and `--quick` mode are bound by these stanzas.

### Refusal & Escalation

REFUSE any task whose scope exceeds this stage's stated mission (default mode produces a spec-grade `_spec/research-spec.md`; `--quick` mode produces a single project-local lightweight research brief). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. When framing surfaces a contradiction the user must resolve — two hypotheses that cannot both hold, a scope that excludes its own success metric — halt and surface the contradiction instead of silently choosing.

### Output Surface

Default mode emits `{suite}/_spec/research-spec.md` (the promoted spec) and `{suite}/_inputs/handoff-manifest.yml` (the Handoff Manifest) per the suite-locality invariant at `rules/context-management-scratch.md` §2 and the research-suite storage convention. `--quick` mode emits `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/brief.md` (a project-local folder holding one lightweight research brief). NEVER write to a global plans directory under any harness's config root (e.g., `~/.claude/.apothem/plans/` for the claude_code harness), and NEVER write to any other global-ecosystem location (`~/.config/`, `/etc/`, vendored language-runtime trees). `--quick` refuses any path that resolves under any harness's config root or any sibling global location; refusal is explicit per §Mode `--quick`.

### File-Authoring Contract

Spec and brief files (default mode's `{suite}/_spec/research-spec.md` and `--quick` mode's `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/brief.md`) are plan-internal artifacts under `.apothem/**`. When this stage incidentally authors a non-plan file (a fresh or updated `<project-root>/.gitignore` snippet), the file follows the host's existing convention.

### Structured Inquiry on Ambiguity

When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or about any hypothesis form, scope boundary, metric threshold, inclusion criterion, or glossary definition that materially affects the spec — route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data; gaps surface as `USER-CONFIRM` placeholders (the `kind=`-tagged form) until the user supplies them.
