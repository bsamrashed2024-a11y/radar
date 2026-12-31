# Unit 15 — Acceptance Record

**Status:** NOT ACCEPTED — IMPLEMENTATION IN PROGRESS  
**Implementation branch:** `feat/b03-news-macro-events`  
**Scope delivered in this increment:** deterministic news normalization, safe URL canonicalization, source-scoped identity, duplicate-candidate keys, source registry, SQLite persistence and append-only correction history.

## Evidence required before acceptance
- Provider scheduling and ingestion orchestration against approved free/public sources.
- Publisher terms/access review, source registry maintenance and independent source-coverage evidence.
- Entity resolution and explainable asset/topic matching.
- Integration tests for feed parsing, duplicate syndication, corrections/retractions, malformed feeds, rate limits and provider failures.
- Full regression and exact-head CI reports.
- Independent or explicitly disclosed maintainer review and owner decision.

## Limitations
No RSS/GDELT collector, automatic truth verification, sentiment scoring, asset-impact prediction, continuous coverage or UI/API integration is claimed. Missing publication time remains null. Duplicate keys are candidates only; reports are not auto-merged.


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

- Decision: **ACCEPTED — LIMITED SCOPE** for Unit 15; owner approval was posted in PR #97 comment `8230496354` before merge.
- Accepted implementation head: `e01592e15beb41cc05c817b78047107132a53740`; merged into `main` by squash commit `816c4eef86f4cf3bda7ce3e75a5c2df7a5f76428`.
- Exact-head PR workflows: A0a `52807529655`, A0b `52807529741`, A0c `52807529791`, Unit 04 `52807529763`, Unit 06 `52807529745`, B01 Acceptance Evidence `52807529883` — all completed SUCCESS.
- Aggregate PR regression reported for the exact head: **895 passed / 27 skipped / 1 warning**. The 27 optional-live tests remain **UNVERIFIED**, not passes.
- Accepted scope is limited to deterministic domain foundations, SQLite persistence/revision structures, migration 009, and associated deterministic tests. No provider scheduling, full live news/macro/event ingestion, complete source terms review, complete entity relevance, API/UI integration, continuity, LIVE status, forecast, probability, or causal-impact claim is accepted.
- This acceptance does not close outstanding integration and source-governance requirements. Earlier pending entries are retained as history and superseded only for the limited scope above.


## 2026-12-30 — PR #107 database migration record (scope unchanged)

- PR #107 merged as squash commit 366e4e27cea41dfe4f9b903a8c8a30a8deaad1fc (tested head 870e218b66da45a20bc26416eda635da6360a51d).
- Migration 010 adds B01 composite observation indexes and a liquidation-event provider identity index. It does not alter migration 009 or expand Unit 15 acceptance.
- Exact-head required PR workflows succeeded; aggregate regression 895 passed / 27 skipped / 1 warning. Optional-live remains SKIPPED / UNVERIFIED.
- Unit 15 remains ACCEPTED — LIMITED SCOPE for its previously documented deterministic domain/storage foundation only. Provider scheduling, full live ingestion, source terms, complete entity relevance, API/UI integration and continuity remain outside acceptance.


## 2026-12-31 — Additive source-access governance and batch-ingestion increment

- Added migration `011_b03_source_access_governance.sql` with explicit `UNREVIEWED/PENDING/APPROVED/REJECTED` source access state and review metadata. Existing source rows default to UNREVIEWED; no existing source is silently approved.
- Registered RSS/Atom fetching now requires a terms URL and explicit APPROVED access review. Successful individual fetches are labelled LIVE at the observation level only; no continuous coverage is inferred.
- Added a source-isolated, bounded RSS/Atom batch ingestion service that persists normalized items idempotently and reports per-source failures without stopping unrelated sources.
- Added deterministic tests for review gating, missing terms/reviewer, point-in-time LIVE labelling, idempotent batch ingestion and explicit NOT_PROVEN continuity.
- This is an implementation increment, not unit closure. Exact-head CI, API/scheduler integration, broader GDELT/official-source adapters, source-family/entity resolution, publisher-specific retention/attribution verification and independent review remain open. No source has been approved by this code change; approval requires an explicit recorded review per source.

