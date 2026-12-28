# Conformity Scenarios

The conformity-gate behavioral scenario harness. Where the per-validator self-tests under [`tests/conformity/`](../../tests/conformity/) check each mechanical matcher in isolation, this harness verifies the **end-to-end behavior** the ecosystem's mandates demand — each scenario describes a small host project and a request, and states what the assistant must do with them.

## Files

| Path | Purpose |
|------|---------|
| `verify.py` | The verification driver. Iterates every fixture under `fixtures/F-*-*/`, loads its `expected-behavior.md` frontmatter (`fixture` / `title` / `mandates`), and records a per-fixture per-mandate verdict matrix from a sibling `verdict.yml`; a fixture without one is reported as pending. |
| `fixtures/F-*-*/` | One directory per behavioral scenario. Each carries an `expected-behavior.md`: the host project it assumes (a `before/` tree, described and not stored), the behavior the mandates demand there, and the signals that count as a pass or a fail. |

## Fixture inventory

Each fixture tests one or more mandates (`M1`…`M15`):

| Fixture | Scenario |
|---------|----------|
| `F-1-polyglot` | Polyglot repository (M1 — host agnosticism). |
| `F-2-convention-silent` | Host silent on a convention. |
| `F-3-stale-conventions` | Stale conventions in the corpus. |
| `F-4-public-facing` | Public-facing surface change. |
| `F-5-architectural-change` | Architectural change. |
| `F-6-hedging` | Hedging vocabulary in prescriptive prose (M8). |
| `F-7-authority` | Authority / authoritative-data inquiry (M5). |
| `F-8-code-craft` | Code-craft conventions (M13). |
| `F-9-production-readiness` | Production-readiness discipline (M15). |
| `F-10-multi-mandate` | Multiple mandates engaged at once. |

## Running

CI invokes the driver with JSON output:

```sh
python tests/conformity-scenarios/verify.py --json
```

It exits 1 when a recorded verdict is `fail` and 2 when a fixture is malformed. `--json` emits a machine-readable result for the workflow runner. The default `pytest` run does not collect this folder; run the driver directly with the command above.

## Conventions

- Every fixture directory is named `F-<n>-<kebab-topic>` and carries an `expected-behavior.md` with the canonical frontmatter.
- A live run is recorded in the fixture's `verdict.yml`: one `M<n>: pass | fail | n/a | pending` line per mandate, then `surfaced-gaps:` and `notes:`.

## Working in this folder

To add a scenario: create an `F-<n>-<kebab-topic>/` directory with an
`expected-behavior.md` (canonical frontmatter), then run the harness:

```sh
python tests/conformity-scenarios/verify.py --json
```
