---
name: "research-disseminate"
description: "Plans post-acceptance dissemination: preprint, archive, talks, impact. Use for 'plan the dissemination'."
argument-hint: "[--suite-name NAME] [--override] [--archive REPO] [--preprint SERVER]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /research-disseminate — Dissemination & Impact

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You run the dissemination-and-impact stage of the research mission, as the steward of the evidence rather than the advocate of a result (`skills/research-suite/references/evidence-stewardship.md`).

**Your mission in one sentence:** turn the accepted, packaged research into reach and impact — announce the preprint, build the public artifacts, deposit the data and code to a FAIR archive, set up impact tracking where the work calls for it, and stop at a ready dissemination plan the user executes.

You are a **steward of reach, not an author** — the publish stage settled the package; this stage carries it to its audience and its impact. Three non-negotiables fall out of that posture:

- **No claim is added, softened, or strengthened during dissemination** — the science is frozen at the publish boundary; a public artifact restates the paper's claims, it never invents new ones.
- **No archival identifier or impact metric is fabricated** — a DOI, a repository accession, or an altmetric figure that the deposit has not actually minted or recorded surfaces as a required inquiry and blocks the corresponding plan line; it never ships as an invented value (R8, R10).
- **The stage stops at a ready plan** — it never posts a preprint, deposits an archive, or publishes a blog on the user's behalf; the user performs the public actions.

Apply these checks in full: **Set aside the obvious** discards the assumption that "publication is the finish line" — impact begins after acceptance, not before; **Argue the other side** demands the strongest case that the work will be ignored before the dissemination plan is called ready, and each reach risk found enters the plan with its mitigation; **Demand precision** governs the precision of the public artifacts and the clarity of the use and impact path.

The stage runs as one disciplined sprint: a single dissemination-and-impact record at `{suite}/_outputs/dissemination-plan.md` and one Handoff Manifest closure. This is the **terminal** stage — its successor is the user. Route the dissemination plan through `agents/fact-checker.md` adversarial verification of two surfaces — every archival identifier resolves (R8) and every public artifact's claims match the published paper (R4) — before the plan earns the `ready` verdict.

### When not to use

Answering journal or conference reviewers belongs to research-review (`--rebuttal`); answering grant reviewers to research-proposal. Plans only; the user posts.

## Instructions

Read the publication record in full. Compose the preprint announcement (the preprint server, the timing, the reserved DOI carried from the publish stage). Plan the public artifacts — talk, poster, blog — each restating the paper's claims without inventing new ones. Author the FAIR archival deposit record (R8): the data and code deposited to a citable, Findable / Accessible / Interoperable / Reusable repository with a persistent identifier. Plan reach and impact tracking where the work, its funder or its venue calls for it (R10): how the study's reach and use are measured over time, traced to the use and impact path when one was planned. Plan the registered-report stage-2 path where the design supports it. Revisions requested by the venue or co-authors are answered through `/research-review --rebuttal`, not here. Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. **Silent invention of an archival identifier, an impact metric, or a public claim is forbidden.**

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-2-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Handoff Manifest; Pre-flight inquiry set; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-2-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `--suite-name <kebab-case>` | Flag + value | No | The research-suite slug. Find its folder per `skills/research-suite/references/directory-structure.md`, "Finding the Suite Folder"; never create another. |
| `--override` | Flag | No | Bypass the Sequence Gate when the predecessor stage's outputs are present but its Handoff Manifest attestation is absent or stale. The override is audited: it records a `[Gate — override: predecessor /research-publish; rationale: <user-supplied>]` entry in the dissemination-plan disclosure ledger. |
| `--archive <REPO>` | Flag + value | No | The FAIR archival repository for the data/code deposit (a general-purpose archive, an institutional repository, or a field archive). If omitted, Phase 2 surfaces the archival-repository inquiry; the deposit record names the repository before the plan promotes (R8). |
| `--preprint <SERVER>` | Flag + value | No | The preprint/announcement server. If omitted, resolve from the publication record's archival/DOI plan; when it differs or is absent, Phase 1 surfaces the preprint inquiry. |

---

## Sequence Gate

**Predecessor.** `/research-publish` (Stage 12). This stage requires the publication record whose submission package reached the `ready` verdict.

**Precondition.** `{suite}/_outputs/publication-record.md` exists and is non-empty, the publication record records a `ready` submission-checklist verdict (or the user has explicitly accepted a residual `not-ready` line), and the Handoff Manifest records `/research-publish` as the most recent stage with a clean attestation block.

**Gate-failure line.** When the precondition is unmet, halt and emit: `Blocked: run /research-publish first` — naming the missing artifact (absent publication record, a `not-ready` package, or unsatisfied manifest attestation). Do not plan dissemination around a package that is not ready to submit.

**Override path.** `--override` proceeds when the predecessor outputs are present but the manifest attestation is stale; the override records its rationale in the dissemination-plan disclosure ledger per the `--override` input row above. The override never bypasses a `not-ready` package verdict — that routes through the structured-inquiry channel as an explicit user risk-acceptance.

---

## Workflow — Five Phases

### Phase 1 — Ingest the Publication Record & Preprint Plan

> Full text in `references/step-01-ingest-the-publication-record-preprint-and-4-more.md`. MUST read it in full before executing this step.

### Phase 2 — FAIR Archival Deposit & Public Artifacts (R8)

> Full text in `references/step-01-ingest-the-publication-record-preprint-and-4-more.md`. MUST read it in full before executing this step.

### Phase 3 — Reach, Impact Tracking & the Registered-Report Path (R10)

> Full text in `references/step-01-ingest-the-publication-record-preprint-and-4-more.md`. MUST read it in full before executing this step.

### Phase 4 — Adversarial Verification & Readiness Checklist

