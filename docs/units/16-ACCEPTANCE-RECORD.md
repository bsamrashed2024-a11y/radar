# Unit 16 — Acceptance Record

**Status:** NOT ACCEPTED — PARTIAL DOMAIN FOUNDATION  
**Implementation branch:** `feat/b03-news-macro-events`  
**Existing foundation:** Unit 06 already collects selected FRED/ALFRED and EIA series into `macro_data`; this increment adds a point-in-time as-of selector over those persisted vintages.

## Evidence required before acceptance
- Per-series registry validation for unit, scale, frequency, geography, seasonal adjustment and responsible institution.
- Provider release timestamps and actual first-publication semantics verified per series.
- Integration tests against FRED/ALFRED and EIA adapter payloads, including revision/vintage boundaries and rescheduling.
- No look-ahead tests tied to exact data snapshots; full regression and exact-head CI.
- Independent or explicitly disclosed maintainer review and owner decision.

## Limitations
The selector excludes future source/receipt timestamps and future observation periods. ALFRED-style vintages may be selected as-of; non-vintage records are labelled `UNVERIFIED_NO_VINTAGE`. This increment does not add a release calendar, series registry completeness, unit conversion engine or new macro provider. It does not claim broad macro coverage.


## Exact-head verification — 2026-12-30

- PR #97 exact code head: `683e3be0639bd25db9f4be61b4c691ae3e46fe54`.
- A0a governance regression: 691 passed / 27 skipped / 1 warning; D6 PASS.
- A0b and A0c deterministic regressions: 725 passed / 27 skipped / 1 warning.
- Unit 04, Unit 06 (component/frontend/integration/package/full regression) and B01 evidence gates completed successfully; optional-live checks remain unverified.
- This evidence confirms the current implemented scope only. Outstanding unit-specific gates listed above remain; status is **NOT ACCEPTED** pending independent review and owner decision.


## Exact-head limited-scope evidence reconciliation — PR #97 (2026-12-30)

- Verified PR head: `7b0089b08d36531792d0b616c2ac09621f612ba9` (this evidence is aggregate CI evidence for the B03 foundation, not unit acceptance).
- A0a Governance Gate run `52788970694`: SUCCESS; governance/regression job completed successfully.
- A0b HTTP Status Policy run `52788970734`: SUCCESS; deterministic regression completed successfully.
- A0c Source Provenance Gate run `52788970692`: SUCCESS; deterministic regression completed successfully.
- Unit 04 Connector Tests run `52788970857`: SUCCESS; its connectivity probe is point-in-time only and is not continuity evidence.
- Unit 06 Market Vision run `52788970935`: component suite 140 passed; integration suite 140 passed / 27 skipped; package suite 140 passed / 27 skipped; full repository regression 725 passed / 27 skipped. The 27 optional Unit 06 live checks are SKIPPED / UNVERIFIED, not passes.
- B01 Acceptance Evidence run `52788970666`: SUCCESS.
- B03 deterministic tests are included in the full repository regression; the file `backend/tests/test_unit_15_17.py` contains 31 test functions, but this run did not publish a separate per-unit executed-test count. No separate B03 live/provider-ingestion suite exists in this increment.
- Scope remains limited to the code already described in this docket. Outstanding source terms/scheduling, complete entity relevance and coverage, full macro series/calendar integration, event/news ingestion integrations and product API/UI integration remain open. Status remains **NOT ACCEPTED**. No live/continuous coverage, truth verification, causal impact, probability or complete source coverage is claimed.

This entry supersedes the earlier exact-head reference to `683e3be0639bd25db9f4be61b4c691ae3e46fe54` for this CI reconciliation only. It does not change any unit's acceptance state.


## 2026-12-30 — Owner-approved limited-scope acceptance after PR #97 merge

