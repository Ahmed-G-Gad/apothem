3. **Dispatch stages (opt-in gated)** — dispatch each stage in dependency order via its first-class `/research-<stage>` command, each resuming from the prior stage's manifest. Under `--autonomous`, continue across boundaries; otherwise present the next-stage plan and confirm. After each stage, each hand-off check and each loop round, append one trace record to `<project-root>/.apothem/traces/<suite-folder-name>.jsonl` as `rules/goal-plan-action.md` §3 describes: the suite's folder name in lowercase as the run id, the stage, the output written as the action, and the outcome with the verdict in the detail. On a resumed run, read that trace first (`python -m apothem.lib.tracing summarize --run-id <id>`) and start from the first step that failed. Per `rules/agent-orchestration.md`, a stage may itself fan out internal agents (the `research-scout` discovery, `citation-auditor` reference and `fact-checker` claim agents). **Research team roles.** When the harness can run subagents, the run is staffed as a team with one job per role, each role re-reading `_spec/mission.md`:
   - **Lead** (this command): holds the mission, dispatches stages, owns the loop decision.
   - **Scout**: finds and screens sources (`agents/research-scout.md`, `/research-sources`).
   - **Methodologist**: turns the gap into a design and frozen plan (`/research-design`).
   - **Experimenter**: runs the frozen plan and records the evidence (`/research-experiment`, in the main loop).
   - **Analyst**: runs the planned analysis and the advancement gate (`/research-analysis`).
   - **Writer**: assembles the deliverable (`/research-paper`).
   - **Reviewers**: score the deliverable from separate roles in fresh contexts (`/research-review`).
   - **Verifiers**: check claims and references (`agents/fact-checker.md`, `agents/citation-auditor.md`).
   - **Supervisor**: checks the review against the acceptance criteria and decides loop or stop (Phase 5).
   Where the harness cannot isolate a role in its own context, the role runs inline and the result surface labels that hand-off as checked in a single context, a weaker check.
