# Unit 06 — Market Vision: External Market Data, Source Provenance and Price Presentation

> Status snapshot: 2026-12-26. This specification records the recovered and implemented Unit 06 scope. It does not claim global market coverage, universal real-time availability, or completion of unrelated analysis units.

## 1. Identity and purpose
- Unit ID: 06.
- Recovered working title: Market Vision (from the repository workflow name).
- Purpose: ingest, validate, normalize, persist and expose external market observations with explicit provenance, freshness, coverage, units, timestamps and failure states; provide a narrow home-screen spot-metals price presentation.
- Completion is scoped to the source families and five-metal presentation listed here. It is not a claim that all planned market-data domains or the entire Radar product are complete.

## 2. Scope

### In scope
1. External market-data source registry and instrument identity for configured crypto, metals, energy, forex, equities and macro instruments, with coverage explicitly PARTIAL where appropriate.
2. Independent provider adapters for Yahoo Finance, EIA, FRED/ALFRED, MetalCharts and retained Goldprice.dev fallback.
3. Source timestamp versus received timestamp, provider identity, units, currency, source reliability, fetch latency, freshness/status and ingestion audit records.
4. Spot/futures distinction; daily/weekly macro cadence and EIA/FRED revision/vintage limits.
5. Market collection engine with batch/periodic/continuous polling modes; continuous means repeated polling and never guarantees a real-time feed.
6. Five home-screen spot-metal cards: XAU, XAG, XPT, XPD and HG, sourced from Gold API through the same-origin FastAPI endpoint.
7. Safe stale/malformed response handling, visible provider attribution, periodic refresh, Asia/Aden display timestamps, responsive PWA integration and accessible status announcement.
8. Deterministic, integration, package, regression, live-provider and browser-smoke verification as detailed below.

### Out of scope
- Technical analysis, market regime classification, indicators, Radar Score, forecasts, trading signals or probabilities.
- Order execution, wallet connection, user account access or paid provider activation.
- Claiming universal asset/exchange coverage or a complete market-wide terminal.
- Replacing MetalCharts ingestion/storage with Gold API display data.
- Tick-by-tick streaming for the five home-screen price cards.
- Point-in-time EIA backtesting until EIA revision/vintage capture is implemented.
- Global energy/macro coverage beyond explicitly configured series.

## 3. Dependencies and consumers
- Governance: BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST; no fabricated data; no merge/release without approval.
- Backend: Python, FastAPI, existing instrument registry, market repository, source-health and ingestion logging.
- Persistence: existing SQLite-compatible schema/repositories; preserve provider and observation metadata.
- Frontend: PWA home view and frontend/js/metals.js; same-origin API only.
- Upstream credentials: optional free EIA/FRED/MetalCharts keys stored server-side/GitHub Actions secrets only. Gold API display endpoint is keyless.
- Downstream consumers: future market analysis units may consume stored observations only after checking coverage, freshness, source provenance and revision limits.

## 4. Data and source contracts

### Common observation contract
Every stored observation must preserve, where supplied:
- instrument identity and source symbol;
- source/provider ID;
- provider observation timestamp (source_ts) and retrieval timestamp (received_at) separately;
- numeric finite value and canonical unit/currency;
- source reliability and fetch latency when available;
- realtime/derived/revised flags where applicable;
- ingestion outcome, failure code and audit context.

Reject malformed identities, invalid units, non-finite/non-positive prices where price semantics require positivity, missing required timestamps, stale observations and invalid period dates. Never replace missing values with fabricated data. Missing adapter/credential/provider coverage must be explicit.

### Source matrix

