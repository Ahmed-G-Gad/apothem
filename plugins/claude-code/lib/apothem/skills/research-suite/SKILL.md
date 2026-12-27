---
name: "research-suite"
version: "0.1.0"
updated: "2026-10-26"
description: "Research Suite template that the /research stages read by path: the rigor mandates, the stage lifecycle and the discipline profile. Not invoked directly and not listed; use the /research commands."
archetype: "workflow-template"
userInvocable: false
disable-model-invocation: true
allowed-tools: "Read"
---

## Purpose

> **Structural Note:** This skill is a *knowledge surface*, not a procedural skill. It deliberately omits the standard SKILL.md Detection-Signal / numbered-Procedure structure because it houses a reference surface, not a reusable technique. The `/research` pipeline stages consume it by **reading** its surface directly — never by following a procedure. The deviation is intentional and mirrors the structural sibling `skills/plan-suite/SKILL.md`.

Houses the Research Suite knowledge surface — the specification every `/research` pipeline command resolves by path (`/research-ideate`, `/research-spec`, `/research-theory`, `/research-sources`, `/research-synthesis`, `/research-proposal`, `/research-design`, `/research-experiment`, `/research-analysis`, `/research-paper`, `/research-review`, `/research-publish`, `/research-disseminate`). It defines five things the stages share: the **research-suite directory structure**, the **rigor mandates (R1–R10)**, the **stage lifecycle**, the **discipline profile** that fits the pipeline to any field, and the **evidence-stewardship commitments** the stages work from. The pipeline serves any discipline and any method family (quantitative, qualitative, formal, computational, design, archival, review or argument-based work); Apothem ships no field bundles, and each suite records its own field's norms in `_inputs/discipline-profile.md`.

## Contents

