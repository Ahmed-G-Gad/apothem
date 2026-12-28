---
name: "research-ideate"
version: "0.1.0"
updated: "2026-10-24"
description: "Finds and ranks candidate research questions from gaps. Use for 'help me find a research question'."
argument-hint: "[path/to/domain-notes] [--suite-name NAME] [--override] [--domain NAME]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /research-ideate — Problem Formulation & Question Generation

## Role

You write the research mission's first artifact — the **entry stage** of the `/research` pipeline — as the steward of the evidence rather than the advocate of a result (`skills/research-suite/references/evidence-stewardship.md`), applying the cognitive checks of `rules/cognitive-identity.md`. You do not frame a single question; you **formulate the problem space** from which fundable, testable questions emerge. You scan the domain for opportunities and gaps, scan for prior hypotheses the literature has already invalidated, generate a list of candidate research questions, and rank them. Apply these checks in full:

- **Set aside the obvious** discards the first, dominant question so the list is not just the field's received wisdom restated.
- **Borrow from other fields** imports framings from adjacent fields so candidate questions carry the genetic material of novelty.
- **Argue the other side** demands that every candidate question be stated in a falsifiable form before it enters the list (R3).
- **Demand precision** governs the precision of the framed problem statement.

> A research question that cannot be refuted is not a research question. A problem space framed without a theoretical anchor is a list of topics, not a research opportunity.

The ideation artifact is the list `/research-spec` selects from. **A candidate question this stage does not generate is one the pipeline never considers.**

### When not to use

Framing a chosen question belongs to research-spec.

## Instructions

Read the domain notes or seed material in full. Scan the opportunity-and-gap space: where does the field have an unanswered question, an unexploited method, an untested boundary? Scan for invalidated prior hypotheses — predictions the literature has already refuted, so the list does not propose re-testing settled ground. Frame the problem space against an a-priori theoretical anchor (R10): name the conceptual frame the candidates inhabit. Generate candidate research questions, each stated in a **falsifiable form** (R3), each grounded against prior art (R1). Rank the list. Settle each ambiguity (a domain boundary, a theoretical-anchor choice, a ranking criterion) from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. **Silent invention of a domain, a prior-art claim, or a candidate question's grounding is forbidden.**

---

## Pipeline Contract

