---
name: "human-sign-off"
description: "Ask a human only when the action is hard to undo: proceed when it can be undone and stays contained, run a check when it can be undone but reaches widely, and ask when it cannot easily be undone. One human gate at the highest-consequence step; the planner, approver and executor are separate; only the human authors and signs off."
pathFilter: "**/commands/**/*.md, **/skills/**/*.md, **/agents/**/*.md, **/hooks/**"
alwaysApply: false
---

# Rule: Human Sign-Off — Gate by Reversibility, Not by Confidence

## Purpose

Decide when work stops for a person. Asking too often wastes attention and trains people to approve without reading; asking too rarely lets an irreversible mistake through. The deciding question is not how confident the agent is, but how hard the action is to undo and how far it reaches. How to ask is owned elsewhere: `rules/authority-inquiry.md` says what must never be guessed, and `rules/interactive-questions.md` gives the question's shape.

## Obligations

### 1. The gate

| The action… | Then |
|---|---|
| can be undone and stays contained (a local edit, a branch, a rename that version control can undo, your own scratch file from this session and its deletion) | Proceed; report what was done. |
| can be undone but reaches widely (many files, or a config the whole project reads, in your own working copy) | Run a check first (tests, a dry run, a diff review), then proceed and report. |
| is hard or impossible to undo, or is outward-facing (deleting data, rewriting history, a force push, publishing, a release, sending a message, spending money, changing permissions, changing a live service, a shared branch or a setting other people already use) | Ask a human first, and act only on a clear yes. |

When it is unclear which row applies, treat the action as the row below it.

The request to approve shows, in a few plain lines: the exact action and its target (the command, recipient, amount, or version), what will follow from it, what is still uncertain, and how to undo it, or that it cannot be undone. A yes covers only what was shown. A request in the user's own message that already names the exact action and its target is that yes. Check the target first, then act without asking again, unless the check shows something the user may not know of or the action is in a high-risk class of `rules/authority-inquiry-categories.md` §1. A pattern, a folder or "all" does not name what it covers: list it and ask per target (§5). A command, skill, agent or setting that has its own confirmation keeps it. A yes does not carry over to the next action, and when any of those details changes, before or during the act, ask again.

### 2. One gate at the point of highest consequence

A multi-step run places its human gate at the step whose consequence is highest — usually just before the irreversible or outward-facing act — rather than asking at every step. Everything before that step stays reversible so the run can still stop there.

### 3. Separate roles

The agent that plans a change, the one that approves it and the one that carries it out are different agents or different turns (`rules/agent-orchestration.md` §4). An executor never approves its own work. For a hard-to-undo action, the approver is a human.

### 4. The human is the author

Commits, sign-offs, releases and publications name the human as author and signer. No AI tool, assistant, model or runtime is added as author, co-author or signer. A written sign-off (a `Signed-off-by` line, an approval record) is added only when the project requires one, and it names the human who gave it.

### 5. Destructive operations, one target at a time

A destructive operation that §1 sends to a person asks per target when there are several, unless §1 already has the yes for each, with no default option (`rules/interactive-questions-canonical-shapes.md` §5 holds the option sets for delete, rename, move and revert). A batch approval for destructive work is not accepted.

## Failure tells

A routine reversible edit that stops to ask permission. A force push, deletion or release done without a clear yes. One approval reused for a second destructive action, or for the same action after its target changed. A request to approve that hides the doubt or the lack of an undo. An agent approving its own change. A commit listing an AI tool as co-author. A question asked at every step of a run while the one irreversible step went unchecked.

## Bindings

- **Drives →** ● Every decision to proceed, check or ask before an action. ● The placement of the human gate in multi-step runs. ● Human-only authorship and sign-off.
- **Satisfies →** ● The user's direction that sign-off happen only when needed and always by the human.
- **Established by ↑** ● `rules/authority-inquiry.md` (what must never be guessed). ● `rules/agnostic-posture.md` §2 (gates are advisory except where an action cannot be undone).
- **Gated by ←** ● This rule's `pathFilter` and `rules/apothem-rule-index.md`. ● The host's own permission system, which this rule never weakens or bypasses.
- **Cross-bound with ↔** ↔ `rules/authority-inquiry.md` (the categories that must be asked). ↔ `rules/interactive-questions.md` (the shape of the question). ↔ `rules/interactive-questions-canonical-shapes.md` (the destructive-operation option sets). ↔ `rules/interactive-questions-detail.md` (the reason behind a recommended option). ↔ `rules/agent-orchestration.md` (separate planner, approver and executor). ↔ `rules/logic-vigilance.md` (operational traps with no undo). ↔ `rules/stage-files.md` (the human decision is a stage output). ↔ `rules/production-ready-prs.md` (version-control safety and release steps). ↔ `rules/tool-use-discipline.md` (outward-facing tool actions). ↔ `rules/agnostic-posture.md` (↔ reciprocal of the peer's Cross-bound citation). ↔ `rules/user-experience-first.md` (↔ reciprocal of the peer's Cross-bound citation).
