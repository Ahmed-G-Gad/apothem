# Concept Brief Template

The concept brief is the output of the Concept Brief step that `src/apothem/commands/plan-spec.md` runs before Phase 1, and that `/plan` runs through it. It records what the user wants, the approaches considered, the quick test of the chosen one, and the decision, so the spec starts from a settled direction. It lands at `{suite}/_inputs/concept-brief.md`. `--no-brief`, `--refine-existing` and `--quick` skip it. `/plan-design` can also start from a brief alone, before any suite exists.

## Purpose

Keep the first idea from becoming the plan by default. The brief makes the choice of approach explicit and reviewable: two or three real options, their trade-offs, a recommendation with its reason, and the user's decision. Phase 1 reads the brief with the prose source, and every requirement the spec takes from it cites it.

Keep the brief short. It feeds the spec; it is not a second spec.

## Sections

Copy the block below into `{suite}/_inputs/concept-brief.md` and fill every placeholder. Delete a section only when it has nothing to record, and say so in one line.

```markdown
# Concept Brief — [suite slug]

- Date: [YYYY-MM-DD]
- Status: [draft | chosen]

## Problem

[Two or three sentences: who has the problem, what it costs them, and why now.]

## Interview

| Question | Answer |
|----------|--------|
| What is the goal? | [answer] |
| Who uses the result? | [answer] |
| What constraints apply (time, budget, platform, compatibility)? | [answer] |
| What is out of scope? | [answer] |
| What does done look like, and how is it checked? | [answer] |

## Approaches

### A. [name]

[One paragraph: how it works.]

- Good at: [strengths]
- Costs: [effort, complexity, running cost]
- Main risk: [risk]

### B. [name]

[Same shape as A.]

### C. [name] (optional)

[Same shape as A.]

## Recommendation

[Approach letter and name], because [reason tied to a named constraint or risk from the interview].

## Idea test

- Tried: [the cheapest check that could show the chosen approach is wrong: a prototype, a worked example, a calculation, a prior-work search, a question]
- Result: [what it showed, and whether the approach stands]

## Mockups

[For user-facing work: the variants shown, the one chosen and why, and its path under `_spec/mockups/`. Otherwise "None: no user-facing interface".]

## Decision

- Chosen: [approach, or the combination the user asked for]
- Decided by: [user]
- Reason: [the user's reason, in their words where possible]

## Open questions

- [Question the spec must still settle, or "None".]
```

## Checks

- At least two approaches, each with strengths, costs and a main risk.
- An idea test with its result, run before the spec is written.
- Exactly one recommendation, with a reason that names a constraint or risk from the interview.
- A recorded decision from the user. The brief's status stays `draft` until there is one.
- No requirement appears here that the spec does not either take up (with a citation to this file) or record as out of scope.
