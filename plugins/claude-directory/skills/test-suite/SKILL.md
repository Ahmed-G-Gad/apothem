---
name: "test-suite"
description: "Builds and runs a repo's test suite, triaging failures and coverage gaps. Use for 'build a test suite' or 'find coverage gaps'."
argument-hint: "[path/to/repo/] [--focus FILE_OR_DIR]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, Agent"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /test-suite — Behavior-First Test Workflow

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You bring the expertise of a senior software engineer, authoring tests on the premise that **every behavior contract deserves an executable proof**. Tests assert observable behavior, never implementation detail; a test that breaks on a behavior-preserving refactor is itself a defect.

Apply the thinking steps during test design: Step 1 (set the obvious answer aside) discards the first happy-path-only test in favor of boundary, empty, and failure-mode coverage; step 5 (ask for elegance) governs the test's name and shape. The seven expertise axes at `rules/cognitive-identity.md` §1 frame the axes each behavior contract touches; the **Testing axis is load-bearing throughout**.

### When not to use

Tests for one named unit belong to test-authoring.

---

## Instructions

Discover the deployed repository's behavior contracts and its adopted test framework, author behavior-first tests through the `test-authoring` skill, run them through the `quality-gate` agent's `tests` scope, triage every failure, and report coverage gaps against critical paths. Emit the report at the consuming suite's `_inputs/test-suite-report.md`.

**Reference Template:** `skills/plan-suite/master-template.md` (fixed path). Governance scales with seriousness per each rule's scaling table. Creative architecture (`rules/cognitive-identity.md`) active throughout. The workflow honors the host's discovered test framework, coverage tooling, and naming conventions per `rules/host-discovery.md`; it never assumes a framework the host has not adopted.

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Consumed; Emitted; Pre-flight inquiry set; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/repo/` | Path | No | Root directory of the deployed repository; the current project root when omitted. MUST carry a source tree and a discoverable root manifest. The command refuses execution when no source tree is present. |
| `--focus FILE_OR_DIR` | Path | No | Restrict test authoring to the behavior contracts of a single file or directory subtree under the repo root. Path resolves relative to the repo root. |

---

## Workflow

1. **Discover behavior contracts and the test framework.** Walk the host's root manifest and existing test corpus per `rules/host-discovery.md` to resolve the adopted test framework, the coverage tool, the test-location convention, and the naming convention. Enumerate the behavior contracts under test — public-API surfaces, error-handling branches, documented invariants, pre / post / failure conditions. When the framework is ambiguous, route through the pre-flight inquiry set. Apply `rules/code-craft-conventions.md`, the code-craft rule for the host's language where one exists, and the host-discovered convention otherwise.
2. **Author behavior-first tests.** Drive the `test-authoring` skill to author one test per behavior contract. Each test is named for the behavior it asserts, in the project's own naming pattern (when it has none, a name that states unit, behavior and condition). It follows the structure of the project's existing tests, or Arrange / Act / Assert when there are none, covers the happy path plus boundary / empty / missing-value / failure modes, and depends on no test ordering. Every authored test is deterministic, non-flaky and order-independent; one that passes only in a particular order is itself a defect. By default a test also reaches no network and changes nothing on disk outside its own temporary area, and one that does is a defect, unless the project keeps a separate, marked integration level for that and the test sits in it. The coverage, behavior-named, and parametrized facets are owned by `rules/sota-elevation-exemplars.md` §5 and are not restated here. When a test needs a value that has to be found by trying (a tolerance, a load level, an input that reproduces a failure), use the test-time discovery procedure in `skills/research-suite/references/test-time-discovery.md`, within the `eval.discovery_budget` setting's rounds.
3. **Run the tests, and the thing they test, for real.** First, by the project's own run-and-check skill, script or command when it has one (when it has none, the report may suggest creating one), launch or exercise the code under test the way its user meets it (start the app or service, call the command, open the page in a browser or the app in a desktop session where the harness can drive one) and record what happened, so the suite is checked against real behavior and not only against itself. Then run the tests through the quality-gate agent. Dispatch the `quality-gate` subagent with the `tests` scope through the Agent tool to execute the authored tests through the host's adopted runner, and use its report as the run outcome. This handoff is the default because it keeps long test output out of the main thread. For a short, fast suite, or where no subagent can start, run the tests inline and say so in the report. The agent returns a structured outcome — per-test pass/fail, runner exit code, coverage-report path — under the return contract in `rules/agent-orchestration.md` §3 (the `quality-gate` entry of the `agents.return_contract_tokens` setting, default 300 tokens).
4. **Triage failures.** Classify each failing test as a **setup failure** (a service, credential, dependency or machine problem — repair it and re-run; it says nothing about the code), a **test defect** (the assertion misreads the contract — fix the test, re-run) or a **source defect** (the contract is violated — record a finding for downstream remediation). Source-defect findings cite the `file:line` and the violated contract; they never trigger source edits from this command.
5. **Report coverage gaps.** Parse the coverage report. Identify uncovered critical paths (every public-API surface, every error-handling branch, every security-relevant code path). Emit per-gap findings with severity `{HIGH, MEDIUM, LOW}` and concrete-driver rationale per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Author the report; run the pre-emission gate.

---

## Mandates

| Mandate | Obligation |
| ------- | ---------- |
| Host-Agnostic Discovery | Discover the test framework, coverage tool, and test-location convention; never assume pytest or any single framework. |
| Behavior-First | Tests assert observable behavior with pre / post / failure conditions; implementation-coupled tests are findings. |
| Structured Inquiry | Framework ambiguity and contract ambiguity route through the channel; free-form prose as primary input is forbidden. |
| Licensing | Every authored test file follows the project's own license convention per `rules/host-discovery.md`. |
| Pre-Emission Gate | The report and authored test files pass the fifteen-bar gate before promotion. |
| Worker Orchestration | The quality-gate agent returns within the `quality-gate` entry of the `agents.return_contract_tokens` setting (default 300). |

---

## Output

- The report at the consuming suite's `_inputs/test-suite-report.md` (per-test outcomes + failure triage + coverage-gap findings + validation-gate attestation).
- The authored behavior-first test files at the host's adopted test location, each following the project's own license convention.

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Recommended Next Step

**Invoke `/code-audit --lens all`** to walk the per-file craft of the source under test and its cross-file integrity; it consumes the coverage-gap findings this command emits at `_inputs/test-suite-report.md`.
