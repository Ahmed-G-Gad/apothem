---
name: "test-authoring"
version: "0.1.0"
updated: "2026-12-26"
description: "Writes behavior-first tests for one unit: happy path, edges, failures. Use for 'write tests for this function'."
archetype: "authoring-template"
userInvocable: true
argument-hint: "[--focus PATH] [--framework NAME]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, Agent"
---

## Purpose

Author behavior-first test cases for a named unit under test, in whatever language and framework the project uses. Every emitted test asserts one observable behavior contract (an input-to-output mapping, a side effect, a raised error, or an edge boundary) in the project's own test structure, with Arrange-Act-Assert as the default. The skill writes the checks first and proves they fail; it never touches the implementation those checks exercise. The same discipline extends to work that is not code: a check can be "every claim has a source", "every figure has a caption and a data file", or "every requirement has an acceptance criterion".

## Detection Signal

The user asks to "write tests", "add a test for", "test this function", "cover this module", "write a failing test", or "increase coverage" — any phrasing that requests new test cases asserting observable behavior against a unit under test.

**Falsifiable counter-signal.** A request to fix a failing test by editing the implementation, scaffold a project, or run an existing suite is NOT a match — those route to the implementation, project-setup, and test-execution surfaces respectively.

## Non-Goals

A deliberately narrow surface. The skill is NOT:

- **An implementation generator.** It authors tests against the unit's behavior contract; it never writes, edits, or repairs the production code the tests exercise. Implementation lands through the host's normal codegen surface, governed by `rules/host-discovery.md`.
- **A green-bar chaser.** A test that passes before the implementation exists asserts nothing. The skill writes assertions that fail against the absent or current behavior first; the contract is satisfied by implementation outside this skill.
- **A test runner.** It authors test files; it does not execute the suite inline, compute a coverage percentage, or gate on a threshold. Running the authored tests is handed to the `quality-gate` subagent scoped to tests (see Recommended Next Step), which drives the project's own test command.
- **A mock-everything tool.** Tests assert behavior, not implementation detail. The skill mocks only at owned boundaries (adapters, injected ports) and never mocks the unit under test itself.
- **A coverage-config editor.** Threshold configuration, CI wiring, and coverage-tool selection are the user's decisions, reported as findings, never silently installed.
- **When not to use.** A whole-repo suite belongs to test-suite; running tests to the quality-gate agent; a check-first change to dev-toolkit.

## Workflow

Six numbered, independently checkable steps. Test authoring only; no implementation edits. Check files stay read-only to whoever makes the change under test: the maker never edits a check to make it pass.

