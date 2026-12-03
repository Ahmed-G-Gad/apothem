<!-- BEGIN APOTHEM MANAGED BLOCK -->
<!-- SPDX-License-Identifier: MIT -->

# Apothem — Codex Bootstrap

This file is the vendor-canonical agent-instructions surface for the
OpenAI Codex CLI (`$CODEX_HOME/AGENTS.md`, default `~/.codex/AGENTS.md`).
It follows the universal AGENTS.md convention adopted across coding-agent
ecosystems. Apothem's governance surface is split between Codex-native
discovery paths and an Apothem-owned support tree for content that is not a
Codex-native primitive.

## Apothem Conventions

The Apothem-managed cohorts are installed as follows:

- `$CODEX_HOME/agents/*.toml` — Codex custom agents converted from Apothem
  Markdown agents.
- `$CODEX_HOME/hooks.json` — Codex lifecycle hook configuration; the hook
  helpers it runs are listed under Apothem support files below.
- `~/.agents/skills/*/SKILL.md` — Apothem skills plus command prompts wrapped
  as Codex skills.

Apothem's Markdown rules and templates are reference material for this file
and the installed skills; the Apothem support files section below names the
directories they were installed to.

Do not place Apothem Markdown rules under `$CODEX_HOME/rules/`. Codex
reserves that directory for `.rules` execution-policy files, which use a
different format and purpose.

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

## Runtime Configuration

Codex CLI's runtime configuration lives at `$CODEX_HOME/config.toml`. Apothem
does not overwrite that operator-owned file; it installs instructions, hooks,
agents, skills, and support content through the vendor-native paths above.

## Operator Surface

Operators may extend project-specific instructions in project-local
`AGENTS.md` files. Re-run `apothem install --harness codex` to refresh this
user-scope bootstrap, converted agents, skills, and support cohorts.

## Apothem support files

Apothem's support root is `<HOME>/.config/apothem`. Apothem rules, skills, commands, and helper definitions cite support files by repository-style paths such as `rules/<name>.md`, `templates/...`, and `hooks/...`. Resolve each citation against the installed directory for its first segment:

- `rules/<path>` is `<HOME>/.config/apothem/rules/<path>`
- `templates/<path>` is `<HOME>/.config/apothem/templates/<path>`
- `hooks/<path>` is `<ROOT>/hooks/<path>`

Start with the rule index at `<HOME>/.config/apothem/rules/apothem-rule-index.md`: it names every rule and when to read it.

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
