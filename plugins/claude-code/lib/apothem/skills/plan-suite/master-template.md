# Master Plan Suite Template — Entry Index

This is the fixed entry path every `/plan` stage resolves: `skills/plan-suite/master-template.md`. The template itself is a set of small linked parts. Read this index, then open only the parts a stage needs; the "What the command reads" column of the Invoking Surfaces table in [`SKILL.md`](SKILL.md) names them. Section numbers are stable, so a citation such as `master-template.md` §4 resolves through the table below.

**Template version:** v0.1.0. A change that alters TM-N or CP-N meaning bumps it, and consumers refuse an older major version than they expect.

## Contents

| Section | Holds | Part |
|---|---|---|
| §0 Project Brief | The prose seed and its discovery protocol, the suite header | [`template-brief.md`](template-brief.md) |
| §0.S Scalability Tier | Tier table, borderline and transition rules | [`template-brief.md`](template-brief.md) |
| §1 Protocol Overview | What the template does, when to use it, the working relationship, NEW and OVERHAUL modes | [`template-protocol.md`](template-protocol.md) |
| §2 Plan Suite Architecture | Directory layout, the multi-file `_spec/`, naming, definitions, sub-phase semantics | [`template-protocol.md`](template-protocol.md) |
| §3 and §3.1 File Templates: `PREAMBLE.md` | The shared context prepended to every phase prompt | [`template-preamble.md`](template-preamble.md) |
| §3.2 and §3.3 `MASTER-PLAN.md` and phase files | The master index and the `PHASE.md` shape | [`template-plan-files.md`](template-plan-files.md) |
| §3.4 and §3.5 `PROGRESS.md` and `PLAN-NOTES.md` | Tracking, the Resumption Contract, the decision audit trail | [`template-tracking-files.md`](template-tracking-files.md) |
| §3.6 and §3.7 Reports and `COMPLETION.md` | Phase reports and the completion report | [`template-reports.md`](template-reports.md) |
| §4 General Mandates | TM-1 to TM-28 | [`template-mandates.md`](template-mandates.md) |
| §5 Execution Framework | Execution order, parallel work, recovery, task management | [`template-execution.md`](template-execution.md) |
| §6 Core Principles | CP-1 to CP-27 | [`template-execution.md`](template-execution.md) |
| §7 Agent Skills Registry | The stage commands and their steps | [`template-usage.md`](template-usage.md) |
| §8 Usage Instructions | Quick start, recovery, manual prompting, parallel phases | [`template-usage.md`](template-usage.md) |
| §9 Appendix: Completeness Checklist | What a finished suite holds | [`template-usage.md`](template-usage.md) |
| §10 Appendix: Definition of Done | The done standard | [`template-usage.md`](template-usage.md) |
| Discipline profile | The field, standards, checks and reviewer a suite records instead of fixed field bundles | [`discipline-profile.md`](discipline-profile.md) |

Three working references sit beside the template: [`suite-resolution.md`](suite-resolution.md) (which suite a stage works on when no path is given), [`plan-review-workflow.md`](plan-review-workflow.md) (the per-pass detail of `/plan-review`) and [`execute-inquiries.md`](execute-inquiries.md) (the question sets `/plan-execute` asks at its stops).

## How to read it

- A stage reads the parts it needs, not every part. A cold stage reads this index first, then those parts.
- Each part opens with a line naming the sections it holds and links back here.
- When a part is missing or unreadable, the stage stops and reports it, as `SKILL.md` §Resolution & Recovery says; it never rebuilds a part from memory.

> **End of Master Plan Suite Template index — v0.1.0**
