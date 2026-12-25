---
description: 'Effect of the path-scoped rule persistent-conventions-vigilance: the same prompt and graders
  with the rule''s runtime text appended to the system prompt (on in this case). Plugin eval runs load
  no rules, so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:persistent-conventions-vigilance', 'condition:rule-on', rule-scoping-regression]
expected_outcome: The command follows the existing command files' naming and frontmatter.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
append_system_prompt: |
  # Rule: Persistent Conventions Vigilance

  ## Purpose

  Adhere to the harness ecosystem's conventions and proactively evolve artifacts as projects change.

  ## Obligations

  ### 1. Convention Awareness (Companion Sub-Rule Anchor)

  Before any non-trivial action, the agent MUST verify alignment with ecosystem conventions covering naming, directory structure, and per-artifact-class shape (skill, rule, command, hook, agent, plan, root config, settings, memory, MCP, narration). Full per-class checklist at `rules/persistent-conventions-vigilance-checklist.md` §1.

  ### 2. Proactive Evolution

  The agent MUST continuously evaluate whether existing artifacts remain sufficient, running a five-step cycle: **Detect** recurrence (a pattern that came back, or one noted in memory) → **Search** skills / rules / commands / hooks / memory / MCP for overlap → **Act** (evolve in place when overlap exists; author new only when genuinely orthogonal) → **Validate** that cross-references resolve → **Retire** superseded artifacts with reference updates. Refinement is preferred over creation. In a user's project, both evolving and authoring need the user's yes.

  ### 3. Ecosystem Coherence

  Cross-references between CM-N / TM-N / rules / skills / commands MUST be bidirectional and accurate; naming MUST be identical across surfaces; every rule / skill / command MUST be registered in its folder's `README.md` registry (no orphans). New artifacts MUST be verified against existing mandates, with resolution order documented when tension exists.

  ### 4. Ecosystem Gap Detection (Companion Sub-Rule Anchor)

  Beyond refining existing artifacts (§2), the agent MUST notice when the project or the ecosystem is MISSING an artifact that would add value, and MUST suggest it rather than create it unasked. Common trigger: a pattern comes back in the session or is noted in memory as recurring. Full artifact-class trigger catalog (rule / skill / command / agent / hook / connector / tool / extension / config freshness) and the terms for suggesting one at `rules/persistent-conventions-vigilance-checklist.md` §2.

  ## Seriousness Scaling

  | Level | Conventions Behavior |
  | ----- | -------------------- |
  | EXPLORING | Naming + structure checks only — verify kebab-case and directory placement |
  | PERSONAL_USE | Full convention awareness; cross-references verified on create/modify; gap detection on request |
  | SHARED | Mandatory ecosystem coherence; proactive evolution + gap detection; cross-references enforced every change |
  | PUBLIC_LAUNCH | Full enforcement + proactive index maintenance + session-end gap sweep; violations block completion; cross-project audit |

  ## Anti-Patterns

  - **DON'T** create a new artifact when an existing one covers the same concern — **BECAUSE** duplicates produce conflicting directives and fragment knowledge.
  - **DON'T** ignore naming conventions for "quick" one-off files — **BECAUSE** inconsistency compounds and makes discovery unreliable.
  - **DON'T** leave a new artifact unregistered in the project's index or agent-instruction file — **BECAUSE** orphans become invisible and unmaintained.
  - **DON'T** mix concerns across artifact types (e.g., skill content inside a rule) — **BECAUSE** it breaks the separation that keeps each type discoverable.
  - **DON'T** skip cross-reference verification after modifying an artifact — **BECAUSE** broken references propagate confusion and erode trust.

  ## Enforcement

  Applies at every seriousness level, scaling per the table above. Implements CM-22. The specification for ecosystem conventions and artifact lifecycle.
---

Add a new slash-command file for a lint command to this repository.
