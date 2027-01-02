# Integrated Readiness Review — 2027-01-01

**Project:** Radar Bsam Rashd ALAreeqi  
**Review branch:** `integration/units-09-26`  
**PR:** #127 — draft/open/unmerged  
**Reviewed implementation evidence head:** `d1c0b5785c614f632406df7ff6ca9d4f658e5c25`  
**Current follow-up head:** `391a36dc56b2d6e63ba3316173689a94380f4595`  
**Decision:** NOT READY FOR APK / NOT READY FOR PROJECT-WIDE ACCEPTANCE.

This record is additive. It does not erase or replace earlier unit acceptance records. A green workflow is evidence for the exact tested scope and SHA only; it does not close a unit whose functional requirements remain incomplete.

## Owner direction

The project owner directed that APK work be deferred. All units must first be implemented to their approved scope, connected end-to-end, tested, corrected, and reviewed. The Android workflow is therefore manual-dispatch only; routine pull-request changes must not build an APK. No release packaging, signing, store publication, or merge is authorized by this record.

## Exact-head evidence available before follow-up changes

On reviewed head `d1c0b5785c614f632406df7ff6ca9d4f658e5c25`:

| Workflow | Run | Result |
|---|---:|---|
| B04 integrated scanner | 53142529845 | SUCCESS — 75 passed |
| B01 limited-scope evidence | 53142529825 | SUCCESS — Unit 07: 167 passed; Unit 08: 157 passed |
| B02 analytics | 53142529831 | SUCCESS — Unit 10: 137; Unit 12: 17; Unit 13: 30; Unit 14: 4; Unit 19: 6; Unit 20: 6; Unit 18 job success |
| Unit 04 connectors | 53142529856 | SUCCESS — connector tests and point-in-time connectivity; no continuity claim |
| A0b HTTP policy | 53142529834 | SUCCESS |
| A0c provenance | 53142529860 | SUCCESS |
| A0a governance | 53142529922 | SUCCESS — D6 PASS; regression 1232 passed / 27 skipped / 1 warning |
| Unit 06 market vision | 53142529827 | SUCCESS — component, frontend, integration, package and full regression; full regression 1232 passed / 27 skipped / 1 warning; optional-live SKIPPED |
| Unit 26 APK workflow | 53142529893 | FAILURE — APK job/emulator path did not provide device acceptance; APK work is now deferred by owner direction |

The 27 optional live-market checks are SKIPPED / UNVERIFIED, not passes. Point-in-time connectivity does not prove continuous availability, completeness, or production support.

## Unit-by-unit readiness assessment

