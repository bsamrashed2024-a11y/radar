# Unit 12 — Strategy Templates Acceptance Record

**Status: TEMPLATE CATALOG VERIFIED ONLY — UNIT NOT ACCEPTED**

## Authorized preparatory scope
A declarative registry of 12 strategy template IDs. All templates remain disabled and dependency-gated. No strategy emits a candidate.

## Files
- backend/radar/b04/catalog.py
- backend/tests/test_unit_11_12_catalog.py
- .github/workflows/b04-catalog.yml

## Explicit exclusions
No entry/exit predicates, stop rules, position sizing, risk defaults, cost assumptions, leverage, backtest metrics, persistence, API, exchange account access or order placement are implemented.

## Verification
Dedicated B04 catalog workflow validates exact IDs/counts, uniqueness, immutable metadata, disabled status and fail-closed lookup. Exact-head run and artifact must be appended after CI completes.

## Gates
Execution remains blocked until Units 10, 11 and 13 are accepted. Every template then requires exact entry/exit/invalidation rules, explicit costs, no-look-ahead tests, deterministic negative vectors and full exact-SHA regression. Numeric risk policies remain OWNER_DECISION_REQUIRED or disabled.

**Decision: NOT ACCEPTED. Template catalog presence is not an enabled strategy.**