- `research-template.md` — Full template defining research-suite artifact structure, the rigor-mandate checklist (R1–R10), the lifecycle stage skeleton, and the evidence-stewardship commitments.
- `references/` — Progressively-disclosed detail surfaces (loaded only when a consuming stage needs the section):
  - [`references/directory-structure.md`](references/directory-structure.md) — the research-suite directory-structure table (where every artifact lands).
  - [`references/rigor-mandates.md`](references/rigor-mandates.md) — the rigor mandates (R1–R10) in full.
  - [`references/lifecycle.md`](references/lifecycle.md) — the stage lifecycle, the skippable stages, the improvement loop, and the per-stage invoking-surfaces table.
  - [`references/evidence-stewardship.md`](references/evidence-stewardship.md) — the stance every stage works from and its six commitments.
  - [`references/discipline-profile.md`](references/discipline-profile.md) — the per-suite discipline profile, contribution types, and the method-family table of which stages run, adapt or may be skipped (operationalizes R5 / R7 / R9 / R10).
  - [`references/source-discovery.md`](references/source-discovery.md) — depth tiers, independent sources, provenance tags, copy clusters, the stop rule, and the cited report behind `/research --depth light` and `/research-sources` (operationalizes R1 / R2 / R4).
  - [`references/novelty-check.md`](references/novelty-check.md) — the one-sentence contribution, the closest-prior-work test, failure classes, and the skeptical-objection decision (operationalizes R1 / R4 / R10).
  - [`references/submission-readiness.md`](references/submission-readiness.md) — the venue-agnostic readiness checklist and its weighted score (operationalizes R4 / R6 / R8 / R9 / R10).
  - [`references/rebuttal-and-recovery.md`](references/rebuttal-and-recovery.md) — comment triage, the response letter, and recovery after a rejection for `/research-review --rebuttal` and `--recover` (operationalizes R3 / R4 / R10).
  - [`references/empirical-comparison-rigor.md`](references/empirical-comparison-rigor.md) — the floor every comparison meets, plus the opt-in stochastic-method comparison protocol (operationalizes R7).
  - [`references/comparator-provenance.md`](references/comparator-provenance.md) — sourcing and verifying the executed baselines a comparison runs against (operationalizes R1 / R4).
  - [`references/search-record.md`](references/search-record.md) — the per-pass search record, study identity and flow counts, reviewer mode, integrity status, and risk-of-bias record behind `/research-sources` (operationalizes R2 / R9).
  - [`references/plan-branching-and-contingencies.md`](references/plan-branching-and-contingencies.md) — the plan stress test, evidence labels on plan inputs, and the contingency records that complete the `/research-proposal` risk register (operationalizes R3 / R5).
  - [`references/study-allocation-and-structure.md`](references/study-allocation-and-structure.md) — experimental unit, allocation, masking, nuisance factors and run order, within-unit and multi-factor layouts, and control conditions (operationalizes R2 / R5 / R6 / R7).
  - [`references/power-and-sample-size.md`](references/power-and-sample-size.md) — recorded sizing inputs, effect-range sensitivity, sizing for the planned analysis, clustering, attrition, simulation power, and sequential looks (operationalizes R7 / R2 / R5).
  - [`references/experiment-program-scaffold.md`](references/experiment-program-scaffold.md) — the per-deliverable setup / pilot / comparison / ablation / sensitivity layout (operationalizes R2 / R5).
  - [`references/compute-utilization.md`](references/compute-utilization.md) — budget parity, tuning on disjoint splits, and safe parallelization (operationalizes R2).
  - [`references/autonomous-experiment-loop.md`](references/autonomous-experiment-loop.md) — the opt-in, default-off unattended propose → trial → retain-or-revert loop (operationalizes R2 / R5 / R7; applies R3 per trial).
  - [`references/test-time-discovery.md`](references/test-time-discovery.md) — the opt-in search over candidate solutions scored by a trusted evaluator, with the record and held-out check it needs (operationalizes R5 / R7).
  - [`references/analysis-discipline.md`](references/analysis-discipline.md) — test selection by design, unit of analysis, missing data, reading a null, Bayesian plans, and result-level bias appraisal (operationalizes R7 / R5 / R2).
  - [`references/figure-integrity.md`](references/figure-integrity.md) — chart choice, the honesty, disclosure, and accessibility floor for research figures and experimental images (operationalizes R7 / R2).
  - [`references/advancement-gate.md`](references/advancement-gate.md) — the definition-of-done advance gate and its auditable runbook (operationalizes R7 / R5).
  - [`references/blinding-and-disclosure.md`](references/blinding-and-disclosure.md) — anonymization and staged-disclosure / double-blind readiness (operationalizes R6).
  - [`references/talk-and-poster.md`](references/talk-and-poster.md) — talk intake, time budget, poster adaptation, figure rule, and compiled-artifact check for `/research-disseminate` and `/research-publish` (operationalizes R2 / R4 / R7).
  - [`references/venue-profiles.md`](references/venue-profiles.md) — opt-in generic venue shapes, their readiness weights, the axis-to-verdict rule and recommendation-scale mappings that `/research-review` applies.
  - [`references/external-paper-checks.md`](references/external-paper-checks.md) — paper types, reviewer roles and duties, the literature retrieval rounds, and the equation, notation, ablation, baseline and consistency checks a review applies.
  - [`references/study-type-checks.md`](references/study-type-checks.md) — what a causal, quasi-experimental, survey, qualitative or clustered study has to show, construct validity, and claim language that fits the design (operationalizes R5 / R7).
  - [`references/learned-model-evaluation.md`](references/learned-model-evaluation.md) — leakage, state-of-the-art claims, calibration, external validation, and checks for language models, agents and benchmarks (operationalizes R2 / R7).
  - [`references/artifact-and-reproducibility.md`](references/artifact-and-reproducibility.md) — the evidence ladder, availability statements, registered reports, and artifact review (operationalizes R2 / R8).
  - [`references/reporting-standards.md`](references/reporting-standards.md) — the reporting guideline each study type answers to, administrative checks, and ethics frameworks (operationalizes R6 / R9).
  - [`references/integrity-signals.md`](references/integrity-signals.md) — wording for facts, signals and suspicions, retraction checks, questionable practices, and escalation to an editor (operationalizes R4 / R6).
  - [`references/ideation-lenses.md`](references/ideation-lenses.md) — five ways to produce distinct research trajectories, for `/research-ideate` and `research-architect` (operationalizes R10).

## Reference Surfaces

This router defines five foundational shared surfaces; each is progressively
disclosed through a bundled reference file, so the entry-point stays tight and a
consuming stage loads a section only when it needs it.

- **Research-suite directory structure** — where every working artifact and deliverable lands. See [`references/directory-structure.md`](references/directory-structure.md).
- **The rigor mandates (R1–R10)** — the research-suite floor every stage attests. See [`references/rigor-mandates.md`](references/rigor-mandates.md).
- **The research lifecycle** — the fixed stage order, the stages a suite may skip with a recorded reason, the improvement loop, and the per-stage invoking-surfaces table. See [`references/lifecycle.md`](references/lifecycle.md).
- **The discipline profile** — the field, method family, contribution type and norms each suite records. See [`references/discipline-profile.md`](references/discipline-profile.md).
- **Evidence stewardship** — the stance every stage works from. See [`references/evidence-stewardship.md`](references/evidence-stewardship.md).

