## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (operationalizing the gap into a study design and freezing the analysis plan in a preregistration). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE running design when the synthesis gap statement is absent or the predecessor Sequence Gate is unsatisfied — route back to `/research-synthesis` first. REFUSE freezing a preregistration whose hypotheses are not falsifiable predictions (R3) — a hypothesis that no observable outcome refutes is returned for restatement, never preregistered. REFUSE collecting confirmatory data within this stage: the preregistration freezes the plan *before* that collection, which belongs to `/research-experiment`. Baseline reproduction, screening runs, and pilots (Phase 3) are exploratory, are labelled so, and never enter the confirmatory analysis.

### Output Surface

The study design lands at `{suite}/_inputs/study-design.md` and the preregistration at `{suite}/_inputs/preregistration.md`, both per the suite-locality invariant at `rules/context-management-scratch.md` §2. NEVER write either artifact outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

Every prediction, variable, and threat cites its provenance — the synthesis gap, the spec hypothesis, or the literature source ID it derives from; the citation is documentary, and no source is authored or rewritten by this command.

### Structured Inquiry on Ambiguity

When uncertain about the design type, the operational measure for a construct, the effect size feeding the power analysis, the sample frame's ethics posture, or whether a borderline hypothesis is falsifiable, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Host-approved conventions are discovered, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate an effect size, a sample size, or a statistical assumption — each traces to the synthesis, a spec metric, or a user-supplied value, or surfaces as a `USER-CONFIRM` placeholder (the `kind=`-tagged form) until supplied (R1, R7).
