<!-- SPDX-License-Identifier: MIT -->

### Step 5: Risk Assessment

> Skip if `--focus` excludes `risk` / `all`.

Deploy an Audit Team (CM-25A) — risk assessment with cross-dimension inputs from Steps 2–4 (using only findings from steps that actually executed).

**5.1 — Consistency-Derived Risks.** Phantom references → dependency risk. Naming inconsistencies → integration risk. Interface mismatches → build-failure risk. Decision contradictions → implementation-confusion risk.

**5.2 — Strategic Risks.** Feasibility of the overall plan given the declared seriousness and scope. Dependency fragility — which single phase failure would cascade most widely? Scope-creep indicators. Technology risk. Skill / knowledge gaps.

**5.3 — Top 3 Failure Risks.** Identify the three most likely failure modes with specific prevention strategies for each. These are concrete, not generic (not "insufficient testing" but "Phase 04's database migration has no rollback strategy if the schema change corrupts existing data").
