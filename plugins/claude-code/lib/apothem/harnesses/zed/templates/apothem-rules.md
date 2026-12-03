<!-- SPDX-License-Identifier: MIT -->

# Apothem — Zed Bootstrap

This file is materialised by `apothem install --harness zed --project <path>` and lands at `<project>/.rules`, the current Zed project agent-instruction surface per <https://zed.dev/docs/ai/instructions>. Zed reads the first project instruction file it finds and `.rules` comes first, so this file takes the place of any `AGENTS.md` or `CLAUDE.md` for Zed; there is no per-tool rules directory, so the whole apothem surface folds into a sentinel-delimited managed block in this single file. Any operator prose in a pre-existing `.rules` outside the sentinels is preserved; the prior file is backed up under the Apothem backup root before the block is written.

## What Apothem governs in this project

Apothem propagates a shared governance and convention surface across every supported AI harness in this project's host environment. Inside Zed, the surface manifests as this `.rules` instruction file:

- **Rules** — engineering rules applied on every interaction. This install writes this one rules file in the project; the disciplines below are the rule text in force here, and the full rule and template files are installed in `~/.config/apothem/` (the Apothem support files section below names them).
- **Skills and commands** — Apothem's skills and slash-style command prompts are installed as skills in `~/.agents/skills/`, in your user home. That folder is one copy for every project and for every tool that reads it, so it is not part of this project. Open the `SKILL.md` of a skill there when a task calls for it.
- **Agents and hooks** — Apothem's sub-agent definitions and hook helpers are not installed by the Zed adapter.
- **Context servers (MCP)** — Zed's MCP surface (`.zed/settings.json` `context_servers`) is operator-owned, not apothem-managed.
- **Global instructions** — Zed's global instruction surface (`~/.config/zed/AGENTS.md`) is operator-owned, not apothem-managed.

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

## Refreshing the file

Apothem manages this block: `apothem install --harness zed --project <this-project-root>` refreshes it and `apothem uninstall --harness zed --project <this-project-root>` removes it; text outside the block is left as is.
