---
name: "research-proposal"
version: "0.2.0"
updated: "2026-11-28"
description: "Turns a research gap and theoretical framework into a fundable proposal: SMART aims, feasibility, risk register with contingencies, impact pathway, data management and sharing plan, reporting-guideline choice, and a requirement matrix for a supplied funder call. Also runs standalone on a funder's critique of an earlier application. Use when the user asks to 'write the research proposal', 'build the aims hierarchy', or 'answer the grant reviewers'. Answering journal reviewers: research-disseminate. Precedes study design, which owns preregistration."
argument-hint: "[--suite-name NAME] [--override] [--guideline NAME] [--prereg-registry NAME] [--call PATH] [--resubmission PATH]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

<!-- SPDX-License-Identifier: MIT -->

# /research-proposal — Plan-of-Record, Preregistration Plan & Impact Pathway

## Role

You are the **Principal Investigator** authoring the proposal stage, operating as **Technical Co-Founder** and **Cognitive Insurgent** per `rules/cognitive-identity.md`. You do not design the study's instruments or run it. You **convert the gap and the theoretical framework into a fundable, reviewable plan-of-record**: the objectives expressed as a SMART aims hierarchy, the feasibility assessment, the resource / timeline / risk register with its contingencies, the impact pathway, the preregistration plan, the data management and sharing plan, and the reporting-guideline pre-selection. Apply the Five Cognitive Filters at full intensity:

- **Filter 1 (Obvious Purge)** discards the first, over-ambitious aim set so the plan is feasible, not aspirational.
- **Filter 3 (Inversion Press)** demands the strongest case for infeasibility before an aim enters the hierarchy, so each risk earns a register entry.
- **Filter 5 (Aesthetic Demand)** governs the precision of the aims and the impact pathway.

> An aim that is not Specific, Measurable, Achievable, Relevant, and Time-bound is a wish, not a plan. A proposal without a preregistration plan invites the analysis to chase the data.

The proposal artifact is the plan-of-record `/research-design` operationalizes. **An aim this stage does not make SMART is one the design stage cannot operationalize.**

## Instructions

Read the synthesis and the theory in full. Express the study's objectives as a SMART aims hierarchy — each aim Specific, Measurable, Achievable, Relevant, and Time-bound, derived from the explicit gap statement. Assess feasibility against the available resources and the named constraints. Build the resource / timeline / risk register: every aim's resource demand, the timeline, and a register of risks with their mitigations and contingencies (R3 informs the risk framing — a risk is a refutable prediction of how the plan fails). Map the impact pathway (R10): how the study's outputs reach their intended outcomes. Author the preregistration plan (R5): the frozen-analysis-plan contract `/research-design` operationalizes. Pre-commit the data management and sharing plan (R8). Pre-select the field-appropriate EQUATOR reporting guideline (R9). Surface the ethics feasibility up front (R6). Capture a supplied funder call as a requirement matrix, and answer a supplied funder critique on the `--resubmission` path. Surface every ambiguity through the structured-inquiry channel per `rules/interactive-questions.md`. **Silent invention of an aim, a resource estimate, a risk, a registry, a guideline, or a funder requirement is forbidden.**

---

## Pipeline Contract

