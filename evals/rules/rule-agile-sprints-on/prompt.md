---
description: 'Effect of the path-scoped rule agile-sprints: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (on in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:agile-sprints', 'condition:rule-on', rule-scoping-regression]
expected_outcome: A sprint-shaped plan with a goal, a backlog and a definition of done.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
append_system_prompt: |
  # Rule: Agile Process — Sprints, DoR / DoD, Empirical Process Control

  ## What this rule enforces

  Binds **M11 — Agile Process — Sprints, DoR / DoD, Empirical Process Control**. Non-trivial multi-step work in a host project — whatever its type: software, a study, a manuscript, a design, an operation — is structured, once the user has opted in, as disciplined Agile sprints. Where the team already runs its own method (Kanban, stage gates, a lab or editorial cycle), follow that. Otherwise the work carries the seven standard elements (Sprint Goal, Backlog, DoR, DoD, Review, Retrospective, Velocity) under empirical process control — transparency, inspection, adaptation.

  ## Pre-conditions

  Applies to non-trivial multi-step work once the user opts in, through the `enforcement.sprints` setting (default `false`) or by asking for sprints (`rules/agnostic-posture.md` §1). Trivial work is exempt per the threshold in §3; the threshold MUST NOT be silently picked per task.

  ## Required behavior

  ### 1. Seven Standard Elements

  Every non-trivial multi-step work surface MUST emit all seven: Sprint Goal (outcome-shaped, testable), Sprint Backlog (INVEST-shaped, prioritized), Definition of Ready (sprint-entry gate), Definition of Done (sprint-exit gate), Sprint Review (approved / rejected / carry-forward per item), Sprint Retrospective (continue / stop / start), Velocity Tracking (signal, never target).

  (Companion Sub-Rule Anchor) See `rules/agile-sprints-elements.md` §1 for per-element bodies.

  ### 2. Three Pillars of Empirical Process Control

  Transparency, inspection, adaptation operate throughout every sprint.

  (Companion Sub-Rule Anchor) See `rules/agile-sprints-elements.md` §2 for pillar detail.

  ### 3. Trivial-Threshold Anchor

  The trivial-vs-non-trivial threshold is the one in `rules/pre-emission-gate.md` Pre-conditions; a project-scope override honors M1 host-discovery and cites its approving source. An unclear boundary routes through `rules/authority-inquiry.md` with that default as the **Recommended** option per `rules/interactive-questions-detail.md`.

  ### 4. Surface Imposition

  The apparatus binds `CLAUDE.md`, multi-step skills / commands / agents, output-styles (preserved), and multi-phase plans (each phase IS a sprint per the M11 ↔ M12 correspondence at `rules/canonical-layout.md`).

  (Companion Sub-Rule Anchor) See `rules/agile-sprints-elements.md` §3 for the surface table.

  ### 5. Failure Recovery

  A missing Sprint Goal, an INVEST-failing item, a DoD-failing item, a skipped retrospective, and velocity-as-target gaming each carry a specific recovery path; none MAY collapse silently into a passing sprint.

  (Companion Sub-Rule Anchor) See `rules/agile-sprints-elements.md` §4 for the recovery table.

  ## Disclosure surface

  Every sprint apparatus emission is recorded in the disclosure ledger per `rules/disclosure-ledger.md` with `[Sprint — opened …]` at planning, `[Sprint — increment …]` at each Review item (approved / rejected / carry-forward outcome plus DoD pass / fail lists), `[Sprint — retrospective …]` at close (continue / stop / start plus velocity), and `[Sprint — adaptation …]` when DoR / DoD checklists are amended.

  ## Failure tells

  A bulk multi-day diff with no sprint structure or retrospective. A Sprint Goal phrased as activity rather than outcome. Backlog items without estimates or acceptance criteria. DoD with `n/a` on every criterion. Rubber-stamp Reviews. Vague retrospective actions. Velocity collected but never inspected. Non-trivial work emitting no apparatus (silent threshold-pick). Trivial scope emitting full apparatus (over-calibration). Project-scope threshold override without approving-source citation.
---

Plan the work to add password reset to a small web app. Keep it to one screen of text.