| Provider | Product/use | Auth/cost | Cadence/coverage | Constraints/status |
|---|---|---|---|---|
| Yahoo Finance | Configured market chart/futures observations | Public endpoint; subject to provider availability/terms | Instrument/interval dependent; PARTIAL | Symbols ending in =F are futures, never spot substitutes. Two unverified metal spot candidates returned HTTP 404 and are not used as spot feeds. |
| EIA | Five U.S. weekly inventory/production/storage series and three daily U.S./Europe spot-price series | Free registered API key for current adapter | Weekly or daily, not intraday; PARTIAL | Current adapter has observation period but no reliable provider publication timestamp. Revision/vintage capture is absent; do not use revised EIA values for point-in-time backtests. |
| FRED / ALFRED | Configured macro series including rates, CPI, unemployment, GDP and PCE | Free registered API key | Series-specific; PARTIAL | ALFRED realtime_start / realtime_end vintage intervals are retained for FRED observations. Live checks require configured free key. |
| MetalCharts | Spot metals XAU/XAG/XPT/XPD/HG ingestion/storage | Free key for all except keyless XAU; 200 requests/month documented | No real-time SLA established; non-realtime; PARTIAL | Visible attribution to metalcharts.org required. No assumed 15-minute delay. METALCHARTS_API_KEY remains backend-only. |
| Goldprice.dev | Retained optional spot-metal fallback adapter | Keyless/free tier; documented rate limits and attribution | Provider documents 15-minute delay | Not active registry provider; last recorded live quotes for all five symbols were stale and therefore UNVERIFIED. |
| Gold API | Home-screen display prices for XAU/XAG/XPT/XPD/HG | Keyless current-price endpoint; no paid service | Provider updates approximately every 30 seconds; browser polls every 30 seconds; PERIODIC, not tick streaming | Same-origin backend only; reject quotes older than 90 seconds or malformed; visible Gold API attribution. Separate from MetalCharts ingestion/storage. |

### Metal instrument units
- XAU, XAG, XPT, XPD: USD per troy ounce.
- HG: USD per pound.
- All five display cards must label the instrument and unit clearly. Spot prices must not be confused with futures or local dealer prices.

### Gold API display endpoint
- Browser route: GET /api/v1/markets/metals/spot/{symbol} on the Radar origin.
- Provider adapter: https://api.gold-api.com/price/{symbol}.
- Validate exact symbol, USD currency, finite positive price, timezone-aware timestamp, not more than 60 seconds in the future and not older than 90 seconds.
- Return HTTP 503 for unavailable/stale/malformed provider responses; do not leak upstream error details.
- Browser refreshes every 30 seconds, pauses while the page is hidden, and shows provider timestamp in Asia/Aden timezone.
- Status badge is a concise accessible live region; do not make the entire five-card grid an aria-live region.
- PWA cache version must be advanced when the new widget asset is introduced.

## 5. API, persistence and behavior
- Keep provider-specific adapters independent; one provider failure must not silently disable unrelated providers.
- Keep source status separate from per-instrument age/latency metrics.
- Keep spot, futures, perpetuals, indices and derived values distinct.
- ADAPTER_REQUIRED, credentials_missing, access_denied, geo_blocked, rate_limited, stale, degraded and unavailable outcomes must remain distinguishable.
- batch runs once; periodic and continuous repeat polling at a configured interval. Continuous is a scheduler mode, not a source SLA.
- Persist source provenance and ingestion outcomes; never overwrite a provider timestamp with local receipt time.
- The home widget reads the backend API only; no provider credentials or direct provider API calls in browser code.

## 6. Security, privacy and cost
- No paid API, subscription, hosting or recurring charge introduced by this unit.
- Optional free keys are server-side only; never commit or return secrets.
- Apply provider quotas conservatively; MetalCharts free quota is documented as 200 requests/month.
- Do not collect user personal data for the public metal-price display.
- Show required attribution adjacent to the relevant public data.
- Do not imply official exchange benchmark or settlement-grade status for third-party spot feeds.

## 7. Acceptance matrix