| Unit | Current evidence and remaining work | Readiness |
|---|---|---|
| 01 Foundation | Historical baseline and regression evidence exist; exact integrated-head revalidation and acceptance record reconciliation required. | REVALIDATE / NOT RE-ACCEPTED |
| 02 Database | Forward-only migration foundations and migration tests exist; verify all 014/015 integration, upgrade/replay paths and full schema inventory against exact head. | PARTIAL |
| 03 Data Trust | Provenance/status/freshness contracts exist in several components; end-to-end enforcement across every provider and consumer remains incomplete. | PARTIAL |
| 04 Connectors | CI and a point-in-time connectivity probe passed; full exchange capability matrix, per-venue adapters and continuity/recovery remain incomplete. | PARTIAL |
| 05 Stream Engine | Ticker/stream foundations exist; sequence/gap recovery, reconnect/resubscription and measured continuity are not established. | PARTIAL |
| 06 Market Vision | Previously owner-accepted limited scope; metals/selected source coverage is not full crypto/macro universe coverage. Optional-live tests remain skipped. | ACCEPTED — LIMITED SCOPE ONLY |
| 07 Liquidity | 167 selected tests passed; scope is fixture-only Binance/Bybit/OKX spot profiles. No LIVE/SUPPORTED claim. | ACCEPTED — LIMITED SCOPE ONLY |
| 08 Derivatives | 157 selected tests passed; scope is Binance USD-M limited semantics. Leverage/risk calculations and broader derivatives coverage remain excluded. | ACCEPTED — LIMITED SCOPE ONLY |
| 09 Whales / on-chain | Immutable on-chain observation model, SQLite persistence and public Ethereum ERC-20 RPC adapter exist. Wallet attribution, whale classification, USD valuation, multi-chain and continuous coverage remain absent. | DOMAIN/ADAPTER FOUNDATION — PARTIAL |
| 10 Indicators | 137 focused tests passed on integrated head; deterministic closed-candle indicator scope only, without broad live/API/UI integration. | ACCEPTED — LIMITED SCOPE ONLY |
| 11 Analysis schools | 51 rule IDs/catalog entries; 23/51 connected to indicators and 28 still need adapters. School definitions are not 51 independently validated predictive models. | PARTIAL |
| 12 Strategy engine | 12 versioned strategy templates and fail-closed evaluator; entries remain blocked without owner-approved risk policy. Persistent lifecycle and validated adapters remain absent. | PARTIAL |
| 13 Timeframes | 30 focused tests passed; canonical timeframe and derived 10-minute lineage only. | ACCEPTED — LIMITED SCOPE ONLY |
| 14 Backtesting | Walk-forward temporal split foundation tested; full trade simulation, fees/slippage, benchmarks, sample adequacy and out-of-sample reports remain incomplete. | PARTIAL |
| 15 News | Normalization, source identity and persistence foundation; collectors, entity resolution, source coverage and relevance/impact integration remain incomplete. | PARTIAL |
| 16 Macro | As-of/vintage selection and registry foundation; complete official-series catalog, ingestion/scheduling, units and UI integration remain incomplete. | PARTIAL |
| 17 Events | Event state/provenance and revision foundations; source ingestion, resolution and downstream integration remain incomplete. | PARTIAL |
| 18 Opportunity scanner | Deterministic scanner pipeline tested; full-universe coverage and all-source eligibility are not established. | PARTIAL |
| 19 Scoring | Research-only weighted score and evidence checks tested; statistical calibration, out-of-sample validation and calibrated confidence are not available. | PARTIAL |
| 20 Meme/listings | Immutable listing observation and as-of/replay behavior tested; contract safety, holder/liquidity/social providers and risk scoring remain absent. | PARTIAL |
| 21 PWA/localization | Bilingual dictionary and core view switching exist; full dynamic UI coverage, responsive/accessibility/offline/device and crypto-data integration remain incomplete. New CI tests now check dictionary parity and referenced keys; exact-head result pending. | PARTIAL |
| 22 Radar AI | Evidence envelope and read-only policy contracts exist; no production read handlers, LLM/provider, retrieval pipeline or complete user-facing assistant integration. | CONTRACT FOUNDATION — PARTIAL |
| 23 Alerts | Candidate generation, suppression, idempotent persistence and expiry reads exist; user preferences, opt-in, delivery, retry, background notifications and end-to-end UI remain absent. | PERSISTENCE FOUNDATION — PARTIAL |
| 24 Testing | Multiple deterministic and integrated CI gates exist; test tiers/reports must be reconciled to exact current head and missing integration coverage closed. | PARTIAL |
| 25 Security | Redaction helper and focused tests exist; full threat model, dependency/security scanning, permission audit and independent security review remain outstanding. | PARTIAL |
| 26 Delivery | Experimental Android scaffold existed, but owner deferred APK work. No APK workflow should run automatically; device/release acceptance is postponed until Units 01–25 are ready. | DEFERRED — NOT ACCEPTED |

## Follow-up changes after reviewed evidence head

1. Changed `.github/workflows/android-apk.yml` to `workflow_dispatch` only. APK builds will not be triggered automatically by pull requests or ordinary code changes.
2. Added Unit 21 tests requiring identical Arabic/English translation-key sets and requiring every `t('key')` reference under `frontend/js` to exist in both locales.
3. These follow-up changes are at `391a36dc56b2d6e63ba3316173689a94380f4595` and require fresh exact-head CI. The preceding test counts must not be attributed to this new head until rerun.

## Work sequence before APK

- Complete provider-neutral contracts and real adapters with truthful source state; no fabricated LIVE data.
- Connect Units 09–20 into one evidence-to-opportunity pipeline, preserving provenance, freshness, as-of boundaries, invalidation and research-only score semantics.
- Connect Units 21–23 to approved read services and persisted alert decisions; maintain read-only AI and no unsupported notification claims.
- Close Unit 24 regression coverage and Unit 25 security review; resolve warnings and skipped-test policy without disguising UNVERIFIED checks.
- Keep the acceptance matrix and per-unit records aligned with implementation and exact-head evidence.
- Only after all prior gates pass and owner review is complete may Unit 26 packaging be re-enabled manually.

**No unit is declared fully complete by this review. No merge is authorized.**