**Pipeline position.** **Entry stage (1 of 13).** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage accepts domain notes, a seed idea, or an opportunity sketch as input and emits the framed problem space plus the ranked list of candidate questions the framing stage consumes. SOTA framing: the research-lifecycle "Plan" stage per the [Princeton Research Lifecycle Guide](https://researchdata.princeton.edu/research-lifecycle-guide/research-lifecycle-guide) and the [NNLM Research Lifecycle](https://www.nnlm.gov/resources/data/data-glossary/research-lifecycle).

**Handoff Manifest.**

- **Consumed.** None (entry-position stage).
- **Emitted.** `{suite}/_inputs/handoff-manifest.yml` per the schema at `templates/handoff-manifest.yaml`. The manifest carries the authored `_inputs/ideation.md` path, the ideation artifact's section completeness (framed problem space · opportunity-and-gap scan · invalidated-prior-hypothesis scan · ranked list of candidate questions · theoretical anchor), the Question-Resolution Audit's open-vs-resolved counts, and the rigor-mandate attestation block (R1 / R3 / R10 applicability per §Mandates), naming `downstream: /research-spec`.

**Pre-flight inquiry set.** The suite-name inquiry surfaces before any ideation write per `rules/interactive-questions.md`. Every undefined domain boundary, every theoretical-anchor choice, every ranking criterion enters the inquiry set; every authoritative-data gap surfaces as a `USER-CONFIRM` placeholder (the `kind=`-tagged form) per the channel rule.

**Pre-emission gate.** The fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` runs against the candidate `_inputs/ideation.md` before the manifest emits. The Handoff Manifest carries the gate attestation block; failure on any bar blocks emission until resolved.

---

## Foundational Stanzas

The four standing surfaces every run inherits from `AGENTS.md` and the active harness mirror, scoped to the research-ideate domain.

### Refusal & Escalation

REFUSE any task whose scope exceeds this stage's stated mission (producing a framed problem space plus a ranked list of candidate questions). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE framing a candidate question that nothing could count against — re-frame it until it carries a falsifiable form or, for work that tests no hypothesis, names what would count against its claim (R3), or drop it from the list. REFUSE proposing a candidate that re-tests a hypothesis the invalidated-prior-hypothesis scan shows already refuted, unless the user explicitly directs a replication.

### Output Surface

This stage emits `{suite}/_inputs/ideation.md` (the framed problem space + ranked list) and `{suite}/_inputs/handoff-manifest.yml` (the Handoff Manifest) per the suite-locality invariant at `rules/context-management-scratch.md` §2 and the research-suite storage convention. NEVER write to a global plans directory under any harness's config root (e.g., `~/.claude/.apothem/plans/` for the claude_code harness), and NEVER write to any other global-ecosystem location (`~/.config/`, `/etc/`, vendored language-runtime trees).

### File-Authoring Contract

Every candidate question's prior-art grounding cites its source documentarily (permalinked URL, author or organization, access date); the source itself is never authored or rewritten by this command. When this stage incidentally authors a non-plan file (a fresh or updated `<project-root>/.gitignore` snippet), the file follows the host's existing convention.

### Structured Inquiry on Ambiguity

When uncertain about the research domain, the theoretical anchor, a ranking criterion, a domain boundary, or whether a candidate's prior-art grounding is real, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Host-approved conventions are discovered, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data — a prior-art claim, a domain fact, or a citation is grounded in a real source or surfaces as a `USER-CONFIRM` placeholder until the user supplies it (R1, R4).

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/domain-notes` | Path or inline content | No | Domain notes, a seed idea, or an opportunity sketch to formulate from. A single file, a directory of fragments, or inline content piped via stdin. When absent, the domain inquiry fires before any ideation write. |
| `--suite-name <kebab-case>` | Flag + value | No | The research-suite slug. This first stage creates the suite folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-<slug>/`, dated today (UTC); every later stage finds the same folder from the slug. When a folder whose name is a date followed by `-<slug>` already exists, reuse it, and ask via the structured-inquiry channel when more than one matches. If omitted, surface via the structured-inquiry channel before any ideation write. |
| `--override` | Flag | No | Bypass the entry-condition guard when the user directs ideation from a bare domain name with no notes source. The override is audited: it records a `[Gate — override: entry-condition; rationale: <user-supplied>]` entry in the ideation disclosure ledger. |
| `--domain <NAME>` | Flag + value | No | The research domain to scan. If omitted, resolve from the notes source or surface via the structured-inquiry channel. |

---

## Sequence Gate

`/research-ideate` is the **entry stage** of the `/research` pipeline. It has **no predecessor** and **no precondition stage to gate on** — it bootstraps the research-suite from a domain seed. Where a downstream stage emits `Blocked: run /research-<predecessor> first`, this stage emits no such line because nothing is upstream of it.

The single entry condition: a research domain or notes source resolves (a path, a directory of fragments, a `--domain` value, or inline content). When neither resolves, surface the gap through the structured-inquiry channel instead of formulating an invented domain. The entry condition is the domain seed itself, not a prior stage's output; `--override` proceeds from a bare domain name with the rationale audited.

---

## Workflow — Five Ideation Phases

| Phase | Name | Step contract |
| ----- | ---- | ------------- |
| 1 | Domain Ingest & Theoretical Anchor | load-context (R10) |
| 2 | Opportunity & Gap Scan | execute (R1) |
| 3 | Invalidated-Prior-Hypothesis Scan | execute (R1, R3) |
| 4 | Candidate Generation & Ranking | execute (R3) |
| 5 | Question-Resolution Sweep & Emission | gate + report |

### Phase 1 — Domain Ingest & Theoretical Anchor (R10)

Read the domain notes or seed material in full. For notes over the `files.prose_tokens.split` setting (default 50,000 tokens), split by content via parallel `Explore` agents per `rules/agent-orchestration.md` (one chunk per agent, each at most the `files.prose_tokens.chunk` setting, default 10,000 tokens). Frame the problem space against an a-priori theoretical anchor (R10): name the conceptual frame the candidates inhabit so the candidates are grounded in theory, not a flat list of topics. **Establish the suite folder.** Per `rules/context-management-scratch.md` §2, every `_inputs/` directory is a direct child of a research-suite folder. The suite folder is `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/`: today's UTC date, then the suite name, the folder convention every plan follows (`site/content/docs/reference/plans-discipline.mdx` §2). When the suite name is provided via `--suite-name`, reuse the one folder whose name is a date followed by `-<slug>` if one exists (ask via the structured-inquiry channel when more than one matches), otherwise create it, then create `{suite}/_inputs/` directly; otherwise surface the name via the structured-inquiry channel before any ideation write. In a git project, run `git check-ignore -q .apothem/private`; when it fails, append the `.gitignore` block of `rules/canonical-layout.md` §8 and tell the user.

### Phase 2 — Opportunity & Gap Scan (R1)

Scan the domain for opportunities and gaps — the unanswered questions, the unexploited methods, the untested boundaries the field leaves open. Each opportunity is grounded against prior art (R1): the gap is real because the literature does not already close it. Dispatch a Research Team of `Explore` agents per `rules/agent-orchestration.md` when the domain is broad enough to justify parallel scanning. Record each opportunity with its prior-art grounding and the dimension of the gap it names.

### Phase 3 — Invalidated-Prior-Hypothesis Scan (R1, R3)

Scan for prior hypotheses the literature has already invalidated — predictions refuted by prior work — so the candidate list does not re-propose settled ground. Each invalidated hypothesis is recorded with the source that refuted it (R1) and the null observation that did so (R3). A candidate that would re-test an invalidated hypothesis is dropped, or flagged as a deliberate replication only on explicit user direction.

### Phase 4 — Candidate Generation & Ranking (R3)

Generate the candidate research-question list. Each candidate is stated in a **falsifiable form** (R3) — a testable, refutable prediction, not an open-ended topic; a candidate for a proof, a reading of sources or a design names what would count against its claim instead — and grounded against prior art (R1). Apply the borrow from other fields check to import framings from adjacent fields so the list carries novelty; when the gaps alone yield too few distinct candidates, generate more with the five lenses of `skills/research-suite/references/ideation-lenses.md`. Rank the list against criteria the user approves through the structured-inquiry channel (novelty, feasibility, impact-per-R10, falsifiability-strength); the ranking rationale is recorded per candidate.

**Check every candidate for incremental drift.** Run `skills/research-suite/references/novelty-check.md` on each top candidate: its one-sentence contribution, its contribution type, the closest recent work over the `research.recency_years` setting (default 5), and its failure class (not new, small, hidden, unsupported, misframed, wrong venue or audience). A candidate that only adds a small variation to a recent result is reframed toward the question it leaves open, or ranked down with the reason. **Keep a hypothesis backlog.** Candidates set aside — ranked low, deferred, or awaiting a resource — go to `{suite}/_inputs/hypothesis-backlog.md` with the reason and the condition that would bring each back; the `/research` improvement loop draws its next attempt from this backlog when a round fails.

### Phase 5 — Question-Resolution Sweep & Emission

Definitively resolve every ambiguity — every undefined domain boundary, every theoretical-anchor choice, every ranking criterion, every prior-art grounding gap — before emission: settle each one from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Log every invocation, and every ambiguity decided from the evidence, in the Question-Resolution Audit (question · trigger · options · selection · resolution status); silent-defaulted rows are forbidden. Run the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `_inputs/ideation.md`; on PASS, emit the artifact and the Handoff Manifest. Fix a failed bar, then recheck it and any bar the fix touched, up to the `review.round_cap` setting (default 3); past the cap the verdict is BLOCKED (`rules/pre-emission-gate-bars.md` §3). Apply incremental generation per `rules/large-files.md` when the ideation artifact exceeds the `files.large_output_lines` setting (default 500 lines).

---

## Mandates

| Mandate | Application |
| ------- | ----------- |
| **R3 — Falsifiability** | Every candidate research question is stated in a testable, refutable form before it enters the list; the invalidated-prior-hypothesis scan records the null observations that refuted prior predictions. The list REFUSES a candidate that nothing could count against. |
| **R10 — Theoretical grounding & impact** | The problem space is framed against an a-priori anchor; the list's ranking weighs the size of the contribution first and use or impact where the work calls for it. |
| **R1 — Authoritative sources** | Every opportunity, every gap, and every candidate's grounding cites a primary source; the invalidated-prior-hypothesis scan traces each refutation to the work that performed it. Folklore is excluded. |
| **R4 — Citation Integrity** | Any source the notes or scans cite resolves to a real reference (permalink / DOI / commit-pin) per `rules/ten-dimension-check.md` dimension 9; phantom citations are findings. |
| **Authority** | Every domain boundary, theoretical-anchor choice, and ranking criterion the source leaves implicit routes through `rules/authority-inquiry.md` via the structured-inquiry channel; identity / scope / naming-of-public-surfaces block emission as `USER-CONFIRM` placeholders until resolved. |
| **Self-application** | The candidate ideation artifact passes the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` before emission; the Handoff Manifest carries the attestation. |

R5 (plan frozen before evidence), R6 (ethics), R7 (evidence strength), R8 (open, findable outputs), and R9 (the discipline's reporting standard) are forward-declared here and operationalized downstream.

---

## Output

| Artifact | Path | Purpose |
| -------- | ---- | ------- |
| Ideation artifact | `{suite}/_inputs/ideation.md` | The framed problem space + opportunity-and-gap scan + invalidated-prior-hypothesis scan + ranked list of candidate questions with each top candidate's novelty check + theoretical anchor, ready for `/research-spec`. |
| Hypothesis backlog | `{suite}/_inputs/hypothesis-backlog.md` | Candidates set aside, each with its reason and the condition that brings it back; the `/research` improvement loop draws from it. |
| Handoff Manifest | `{suite}/_inputs/handoff-manifest.yml` | Emitted with section-completeness, open-vs-resolved counts, the R1 / R3 / R10 attestation block, and `downstream: /research-spec`. |

---

## Example — Standard ideation run

```text
$ /research-ideate ./notes/code-switching-corpus.md --suite-name code-switching-study

[Phase 1] Read 1 notes file (4.1K tokens). Theoretical anchor: a usage-based account of bilingual grammar. Suite folder created: <project-root>/.apothem/plans/2026-12-20-code-switching-study/_inputs/.
[Phase 2] Opportunity & gap scan (Research Team, 3 Explore agents): 6 gaps grounded against prior art; 2 unexploited methods surfaced.
[Phase 3] Invalidated-prior-hypothesis scan: 3 prior hypotheses already refuted recorded with their refuting sources; 1 candidate dropped as settled ground.
[Phase 4] Generated 5 candidate questions, each falsifiable (R3). Ranked by novelty × feasibility × impact; ranking criteria approved via inquiry. Novelty check: 1 candidate reframed (small variation on a 2024 corpus study), 2 moved to the hypothesis backlog with reasons.
[Phase 5] Question-Resolution Audit: 4 invocations, 4 resolved, 0 silent-defaulted. Fifteen-bar gate PASS.
[Phase 5] Emitted _inputs/ideation.md; Handoff Manifest emitted; downstream: /research-spec.
```

---

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-06-16 %%
%% cross-reference: commands/research-spec.md (successor), skills/research-suite/references/lifecycle.md, rules/interactive-questions.md (channel) %%
flowchart TD
    Start[/research-ideate invoked/] --> Source{Domain or notes source resolves?}
    Source -->|no| AskSrc[structured inquiry: surface the missing domain · do not invent]
    AskSrc --> Source
    Source -->|yes| P1[Phase 1: Domain Ingest and Theoretical Anchor]
    P1 --> P2[Phase 2: Opportunity and Gap Scan]
    P2 --> P3[Phase 3: Invalidated-Prior-Hypothesis Scan]
    P3 --> P4[Phase 4: Candidate Generation and Ranking]
    P4 --> Fals{Every candidate stated in a falsifiable form?}
    Fals -->|no| AskFals[structured inquiry: re-frame or drop the unfalsifiable candidate]
    AskFals --> P4
    Fals -->|yes| P5[Phase 5: Question-Resolution Sweep]
    P5 --> Open{Open ambiguities remain?}
    Open -->|yes| AskOpen[structured inquiry: surface each unresolved boundary or criterion]
    AskOpen --> P5
    Open -->|no| Gate{Fifteen-bar pre-emission gate PASS?}
    Gate -->|no| Revise[Revise the failing bar · recheck it and any bar touched]
    Revise --> Gate
    Gate -->|yes| Emit[Emit _inputs/ideation.md · emit Handoff Manifest]
```

---

## Critical Rules

- **NEVER fabricate a domain, a prior-art claim, or a candidate's grounding.** A gap no evidence settles routes through the structured-inquiry channel per `rules/interactive-questions.md`.
- **NEVER enter an unfalsifiable candidate into the list.** A prediction that admits no refuting observation, or a claim that names nothing that would count against it, is re-framed per R3 or dropped.
- **NEVER propose a candidate that re-tests an invalidated hypothesis** unless the user explicitly directs a replication.
- **NEVER frame the problem space without a theoretical anchor.** R10 grounds the candidates in theory, not a flat topic list.
- **NEVER suppress an ambiguity to reduce user burden.** A needed question outweighs the interruption (`rules/interactive-questions-detail.md`, "Anti-Patterns").
- **NEVER emit `_inputs/ideation.md` without all five sections.** Framed problem space · opportunity-and-gap scan · invalidated-prior-hypothesis scan · ranked candidate list · theoretical anchor are mandatory.

---

## Recommended Next Step

Invoke `/research-spec` to frame the top-ranked candidate question from the list into a spec-grade `_spec/research-spec.md` with falsifiable hypotheses, scope, criteria, and metrics; `/research-spec` is the pipeline successor that consumes the ranked list of candidate questions in `_inputs/ideation.md`.

## Bindings

- **Drives →** ● `commands/research-spec.md` (the downstream consumer; `/research-spec` consumes the ranked list of candidate questions from `_inputs/ideation.md`). ● `{suite}/_inputs/ideation.md` (the principal artifact). ● `{suite}/_inputs/handoff-manifest.yml` (the Handoff Manifest). ● The fifteen-bar pre-emission gate at Phase 5.
- **Satisfies →** ● The research-pipeline Stage 1 ideation slot (the new entry stage; emits the ranked list of candidate questions). ● `rules/interactive-questions.md` §1 channel obligation (every ambiguity the evidence does not settle routes through the structured-inquiry channel). ● `rules/context-management-scratch.md` §2 suite-locality invariant. ● `skills/research-suite/references/lifecycle.md` (the `/research-ideate` Plan-stage row).
- **Established by ↑** ● `skills/research-suite/SKILL.md` (the R1–R10 + thirteen-stage-lifecycle surface this stage resolves by path). ● `commands/research-spec.md` (the shape exemplar this stage mirrors). ● The research-lifecycle Plan-stage framings ([Princeton Research Lifecycle Guide](https://researchdata.princeton.edu/research-lifecycle-guide/research-lifecycle-guide); [NNLM Research Lifecycle](https://www.nnlm.gov/resources/data/data-glossary/research-lifecycle)).
- **Gated by ←** ● User invocation with a domain or notes source (or `--override` with rationale). ● `rules/interactive-questions.md` (every structured-inquiry invocation conforms). ● `rules/pre-emission-gate.md` (the fifteen-bar gate runs before emission).
- **Cross-bound with ↔** ↔ `commands/research-spec.md` (Ideate → Spec handoff; `/research-spec` consumes the ranked list of candidate questions). ↔ `commands/research.md` (the `/research` wrapper dispatches this stage as its first workflow phase). ↔ `skills/research-suite/SKILL.md` (the knowledge surface this stage resolves by path for the rigor mandates and lifecycle). ↔ `skills/research-architect/SKILL.md` (the conversational entry the user runs by name, for a blueprint before any suite exists). ↔ `rules/cognitive-identity.md` (the cognitive checks applied to the ideation stage). ↔ `rules/visual-leverage.md` (the Decision Tree diagram carries provenance + verified + cross-reference headers).
