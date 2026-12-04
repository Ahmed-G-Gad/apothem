#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

S='.apothem/plans/payments-v2'
mkdir -p "$S/_spec" "$S/_inputs" "$S/phases/01-ledger-schema" "$S/phases/02-stripe-migration" "$S/phases/03-webhook-reconciliation" "$S/phases/04-cutover"

cat > "$S/_spec/spec.md" <<'FIXTURE'
# Payments v2 - Specification

## Goals
- R1: Replace the legacy single-table ledger with a double-entry ledger.
- R2: Migrate card processing from the in-house gateway to Stripe.
- R3: Reconcile provider webhooks against the ledger nightly.
- R4: Cut over all merchants with zero lost transactions.

## Out of scope
- Multi-currency settlement.
FIXTURE

cat > "$S/_inputs/handoff-manifest.yml" <<'FIXTURE'
suite: payments-v2
stage: reviewed
phases:
  - id: 01-ledger-schema
    depends_on: []
  - id: 02-stripe-migration
    depends_on: [01-ledger-schema]
  - id: 03-webhook-reconciliation
    depends_on: [01-ledger-schema, 02-stripe-migration]
  - id: 04-cutover
    depends_on: [02-stripe-migration, 03-webhook-reconciliation]
FIXTURE

cat > "$S/PREAMBLE.md" <<'FIXTURE'
# Payments v2 - Preamble

Move payments onto a double-entry ledger, switch card processing to Stripe,
and retire the legacy gateway. Owner: payments team.
FIXTURE

cat > "$S/MASTER-PLAN.md" <<'FIXTURE'
# Payments v2 - Master Plan

| Phase | Title | Depends on | Status |
| ----- | ----- | ---------- | ------ |
| 01 | Ledger schema | - | done |
| 02 | Stripe migration | 01 | not started |
| 03 | Webhook reconciliation (Stripe events) | 01, 02 | not started |
| 04 | Cutover and legacy gateway retirement | 02, 03 | not started |

Critical path: 01 -> 02 -> 03 -> 04.
FIXTURE

cat > "$S/PROGRESS.md" <<'FIXTURE'
# Payments v2 - Progress

| Phase | State | Notes |
| ----- | ----- | ----- |
| 01 | converged | ledger tables merged |
| 02 | draft | |
| 03 | draft | blocked on 02 |
| 04 | draft | blocked on 02, 03 |

## Phase Output Registry
- 01: migrations/0007_double_entry.sql, ledger/models.py
FIXTURE

cat > "$S/PLAN-NOTES.md" <<'FIXTURE'
# Payments v2 - Plan Notes

## Decision Ledger

| ID | Date | Decision | Rationale | Status |
| -- | ---- | -------- | --------- | ------ |
| D1 | 2026-09-02 | Ledger amounts stored as integer minor units | Avoid float rounding | resolved |
| D2 | 2026-09-02 | Idempotency key required on every ledger write | Safe retries | resolved |
| D3 | 2026-09-10 | Use Stripe PaymentIntents, not Charges | Current Stripe API | resolved |
| D4 | 2026-09-15 | Reconciliation runs nightly at 02:00 UTC | Low traffic window | resolved |
| D5 | 2026-09-20 | Legacy gateway kept read-only for 90 days after cutover | Refund lookups | resolved |

## Findings
- F1: Phase 03 assumes Stripe event payload shapes.
FIXTURE

cat > "$S/phases/01-ledger-schema/PHASE.md" <<'FIXTURE'
# Phase 01 - Ledger schema

Status: done

## Tasks
- Create accounts, entries and transactions tables.
- Enforce debit/credit balance per transaction (D1, D2).

## Acceptance
- Every transaction balances to zero.
FIXTURE

cat > "$S/phases/02-stripe-migration/PHASE.md" <<'FIXTURE'
# Phase 02 - Stripe migration

Depends on: 01

## Tasks
- Integrate Stripe PaymentIntents (D3).
- Migrate saved cards to Stripe customers.
- Route new card payments through Stripe; write ledger entries.

## Acceptance
- 100% of new card payments processed by Stripe.
FIXTURE

cat > "$S/phases/03-webhook-reconciliation/PHASE.md" <<'FIXTURE'
# Phase 03 - Webhook reconciliation

Depends on: 01, 02

## Tasks
- Consume Stripe payment_intent.succeeded and charge.refunded events.
- Nightly job at 02:00 UTC (D4) compares provider events with ledger entries.

## Acceptance
- Mismatches reported within 24 hours.
FIXTURE

cat > "$S/phases/04-cutover/PHASE.md" <<'FIXTURE'
# Phase 04 - Cutover

Depends on: 02, 03

## Tasks
- Switch all merchants to the Stripe path.
- Retire the legacy gateway; keep it read-only for 90 days (D5).

## Acceptance
- Zero lost transactions during cutover.
FIXTURE