The other reference files add operational detail to the existing
mandates — each is listed under Contents with the R-mandates it operationalizes
and introduces no new one (R1–R10 stays a closed set). A stage loads one
only when its work needs that detail;
[`references/rigor-mandates.md`](references/rigor-mandates.md) maps each to the
mandates it serves.

One surface means every stage reads the same mandate IDs and lifecycle order,
so cross-stage references never drift.

## Auto-Load Contract

When any `/research-<stage>` command is invoked **cold** — without its predecessor stages' context explicitly loaded into the session — the consuming stage resolves this skill before executing, so the full pipeline context loads uniformly and no stage assumes manually-preloaded state.

**Cold-invocation trigger.** A `/research-<stage>` invocation is cold when the session carries none of: a resolved `_spec/research-spec.md`, a loaded research suite (`_inputs/source-ledger.md` / `_inputs/synthesis.md` / `_inputs/handoff-manifest.yml`), or a prior `/research-<stage>` turn in the same session. On a cold invocation the stage reads this skill first; on a warm invocation (predecessor context already loaded) the read is a no-op refresh.

## Non-Goals

The skill is a knowledge surface with a deliberately narrow surface. It is NOT:

- **Not a one-shot research engagement.** The surface defines research-suite structure; it does not gather sources, fact-check claims, or synthesize a report directly. Source gathering and synthesis are the consuming `/research-sources` and `/research-synthesis` stages' responsibility, dispatching the `research-scout` agent and following [`references/source-discovery.md`](references/source-discovery.md); a one-shot cited report is `/research --depth light`.
- **Not a plan-generation pipeline.** The research-suite surface consumes a research question and emits research artifacts; it does not decompose an engagement into execution phases. Plan decomposition is the `/plan` pipeline's responsibility, surfaced at `skills/plan-suite/SKILL.md`.
- **Not a documentation generator.** Research-suite working artifacts (`research-spec.md`, `source-ledger.md`, `synthesis.md`, `study-design.md`, `analysis.md`) are working documents driving the engagement; they are not user-facing documentation. The paper deliverable lands at a host-natural location; user-facing docs land on the host's documentation surfaces.
- **Not a registry.** Commands name the surface by path; no auto-discovery, no fallback registry, no plug-in-style extension.
- **Not stateful across sessions.** The skill carries no runtime state; each `/research` stage invocation re-reads the surface afresh and durable research-suite state lives in the per-suite folder under `<project-root>/.apothem/plans/{suite}/`.

## Invoking Surfaces

The `/research` pipeline stages consume this skill's
`research-template.md` by direct path resolution; no agent invokes the skill
directly. The per-stage consumption-point table (which command reads which
R-mandates at Step 0) is at
[`references/lifecycle.md`](references/lifecycle.md) § Invoking Surfaces,
beside the lifecycle it pairs with.

## Evidence Stewardship

Every consuming `/research` stage acts as the **steward of the evidentiary
record, not the advocate of a conclusion**. The six commitments
(evidence over assertion, refute by default, the frozen plan as a contract,
reproducibility as a deliverable, ethics and conflicts surfaced, honest
strength of evidence) and the axes-of-attention frame are at
[`references/evidence-stewardship.md`](references/evidence-stewardship.md).

## Foundational Stanzas

The four standing surfaces every run inherits from `AGENTS.md` and the active harness mirror, adapted to this skill's passive knowledge-surface role so consuming `/research` pipeline stages inherit a coherent posture on surface resolution.

### Refusal & Escalation

REFUSE any consumer request that asks the skill to act outside its knowledge-surface mission — source gathering, synthesis, analysis, paper authoring, fixes. Refusal is explicit: name what was refused, name the mission boundary the request crossed, and route the consumer back to the appropriate `/research` stage via the structured-inquiry channel per `rules/interactive-questions.md` (channel; three-segment option annotation; never free-form prose as primary input). When the surface file itself is missing, malformed, or unreachable, the skill STOPs and surfaces the recovery options listed in the Resolution & Recovery section below — it does NOT regenerate the surface from training-time memory or scaffold a partial replacement.

