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
| Authoritative datum | Inquiry surfacing per `rules/authority-inquiry.md`, with a `<USER-CONFIRM:kind=...>` placeholder until user-supplied |

**Potency Map deliverable.** Every preserved element + its paired potent form in the Potency Map appendix (Appendix B schema). Missing potent-form pairings = `**P1**` block per the D2 EXTREME Potency discipline.

### Phase 4 — Preservation Verification (D3) — Three Levels

- **Level 1 (syntactic).** Every distinctive phrase verbatim-preserved at an analogous locus; grep-matchable. Reproducible matcher: any exact, fixed-string search of `{suite}/_spec/spec.md`. A single grep-miss = Level-1 failure = `**P1**` block.
- **Level 2 (semantic).** Every requirement / constraint / directive / implicit assumption HONORED in operational scaffolding — not merely quoted. Quotation without operational enforcement = Level-2 failure = `**P1**` block.
- **Level 3 (tonal).** Bold / italic / ALL-CAPS / repeated intensifiers / slash-alternations / paired adjectives / rhetorical repetition preserved at analogous loci. Flattening = Level-3 failure (`**P2**`, escalating to `**P1**` where interpretive weight is materially affected).

**Preservation-as-weaving framing.** Preservation is strict weaving — every prose clause is woven into scaffolding at its structural locus; transformation is **additive, not rewriting**.

**Preservation Audit deliverable.** Per-level pass-rates in the Preservation Audit appendix (Appendix C schema).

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