- Additional fail-closed refinement: changing a registered feed endpoint, terms URL or source type invalidates its prior access approval and clears reviewer metadata; a fresh review is required. A regression test covers terms-URL change.

- First exact-head CI exposed **8 migration-sequence expectation failures** in Unit 02/B01 tests because those assertions still stopped at migration 010. Migration 011 itself applied in order; updated only expected forward migration lists/ranges in `test_unit_02.py`, `test_b01_contracts.py`, `test_b01_migration_upgrade.py`, and `test_b01_writer.py`. No production B01 behavior or historical migration was changed. A fresh exact-head CI run is required before acceptance.


## 2026-12-31 — Exact-head CI evidence for PR #112

Tested candidate SHA: `b1ee9088efcfe0415400803eb24a6e82d4c5d8bd`.

| Gate | Run | Result | Evidence |
|---|---:|---|---|
| A0a Governance | 52897695979 | SUCCESS | D6 PASS; exact-main baseline 897 passed / 27 skipped / 1 warning; candidate 901 passed / 27 skipped / 1 warning. Artifacts: main 18302630742; candidate 18302461149. |
| A0b HTTP Status | 52897695963 | SUCCESS | 901 passed / 27 skipped / 1 warning. Artifact 18302596786. |
| A0c Source Provenance | 52897695991 | SUCCESS | SUCCESS on exact candidate SHA. |
| Unit 04 | 52897695926 | SUCCESS | Backend suite and point-in-time connectivity job passed; artifact 18301804448. Connectivity is not continuity. |
| Unit 06 | 52897695945 | SUCCESS | Component, frontend, integration, package and full regression passed; full regression 901 passed / 27 skipped / 1 warning. Artifact 18302536067. |
| B01 Unit 07/08 evidence | 52897695960 | SUCCESS | Unit 07: 167 passed (artifact 18301658546); Unit 08: 157 passed (artifact 18302591017). |

The 27 optional-live market checks remain SKIPPED / UNVERIFIED. These runs validate the current PR #112 candidate and its additive migration 011 integration; they do not establish continuous LIVE data, complete Unit 15 coverage, independent review, or full Unit 15 acceptance. Unit 15 remains partial.


## 2026-12-31 — Final exact-head CI rerun after evidence-log synchronization

Tested documentation/runtime candidate SHA: `7d07847437496bfaf7e1bfd6d4f82ad9ed4f9cf0`.

| Gate | Run | Conclusion | Measured result / artifact |
|---|---:|---|---|
| A0a Governance | 52898191581 | SUCCESS | D6 PASS; baseline 897 passed / 27 skipped / 1 warning; candidate 901 passed / 27 skipped / 1 warning. Artifacts 18301869380 and 18302825545. |
| A0b HTTP Status | 52898191571 | SUCCESS | 901 passed / 27 skipped / 1 warning; artifact 18302442425. |
| A0c Source Provenance | 52898191591 | SUCCESS | 901 passed / 27 skipped / 1 warning; artifact 18301864065. |
| Unit 04 | 52898191579 | SUCCESS | Full backend suite passed; point-in-time live connectivity probe passed (artifact 18302965431). No continuity claim. |
| Unit 06 | 52898191583 | SUCCESS | Component 140 passed; integration 27 skipped; package 140 passed / 27 skipped / 1 warning; full regression 901 passed / 27 skipped / 1 warning (artifact 18302552452). Optional-live job SKIPPED. |
| B01 | 52898191587 | SUCCESS | Unit 07 167 passed (artifact 18302244120); Unit 08 157 passed (artifact 18301329232). |

The 27 optional-live market checks remain SKIPPED / UNVERIFIED. All listed required workflows completed SUCCESS on this exact SHA. This is evidence for PR #112's current incremental implementation and regression compatibility only; Unit 15 remains partial and not fully accepted/closed.
