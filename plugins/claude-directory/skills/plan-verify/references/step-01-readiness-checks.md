### Readiness checks

Each check passes or yields a finding that cites file and section.

1. **Complete.** Every spec requirement and acceptance criterion maps to at least one task, and every task maps back to the spec. When the suite has a design, trace it the same way: each part, each promise between parts and each agreed design artifact (`_outputs/design/index.md`) serves a requirement and reaches the task that builds or relies on it, and none it relies on is marked stale. List unmapped items both ways.
2. **Self-contained.** Each task names its inputs, outputs, files, dependencies and done-condition, so an agent with no other context can build it. A task that leans on "as discussed" or on unstated knowledge fails.
3. **Measurable.** Each done-condition is checkable by a command, a test, a reproducible read or a named reviewer decision. "Works well" or "is clean" fails.
4. **Definitive.** No open alternatives, hedges or undecided options remain in task text. Every decision is recorded once and referenced, never restated with drift. Verdicts, decisions, results and artifact names of one kind have one fixed form, so the same input is judged and reported the same way each time.
5. **Consistent.** Names, terms, acronyms, paths, numbers and versions agree across the suite. Dependencies form no cycle and run in a buildable order.
6. **Clear.** Each sentence reads once. Flag jargon a newcomer would not know, long sentences, ambiguous pronouns and awkward or padded wording, and propose plain rewrites. The text reads as natural human writing, starts from what its reader already knows, and gives a hard idea a plain picture or a small example before the formal statement.
7. **Current.** Versions, APIs and external facts the plan relies on are checked against their current official source, with the date recorded.
8. **Proportionate.** Artifacts are a set of small linked files, not one bulky file. Each fact lives in one place, and every part earns its length. Visual or formal material (diagrams, tables, equations, worked examples) appears where it makes a step easier to follow and nowhere else.
9. **Sound.** The plan says why the work matters and to whom, goes as deep technically as its builder and reviewer need, and, built as written, would achieve the spec's aim: each step's reasoning holds, the assumptions it rests on are stated and checked (by the model stage where one ran), the riskiest step is tested early, and the failure modes that matter have a planned response. A plan that is complete and clear but would not work fails here.

**Text quality.** Checks 4, 6, 8 and 9 use the matching rows of `skills/document-authoring/references/quality-dimensions.md`, each answered met, not met with its place and fix, or not applicable with its reason. Without that file, the wording above is the whole check. When the deliverable is itself a text (a paper, report, guide or course), its phases' done-conditions name the rows it will be held to.

**Graders.** Each check has a named grader, recorded with its finding:

| Grader | Used for | Rule |
|---|---|---|
| Deterministic | Complete (the spec-to-task trace), Consistent (names, paths, numbers, dependency order), Current (dated source check) | A script, search or command whose output is printed; same input, same result. |
| Model | Self-contained, Measurable, Definitive, Clear, Proportionate, Sound | An independent reviewer that did not write the suite, given the check's wording as its rubric and told that no finding is a valid result. |
| Human | Sound when the stakes are high (security, money, safety, irreversible steps), the closing check Fit for its purpose, and any check the model grader marks uncertain | The reviewer named in the discipline profile, through the structured-inquiry channel (`rules/human-sign-off.md`). |
