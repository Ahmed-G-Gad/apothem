<!-- BEGIN APOTHEM MANAGED BLOCK -->
<!-- SPDX-License-Identifier: MIT -->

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

# Apothem — Project Instructions

Apothem wrote this block with `apothem install --harness github-copilot`. It lands at `<project>/.github/copilot-instructions.md`, the repository-wide custom instructions file (<https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions>), which Copilot applies to requests made in this repository, including chat, the cloud agent, and code review. Other coding tools can read the same file, so this block carries project-wide guidance only and names no single tool as its reader. GitHub notes that shorter instruction files are more likely to be processed in full, so the shared-profile section, when the profile sets one, comes first in this block.

This install writes this one file and, in `.github/agents/`, Apothem's sub-agent definitions as Copilot custom agents, one `.agent.md` file each; they are part of the repository, so teammates and the cloud agent see them too. It also registers two hooks, a session-start bootstrap and a context-size advisory after tool use, in `.github/hooks/apothem.json`, with their scripts in `.apothem/support/github-copilot/hooks/`; that file names this machine's interpreter, so commit it only if your team shares that layout. Apothem's skills and slash-style command prompts are installed as skills in `~/.agents/skills/` in your user home, one copy for every project and for every tool that reads that folder, and its full rule and template files are installed in `~/.config/apothem/` (the Apothem support files section below names them). Surfaces that run outside this machine, such as the cloud agent and code review on GitHub, do not see those folders, so the disciplines below are the Apothem rule text in force there.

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

## Modal hierarchy

When the operator's request conflicts with an apothem rule, the rule wins; surface the conflict and propose the rule-conformant alternative. When two apothem surfaces conflict, the most specific path-filtered rule wins over the always-on rule.

## Maintaining this block

Apothem manages this block: `apothem install --harness github-copilot --project <this-project-root>` refreshes it and `apothem uninstall --harness github-copilot --project <this-project-root>` removes it; text outside the block is left as is.

## Apothem support files

Apothem's support root is `~/.config/apothem`. Apothem rules, skills, commands, and helper definitions cite support files by repository-style paths such as `rules/<name>.md`, `templates/...`, and `hooks/...`. Resolve each citation against the installed directory for its first segment:

- `rules/<path>` is `~/.config/apothem/rules/<path>`
- `templates/<path>` is `~/.config/apothem/templates/<path>`
- `hooks/<path>` is `.apothem/support/github-copilot/hooks/<path>`

Start with the rule index at `~/.config/apothem/rules/apothem-rule-index.md`: it names every rule and when to read it.

A cited path whose first segment is not listed here is not installed.
<!-- END APOTHEM MANAGED BLOCK -->