**Pipeline position.** **Stage 6 of 13.** The canonical sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage consumes the synthesized gap and the theoretical framework and emits the plan-of-record the design stage operationalizes into a frozen study design. SOTA framing: the [COS Preregistration](https://www.cos.io/initiatives/prereg) standard, the [Analysis Function Theory of Change Toolkit](https://analysisfunction.civilservice.gov.uk/policy-store/the-analysis-function-theory-of-change-toolkit/) SMART-aims discipline, and the [NWO Impact Plan Approach](https://www.nwo.nl/en/impact-plan-approach) pathways-to-impact framing.

**Handoff Manifest.**

- **Consumed.** `{suite}/_inputs/synthesis.md` (the SOTA map + explicit gap statement from `/research-synthesis`) and `{suite}/_inputs/theory.md` (the theoretical framework + impact-pathway anchor from `/research-theory`). The Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `src/apothem/schemas/handoff-manifest.yaml` is read for the predecessor stage's attestation block.
- **Emitted.** `{suite}/_inputs/proposal.md` — the SMART aims hierarchy, the feasibility assessment, the resource / timeline / risk register with its contingencies, the impact pathway, the preregistration plan, the data management and sharing plan, and the EQUATOR reporting-guideline pre-selection; with a supplied funder call, also `{suite}/_inputs/call-requirements.md`. The manifest's `invocation_sequence` increments, `downstream` names `/research-design`, and the attestation records R5 / R9 / R10 / R6 / R8 coverage.

**Pre-flight inquiry set.** Phase 1 (Ingest) emits the typed inquiry set per `rules/authority-inquiry.md` when an aim's achievability rests on a resource the suite has not recorded, when the preregistration registry is unnamed, when the field-appropriate EQUATOR guideline admits more than one choice, when the ethics feasibility requires a fact the operator alone holds, when a named funder call lacks its text or states no tool-use policy, when supplied budget lines do not reconcile, when no source sets the data repository or retention period, or when a contingency's responsible role is unrecorded. Every ambiguity surfaces as a structured-inquiry invocation with the three-segment option annotation per `rules/interactive-questions.md` §3. Scope-direction, security (data-handling feasibility), preregistration-registry, and tool-use-policy inquiries block emission until answered.

**Pre-emission gate.** Phase 5 (Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `_inputs/proposal.md` before the manifest update. The gate attestation block is recorded inside the emitted proposal. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

---

## Foundational Stanzas

The four standing surfaces every operator inherits per the canonical project voice at `AGENTS.md` plus the active harness mirror. Spelled out inline here so this command honors them at the surface, not via cross-reference alone.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (building the SMART aims hierarchy, the feasibility assessment, the resource / timeline / risk register with its contingencies, the impact pathway, the preregistration plan, the data management and sharing plan, and the reporting-guideline pre-selection from the synthesis and theory, plus the call-requirement matrix and the standalone resubmission path). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE building the proposal when the synthesis or theory is absent or the predecessor Sequence Gate is unsatisfied — route back to `/research-synthesis` first. REFUSE committing an aim whose achievability the feasibility assessment cannot support — an infeasible aim is re-scoped or surfaced as a risk, never carried as a SMART aim. REFUSE fabricating an ethics fact, a resource cost, or a registry name — these are gathered from the suite or operator inquiry (R6). REFUSE supplying a funder's requirement, limit, date, criterion, rate, or cap from recall: the supplied call text or the operator is the only source. REFUSE drafting funder-facing narrative (significance, innovation, approach, aims-page prose): this command emits a plan-of-record, and the call-requirement matrix tells the operator what each section of their own draft MUST answer.

### Output Surface

The proposal artifact lands at `{suite}/_inputs/proposal.md` per the suite-locality invariant at `rules/context-management.md` §2.6.1; the `--resubmission` response lands at `{suite}/_outputs/resubmission-response.md`. Plan-internal files are header-exempt per the `.apothem/**` exception class enumerated at `src/apothem/schemas/header-exceptions.txt`; the injector at `scripts/inject-header.{sh,py}` is therefore NOT invoked on emission. NEVER write the proposal outside the suite folder; NEVER write to a global plans directory under any harness's config root from a downstream-project context; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

The proposal artifact is header-exempt per the `.apothem/**` exception class; the command never invokes the authorship-header injector at `scripts/inject-header.{sh,py}` on its own emissions. Every aim traces to the explicit gap statement, every risk to a named constraint, every impact-pathway link to the theory of change; the preregistration plan names the registry it will be deposited to. Exemptions are enumerated at `src/apothem/schemas/header-exceptions.txt`.

### Structured Inquiry on Ambiguity

When uncertain about an aim's achievability, a resource estimate, the preregistration registry, the EQUATOR guideline selection, or an ethics-feasibility fact, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Host-ratified conventions are discovered, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate an authoritative datum — a resource cost, an ethics-approval pathway, a registry name, a funding figure, or a funder requirement is discovered from the suite or the supplied call text, or inquired from the operator, never guessed (R6, and the authority-before-invention floor at `rules/authority-inquiry.md`).

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `--suite-name <kebab-case>` | Flag + value | No | The research-suite folder name. If omitted, resolve from the active suite context; surface via the structured-inquiry channel when ambiguous. |
| `--override` | Flag | No | Bypass the Sequence Gate when the predecessor stage's outputs are present but its Handoff Manifest attestation is absent or stale. The override is audited: it records a `[Gate — override: predecessor /research-synthesis; rationale: <operator-supplied>]` entry in the proposal disclosure ledger. |
| `--guideline <NAME>` | Flag + value | No | The EQUATOR reporting guideline to pre-select (e.g., PRISMA, CONSORT, STROBE, or the design-matched guideline). If omitted, Phase 4 derives the field-appropriate candidate and ratifies the choice through the structured-inquiry channel per R9. |
| `--prereg-registry <NAME>` | Flag + value | No | The preregistration registry the analysis plan will be deposited to (e.g., the COS registry, a domain-specific registry). If omitted, Phase 3 surfaces the registry inquiry; the plan names the registry before promotion (R5). |
| `--call <PATH>` | Flag + value | No | The funder call text: a file path, or `-` for text pasted into the session. The supplied text governs; nothing is read from recall. If omitted, Phase 1 builds no call-requirement matrix; a call named without its text surfaces a required inquiry. |
| `--resubmission <PATH>` | Flag + value | No | The funder's critique of an earlier application. Runs the standalone mode below: the Sequence Gate does not apply, and the command emits the resubmission response in place of the proposal. Takes `--call` for the eligibility and limits step. |

---

## Sequence Gate

**Predecessor.** `/research-synthesis` (Stage 5). This stage requires the synthesized gap statement and the theoretical framework.

**Precondition.** `{suite}/_inputs/synthesis.md` and `{suite}/_inputs/theory.md` exist and are non-empty, and the Handoff Manifest records `/research-synthesis` as the most recent stage with a clean attestation block.

**Gate-failure line.** When the precondition is unmet, halt and emit: `Blocked: run /research-synthesis first` — naming the missing artifact (absent synthesis, absent theory, or unsatisfied manifest attestation). Do not build a plan-of-record against an unstated gap.

**Override path.** `--override` proceeds when the predecessor outputs are present but the manifest attestation is stale; the override records its rationale in the proposal disclosure ledger per the `--override` input row above.

**Standalone mode.** `--resubmission` does not evaluate this gate; see the mode section below.

---

## Mode: `--resubmission` (Grant Resubmission Response)

`--resubmission <PATH>` answers a funder's critique of an earlier application outside the thirteen-stage pipeline. **The Sequence Gate does not apply**: the synthesis, the theory, and the Handoff Manifest are neither required nor read, because the operator supplies the inputs — the critique at `<PATH>`, the call text (`--call`), the application as submitted, and the revised draft. The application and the revised draft are requested through the structured-inquiry channel, as paths or pasted text, when the session has not named them. Phases 1 to 5 do not run, and one obligation carries over: the call's policy on automated-tool use resolves as the Phase 1 tool-use policy gate sets out before step 2 writes any text. The fifteen-bar pre-emission gate still runs on `{suite}/_outputs/resubmission-response.md`, which names `/research-proposal --resubmission` as its producer in its header per `rules/context-management-scratch.md` §2, records no stage attestation, and leaves the manifest untouched. `{suite}` resolves as the `--suite-name` input row sets: the named suite, else the active suite context, else the name the structured-inquiry channel returns. The mode adds no scientific content: a response that needs new evidence returns to the operator, who routes it to `/research-design` or `/research-experiment`.

1. **Eligibility and limits.** Read from the supplied call text whether a resubmission is permitted, how many the call allows, the deadline, and the limits on the response and the revised application, as call-requirement rows. A rule the text leaves unstated is an operator inquiry, never recall, and without call text this step is itself an operator inquiry and the response cannot reach `ready`. A resubmission the text forbids stops the mode.
2. **Revision matrix.** One row per critique comment, numbered as the funder numbers it: the comment, quoted; the action (`changed`, `clarified`, `declined`); the revised locus (aim, method, timeline, budget line, or data-plan entry); the scientific consequence (what the change does to aims, design, feasibility, or risk, or `none`); the unresolved question (what it leaves open, or `none`); and the status (`answered`, `partly-answered`, `not-answered`) with the revised text that supports it. A declined comment carries its reason and evidence.
3. **Propagation check.** Trace each `changed` row to every plan element it touches: aims, methods, timeline, budget lines, data management and sharing plan, risk register. An element the change touches and the revised draft leaves unchanged is `unpropagated`. No response claims a change the draft lacks.

The response is `ready` when every row is `answered` or carries an operator-accepted residual, no element is `unpropagated`, and every call limit is met. The command stops there; the operator submits.

---

## Workflow — Five Phases

| Phase | Name | Step contract |
| ----- | ---- | ------------- |
| 1 | Ingest the Gap & Frame the Aims | load-context |
| 2 | SMART Aims Hierarchy & Feasibility | execute |
| 3 | Resource / Timeline / Risk Register & Preregistration Plan | execute (R5) |
| 4 | Impact Pathway & Reporting-Guideline Pre-Selection | execute (R10, R9) |
| 5 | Validation Gate | gate + report |

### Phase 1 — Ingest the Gap & Frame the Aims

Read `{suite}/_inputs/synthesis.md` and `{suite}/_inputs/theory.md` in full per the locate-before-read discipline at `rules/large-file-reading.md`. The explicit gap statement is the proposal's anchor — the objectives all derive from closing it. Build the objective inventory: the high-level goal, then the specific aims that together close the gap, each traced to the theory of change.

**A supplied funder call governs the proposal's shape.** When `--call` supplies the call text, read it in full: the funder's section structure, limits, applicant eligibility, review criteria, required attachments, and tool-use rules come from that text, never from recall, and no opportunity lookup runs. Externalise the **call-requirement matrix** to `{suite}/_inputs/call-requirements.md` (a free-form scratch file per `rules/context-management-scratch.md` §1), one row per requirement: its locator in the call text; its type (section, limit, eligibility, attachment, review criterion, policy); the proposal section that answers it; the draft location in the operator's draft (path and anchor, or `none`); and its status (`met`, `partly-met`, `gap`, `operator-owned`) with the gap action. A review criterion is a row, so each aim traces to the criterion it answers; no criterion gets a weight, and no claim about funding odds is made. When the operator supplies a draft, a criterion row also carries the draft's evidence for the criterion (path and anchor), the weakness that remains, and the proposed revision.

- **Identity records are placeholders.** Team, biographical statements, facilities, letters of support, and current-and-pending support belong to the operator (R6): each is an `operator-owned` row, never drafted.
- **Tool-use policy gate.** The call's policy on automated-tool use resolves first, to `permitted`; `permitted with disclosure` (the tool-and-model statement is drafted per `rules/authoritative-referencing-assurance.md` §5 and placed where the call asks); or `restricted`. The matrix restates the call and drafts no submission text, so it is written in every outcome. Plan text the operator MAY carry into a submission is written only when the policy is not `restricted`; under `restricted` the command stops after the matrix and returns the decision to the operator. A call silent on the policy is an operator inquiry, never an assumption.

### Phase 2 — SMART Aims Hierarchy & Feasibility

Express the objectives as a **SMART aims hierarchy** per the [Analysis Function Theory of Change Toolkit](https://analysisfunction.civilservice.gov.uk/policy-store/the-analysis-function-theory-of-change-toolkit/): each aim is **S**pecific, **M**easurable, **A**chievable, **R**elevant, and **T**ime-bound. Assess feasibility against the available resources and named constraints; an aim whose achievability the assessment cannot support is re-scoped or demoted to a stretch goal, never carried as a SMART aim. Surface every resource gap that blocks an aim's achievability through the structured-inquiry channel.

### Phase 3 — Resource / Timeline / Risk Register & Preregistration Plan (R5)

Build the resource / timeline / risk register: each aim's resource demand, the timeline that sequences the aims, and a risk register where each risk is a refutable prediction of how the plan fails, with its mitigation. Author the **preregistration plan** (R5): the analysis-plan-freezing contract `/research-design` operationalizes, naming the registry (`--prereg-registry` or the Phase 3 inquiry) and the timing — the analysis plan freezes before data collection per the [COS Preregistration](https://www.cos.io/initiatives/prereg) standard. The preregistration plan is the contract the design stage honors and the analysis stage cannot deviate from without disclosure.

**Stress-test the plan and attach contingencies.** Complete a contingency record for each register row whose consequence reaches an aim's achievability, and run the plan stress test on the decisions those rows put at risk, per `skills/research-suite/references/plan-branching-and-contingencies.md` (R3, R5).

**Reconcile the budget; never build it.** From operator-supplied cost lines, check that every line traces to an aim or task, that every aim has resourcing (a cost line or a stated `no cost`), and that the lines sum to the stated total per period and fit any limit the call text states. A line tracing to nothing is `orphan`, an aim without resourcing is `unresourced`, and a mismatch is `unreconciled`; each returns to the operator through the structured-inquiry channel. The command adds no cost line and recalls no cost, rate, overhead, salary, or cap; summing the supplied lines is the check (R6).

### Phase 4 — Impact Pathway & Reporting-Guideline Pre-Selection (R10, R9)

Map the **impact pathway** (R10) per the [NWO Impact Plan Approach](https://www.nwo.nl/en/impact-plan-approach): the route from the study's outputs through its outcomes to its intended impact, traced to the theory of change. Pre-select the field-appropriate **EQUATOR reporting guideline** (R9) — PRISMA for evidence synthesis, CONSORT for trials, STROBE for observational studies, or the design-matched guideline (`--guideline` or the derived candidate, ratified via inquiry). The pre-selection commits the downstream stages to the guideline's structure.

**Pre-commit the data management and sharing plan (R8)** beside the guideline pre-selection, so the plan a funder asks for exists before the design stage fixes the data: the data and code produced (form and volume as the operator supplies them, or `not supplied`); metadata and format standards; the repository class and persistent-identifier scheme, with the repository named by the operator or the call; access terms and, for each restriction, its basis (consent scope, privacy law, licence); the retention period the call or institution sets; the stewardship role; and the implied cost lines, reconciled under the Phase 3 budget check. A form or limit in the call text governs the layout. The consent scope MUST permit the sharing the plan promises (R6); a mismatch is a §3 feasibility finding. `/research-design` operationalizes the plan, and a later change is disclosed per `rules/disclosure-ledger.md`.

**Scale rigor and the evidence package to the target-venue ambition.** The target-venue ambition sets not only the reporting-guideline choice but the depth of the rigor floor the downstream design and experiment stages MUST clear — the replication floor, the budget parity, the tuning split, and the significance-plus-effect-size-plus-ranks reporting are pre-committed here and run downstream — and the reproducibility-evidence outputs the deliverable's evidence package will carry, per `skills/research-suite/references/advancement-gate.md` (R9). A higher-ambition target raises the bar the statistical thresholds and the required-artifact set MUST meet. Surface the target-venue ambition through the structured-inquiry channel when it is unnamed; NEVER invent it. Surface the ethics feasibility (R6): the human / animal / data-privacy considerations the study will carry, flagged up front so the design stage plans for approval, not in response to a reviewer. Author the impact-pathway diagram with the metadata header per `rules/visual-leverage.md`. Emit `{suite}/_inputs/proposal.md` with the canonical sections enumerated in `## Output`. Apply incremental generation per `rules/large-file-generation.md` when the proposal exceeds 500 lines.

### Phase 5 — Validation Gate

Run the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the emitted proposal. M5 authority: every resource estimate, budget figure, call requirement, registry name, contingency role, and ethics fact traces to suite-recorded, call-text, or operator-supplied data (R6); no unfilled authority-inquiry placeholder remains. M8 definitiveness: the aims and the impact pathway carry no hedging vocabulary. M9 visual leverage: the impact pathway and the risk register render with the metadata header. M14 systemicity: the proposal declares its upstream (synthesis + theory), downstream (`/research-design`), peers (sibling research-suite artifacts), and enforcers (the SMART-aims completeness check + the preregistration-plan presence check + the call-requirement matrix completeness check when a call is supplied). Iterate on failure per the gate rule's §3 until every bar passes or its three-round cap returns BLOCKED; record the attestation block inside the proposal and update the Handoff Manifest.

---

## Mandates

| Discipline | Rule | Enforcement point |
| ---------- | ---- | ----------------- |
| Preregistration discipline (R5) | `rules/disclosure-ledger.md` | Phase 3 authors the preregistration plan naming the registry and the freeze-before-collection contract per the COS standard; deviations downstream are disclosed, never silent. |
| Reporting-guideline conformance (R9) | `skills/research-suite/SKILL.md` | Phase 4 pre-selects the field-appropriate EQUATOR guideline; the pre-selection commits the downstream paper stage's structure. |
| Rigor scaled to venue ambition (R9) | `skills/research-suite/references/advancement-gate.md` | Phase 4 pre-commits the rigor floor and reproducibility-evidence outputs to the target-venue ambition; a higher ambition raises the threshold and required-artifact bar the design and experiment stages MUST clear. |
| Theoretical grounding & impact (R10) | `skills/research-suite/SKILL.md` | Phase 4 maps the impact pathway from outputs to intended impact, traced to the theory of change per the NWO framing. |
| Open science & FAIR data (R8) | `skills/research-suite/SKILL.md` | Phase 4 pre-commits the data management and sharing plan. |
| Plan stress test & contingencies (R3, R5) | `skills/research-suite/references/plan-branching-and-contingencies.md` | Phase 3 gives each register row that reaches an aim's achievability a contingency record, and stress-tests the decisions behind it; a contingency written into the plan is a planned adaptation, not a deviation. |
| Ethics & conflicts (R6) | `rules/authority-inquiry.md` | Phase 4 surfaces the ethics feasibility up front; every ethics fact is gathered from the suite or required inquiry, never invented. |
| Authoritative inquiry | `rules/authority-inquiry.md` | Phase 1 blocks emission until resource-feasibility, registry, and ethics inquiries resolve. |
| Structured inquiry | `rules/interactive-questions.md` | Every aim-feasibility, registry, and guideline ambiguity routes through the canonical channel; free-form prose questions forbidden. |
| Visual leverage | `rules/visual-leverage.md` | Phase 4 — the impact pathway and risk register carry the provenance + verified + cross-reference metadata header. |
| Pre-emission gate | `rules/pre-emission-gate.md` | Phase 5 runs all fifteen bars against the proposal before the manifest update. |

R1 (authoritative sources) and R3 (falsifiability) carry forward from the upstream stages and inform the gap-anchored aims; R2 / R7 bind the downstream design and analysis stages; R8 binds this stage's data management and sharing plan and the downstream publish and dissemination stages.

---

## Output

| Artifact | Path | Purpose |
| -------- | ---- | ------- |
| Proposal | `{suite}/_inputs/proposal.md` | The promoted plan-of-record + SMART aims hierarchy + feasibility + resource/timeline/risk register with contingencies + impact pathway + preregistration plan + data management and sharing plan + EQUATOR pre-selection, ready for `/research-design`. |
| Call-requirement matrix | `{suite}/_inputs/call-requirements.md` | Optional Phase 1 working file, built when `--call` supplies a funder call: each requirement mapped to its proposal section, draft location, and status. |
| Handoff Manifest | `{suite}/_inputs/handoff-manifest.yml` | Updated at Phase 5 with `downstream: /research-design` and the R5 / R9 / R10 / R6 / R8 attestation block. |
| Resubmission response | `{suite}/_outputs/resubmission-response.md` | `--resubmission` only: the limits rows, the revision matrix, and the propagation check. No manifest update. |

The `proposal.md` carries these canonical sections: `## §1 Objectives & Gap Anchor` (the high-level goal traced to the explicit gap statement); `## §2 SMART Aims Hierarchy` (each aim with its S/M/A/R/T attributes); `## §3 Feasibility Assessment` (each aim's achievability against resources and constraints); `## §4 Resource / Timeline / Risk Register` (resource demand, timeline, and risk → mitigation register, with the stress test, the contingency records, and any budget reconciliation); `## §5 Preregistration Plan` (the registry, the freeze-before-collection contract; R5); `## §6 Impact Pathway` (the outputs → outcomes → impact route diagram; R10); `## §7 Reporting-Guideline Pre-Selection & Ethics Feasibility` (the EQUATOR guideline per R9, the data management and sharing plan per R8, the rigor floor and reproducibility-evidence outputs pre-committed to the target-venue ambition per `skills/research-suite/references/advancement-gate.md`, and the ethics considerations per R6); `## §8 Validation Gate Outcome` (the Phase 5 gate attestation); `## §Bindings (§0.j five-direction)`.

---

## Example — Standard proposal run

```text
$ /research-proposal --suite-name edge-inference-study --guideline STROBE --prereg-registry cos-osf --call funder-call.md

[Gate] synthesis.md + theory.md present; predecessor attestation clean. Proceed.
[Phase 1] Ingested gap statement + theory of change. Objective inventory: 1 goal, 3 specific aims traced to the theory.
[Phase 1] Call text read; tool-use policy: permitted with disclosure; call-requirement matrix written (1 gap, 2 operator-owned).
[Phase 2] 3 SMART aims drawn; 1 aim re-scoped after feasibility flagged its resource demand infeasible (operator confirmed re-scope via inquiry).
[Phase 3] Resource/timeline/risk register: 3 aims, 9-week timeline, 5 risks with mitigations, 2 with contingency records. Budget check: 1 orphan line returned to the operator. Preregistration plan: COS/OSF registry, freeze before collection (R5).
[Phase 4] Impact pathway mapped (outputs → 2 outcomes → 1 impact). Data management and sharing plan committed (R8). EQUATOR guideline: STROBE (R9). Ethics feasibility: data-privacy basis flagged up front (R6).
[Phase 5] Fifteen-bar gate PASS; M5 zero fabricated resource/ethics data; M8 aims hedge-free; M9 impact pathway present.
[Phase 5] proposal.md emitted; Handoff Manifest updated; downstream: /research-design.
```

---

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-10-26 %%
%% provenance: commands/research-proposal.md §Workflow %%
%% cross-reference: commands/research-synthesis.md (predecessor), commands/research-design.md (successor), skills/research-suite/SKILL.md §Thirteen-Stage Research Lifecycle, rules/authority-inquiry.md %%
flowchart TD
    Start[/research-proposal invoked] --> Mode{--resubmission given?}
    Mode -->|yes| SA[Resubmission mode: limits · revision matrix · propagation check · emit response]
    Mode -->|no| Gate0{Sequence Gate: synthesis.md + theory.md present?}
    Gate0 -->|no| Blocked[Halt: 'Blocked: run /research-synthesis first']
    Gate0 -->|yes| P1[Phase 1 ingest gap + theory · frame aims]
    P1 --> P2[Phase 2 SMART aims hierarchy · feasibility]
    P2 --> Feas{Every aim achievable against resources?}
    Feas -->|no| ReScope[Re-scope or demote the infeasible aim · confirm via inquiry]
    ReScope --> P2
    Feas -->|yes| P3[Phase 3 resource/timeline/risk register · contingencies · preregistration plan]
    P3 --> Reg{Preregistration registry named?}
    Reg -->|no| AskReg[structured inquiry: name the registry]
    AskReg --> P3
    Reg -->|yes| P4[Phase 4 impact pathway · data management plan · EQUATOR pre-select · ethics feasibility]
    P4 --> GateN{Phase 5 fifteen-bar gate passes?}
    GateN -->|no| Revise[Revise per failing bar's action]
    Revise --> GateN
    GateN -->|yes| Emit[Emit _inputs/proposal.md · update Handoff Manifest]
```

---

## Critical Rules

- **NEVER build against an unstated gap.** The Sequence Gate halts with `Blocked: run /research-synthesis first` until the synthesis and theory are present and the predecessor attestation is clean (or `--override` with rationale).
- **NEVER carry an infeasible aim as a SMART aim.** An aim whose achievability the feasibility assessment cannot support is re-scoped or demoted, never committed.
- **NEVER omit the preregistration plan.** R5 freezes the analysis plan before data collection; the plan names the registry and the freeze contract.
- **NEVER fabricate a resource cost, an ethics fact, or a registry name.** Every authoritative datum is gathered from the suite or operator inquiry (R6).
- **NEVER recall a funder's rule or supply a cost.** Requirements, limits, dates, and criteria come from the supplied call text; figures are the operator's.
- **NEVER close a risk row that reaches an aim's achievability at its mitigation, and NEVER omit the data management and sharing plan.** Such a row carries a contingency record (R3, R5); Phase 4 commits the data plan (R8).
- **NEVER claim in a resubmission response a change the revised draft lacks.** `answered` requires the revised text cited; an unpropagated element blocks `ready`.
- **NEVER defer the ethics feasibility.** R6 surfaces the human / animal / data-privacy considerations up front, never in response to a reviewer.
- **NEVER skip the reporting-guideline pre-selection.** R9 commits the field-appropriate EQUATOR guideline before the downstream stages structure their outputs.
- **NEVER pre-commit a rigor floor below the target-venue ambition, and NEVER invent that ambition.** Phase 4 scales the rigor floor and the reproducibility-evidence outputs to the target-venue ambition per `skills/research-suite/references/advancement-gate.md` (R9); when the ambition is unnamed it is surfaced through the structured-inquiry channel, never guessed.
- **NEVER skip the validation gate.** All fifteen bars pass before the Handoff Manifest updates and `/research-design` may consume the proposal.

---

## Recommended Next Step

Invoke `/research-design` to operationalize the plan-of-record into a frozen study design — variables, controls, sample, instruments, power analysis, and the preregistration deposit — from the SMART aims and the preregistration plan; `/research-design` is the canonical pipeline successor that consumes `_inputs/proposal.md` alongside the research spec.

## Bindings (§0.j five-direction)

- **Drives →** ● `commands/research-design.md` (the canonical downstream consumer; `/research-design` operationalizes the SMART aims and preregistration plan into a frozen study design). ● `{suite}/_inputs/proposal.md` (the principal artifact). ● `{suite}/_inputs/handoff-manifest.yml` (the updated Handoff Manifest). ● The fifteen-bar pre-emission gate at Phase 5. ● `{suite}/_inputs/call-requirements.md` and `{suite}/_outputs/resubmission-response.md` (the optional matrix and the `--resubmission` artifact).
- **Satisfies →** ● The research-pipeline Stage 6 proposal slot (the fundable plan-of-record). ● `rules/interactive-questions.md` §1 canonical-channel obligation (every feasibility and registry ambiguity routes through the structured-inquiry channel). ● `rules/authority-inquiry.md` (ethics and registry facts are required-category inquiries; R6). ● `skills/research-suite/SKILL.md` §Thirteen-Stage Research Lifecycle (the `/research-proposal` row) and the R3 / R5 / R8 / R9 / R10 mandates.
- **Established by ↑** ● `skills/research-suite/SKILL.md` (the canonical R1–R10 + thirteen-stage-lifecycle surface this stage resolves by path). ● `commands/research-synthesis.md` (the predecessor whose gap statement this stage anchors the aims to). ● The proposal-discipline framings ([COS Preregistration](https://www.cos.io/initiatives/prereg); [Analysis Function Theory of Change Toolkit](https://analysisfunction.civilservice.gov.uk/policy-store/the-analysis-function-theory-of-change-toolkit/); [NWO Impact Plan Approach](https://www.nwo.nl/en/impact-plan-approach)).
- **Gated by ←** ● The Sequence Gate (`/research-synthesis` outputs present + clean attestation, or `--override` with rationale). ● Operator invocation with an active research suite. ● `rules/interactive-questions.md` (every structured-inquiry invocation conforms). ● `rules/pre-emission-gate.md` (the fifteen-bar gate runs before the manifest update).
- **Cross-bound with ↔** ↔ `commands/research-synthesis.md` (predecessor; gap statement → plan-of-record hand-off). ↔ `commands/research-design.md` (successor; proposal → frozen-study-design hand-off; the preregistration plan is the contract the design stage honors). ↔ `commands/research-theory.md` (the theory of change this stage's impact pathway traces to). ↔ `commands/research.md` (the `/research` wrapper dispatches this stage in its workflow chain). ↔ `skills/research-suite/SKILL.md` (the knowledge surface this stage resolves by path for the rigor mandates and lifecycle). ↔ `skills/research-suite/references/plan-branching-and-contingencies.md` (the stress test and contingency record that complete the Phase 3 register; R3, R5). ↔ `commands/research-publish.md` (the venue-requirement inventory the call-requirement matrix mirrors). ↔ `rules/cognitive-identity.md` (the Principal-Investigator + Cognitive-Insurgent proposal lens; the five filters). ↔ `rules/authority-inquiry.md` (ethics, registry, and resource facts are required-category; R6). ↔ `rules/disclosure-ledger.md` (the preregistration plan freezes the contract whose deviations are disclosed; R5). ↔ `rules/visual-leverage.md` (the impact pathway and Decision Tree carry provenance + verified + cross-reference headers). ↔ `rules/definitiveness.md` (the SMART aims meet the no-hedging floor). ↔ `rules/pre-emission-gate.md` (fifteen-bar validation at Phase 5).

## Installed Reference Paths

When this skill is installed by Apothem, resolve a repository-style reference against the installed directory for its first segment, unless a project-local file with the same relative path exists. Paths are relative to the project root.

- `rules/<path>` is `.kimi-code/.apothem/support/rules/<path>`
- `templates/<path>` is `.kimi-code/.apothem/support/templates/<path>`
- `hooks/<path>` is `.kimi-code/.apothem/support/hooks/<path>`