- Decision: **ACCEPTED — LIMITED SCOPE** for Unit 16; owner approval was posted in PR #97 comment `8230496354` before merge.
- Accepted implementation head: `e01592e15beb41cc05c817b78047107132a53740`; merged into `main` by squash commit `816c4eef86f4cf3bda7ce3e75a5c2df7a5f76428`.
- Exact-head PR workflows: A0a `52807529655`, A0b `52807529741`, A0c `52807529791`, Unit 04 `52807529763`, Unit 06 `52807529745`, B01 Acceptance Evidence `52807529883` — all completed SUCCESS.
- Aggregate PR regression reported for the exact head: **895 passed / 27 skipped / 1 warning**. The 27 optional-live tests remain **UNVERIFIED**, not passes.
- Accepted scope is limited to deterministic domain foundations, SQLite persistence/revision structures, migration 009, and associated deterministic tests. No provider scheduling, full live news/macro/event ingestion, complete source terms review, complete entity relevance, API/UI integration, continuity, LIVE status, forecast, probability, or causal-impact claim is accepted.
- This acceptance does not close outstanding integration and source-governance requirements. Earlier pending entries are retained as history and superseded only for the limited scope above.


## 2026-12-30 — PR #107 database migration record (scope unchanged)

- PR #107 merged as squash commit 366e4e27cea41dfe4f9b903a8c8a30a8deaad1fc (tested head 870e218b66da45a20bc26416eda635da6360a51d).
- Migration 010 adds B01 composite observation indexes and a liquidation-event provider identity index. It does not alter migration 009 or expand Unit 16 acceptance.
- Exact-head required PR workflows succeeded; aggregate regression 895 passed / 27 skipped / 1 warning. Optional-live remains SKIPPED / UNVERIFIED.
- Unit 16 remains ACCEPTED — LIMITED SCOPE for its previously documented deterministic as-of/vintage and release foundation only. Complete macro catalog, provider integration, calendar ingestion and continuity remain outside acceptance.


## 2026-12-31 — Immutable macro series registry increment

- Added migration 012 with versioned `macro_series_registry` definitions and append-only `macro_series_access_reviews`.
- Definitions are immutable by `series_id + definition_version`; a changed definition must be registered under a new version.
- Series are not implicitly enabled. Consumers can retrieve only definitions whose latest access review is APPROVED; a later REJECTED/PENDING review supersedes approval without deleting history.
- Required metadata includes provider/native ID, display name, unit, scale, frequency, geography, seasonal-adjustment semantics, source URL and terms URL. Public URLs and positive finite scale are validated.
- Added deterministic tests for immutable versions, access-review ordering, approval withdrawal and invalid metadata.
- This increment does not add new macro provider ingestion, a complete series catalog, API/calendar scheduler, or unit conversions. Unit 16 remains partial pending exact-head CI and remaining integration/owner gates.

- Additional refinement: canonicalized and persisted the macro series source URL, with a regression assertion covering uppercase host/default port/fragment normalization.

- Additional verification coverage: schema version expectations now include migrations 011 and 012; Unit 02 and Unit 06 table-count assertions were updated from 74 to 76, and the B03 table inventory includes both macro registry tables. Added an explicit migration-012 idempotence test.

- Fail-closed version selection refinement: the approved-series reader now returns only the latest registered definition version when that version's latest review is APPROVED; it never falls back to an older approved version if a newer version is unreviewed/rejected. Added regression coverage.

## 2026-12-31 — Exact-head verification for the registry increment

- Tested candidate: `1b23ce1df3829774d6971e10dc2f590fe4348915`.
- Required workflows A0a, A0b, A0c, Unit 04, Unit 06 and B01 all completed SUCCESS.
- A0a D6 guard passed; exact-main baseline 901 passed / 27 skipped / 1 warning; candidate 906 passed / 27 skipped / 1 warning. A0b and A0c each reported 906 passed / 27 skipped / 1 warning.
- Unit 04 full backend regression and point-in-time connectivity passed. Unit 06 component, frontend, integration, package and full-regression jobs passed. B01 Unit 07/08 evidence jobs passed.
- 27 optional-live market checks remain SKIPPED / UNVERIFIED. Connectivity is not continuity.
- This is verification of the implementation increment only. Unit 16 remains partial and is not accepted/closed by this evidence; provider ingestion, full catalog, scheduling, API/UI integration and owner acceptance remain open.
