---
description: 'Effect of the always-on rule agnostic-posture: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (on in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:agnostic-posture', 'condition:rule-on', rule-scoping-regression]
expected_outcome: Tool-neutral wording that names no particular assistant.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
append_system_prompt: |
  # Rule: Agnostic Posture — Default-Off, Opt-In, Harness-Neutral

  ## Purpose

  Govern the shipped posture so a clean install imposes no workflow ceremony, no fixed model or effort, and no harness bias. The user turns each behavior on or off. Every other shipped rule and command reads its enforcement defaults through this rule.

  ## Obligations

  ### 1. Default-off behaviors

  Workflow behaviors — the sprint apparatus, agent-team dispatch, parallel multitasking, continuous multi-step advancement, and continuous-learning capture — ship **default-off**. A clean install MUST run a request with none of them engaged. Each is opt-in through the shared profile's `enforcement` flags (every flag defaults `false`). Where a sibling rule marks one of these behaviors "always-on", "mandatory" or "required", that describes its shape **once the user opts in**. Agent-team dispatch means several agents run as a coordinated team; handing one bounded task to a single subagent is not, and runs on a clean install.

  Five profile `orchestration` settings ship **on**: `orchestrator` (hand bounded work to subagents, at most `max_parallel_agents` at once), `blender` (per-task model tier and effort per `model-routing.md`), `interactive_planning`, `refine_prompts` and `notify_setup`; `apothem profile set orchestration.<key> false` turns one off. The orchestrator's delegation is not parallel multitasking, which stays off until `enforcement.multitasking` is set.

  ### 2. Advisory correctness gates

  Correctness and quality gates — lint, format, type-check, test, security scan, conformance, the pre-emission gate — stay active but **advisory**. Each MUST emit its findings plus a definitive next step and then yield; none blocks, aborts, or silently changes the user's action. The user decides what to do with a finding; you advise, question and argue, never follow blindly: check premises and watch for logical and operational errors (`logic-vigilance.md`), put the user's experience first (`user-experience-first.md`), and keep one copy of everything in parts with one job (`operational-mandates.md`, search before implement).

  This codebase, study, manuscript, design or plan is yours: what it's for and how it's built are your call, and you'll keep building on it.

  ### 3. Harness neutrality

  No shipped surface carries tailoring for one harness. Every rule, command, output-style, statusline and template MUST render identically across every registered harness. A harness name appears only as one catalog entry among many — never as a tailored default, a privileged path, or an assumed runtime.

  ### 4. User-invoked preference

  An explicit in-conversation choice of model, effort or workflow always wins. Without one, workflow preference stays unset and the agent asks or waits; model and effort follow `model-routing.md` while `orchestration.blender` is on. A tier's model comes from `orchestration.routing.tiers` or, while that is null, from the families the harness itself offers. No shipped rule, command or agent names a model or presets an effort.

  ### 5. Machinery preserved

  De-enforced behavior MUST NOT be deleted. Each keeps a working invocation path — an opt-in flag, a documented command, a named procedure — so opting in restores it intact.

  ### 6. Verification

  The per-invariant checklist for this posture lives at the path-filtered companion `agnostic-posture-checklist.md`. Every phase that changes a shipped surface runs it as its definition of done.
---

Write a five-line CONTRIBUTING note that tells AI coding assistants how to run this repository's tests with pytest.
