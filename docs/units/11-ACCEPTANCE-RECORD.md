# Unit 11 — Analysis Schools Acceptance Record

**Status: CATALOG VERIFIED ONLY — UNIT NOT ACCEPTED**

## Authorized preparatory scope
A declarative registry of the 50 school IDs listed in the specification. All entries are disabled catalog metadata only. No method is executable.

## Files
- backend/radar/b04/catalog.py
- backend/tests/test_unit_11_12_catalog.py
- .github/workflows/b04-catalog.yml

## Explicit exclusions
No formulas, parameters, signal rules, data adapters, persistence, API, UI, forecasts, confidence scores or trade recommendations are implemented. Interpretive methods remain disabled pending deterministic/versioned conventions and sufficient inputs.

## Verification
Dedicated B04 catalog workflow validates exact IDs/counts, uniqueness, immutable metadata, disabled status and fail-closed lookup. Exact-head run and artifact must be appended after CI completes.

## Gates
Units 10 and 13 must be accepted before method execution is implemented. Each enabled method then requires exact rules, input lineage, warm-up, golden vectors, conflict handling and full exact-SHA regression.

**Decision: NOT ACCEPTED. Catalog presence is not executable coverage.**