| ID | Acceptance requirement | Evidence / result | Status |
|---|---|---|---|
| U06-01 | Configured source/instrument registry records explicit provider, identity, units and PARTIAL/adapter-required coverage | Unit 06 component and package tests; PR #9 exact head | PASS |
| U06-02 | EIA series IDs, units, cadence and categories are validated; daily prices are not inventory/production | EIA live probes 8/8 passed on recorded probe; deterministic tests | PASS (point-in-time) |
| U06-03 | FRED/ALFRED vintage intervals retained and as-of behavior tested | FRED live probes 3/3 passed; deterministic vintage-boundary/as-of tests | PASS (point-in-time) |
| U06-04 | MetalCharts spot-metal adapter validates response identity/unit/price/time and has no invented delay | Five configured probes passed on recorded probe; no fixed 15-minute delay assumed | PASS (point-in-time) |
| U06-05 | Goldprice.dev stale fallback remains rejected and is not silently active | Five symbols stale in last recorded probe; stale guard rejects them | PASS as safe fallback behavior; provider freshness UNVERIFIED |
| U06-06 | Gold API backend endpoint validates five symbols and returns safe errors for stale/malformed data | Backend adapter/API deterministic tests on PR #12 | PASS |
| U06-07 | Home view displays all five metal cards with correct units, timestamp, attribution and unavailable states | Frontend contract checks and actual Chromium Playwright smoke test | PASS |
| U06-08 | Refresh is periodic, pauses while hidden, handles unexpected errors, and avoids excessive screen-reader announcements | Chromium smoke test; 30-second polling; scoped status live region | PASS |
| U06-09 | No paid provider/key in frontend; same-origin API; PWA cache updated | Source review and frontend/browser checks | PASS |
| U06-10 | Unit 06 changes preserve existing backend behavior | Full backend regression on exact PR #9 and PR #12 heads; Unit 04 regression on PR #12 head | PASS |
| U06-11 | Main Pages workflow for merged PR #12 completes successfully on merge commit | Run 51904105384 on 7d89e9e... completed success | PASS |
| U06-12 | EIA vintage/revision history available for point-in-time backtesting | Not implemented; explicit unknown revision state | BLOCKED / OUT OF SCOPE |
| U06-13 | All planned asset classes and source families have global/complete coverage | Not claimed; current coverage is PARTIAL and adapters remain required for missing families | NOT CLAIMED |

## 8. Verification record

### PR #9 — source ingestion and registry
- PR: https://github.com/bsamrashed2024-a11y/radar/pull/9
- Branch: feature/unit06-energy-prices
- Exact tested head: 39c906ac3e4c5ba7b473ccc109e8710f1e6f31b7
- Merge commit: 4b2812a98c0f170a3b51113bcef9225f9a476040
- Merged: 2026-12-26T04:54:14Z.
- Unit 06 component: 110 passed.
- Package: 110 passed, 27 skipped.
- Full regression: 450 passed, 27 skipped.
- Optional live: 20 passed, 7 skipped.
- Integration and Unit 04 PR checks: success.
- EIA 8/8, FRED 3/3, MetalCharts 5 configured probes passed at probe time; Yahoo 4 passed and 2 unverified metal-spot candidates HTTP 404 were skipped; Goldprice.dev five stale symbols correctly remained UNVERIFIED.
- Workflow evidence: https://github.com/bsamrashed2024-a11y/radar/actions/runs/51899003708

### PR #12 — home-screen spot-metal display
- PR: https://github.com/bsamrashed2024-a11y/radar/pull/12
- Branch: feature/unit06-metals-live-prices
- Exact tested head: 42abe7aec9046985f2006384f8bf27bc698a9378
- Merge commit / main snapshot at close: 7d89e9ea920da195dad0663a4a5b6b7e09482bed
- Merged: 2026-12-26T05:38:48Z.
- Unit 06 workflow run 51903785478: component, Gold API live smoke, frontend/browser validation, integration, package and full regression jobs all succeeded; optional-live job skipped because it was not enabled for this event.
- Gold API live smoke checked all five public symbols and passed at probe time.
- Actual Chromium Playwright smoke test passed, including all five cards, accessibility/live-region scope and no uncaught page errors.
- Unit 04 workflow run 51903785494: backend regression and live REST/WebSocket connectivity jobs succeeded.
- Artifacts: unit06-component-report (17894677527), unit06-integration-report (17893804015), unit06-package-report (17895195760), unit06-full-regression-report (17894797507), unit04-backend-test-report (17893948775), unit05-real-connectivity-evidence (17894797266).
- Main Pages deployment workflow run 51904105384 on merge commit 7d89e9e...: completed success.

