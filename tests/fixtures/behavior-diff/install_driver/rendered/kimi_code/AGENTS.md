<!-- BEGIN APOTHEM MANAGED BLOCK -->
<!-- SPDX-License-Identifier: MIT -->

# Apothem — Project Instructions

Apothem wrote this block with `apothem install --harness kimi-code`.
`AGENTS.md` is a shared instruction file: any coding tool that follows the
AGENTS.md convention reads it, so this block carries project-wide guidance
only and names no single tool as its reader.

## Apothem reference material

The install placed Apothem's skills and reference material in this project:

- `.kimi-code/skills/` — Apothem skills, plus command prompts wrapped as
  skills, in the project skills directory.
- `.kimi-code/agents/` — Apothem helper definitions, one sub-agent file each.
  Helpers are used on request, not launched automatically, so ask for a helper
  by name to hand a task to it.

Apothem's rules, templates, and hook helpers are installed under
`.kimi-code/.apothem/support/`; the Apothem support files section below names
their directories. Read the matching file there when a task calls for one of
those rules, skills, or templates.

## Engineering disciplines in force

Apothem's foundational mandates apply in every session:

- **Plans-Locality.** Plan-suite artefacts (PROGRESS.md, PLAN-NOTES.md, PHASE.md, REPORT.md) live under `<project>/.apothem/plans/{suite}/` — the sole canonical home; a legacy `<project>/.plans/` tree upgrades via `apothem migrate-workspace`. They never land in a global plans directory or any other global-ecosystem location.
- **Authority hygiene.** Never fabricate identity, scope, security posture, or version-pin data. Surface ambiguity through a question instead of inventing a plausible-looking value.
- **Definitiveness.** Hedging vocabulary (`maybe`, `might`, `usually`, `generally`, `typically`, `probably`) is eliminated where binding prescription is possible. Pre / post / failure conditions are stated on every contract.
- **Production-ready discipline.** Every change ships in production-ready form — tests, docs, CHANGELOG entry, conformant commit message, CI green — in the same change-set.
- **Plain-language.** Codebase artefacts and user-facing prose read as natural domain language with zero trace of internal planning structure.
- **Human-only authorship.** Git commit messages, PR descriptions, branch names, and tag annotations carry human contributors only — never the underlying language model, runtime, IDE extension, or any automated tool as a co-author.
- **Lean-context delegation.** Where the host provides delegated-worker dispatch, broad reads and heavy workloads route to a spawned worker by default so the main working context stays lean. The heavy parallel apparatus stays opt-in.
- **Observe-decide-act discipline.** Tool use runs as a loop — observe, decide from what was observed, then act — never an edit before a read or a result asserted before a check; the loop closes on a verifiable condition, never a fixed number of tries.
- **Source accessibility.** When the authoritative source for a claim, convention, or version pin is unreachable, ask the operator for it in full rather than substituting a lower-trust open page.
- **Session closure.** Every session ends with a recommended next step, a done / deferred account, and a statement of what was checked and how it came out.

## Maintaining this block

Apothem manages this block: `apothem install --harness kimi-code --project
<this-project-root>` refreshes it and
`apothem uninstall --harness kimi-code --project <this-project-root>` removes
it; text outside the block is left as is.

## Apothem support files

Apothem's support root is `.kimi-code/.apothem/support/` in this project. Apothem rules, skills, commands, and helper definitions cite support files by repository-style paths such as `rules/<name>.md`, `templates/...`, and `hooks/...`. Resolve each citation against the installed directory for its first segment, relative to this project's root:

- `rules/<path>` is `.kimi-code/.apothem/support/rules/<path>`
- `templates/<path>` is `.kimi-code/.apothem/support/templates/<path>`
- `hooks/<path>` is `.kimi-code/.apothem/support/hooks/<path>`

Start with the rule index at `.kimi-code/.apothem/support/rules/apothem-rule-index.md`: it names every rule and when to read it.

A cited path whose first segment is not listed here is not installed.

# Apothem Shared Profile

Managed by Apothem from the shared profile. Edits inside the sentinels are overwritten on the next `apothem install`; change the shared profile instead.

## Operator

- **Name:** Golden-Corpus-Operator
- **Role:** release engineer
- **Email:** golden@corpus.invalid
- **Website:** https://golden.corpus.invalid
- **GitHub:** @golden-corpus-operator

## Preferences

- **Primary language:** python
- **Response style:** concise
- **Governance seriousness:** PUBLIC_LAUNCH

## Custom Rules

- golden-corpus-validate-input-before-write

## Opted-in Behaviors

- Sprint apparatus for non-trivial multi-step work

## MCP Servers

Configured MCP servers (materialized into the harnesses with a native MCP config surface; named here as reference for the rest):
- golden-corpus-srv
<!-- END APOTHEM MANAGED BLOCK -->