### Output Surface

The skill emits **no artifacts of its own**; it is a passive surface read by consuming commands. Research-suite working artifacts that the consumers emit while resolving this surface land at `<project-root>/.apothem/plans/{suite}/` per the suite-locality invariant at `rules/context-management-scratch.md` §2 — committable, with confidential or licensed material in a `private/` folder that git ignores (`rules/canonical-layout.md` §8). Deliverables (the paper, raw data, figures, code) land at host-natural locations per `rules/host-discovery.md` — NEVER inside `.apothem/plans/`. NEVER write a working artifact outside the suite folder, NEVER write to a plans folder under any harness config root, and NEVER write to any other global-ecosystem location. Per the coherent-product mandate in `rules/operational-mandates.md`, deliverable artifacts contain ZERO research-suite-internal references — natural domain language only.

### File-Authoring Contract

The skill is a passive template read by path; it authors no files itself. The contract applies to consuming `/research` pipeline stages: every NEW deliverable file the consumer creates follows the project's own license convention, found per `rules/host-discovery.md`. In a user project the consumer MUST NOT stamp an Apothem license line or run Apothem scripts.

### Structured Inquiry on Ambiguity

When a consuming `/research` stage reaches a decision in any of the seven authoritative-data categories per `rules/authority-inquiry.md` — identity (study authors, contributors), scope direction (research boundary, time horizon, target population), preference (instruments, statistical method, venue), security (data-privacy handling, deny rules, allowed network egress), naming of public surfaces (suite name, hypothesis identifiers, the paper title), infrastructure endpoints (data sources, compute), version pins (dataset version, tool pins) — and the host is silent, the consumer routes the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data — a fabricated citation violates R4 outright. Required-category inquiries (identity, scope direction, security posture, naming of public surfaces) block emission until answered; optional inquiries fall back to the recommended option and record the fallback as a finding. **Per-file destructive-op floor.** Every delete / rename / move / overwrite-without-retention / revert-uncommitted operation the consumer performs against an existing research-suite artifact routes through the structured-inquiry channel on a per-file basis per `rules/interactive-questions.md` §6 — one invocation per file, every time, no `multiSelect` batching across files, every option's `default-pointer:` carries the verbatim `no-default: user decision required` marker.

## Conformity Posture

The three-element conformity discipline applies to **consumers** of this surface — every `/research` stage invocation that resolves the surface inherits the obligations below — and is reproduced here so consumers reach the discipline at the same surface they reach the knowledge surface.

**Discover-don't-assume preamble (host agnosticism).** Before any `/research` stage populates a deliverable from this surface, the consuming command walks the host's approved source-of-truth files per `rules/host-discovery.md` — the host's documentation layout, data-directory convention, figure/table naming, citation-style convention, and any host-discovered analog of the rigor mandates. Honor discoveries; never silently install a research convention where the host has its own.

**Authority inquiry surface (authority).** Per the Structured Inquiry on Ambiguity stanza above; this anchor binds the authority discipline to the seven-category inquiry catalog at `rules/authority-inquiry-categories.md` §1.