## 9. Completion decision and residual limitations

**Implementation and verification for the recovered Unit 06 scope: COMPLETE.** Both source-ingestion work (PR #9) and home-screen metals presentation (PR #12) are merged and their exact tested heads passed the recorded checks. The main Pages workflow also succeeded on the merge commit.

This completion does not mean all Radar market data is globally complete or all providers are permanently live. Coverage remains PARTIAL; Goldprice.dev fallback freshness is UNVERIFIED; EIA vintage/revision capture is absent; provider probes are point-in-time; and no tick-by-tick stream is claimed. Future analysis, scoring and forecasts belong to their own units.

The historical archive is not exhaustive: exact historical unit catalogue and some detailed catalogs/requirements remain under reconciliation in REQUIREMENTS-TRACEABILITY.md. That archive limitation does not invalidate the bounded Unit 06 implementation recorded here.

## 10. Change control
Any new source, symbol, cadence, provider, API field, storage contract, attribution rule or UI behavior must be additive, tested and documented. Do not remove existing source adapters or replace one provider with another without an approved decision and compatibility evidence.


## 11. Deployment architecture correction — production display remains BLOCKED

A final review of the actual deployment workflow found an important gap that supersedes any interpretation of U06-11 as proof that the public price cards work on the deployed GitHub Pages site:

- The repository workflow .github/workflows/static.yml uploads only ./frontend to GitHub Pages. GitHub Pages serves static files; it does not run the Python/FastAPI application.
- The price widget uses an absolute same-origin API path, /api/v1/markets/metals/spot/{symbol}. That route exists only in backend/radar/api.py and is served by FastAPI. It is not created by the static Pages workflow.
- Therefore the successful Pages workflow run 51904105384 proves that the static frontend artifact was published on main SHA 7d89e9e..., but it does NOT prove that the price-card API exists at the deployed Pages origin. The cards will not receive prices from that static deployment unless a compatible backend/API origin is provisioned and the frontend routing is configured for it.
- The Chromium Playwright test passed against the FastAPI-served app in CI. It proves browser behavior in that test environment, not production GitHub Pages + API integration.

### Corrected status
- Source ingestion implementation and provider evidence: COMPLETE for the configured, partial scope.
- FastAPI endpoint and PWA integration: IMPLEMENTED + TESTED when the app is run through FastAPI (run command: uvicorn main:app --app-dir backend).
- GitHub Pages static frontend publication: WORKFLOW SUCCESS.
- Public deployed price-card end-to-end availability: BLOCKED / NOT VERIFIED because the deployed static origin has no FastAPI backend route.
- Overall Unit 06 public-release acceptance: BLOCKED until a no-cost backend hosting/routing decision is approved and deployed, then a real browser smoke test is run against the deployed URL.

### Required closure action
Choose and approve a free backend deployment/routing architecture compatible with FREE-FIRST. Do not silently add a paid host, expose a provider key, change the frontend to an unverified direct-provider call, or claim that GitHub Pages runs FastAPI. After approval: deploy the FastAPI API on the selected free service, configure the frontend API origin safely, add a health/API deployment check to CI, run live five-symbol validation and a browser test against the actual public deployment, then append exact evidence here and in the ledger.

This correction is authoritative over the earlier broad wording in section 9 and U06-11: implementation is complete locally/CI, but Unit 06 is not fully closed for public production display yet.
