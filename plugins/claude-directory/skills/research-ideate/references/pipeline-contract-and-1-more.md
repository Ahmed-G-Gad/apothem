## Pipeline Contract

**Pipeline position.** **Entry stage (1 of 13).** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage accepts domain notes, a seed idea, or an opportunity sketch as input and emits the framed problem space plus the ranked list of candidate questions the framing stage consumes. SOTA framing: the research-lifecycle "Plan" stage per the [Princeton Research Lifecycle Guide](https://researchdata.princeton.edu/research-lifecycle-guide/research-lifecycle-guide) and the [NNLM Research Lifecycle](https://www.nnlm.gov/resources/data/data-glossary/research-lifecycle).

**Handoff Manifest.**

- **Consumed.** None (entry-position stage).
- **Emitted.** `{suite}/_inputs/handoff-manifest.yml` per the schema at `templates/handoff-manifest.yaml`. The manifest carries the authored `_inputs/ideation.md` path, the ideation artifact's section completeness (framed problem space · opportunity-and-gap scan · invalidated-prior-hypothesis scan · ranked list of candidate questions · theoretical anchor), the Question-Resolution Audit's open-vs-resolved counts, and the rigor-mandate attestation block (R1 / R3 / R10 applicability per §Mandates), naming `downstream: /research-spec`.

**Pre-flight inquiry set.** The suite-name inquiry surfaces before any ideation write per `rules/interactive-questions.md`. Every undefined domain boundary, every theoretical-anchor choice, every ranking criterion enters the inquiry set; every authoritative-data gap surfaces as a `USER-CONFIRM` placeholder (the `kind=`-tagged form) per the channel rule.

**Pre-emission gate.** The fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` runs against the candidate `_inputs/ideation.md` before the manifest emits. The Handoff Manifest carries the gate attestation block; failure on any bar blocks emission until resolved.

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
