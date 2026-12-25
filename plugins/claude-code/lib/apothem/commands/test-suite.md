---
name: "test-suite"
version: "0.1.0"
updated: "2026-12-23"
description: "Builds and runs a repo's test suite, triaging failures and coverage gaps. Use for 'build a test suite' or 'find coverage gaps'."
argument-hint: "[path/to/repo/] [--focus FILE_OR_DIR]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep, Agent"
---

# /test-suite — Behavior-First Test Workflow

---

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

**Pipeline position.** Consumes the deployed repository's behavior contracts (public-API surfaces, error-handling branches, documented invariants) and emits the test report downstream remediation cycles consume. **Upstream:** entered from `/plan-execute`'s implementation hand-off or invoked standalone against a deployed repository. **Downstream:** `/code-audit` (per-file craft and cross-file forensics) reads the coverage-gap findings.

**Consumed.** The deployed repository's source tree, its root manifest (`pyproject.toml` / `package.json` / `Cargo.toml` / `go.mod` / sibling), and its existing test corpus. No upstream manifest is required; the command operates against on-disk state.

**Emitted.** The report at `_inputs/test-suite-report.md` plus the authored test files at the host's adopted test location.

**Pre-flight inquiry set.** The Discover phase emits the typed inquiry set per `rules/authority-inquiry.md` when the host's test framework is ambiguous (no framework declared in the manifest, no existing test corpus to converge on, or multiple frameworks present). Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md` — framework choice is a required-category naming decision and blocks test authoring until resolved.

**Pre-emission gate.** The Report phase runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate report and the authored test files before promotion; the gate attestation block lands inside the report. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

---

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's mission (authoring and running behavior-first tests against a deployed repository) — name what was refused, name the boundary crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE authoring tests against an ambiguous behavior contract the user has not adopted — route the ambiguity through `rules/authority-inquiry.md`. REFUSE modifying source under test to make a failing test pass — this workflow authors tests, not source remediation; remediation routes through `/plan-execute`.

### Output Surface

The report lands at the consuming suite's `_inputs/test-suite-report.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2. Authored test files land at the host's adopted test location discovered per `rules/host-discovery.md` (mirroring the source layout the host's existing tests follow). With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write the report outside the suite folder, to a global plans directory under any harness's config root, or to any other global-ecosystem location.

### File-Authoring Contract

Authored test files are codebase artifacts. Each new one follows the project's own license convention, found per `rules/host-discovery.md`. In a user project the command MUST NOT stamp an Apothem license line or run Apothem scripts.

### Structured Inquiry on Ambiguity

When uncertain about the host's test framework, the behavior contract under test, coverage-threshold targets, or test-location convention, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Free-form prose questions as primary input are forbidden. NEVER fabricate a behavior contract — every authored test asserts a contract the source observably carries or the user has adopted.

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

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-25 %%
flowchart TD
    Start[/test-suite invoked against a repo/] --> Discover{Test framework discoverable from manifest or corpus?}
    Discover -->|no| Inquire[Route framework choice through structured inquiry · rules/authority-inquiry.md]
    Discover -->|yes| Contracts[Enumerate behavior contracts · public API + error branches + invariants]
    Inquire --> Contracts
    Contracts --> Author[Author behavior-first tests · test-authoring skill]
    Author --> Run[Run via quality-gate tests scope · quality return budget]
    Run --> Outcome{Any failing test?}
    Outcome -->|no| Coverage[Parse coverage · report critical-path gaps]
    Outcome -->|yes| Triage{Setup failure, test defect or source defect?}
    Triage -->|setup failure| FixSetup[Repair the setup · re-run]
    FixSetup --> Run
    Triage -->|test defect| FixTest[Correct the assertion · re-run]
    Triage -->|source defect| Finding[Record finding · cite file:line + contract · no source edit]
    FixTest --> Run
    Finding --> Coverage
    Coverage --> Gate[Run fifteen-bar pre-emission gate · emit report]
```

---

## Recommended Next Step

**Invoke `/code-audit --lens all`** to walk the per-file craft of the source under test and its cross-file integrity; it consumes the coverage-gap findings this command emits at `_inputs/test-suite-report.md`.

## Bindings

- **Drives →** `commands/code-audit.md` (per-file craft and cross-file forensic consumer of the coverage-gap findings and baseline). The remediation surface at `/plan-execute` invocations targeting a source-defect finding. The authored test files at the host's adopted test location. The fifteen-bar pre-emission gate at the Report phase.
- **Driven by ←** `commands/plan-execute.md` (implementation hand-off: authored source precedes behavior-first test authoring).
- **Satisfies →** The `commands/README.md` command catalog's Cohort-commands row for `/test-suite` (the registry entry that confirms this command's place in the slash-command catalog). The consuming suite's behavior-contract coverage surface.
- **Established by ↑** The `commands/README.md` command catalog. `rules/cognitive-identity.md` §1 seven expertise axes (the Testing axis is load-bearing). `rules/code-craft-conventions.md` (the language-neutral craft floor, with per-language bindings such as `rules/code-craft-python.md`). `rules/host-discovery.md` (the test framework is discovered, not assumed).
- **Gated by ←** The target repository's source-tree presence and discoverable manifest. The harness's Agent + structured inquiry + Read + Write + Bash tool surface (the workflow authors tests, runs them via the quality-gate agent, and invokes the host's runner via Bash).
- **Cross-bound with ↔** `skills/test-authoring/SKILL.md` (the behavior-first test-authoring procedure this command drives). `agents/quality-gate.md` (the test-execution agent this command dispatches). `commands/code-audit.md` (cross-file forensic sibling). `rules/host-discovery.md` (framework discovery). `rules/authority-inquiry.md` (framework-choice inquiry). `rules/interactive-questions.md` (three-segment option annotation). `rules/code-craft-conventions.md` (the language-neutral test-craft floor). `rules/interactive-questions-detail.md` (coverage-gap severity carries concrete-driver rationale). `rules/agent-orchestration.md` (quality-gate return contract). `rules/pre-emission-gate.md` (Report-phase fifteen-bar validation).