1. **Resolve the unit and the framework.** Discover the project's test framework, test-directory layout, fixture conventions, and naming idioms from its own files per `rules/host-discovery.md` (its manifest and test configuration, and the naming pattern of its existing tests). `--focus PATH` names the unit; `--framework NAME` overrides the discovered framework when the host runs more than one.
2. **Extract the behavior contract.** Read the unit under test and enumerate its observable contract — every input domain, every return shape, every side effect, every raised exception type, every edge boundary (empty, null, zero, max, Unicode, boundary off-by-one). Take each expected result from a source other than that code: the specification, the documentation, an issue or the user. Where the code is the only source, mark the row "pins current behavior" and list it for the user to confirm, because a test copied from the code repeats its mistakes. Where a rule has a threshold, write the exact result on each side of it (with free delivery from 50, an order of 49.99 pays and one of 50.00 does not), because the rule in words leaves the boundary open. Record each contract item as a distinct row; one row becomes one test.
3. **Write failing assertions first.** For each contract row, author one test in the structure that the project's existing tests or its framework use (for example given-when-then, table-driven, or property-based). With no pattern to follow, use Arrange-Act-Assert, because it keeps setup, action and outcome apart and makes a failure easy to place: the **Arrange** block builds the fixture and inputs, the **Act** block invokes the unit once, the **Assert** block checks exactly one observable outcome. The assertion fails against absent or current behavior before the implementation satisfies it. A test of behavior that already works passes at once; its proof that it can fail is the control of step 5. One behavioral claim per test; names that describe the behavior (unit, condition, expected result) in the project's own naming pattern, with the test comments and docstrings following `rules/code-craft-conventions.md`.
4. **Cover happy, edge, and failure paths, at the right level.** Follow the balance of test levels the project already keeps. With none, prefer many fast, narrow checks, fewer checks across a few units together, and a handful end to end, because narrow checks run often and point at the fault; move the balance toward the joins when the risk sits there. The same reasoning applies to non-code work (per-item checks such as a source per claim, then section-level checks, then one whole-document read). Partition the contract into the **happy path** (valid in-domain inputs), the **edge boundaries** (empty, null, zero, max, Unicode), and the **failure modes** (invalid inputs, missing dependencies, raised exceptions asserted with the framework's exception-matcher). Every partition carries at least one covering test; a bug-fix request adds a regression test pinning the prior defect. When an input or threshold has to be found by trying candidates, follow the test-time discovery procedure in `skills/research-suite/references/test-time-discovery.md`, within the `eval.discovery_budget` setting's rounds.

   **Use data that can expose a mistake.** Give records distinct values, and include duplicate names, ties, a zero count and an empty group, so that a swapped, merged or dropped item changes the result. Compare item by item under a stable key, not totals alone: a total can be right while every row is wrong. For an exported file, a message or a page, open the delivered result again and check that, not the object it was built from.

   **State what always holds** when the inputs are too many to list: a round trip returns the original; a second run changes nothing more; a fast version agrees with a slow, plain one; the old and the new version of a migrated part agree on the same inputs. Pair two properties that fail in different ways, because one alone has an empty answer that meets it (a total that is always zero is never negative).
5. **Prove each check can fail.** A test with no way to fail verifies nothing. For every partition add one control: an assertion built to fail, such as an input the unit must reject asserted as accepted, or a deliberately wrong expected value. Mark each control with the framework's expected-failure marker, in its strict form where one exists, so the suite stays green while the control fails and an unexpected pass is reported. This skill does not run the suite, so name the command whose output must show every control as an expected failure; a control that reports an unexpected pass means the check is vacuous and the surrounding assertions are not trusted until it is fixed. Record each control in the coverage map.
6. **Report residual coverage gaps.** Name every contract row left uncovered and why (data not yet discoverable, behavior under-specified, boundary requires host input). Uncovered rows are reported as findings for the user to triage, never silently dropped.

## Return Contract

Output is the set of authored test files plus a coverage-map summary (markdown). Maximum response: the `agents.return_contract_tokens` setting for `test-authoring` (default 800). Structure:

- **Tests authored:** bulleted list — file path, test name, contract row, partition (happy / edge / failure).
- **Coverage map:** contract rows covered vs. residual, with each residual row's triage reason and the control-case outcome per partition.
- **Gaps:** behavior contracts the host has not yet specified (if applicable).

**Token-budget override.** The invoker may request a higher budget for exhaustive enumeration; honor it. Prefer raising the budget over truncating the coverage map.

## Foundational Stanzas

### Refusal & Escalation

REFUSE any request that asks the skill to act outside its mission — editing the implementation under test, scaffolding a project, running the suite, computing coverage percentages, or mutating coverage configuration. Refusal is explicit: name what was refused, name the mission boundary crossed, and route the user to the right surface through the structured-inquiry channel per `rules/interactive-questions.md`. When the unit under test cannot be located or its behavior contract is unreadable, STOP and surface the recovery options — never invent a contract from training-time memory.

### Output Surface

The skill writes test files at the project's test location, discovered per `rules/host-discovery.md` (mirror-the-source layout where the host uses one; sibling-of-source where it does not). NEVER write a test outside the host's test tree, NEVER write to a global location, and NEVER edit the implementation under test. Per `rules/operational-mandates.md` "Coherent Product", authored tests carry no plan-internal references, only the project's own domain language.

### New Files

A new file follows the project's own conventions, found per `rules/host-discovery.md`; the skill runs the project's own tools, never Apothem's.

### Structured Inquiry on Ambiguity

When the skill reaches a decision in any of the seven authoritative-data categories per `rules/authority-inquiry.md` — identity, scope direction (which unit, which subtree), preference (test framework, fixture style, mocking library, coverage tool), security (test-fixture credentials), naming of public surfaces (test-file naming), infrastructure endpoints (integration-test targets), version pins — and the host is silent, ask through the structured-inquiry channel with a rationale, a recommendation, and a default pointer per `rules/interactive-questions.md` §3. NEVER invent authoritative data. Every overwrite of an existing test file routes through the per-file destructive-op floor per `rules/interactive-questions.md` §6 — one invocation per file, no `multiSelect` batching, every option's `default-pointer:` carrying the verbatim `no-default: user decision required` marker.

## Recommended Next Step

**Dispatch the `quality-gate` subagent, scoped to tests, through the Agent tool against the authored files** (the project's own test command on the focus path) to confirm that every assertion for behavior not yet built fails and that every control reports its expected failure, and use its report as the run result. This handoff is the default because it keeps long test output out of the main thread. For a few fast tests, or where no subagent can start, run them inline; the report MUST say which way they ran. Then hand the failing suite to the implementation surface.

## Bindings

- **Drives →** ● Every behavior-first test file authored at the project's test location. ● The one-behavior-per-test discipline at every emitted test. ● The coverage-map summary that reports residual gaps for the user to triage.
- **Satisfies →** ● `skills/README.md` registry row "test-authoring" (skills/ class). ● The behavior-first test-authoring mission in the project's own test structure (Arrange-Act-Assert by default).
- **Established by ↑** ● `CLAUDE.md` Source Layout (skills/ folder-with-`SKILL.md` class). ● `rules/code-craft-conventions.md` (test and comment conventions in any language). ● `rules/ten-dimension-check-dimensions.md` dimension 10 (examples / tests / docstrings).
- **Gated by ←** ● The harness's Write / Edit / Read / Glob / Grep / Bash tool surface. ● The presence of a locatable unit under test and a discoverable test framework per `rules/host-discovery.md`.
- **Cross-bound with ↔** ↔ `rules/code-craft-conventions.md` (test-craft and comment conventions). ↔ `rules/host-discovery.md` (framework and layout discovery). ↔ `rules/interactive-questions.md` (structured-inquiry channel for ambiguity and destructive-op floor). ↔ `rules/clean-room-generation-protocols.md` §4.2 (test-behavioral derivation). ↔ `skills/dev-toolkit/SKILL.md` (the check-first loop that uses these tests). ↔ `agents/quality-gate.md` (runs the authored tests).
