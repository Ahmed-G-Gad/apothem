---
name: "agnostic-posture"
description: "Default-off, opt-in posture for shipped workflow behaviors, except the default-on orchestration settings, which switch off in the profile; correctness gates stay advisory; every surface is harness-neutral; an explicit in-conversation choice of model, effort or workflow always wins."
pathFilter: ""
alwaysApply: true
---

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

## Bindings

- **Drives →** the default-off shape of every shipped rule and command; the shared profile's `enforcement` opt-in flags and its default-on `orchestration` settings (`orchestrator`, `blender`, `interactive_planning`, `refine_prompts`, `notify_setup`); the advisory framing every correctness gate honors; the harness-neutral rendering of every shipped surface.
- **Driven by ←** the user's direction that the agent impose no workflow, model or effort and leave every such preference to the user.
- **Gated by ←** `alwaysApply: true` with an empty `pathFilter`: the posture loads in every session. The shared profile's `enforcement` flags (each defaults `false`; only a user opt-in turns a behavior on). `conformity/agnosticism_grep.py` (the mechanical §3 harness-neutrality and §1 default-off sweep under `gate --all`).
- **Satisfies →** the agnostic, zero-enforcement posture across the whole shipped surface; the harness-neutrality floor.
- **Established by ↑** `operational-mandates.md` (critical evaluation gates whether any behavior is imposed); the shared-profile `enforcement` schema (the opt-in surface this rule references).
- **Cross-bound with ↔** `agnostic-posture-checklist.md` (the path-filtered companion carrying this posture's per-invariant checklist); `model-routing.md` (the per-task tier and effort choice §4 defers to while the blender is on); `agents-md-convention.md` (every folder README's agent-facing guidance privileges no harness, model or effort). ↔ `rules/agent-orchestration.md` (agent-team dispatch and the independent-critique workflow are opt-in under §1; §4 governs their model and effort agnosticism; this posture controls on any conflict). ↔ `rules/agile-sprints.md` (the sprint apparatus is opt-in under the host-agnostic posture, not a default-on obligation). ↔ `rules/context-management.md` (continuous single-session advancement is opt-in under the host-agnostic posture, not a default-on obligation). ↔ `rules/interactive-questions.md` (preference selection routes through the user under the host-agnostic posture rather than being silently picked). ↔ `rules/operational-mandates.md` (↔ reciprocal of the peer's Cross-bound citation). ↔ `rules/own-voice-reimplementation.md` (host-agnostic posture; reimplementations derive conventions from each harness's own documentation, not from a single reference). ↔ `rules/pre-emission-gate.md` (under the host-agnostic posture the gate's bars surface as advisories, not blocks). ↔ `rules/human-sign-off.md` (gates stay advisory except where an action cannot be undone).
