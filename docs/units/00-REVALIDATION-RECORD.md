# Units 01–06 — Revalidation Record

**Status:** TEMPLATE — no unit is re-accepted by this file alone.
**Policy:** Mark a row VERIFIED only from an exact-head run ID and report/artifact. A skipped test is UNVERIFIED, never PASS.

## Exact main head

- Revalidated head: `<MAIN_SHA>`
- Date: `<YYYY-MM-DD>`
- Tree-equivalent PR evidence, if used: record its PR head separately and do not label it an exact-main run.

## Required workflow evidence

| Workflow | Run ID | Conclusion | Notes / artifact |
|---|---:|---|---|
| A0a Governance Gate | `<id>` | `<success/failure>` | D6 PASS; baseline and regression counts |
| A0b HTTP Status Policy | `<id>` | `<success/failure>` | deterministic regression |
| A0c Source Provenance | `<id>` | `<success/failure>` | deterministic regression |
| Unit 04 Connector Tests | `<id>` | `<success/failure>` | unit04 + point-in-time connectivity only |
| Unit 06 Market Vision | `<id>` | `<success/failure>` | component / integration / package / full regression |

## Per-unit disposition

| Unit | Evidence on this head | Disposition |
|---|---|---|
| 01 Foundation | health/liveness/readiness tests + A0a | PENDING / VERIFIED |
| 02 Database | migrations and transaction tests in `test_unit_02.py` | PENDING / VERIFIED |
| 03 Data Trust | `test_external_origin.py`, `test_unit_03.py` | PENDING / VERIFIED |
| 04 Connectors | `test_unit_04*.py`, Unit 04 run | PARTIAL / VERIFIED |
| 05 Stream Engine | `test_integration_05.py`, `test_stream_engine_websocket_05.py` | PARTIAL (ticker scope only) |
| 06 Market Vision | `test_unit_06.py`, `test_integration_06.py`, `test_gold_api_endpoint.py` | PARTIAL (selected families only) |

## Counting and claim rules

- Separate unit, integration, and optional-live counts.
- Skipped optional-live checks are UNVERIFIED, not PASS.
- Point-in-time connectivity does not prove continuity or production availability.
- Update `docs/ACCEPTANCE-MATRIX.md` rows 01–06 only after this record is completed with exact evidence.
- This record is revalidation evidence, not a substitute for each unit's owner acceptance.
