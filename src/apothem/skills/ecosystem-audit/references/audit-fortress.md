# Ecosystem-Audit References — Audit-Fortress Phase Skeleton

Reference for the [`ecosystem-audit`](../SKILL.md) skill. This file is the
single home for the decision-tree skeleton shared by the nine review commands
(`/code-audit`, `/security-audit`, `/architecture-review`, `/ux-review`,
`/a11y-audit`, `/docs-review`, `/dependency-audit`, `/supply-chain-audit`,
`/threat-model-audit`). Each command's `## Decision Tree` section cites this
skeleton and supplies its row from the parameter table below; the per-command
delta is captured by `tools-probed`, `borderline-classes`, `focus-semantics`,
and `pipeline-tail-handoff`.

The skeleton lives here, under the skill's bundled `references/` directory, so
it loads selectively when a consuming command resolves it — keeping the skill's
entry-point procedure tight.

## Flowchart

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-05-11 %%
%% cross-reference: skills/ecosystem-audit/SKILL.md (the audit skill this skeleton extends) %%
flowchart TD
    Start[/audit-or-review invoked/] --> Input{Input surface resolvable?}
    Input -->|no| Abort[STOP — surface structured inquiry for correct input]
    Input -->|yes| Prereq{Per-command prerequisites met?}
    Prereq -->|no| AskPrereq[structured inquiry: approve alternate scope · abort]
    Prereq -->|yes| Focus{<command-focus-semantics> flag set?}
    Focus -->|yes| Narrow[Restrict walk per focus semantics]
    Focus -->|no| Full[Walk full default scope]
    Narrow --> P0[Phase 0: Input Ingest]
    Full --> P0
    P0 --> Tools{<command-tools> available?}
    Tools -->|no| AskTools[structured inquiry: approve tool subset · abort]
    Tools -->|yes| P1[Phase 1: Per-Item Walk]
    AskTools --> P1
    P1 --> P2[Phase 2: Per-Finding Triage]
    P2 --> Border{<command-borderline-classes> calls?}
    Border -->|yes| AskSev[structured inquiry: surface each borderline call]
    AskSev --> P2
    Border -->|no| P3[Phase 3: Findings Emission]
    P3 --> P4[Phase 4: Validation Gate]
    P4 --> Bar{All gate bars pass?}
    Bar -->|no| Revise[Revise the failing bar · recheck it and any bar touched]
    Revise --> Bar
    Bar -->|yes| Promote[Promote findings artifact]
    Promote --> Done[<pipeline-tail-handoff>]
```

The tree distinguishes three fork classes: **deterministic forks**
(input-surface resolution, prerequisite presence, flag presence,
tool-availability, gate-bar verdicts), **structured-inquiry forks**
(alternate-scope approval, prerequisite-disposition approval,
tool-subset approval, borderline severity calls), and **iteration forks**
(the Phase 2 borderline-triage loop, the Phase 4 gate-bar loop). Commands may
add command-specific intermediate phases between Phase 1 and the final emission
phase; the parameter table's `tools-probed` and `borderline-classes` rows name
each command's substantive deltas, and the `pipeline-tail-handoff` row names the
terminal node that replaces the generic `<pipeline-tail-handoff>` placeholder.

## Per-Command Parameter Table

| Command | `tools-probed` | `borderline-classes` | `focus-semantics` | `pipeline-tail-handoff` |
|---------|----------------|----------------------|-------------------|-------------------------|
| `/code-audit` | the project's own type checker, dead-code finder, duplicate detector, and coverage report, found in its manifests; under `--lens craft`, its formatter and linter settings for per-file convention defaults | public-API dead-code disambiguation · open layer-assignment questions · borderline per-file craft severity · gate-bar `n/a` rationales | `--focus AREA` ∈ `{type-hints, coverage, dead-code, duplicates, architecture, logic, all}` skips irrelevant phases; `--lens craft` walks files one by one | Findings go to `/security-audit` and to remediation |
| `/security-audit` | secrets sweep · injection-surface walk · deserialization / path-traversal / RCE detectors · the project's own static analyzer · CVE feeds | false-positive vs. accepted-risk triage | `--focus` restricts to a single category (secrets / injection / deserialization / path-traversal / dependencies / codeql / permissions) | Findings go to `/architecture-review` and to remediation |
| `/architecture-review` | `_inputs/design.md` upstream artifact · layer-traceability walker · cycle detector | undesigned-component vs. design-gap vs. code-undiscipline vs. future-delivery classification | `--focus LAYER` restricts audit to one layer of the architecture the design declares, or of the default four (Domain / Application / Infrastructure / Presentation) | Findings go to `/ux-review` and to remediation |
| `/ux-review` | CLI-ergonomics walker · installation flow probe · error-recovery walk · documentation discoverability sweep | surface-gap disposition (inventory completeness) | `--focus SURFACE` restricts walk to a single named surface (CLI / install / errors / docs) | Findings go to `/a11y-audit` and to remediation |
| `/a11y-audit` | the accessibility checkers the project or host provides (automated rule engine, page crawler, rendered-page audit) | borderline a11y severity calls (WCAG level interpretation, AT-impact disambiguation) | `--focus` restricts crawl to focus subtree (default: all reachable pages up to host ceiling) | Findings go to `/docs-review` and to remediation |
| `/docs-review` | the project's docs-site generator, found in its configuration, for convention defaults | borderline severity calls on per-page documentation findings | `--focus` restricts walk to focus subtree (default: the project's docs source + root singletons) | Findings go to `/dependency-audit` and to remediation |
| `/dependency-audit` | each ecosystem's own audit command and a cross-ecosystem vulnerability database query · lockfile resolvers | borderline CVE severity calls · lockfile-generation approval | `--focus` restricts walk to a single manifest or package (default: full dependency graph) | Findings go to `/supply-chain-audit` and to remediation |
| `/supply-chain-audit` | the project's own targets across the seven axes (SLSA · Sigstore · SBOM · Scorecard · REUSE · action pinning · token permissions) | borderline severity calls on per-axis findings | `--focus AXIS` restricts walk to a single axis (default: all seven axes) | Findings go to `/threat-model-audit` and to remediation |
| `/threat-model-audit` | STRIDE per-element walker · PASTA seven-stage pass · threat-actor taxonomy · upstream architecture and security artifacts | boundary-set approval · upstream-first vs. proceed-without approval · borderline severity / actor calls | `--focus` restricts walk to a single trust boundary or threat actor (default: full architectural surface) | Audit chain complete; findings go to `/release check` and to remediation |

## Bindings

- **Drives →** ● The `## Decision Tree` section of each of the nine review commands (each cites this skeleton and supplies its parameter-table row).
- **Satisfies →** ● The [`ecosystem-audit`](../SKILL.md) skill's reference-surface obligation (the skeleton loads selectively, beside the skill's entry-point procedure).
- **Established by ↑** ● [`ecosystem-audit/SKILL.md`](../SKILL.md) (the audit skill this reference extends).
- **Cross-bound with ↔** ↔ `commands/code-audit.md` + `commands/security-audit.md` + `commands/architecture-review.md` + `commands/ux-review.md` + `commands/a11y-audit.md` + `commands/docs-review.md` + `commands/dependency-audit.md` + `commands/supply-chain-audit.md` + `commands/threat-model-audit.md` (the nine review commands that use this skeleton).
