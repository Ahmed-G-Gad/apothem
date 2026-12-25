# Novelty Check

Reference surface for the [`research-suite`](../SKILL.md) skill. Houses the
check that a claimed contribution is new, large enough to matter, and framed so
a reader sees what changed. `/research-ideate` runs it on candidate questions,
`/research-synthesis` on the gap statement, `/research-paper` on the
introduction, and `/research-review` on the novelty axis. Loads selectively,
beside `SKILL.md`, so the router's entry-point stays tight.

This surface adds operational detail to existing rigor mandates (R1, R4 and
R10); it introduces no new R-mandate, and R1–R10 stays a closed set of ten.

## Procedure

1. **State the contribution in one sentence.** Name what is new and for whom, in words a strong researcher one field away would follow. A contribution that needs a paragraph is not yet stated.
2. **Name the contribution type.** Pick one value from the contribution-type table in [`discipline-profile.md`](discipline-profile.md) (`method`, `mechanism`, `empirical-finding`, `dataset-or-resource`, `design`, `proof`, `interpretation`, `position`, `synthesis`, `replication`). Each type faces a different bar; a method is judged against baselines, an interpretation against the sources it reads, a proof against what was already proved.
3. **Break the contribution into its components.** List the parts the contribution is made of: the problem as framed, the setting or assumptions, the method or mechanism, the data or material, the evaluation (benchmarks, metrics, protocol), the theory or proof, and the application. Skip a part the work does not have. Each component gets its own search for prior work and one verdict: **new** (no prior work found doing it in this setting), **known** (prior work does it; cite it), or **adapted** (known elsewhere, new in this setting; cite the origin and name what changed). Then check the combination: a set of known components can still be new together, but only when no prior work combines them, and that search is recorded too. The work may be called novel without qualification only when every component is new, or when the combination is new and the text says the novelty lies in the combination. Otherwise the claim names the components that are new and cites the rest.
4. **Test every "first" against the closest prior work.** For each "first", "novel", "new" or "unlike prior work" in the text, find the closest prior work and write one line on what it did and what this work adds. A claim the closest prior work already makes is removed or narrowed. A "first" that rests on a component marked known or adapted in step 3 is narrowed to the components marked new.
5. **Audit for recent competitors.** Search for work from the last `research.recency_years` setting (default 5) years, including preprints, theses and work in other fields that solves the same problem under another name. Add each to the comparison set with one line on how this work differs. A comparison set with nothing recent is a warning sign, recorded as such.
6. **Classify any failure.** When the check fails, name the class, because each has its own fix:
   - **Not new**: prior work already did it, or every component is known and so is their combination. Fix: cite it and reframe as a replication, extension or application, or drop the claim.
   - **Small**: new but marginal. Fix: narrow the claim to what the margin supports, or add the work that makes it matter.
   - **Hidden**: new but buried. Fix: move the contribution to the title, abstract, first figure and last paragraph of the introduction.
   - **Unsupported**: claimed but not shown. Fix: add the evidence or remove the claim.
   - **Misframed**: real but described as the wrong type. Fix: reframe to the right type and its bar.
   - **Wrong venue or audience**: real but not what this audience values. Fix: retarget.
7. **Write the strongest skeptical objection.** In two or three sentences, write the objection a well-read skeptic would raise against the novelty. Then decide one of: **reframe**, **narrow**, **cite** (add the missing prior work), **retarget**, or **submit** as is. Record the decision and its reason.

Novelty is a separate question from text similarity. A similarity screen checks
reuse of wording (see [`submission-readiness.md`](submission-readiness.md),
Overlap and reuse); it says nothing about whether the idea is new, and a low
similarity score is never evidence of novelty. An empty search is never taken
as evidence of novelty either: it is reported as "not found in the searches
recorded", with the search record.

## Output

A short novelty record, kept in the stage artifact that ran the check:

| Field | Content |
|---|---|
| Contribution | The one sentence |
| Type | One contribution-type value |
| Component: _name_ | One row per component from step 3: new, known or adapted, the closest prior work for it, and what this work changes |
| Combination | New or known, with the closest prior work that combines the same components |
| Closest prior work | Each, with what it did and what this work adds |
| Recent competitors | Each, with how this work differs |
| Failure class | None, or one class from step 6 |
| Skeptical objection | Two or three sentences |
| Decision | Reframe, narrow, cite, retarget or submit, with the reason |
| Search record | Pointer to the queries, indexes and dates |

## Bindings

- **Drives →** ● The novelty filter in `/research-ideate`. ● The gap statement in `/research-synthesis`. ● The introduction's contribution sentence in `/research-paper`. ● The novelty axis and the `novelty` reviewer role in `/research-review`.
- **Satisfies →** ● The [`research-suite`](../SKILL.md) skill's reference-surface obligation (the novelty check loads selectively, beside the router).
- **Established by ↑** ● [`research-suite/SKILL.md`](../SKILL.md) (the knowledge surface this reference extends). ● [`references/rigor-mandates.md`](rigor-mandates.md) (R1, R4 and R10, which this surface operationalizes).
- **Cross-bound with ↔** ↔ [`references/discipline-profile.md`](discipline-profile.md) (contribution types). ↔ [`references/submission-readiness.md`](submission-readiness.md) (the novelty item of the readiness check). ↔ [`references/external-paper-checks.md`](external-paper-checks.md) (the `novelty` reviewer role). ↔ `skills/paper-toolkit/SKILL.md` (its likely-reviewer-questions mode points here).
