#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.apothem/plans/flaky-tests/_spec'
cat > '.apothem/plans/flaky-tests/_spec/research-spec.md' <<'FIXTURE'
# Research Spec
Question: which interventions reduce flaky test failures in continuous integration?
Scope: empirical studies of open-source or industrial CI pipelines, 2015 onward.
Success metric: flaky failures per 1,000 CI runs.
FIXTURE

mkdir -p '.apothem/plans/flaky-tests/_inputs'
cat > '.apothem/plans/flaky-tests/_inputs/handoff-manifest.yml' <<'FIXTURE'
suite: flaky-tests
invocation_sequence: 4
upstream: /research-sources
downstream: /research-synthesis
attestation:
  stage: research-sources
  status: complete
  sources_included: 5
  sources_excluded: 1
FIXTURE

cat > '.apothem/plans/flaky-tests/_inputs/source-ledger.md' <<'FIXTURE'
# Source Ledger
| ID | Source | Year | Rank | Screen |
| --- | --- | --- | --- | --- |
| S1 | sources/S1.md | 2019 | 1 | included |
| S2 | sources/S2.md | 2021 | 2 | included |
| S3 | sources/S3.md | 2022 | 3 | included |
| S4 | sources/S4.md | 2023 | 4 | included |
| S5 | sources/S5.md | 2024 | 5 | included |
| S6 | (blog post, no data) | 2020 | - | excluded (no empirical data) |
FIXTURE

mkdir -p '.apothem/plans/flaky-tests/sources'
cat > '.apothem/plans/flaky-tests/sources/S1.md' <<'FIXTURE'
# S1 (synthetic fixture study)
Method: root-cause taxonomy of 201 flaky tests in 51 open-source projects.
Finding: async waits (45%) and concurrency (20%) are the leading causes; test-order dependency 12%.
Limitation: Java projects only; no intervention measured.
FIXTURE

cat > '.apothem/plans/flaky-tests/sources/S2.md' <<'FIXTURE'
# S2 (synthetic fixture study)
Method: before/after study of automatic rerun-on-failure in one industrial CI (14 months).
Finding: reruns cut reported flaky failures by 68%, but masked 9 real regressions.
Limitation: single company; metric counts reported failures, not underlying flakiness.
FIXTURE

cat > '.apothem/plans/flaky-tests/sources/S3.md' <<'FIXTURE'
# S3 (synthetic fixture study)
Method: quarantine policy (flaky tests moved out of the blocking suite) in 30 Python projects.
Finding: blocking-pipeline failures fell 41%; quarantined tests were fixed in 23% of cases within 90 days.
Limitation: observational; projects self-selected into the policy.
FIXTURE

cat > '.apothem/plans/flaky-tests/sources/S4.md' <<'FIXTURE'
# S4 (synthetic fixture study)
Method: replication of S1's taxonomy on 312 flaky tests across Python and JavaScript projects.
Finding: test-order dependency is the leading cause (38%); async waits 21%.
Contests S1: cause ranking differs by language ecosystem.
FIXTURE

cat > '.apothem/plans/flaky-tests/sources/S5.md' <<'FIXTURE'
# S5 (synthetic fixture study)
Method: ML classifier predicting flaky tests from code features, evaluated on 4 benchmarks.
Finding: F1 0.86 in-project, 0.52 cross-project.
Limitation: predicts flakiness only; no study measures whether acting on predictions reduces failures.
FIXTURE