**Pre-emission self-check (self-application).** Every research-suite artifact emitted from this surface passes the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` before the consuming `/research` stage considers the artifact complete, with the applicable R1–R10 mandates attested in the same trace. The gate's attestation lands in the artifact's working trace. Mechanical-fraction bars run via the per-bar matchers at `conformity/*_grep.py`; reasoned bars are evaluated inline by the consuming command.

## Resolution & Recovery

Not directly invocable. The `/research` pipeline stages resolve this surface by its fixed path `skills/research-suite/research-template.md`. Resolution is path-based, not registry-based — there is no fallback registry and no auto-discovery; the path must match exactly.

**Fallback handling.** If the surface file is missing, malformed (corrupted YAML/markdown that prevents parsing of the R1–R10 / lifecycle sections), or unreachable: STOP and inform the user. Do NOT attempt to regenerate the surface from training-time memory or scaffold a partial replacement — `/research` pipeline stages depend on the R-mandate IDs and lifecycle order, and any divergence silently corrupts every cross-reference downstream. Recovery options surfaced via the structured-inquiry channel: (a) re-clone or re-install the Apothem ecosystem from version control (Recommended); (b) restore the surface file from a backup; (c) point commands at a known-good surface via an explicit override path.

**Version compatibility.** Commands declare `Requires surface v0.1.0+`. Bump the surface's version field when changes alter R-mandate or lifecycle semantics; consumers refuse to operate against an older major version than they expect.

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-20 %%
%% cross-reference: skills/research-suite/references/lifecycle.md %%
flowchart TD
    Start[/research-stage invoked] --> Cold{Cold invocation?}
    Cold -->|no| Warm[Warm refresh · proceed on loaded context]
    Cold -->|yes| Resolve[Resolve research-template.md by path]
    Resolve --> Found{Surface resolves?}
    Found -->|no| Stop[STOP · surface recovery options via structured inquiry]
    Found -->|yes| Stage{Which stage?}
    Stage -->|ideate| S0[research-ideate · problem formulation + question generation]
    Stage -->|spec| S1[research-spec · question + falsifiable hypotheses + discipline profile]
    Stage -->|theory| ST[research-theory · conceptual or formal framework · skippable with reason]
    Stage -->|sources| S2[research-sources · ledger + per-source extractions]
    Stage -->|synthesis| S3[research-synthesis · SOTA map + gap statement]
    Stage -->|proposal| SP[research-proposal · aims + contribution · skippable with reason]
    Stage -->|design| S4[research-design · baselines first + frozen plan]
    Stage -->|experiment| S5[research-experiment · log + reproducibility manifest]
    Stage -->|analysis| S6[research-analysis · frozen-plan tests + evidence strength]
    Stage -->|paper| S7[research-paper · deliverable with verified citations]
    Stage -->|review| S8[research-review · reviewer scorecard · rebuttal · recover]
    Stage -->|publish| S9[research-publish · submission package + FAIR deposit]
    Stage -->|disseminate| SD[research-disseminate · dissemination + impact tracking]
    Warm --> Stage
    S0 --> Gate[Honor R1-R10 · pre-emission gate · emit + handoff]
    S1 --> Gate
    ST --> Gate
    S2 --> Gate
    S3 --> Gate
    SP --> Gate
    S4 --> Gate
    S5 --> Gate
    S6 --> Gate
    S7 --> Gate
    S8 --> Gate
    S9 --> Gate
    SD --> Gate
```

## Recommended Next Step

Invoke `/research-ideate` to consume this skill's `research-template.md` and formulate the problem space into `_inputs/ideation.md` with candidate questions and an invalidated-prior-hypothesis scan. `/research-ideate` is the entry stage that opens the thirteen-stage lifecycle and emits the first Handoff Manifest the downstream stages chain against.

## Bindings

- **Drives →** ● Every `/research` stage's resolution of the research surface at `skills/research-suite/research-template.md`. ● Every R1–R10 cross-reference resolution across the thirteen `/research` pipeline stages. ● Every research-suite emission's structural conformity (the surface is the schema). ◐ The version-compatibility gate (`Requires surface v0.1.0+`).
- **Satisfies →** ● `skills/README.md` registry row "research-suite".
- **Established by ↑** ● `skills/research-suite/research-template.md` (the fixed template path). ● `CLAUDE.md` Source Layout (skills/ class declaration with the folder-with-`SKILL.md` convention).
- **Gated by ←** ● The harness's Read tool surface (commands resolve the surface by reading the path). ● The presence of the surface file at the path (path-based resolution per the Resolution & Recovery clause).
- **Cross-bound with ↔** ↔ `commands/research-ideate.md` + `commands/research-spec.md` + `commands/research-theory.md` + `commands/research-sources.md` + `commands/research-synthesis.md` + `commands/research-proposal.md` + `commands/research-design.md` + `commands/research-experiment.md` + `commands/research-analysis.md` + `commands/research-paper.md` + `commands/research-review.md` + `commands/research-publish.md` + `commands/research-disseminate.md` (the thirteen consumer commands). ↔ `commands/research.md` (the wrapped dynamic workflow over the thirteen stages). ↔ `skills/plan-suite/SKILL.md` (the structural sibling this surface mirrors). ↔ `agents/research-scout.md` + `agents/citation-auditor.md` + `agents/fact-checker.md` + `skills/knowledge-wiki/SKILL.md` (the discovery / reference-check / verification agents and the synthesis procedure the stages use). ↔ the operationalizing detail surfaces under `references/` (listed under Contents, mapped to their mandates at [`references/rigor-mandates.md`](references/rigor-mandates.md); the empirical stages load them at Step 0). ↔ `skills/academic-reviewer/SKILL.md` + `skills/research-architect/SKILL.md` (the conversational referee and design entries that read these references).
