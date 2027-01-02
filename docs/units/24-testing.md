# Unit 24 — Testing and Verification System

**Cross-cutting unit:** applies to every batch and unit  
**Specification:** DRAFT BASELINE — CONTINUOUS QUALITY GATE  
**Implementation:** CROSS-UNIT INTEGRATION TEST SLICE ADDED — PR #127 — NOT ACCEPTED  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## Purpose
Provide reproducible evidence that every accepted behavior works, fails safely and remains compatible. Testing is continuous, not deferred to final delivery. A unit is never complete because code exists or one workflow is green.

## Test layers
1. Pure unit tests for deterministic domain logic, formulas, validation and state transitions.
2. Contract tests for schemas, units, timestamps, provenance and adapter capability.
3. Integration tests at repository/API boundaries using isolated databases and deterministic fixtures.
4. Component/browser/device tests for PWA navigation, localization, offline behavior and accessibility.
5. Package tests for cross-module compatibility and dependency gates.
6. Full regression against both exact PR head and pinned main baseline.
7. Optional external/provider-live tests, strictly separated from deterministic tests.

## Data and fixture truth
Fixtures are labeled TEST_FIXTURE/MOCK and cannot enter production tables or user-facing performance claims. No test may fabricate a provider response and call it LIVE. Optional-live tests must report PASS/FAIL/SKIP/UNVERIFIED distinctly; skip is never pass. Missing credentials or geo restrictions must not be bypassed.

## Required evidence per change
Record exact code SHA, base SHA, workflow/run IDs, commands, pass/fail/skip counts, warning count, artifacts/reports, test environment, changed files and known limitations. Reports must be retained and linked from the unit acceptance record and append-only ledger.

## Determinism and coverage
Use fixed clocks, seeded randomness, immutable fixtures and controlled network boundaries. Test positive, negative, boundary, malformed, stale, future, partial, duplicate, replay, timeout, outage and permission-denied cases. Verify critical safety branches are actually exercised. Track coverage where meaningful; line coverage alone is not acceptance.

## Regression and baseline comparison
Run complete regression on the exact PR head and a pinned main baseline. Explain newly failing or newly skipped tests; do not mask failures by broad skips or weakened assertions. Test migrations against a copy of the prior schema and preserve existing data. Any test skip must have a reason, owner and follow-up.

## Acceptance
Unit 24 remains PENDING until the CI policy is audited, required test layers are implemented, report artifacts are reproducible, skips are explicit, exact-head regressions pass and every unit acceptance record links its evidence. Unit 24 does not override unit-specific gates or owner approval.


## Integrated runtime increment — 2027-01-01

Added `backend/tests/test_integrated_09_11_12_14_18_19_20_22_23.py`, a single deterministic pipeline test spanning on-chain observations, owner school, strategy evaluator, scanner, research scoring, read-only AI context, alert eligibility, listing evidence and walk-forward temporal splitting.

The test asserts that unverified on-chain evidence leaves the owner school PARTIAL; strategy/scanner cannot promote it; research scoring is explicitly uncalibrated and has no probability; AI context cannot grant tool authority; alerts suppress fixture evidence; listing observations remain TEST_FIXTURE; and late-arriving historical data is excluded from the earlier backtest partition.

The existing B04 workflow now runs this integrated test plus the Unit 15–17 foundation suite. This is one vertical integration test, not full end-to-end acceptance across all routes, adapters, devices, or all 26 units.