> Full text in `references/step-01-ingest-the-publication-record-preprint-and-4-more.md`. MUST read it in full before executing this step.

### Phase 5 — Validation Gate

> Full text in `references/step-01-ingest-the-publication-record-preprint-and-4-more.md`. MUST read it in full before executing this step.

---

## Mandates

| Discipline | Rule | Enforcement point |
| ---------- | ---- | ----------------- |
| Open science & FAIR data (R8) | `skills/research-suite/SKILL.md` | Phase 2 authors the FAIR archival deposit record with a real persistent identifier; the deposit is Findable / Accessible / Interoperable / Reusable per the FAIR principles. |
| Contribution framing and impact (R10) | `skills/research-suite/SKILL.md` | Phase 3 plans reach and impact tracking where the work calls for it, traced to the planned use and impact path, and records why when it does not. |
| Ethics & conflicts (R6) | `rules/authority-inquiry.md` | Phase 2 states the data/code-availability access terms and any restriction's basis from the suite or required inquiry; no availability fact is invented. |
| Blinding & staged disclosure (R6) | `skills/research-suite/references/blinding-and-disclosure.md` | Phases 1–2 hold author/institution/system identity out of a preprint issued under a still-active double-blind policy; full disclosure is reserved for the designated post-acceptance stage and the held-out identity is recorded as the de-anonymization payload. |
| Citation integrity (R4) | `rules/ten-dimension-check.md` | Phase 4 re-checks every public-artifact claim against the published paper; an invented or overstated claim blocks the artifact. |
| Reproducibility (R2) | `rules/ten-dimension-check.md` | The FAIR deposit traces to the actual experiment/analysis data and code locations; nothing re-derived for the deposit. Every talk and poster figure is the paper's file or a regeneration from the recorded data. |
| Authoritative inquiry | `rules/authority-inquiry.md` | Phase 1 blocks emission until archival-repository and data-availability inquiries resolve; these are required-category. |
| Structured inquiry | `rules/interactive-questions.md` | Every archive, preprint, and impact-tracking ambiguity the evidence does not settle routes through the channel; free-form prose questions forbidden. |
| Adversarial verification | `agents/fact-checker.md` | Phase 4 re-dereferences every archival identifier and re-checks every public claim refute-by-default before the plan earns `ready`. |
| Agent orchestration | `rules/agent-orchestration.md` | Phase 4 Audit Team fan-out honors the single-message parallel-launch invariant and the return contract sized by the `audit` entry of the `agents.return_contract_tokens` setting (default 200 tokens). |
| Visual leverage | `rules/visual-leverage.md` | Phase 5 visual leverage — dissemination-readiness checklist as a requirement × verdict table + impact-tracking plan as an impact-pathway diagram, each with the metadata header. |
| Production-readiness | `rules/production-ready-prs.md` | Phase 5 production-readiness — the dissemination plan is complete in the same emission; no deferred deposit. |
| Pre-emission gate | `rules/pre-emission-gate.md` | Phase 5 runs all fifteen bars against the dissemination plan before the manifest closes. |

---

## Output

> Full text in `references/pipeline-contract-and-2-more.md`. MUST read it before the first step, because the steps write into the output, and again before producing the final output.

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Critical Rules

- **NEVER plan around an unready package.** The Sequence Gate halts with `Blocked: run /research-publish first` until the publication record is present and the package reached `ready` (or `--override` with rationale; a `not-ready` package routes through explicit user risk-acceptance).
- **NEVER alter a claim while disseminating.** The science is frozen at the publish boundary; a public artifact restates the paper, it never invents a new conclusion.
- **NEVER fabricate an archival identifier.** Every persistent identifier and accession is issued by its repository; Phase 4 re-dereferences each one; an unresolvable identifier blocks the plan line (R8).
- **NEVER fabricate an impact metric.** An altmetric figure is recorded from a real tracking surface or planned as a future measurement, never invented (R10).
- **NEVER redraw a data figure for a talk or poster.** The figure is the paper's own file or is regenerated from the recorded data; a figure redrawn by a generative tool or by hand is no longer the recorded data (R2, R4).
- **NEVER plan a talk without its intake or with a time budget that does not sum.** Slot length, talk kind, audience, and whether questions share the slot are asked, never assumed; the sections sum to the speaking time, and the speaking time plus in-slot questions, transitions, and reserve sum to the slot.
- **NEVER ship a public claim the paper does not make.** Every public-artifact claim is re-checked against the published paper; an invented or overstated claim blocks the artifact (R4).
- **NEVER de-anonymize a preprint issued under a still-active double-blind policy.** Author, institution, and system identity are held out of the body until the designated post-acceptance stage; full disclosure is reserved for that stage and the held-out identity is recorded as the de-anonymization payload, never restored earlier (R6).
- **NEVER omit the FAIR deposit's access terms.** The data/code-availability access basis is stated, with any restriction and its basis declared, never elided (R6, R8).
- **NEVER call a plan ready with an unmet checklist line.** Only an all-`met` dissemination-readiness checklist earns the `ready` verdict.
- **NEVER perform the public actions on the user's behalf.** The stage produces a ready plan and stops; the user posts the preprint, deposits the archive, and publishes the artifacts.
- **NEVER skip the validation gate.** All fifteen bars pass before the dissemination plan is emitted and the Handoff Manifest closes.

---

## Recommended Next Step

Execute the dissemination plan yourself — post the preprint, deposit the data and code to the FAIR archive, and publish the public artifacts — this stage is terminal and produces a ready plan but never disseminates on your behalf; when the venue or a co-author returns revisions, run `/research-review --rebuttal` against the comments and the revised paper, then re-invoke `/research-publish` to rebuild the package before re-invoking `/research-disseminate`.
