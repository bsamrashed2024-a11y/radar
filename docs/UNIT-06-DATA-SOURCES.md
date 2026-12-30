# Unit 06 — External data-source limits and attribution

This document describes the implemented source mappings and their current evidence limits. A registry entry or passing deterministic test proves configuration and software behavior; it does not prove that a provider is reachable or that its latest observations have been verified live.

## Goldprice.dev retained fallback adapter

- Endpoint: `GET https://api.goldprice.dev/v1/prices?symbol={BASE}-USD-SPOT`.
- The adapter supports XAU, XAG, XPT, XPD and HG, but it is **not the active registry provider** for the configured spot instruments; the registry currently routes those instruments to MetalCharts.
- The provider documents 15-minute delayed, non-streaming quotes. This delay applies to Goldprice.dev only and must not be copied to MetalCharts metadata.
- Documented keyless limits: 10 requests/minute and 100 requests/hour per IP. A free key provides 5,000 requests/month and 10 requests/minute.
- Public display on the free plan requires a visible link to `https://goldprice.dev` near the displayed prices.
- The adapter marks quotes non-realtime, retains provider and received timestamps separately, and rejects stale data using its 30-minute timestamp-age guard.
- This optional third-party source is not an exchange, official benchmark, guaranteed-uptime feed or settlement-grade reference.
- Live provider reachability remains UNVERIFIED: the latest live probe returned stale quotes for all five symbols. It remains a separately reviewed fallback only.

Provider documentation:
- https://goldprice.dev/docs/endpoints/prices
- https://goldprice.dev/free-plan-limits

## EIA energy series

The EIA adapter uses explicit allowlisted series IDs through the official API v2 `/seriesid/{id}` compatibility route. The API requires a free registered EIA key. EIA also publishes bulk downloads that can be accessed without an API key; the current adapter's API path does not silently substitute those downloads.

### Weekly U.S. inventory, production and storage

| Instrument | EIA series | Unit | Frequency |
|---|---|---|---|
| U.S. commercial crude oil inventories | `PET.WCESTUS1.W` | thousand barrels | weekly |
| U.S. gasoline stocks | `PET.WGTSTUS1.W` | thousand barrels | weekly |
| U.S. distillate fuel oil stocks | `PET.WDISTUS1.W` | thousand barrels | weekly |
| U.S. crude field production | `PET.WCRFPUS2.W` | thousand barrels/day | weekly |
| Lower 48 working natural-gas storage | `NG.NW2_EPG0_SWO_R48_BCF.W` | billion cubic feet | weekly |

These are U.S.-centric series, not global energy coverage. Their expected observation cadence is seven days and registry coverage is PARTIAL.

### Daily U.S. and Europe spot prices

These are daily observations, not intraday quotes.

| Instrument | EIA series | Unit | Frequency |
|---|---|---|---|
| WTI Cushing spot price | `PET.RWTC.D` | USD/barrel | daily |
| Europe Brent spot price | `PET.RBRTE.D` | USD/barrel | daily |
| Henry Hub natural-gas spot price | `NG.RNGWHHD.D` | USD/MMBtu | daily |

These are configured as `spot` / `price` instruments with an expected daily cadence of 86,400 seconds and PARTIAL coverage. The engine stores them in the macro-data category `other`; they must not be classified as inventory or production. The EIA adapter validates each configured series' provider unit against its series-specific allowlist and rejects malformed observation-period dates before persistence. Live probes observed EIA v2 compact unit codes: `MBBL` (thousand barrels), `MBBL/D` (thousand barrels/day), `BCF` (billion cubic feet), `$/BBL` (USD/barrel), and `$/MMBTU` (USD/MMBtu). These exact codes are accepted only for the matching series families and normalized to the registry's canonical unit labels; unexpected units remain rejected.

Additional regions, refined products, LNG flows, electricity, coal and renewable generation are outside the currently mapped EIA coverage and require separately validated series IDs, units, frequencies and source timestamps.

Official references:
- EIA API v2 documentation: https://www.eia.gov/opendata/documentation.php
- EIA API registration and bulk downloads: https://www.eia.gov/developer/
- U.S. commercial crude inventories: https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=W&n=PET&s=WCESTUS1
- Gasoline stocks: https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=W&n=PET&s=WGTSTUS1
- Distillate stocks: https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=W&n=PET&s=WDISTUS1
- Crude production: https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=W&n=PET&s=WCRFPUS2
- Natural-gas storage dashboard: https://www.eia.gov/opendata/browser/natural-gas/stor/wkly
- Petroleum spot-price dashboard: https://www.eia.gov/opendata/petroleum_dashboard.php
- Henry Hub spot-price series: https://www.eia.gov/opendata/v1/embed.php?series_id=NG.RNGWHHD.D&type=chart

Live EIA reachability remains UNVERIFIED until the optional live probe passes with a valid free `EIA_API_KEY` secret. The EIA adapter currently receives the observation period but not a provider publication timestamp; source-health age therefore uses the period date at UTC midnight as an observation-period age proxy, not as proof of feed publication freshness or ingestion delay.

## FRED / ALFRED macro series

- FRED observations require a registered API key; the configured adapter remains unavailable for authenticated live checks until a free `FRED_API_KEY` secret is provided.
- Configured examples include Treasury yields, CPI, unemployment, GDP and PCE price-index series.
- Deterministic tests validate adapter behavior, not provider reachability or current observation freshness.
- The FRED adapter requests ALFRED vintage dates, expands vintage observations, and the repository stores `realtime_start` / `realtime_end` intervals. The deterministic suite includes vintage-boundary, revision and as-of retrieval tests. Live FRED/ALFRED behavior still requires the optional authenticated provider checks.
- EIA observations in this adapter do not include ALFRED-style vintage intervals. The repository therefore stores their revision state as unknown (`NULL`) unless the provider explicitly supplies it. Do not claim point-in-time EIA revision history or use revised EIA values in historical backtests without a separate source of vintage evidence.

## Verified run record — 2026-12-25

The dedicated-branch push run on commit `c664611db2e9498a8bd78d9260dc67b979fcdcdf` completed successfully:

- GitHub Actions run: `51860572953` (all five jobs succeeded).
- Deterministic Unit 06 component suite: 105 passed.
- Package acceptance suite: 105 passed, 22 skipped (optional live checks intentionally disabled in this suite).
- Full backend regression: 445 passed, 22 skipped.
- Explicit live provider probe: 15 passed, 7 skipped.
- Live EIA checks: all eight configured series passed, including the five weekly inventory/production/storage series and three daily spot-price series. The observed compact unit codes are now accepted only by their matching series routes.
- Live FRED checks: all three configured probe series passed.
- Live Yahoo checks: four configured chart/futures probes passed. Two Yahoo metal-spot candidates returned HTTP 404 and were skipped; they are not used as substitutes for the separate spot feed.
- Goldprice.dev: all five spot symbols returned stale provider data and were skipped as UNVERIFIED. The adapter continues rejecting stale data; its five instruments remain PARTIAL and must not be represented as fresh or live.

This run validates the EIA, FRED and Yahoo probes at the recorded time. It does not validate Goldprice.dev freshness, global coverage, or continuous streaming. Re-run live checks when the Goldprice.dev provider begins returning fresh quotes.

## Status and interpretation rules

- `PARTIAL` means a source or instrument is configured with limited coverage; it does not mean its live feed has been verified.
- Missing credentials, skipped optional live tests, unavailable providers or unverified timestamps must remain UNVERIFIED / PARTIAL. They must never be presented as PASS or LIVE.
- A successful deterministic test run proves only the tested software behavior under its test conditions.
- Yahoo symbols ending in `=F` are futures contracts, not spot prices. Do not substitute futures for spot instruments.
- Unit 06 is ingestion, source provenance and storage. It does not establish trading signals, forecasts, probabilities or investment recommendations.


## MetalCharts free-tier fallback for spot metals

- Added as the preferred spot-metal provider after Goldprice.dev returned stale quotes in the recorded live verification.
- Endpoint: `GET https://api.metalcharts.org/v1/prices`; one response contains keyed spot quotes under `data.XAU`, `data.XAG`, `data.XPT`, `data.XPD`, and `data.HG` where available.
- A free account key is required for all metals except keyless XAU at `GET /v1/gold`. No paid plan is required or configured. The adapter reads `METALCHARTS_API_KEY` only from the backend environment and never exposes it to the frontend.
- Free-tier allowance documented by provider: 200 requests/month. Plan quota must be observed; no high-frequency polling or continuous/live claim is made.
- Free-tier public display requires visible attribution to https://metalcharts.org near displayed prices.
- The adapter validates exact symbol, USD currency, provider-declared unit, positive finite price, timestamp timezone, stale flag and maximum five-day timestamp age. It records quotes as non-realtime. No fixed provider delay is asserted because the documented contract does not establish a 15-minute delay or real-time SLA.
- Spot and futures remain separate. MetalCharts is a third-party provider, not an official exchange benchmark or settlement-grade reference.
- If `METALCHARTS_API_KEY` is absent, XAU may use the keyless endpoint; XAG/XPT/XPD/HG remain unavailable and must be reported as credentials missing, never fabricated. Goldprice.dev adapter and stale-data guard remain in the codebase for a separately reviewed fallback path; the current registry routes configured spot instruments to MetalCharts.
- Live validation requires a free MetalCharts key in GitHub Actions secret `METALCHARTS_API_KEY`; absence causes explicit skips for non-gold symbols, not a pass.

Provider references:
- https://metalcharts.org/metals-api/docs (API response contract, free-tier quota and attribution)
- https://api.metalcharts.org/v1/gold (keyless gold endpoint)


## Gold API price-card display adapter — separate UI source

- The home-screen cards for XAU, XAG, XPT, XPD and HG use Gold API as a separate display source. These quotes are not attributed to MetalCharts and do not replace the Unit 06 MetalCharts ingestion adapter or its stored observations.
- Browser code calls only the same-origin Radar endpoint `GET /api/v1/markets/metals/spot/{symbol}`. The FastAPI entry point is `backend/main.py` (run from the repository root with `uvicorn main:app --app-dir backend`). The same FastAPI app also serves the PWA from `frontend/`, so local/self-hosted use has one origin and needs no separate CORS or reverse-proxy configuration. A production reverse proxy may sit in front of this single app; do not point the browser directly at the provider.
- The backend fetches `https://api.gold-api.com/price/{symbol}`, normalizes the quote, and validates symbol, USD currency, positive finite price, timezone-aware provider timestamp and freshness. Quotes older than 90 seconds or malformed responses are rejected with HTTP 503; provider errors are not leaked to the browser.
- The provider documents approximately 30-second source updates, but Radar does not promise a 30-second display cadence. The PWA refreshes its cards every five minutes. It first tries the same-origin backend (rejecting quotes older than 90 seconds), then falls back per symbol to `frontend/data/metals.json`, a GitHub Pages snapshot generated by a scheduled GitHub Actions workflow every five minutes. GitHub may delay or skip scheduled runs, so the frontend rejects snapshots older than 15 minutes and rejects individual source quotes older than 15 minutes; stale or unavailable values remain hidden. The UI labels fallback values as scheduled snapshots, shows source timestamps in Asia/Aden time, and keeps the Gold API attribution. This is periodic data, not tick-by-tick streaming.
- Gold API is keyless for current-price endpoints; no secret or paid API is required. The browser never receives provider credentials. The five symbols are requested concurrently, remaining below the documented six-request-per-second rate limit under a single refresh.
- Gold API display data is a presentation feed. It is not silently merged into the MetalCharts/EIA/FRED/Yahoo ingestion records, is not an official exchange benchmark, and must not be substituted for futures or local dealer prices.
- Deterministic tests cover symbol/currency/price/timestamp validation, stale rejection and HTTP response behavior. Static CI alone does not prove provider reachability or quote accuracy.
- The browser schedules a freshness-boundary refresh for every rendered quote and hides/replaces it when its provider timestamp exceeds the applicable 90-second API or six-minute snapshot limit; it does not leave an expired card visible until the next five-minute polling interval. The Unit 06 Playwright gate advances the browser clock to verify the 90-second API expiry behavior.


## M-01 — independent external-market provenance gate

- `backend/radar/quality/external_origin.py` defines `ExternalDataGate` and a separate `ExternalOrigin` classification for Unit 06 external-market observations. It does not change, wrap, weaken, or bypass the crypto `DataGate` in `quality/origin.py`.
- Before any future API/UI binding of `external_quotes`, the read boundary must call `ExternalDataGate.validate_quote` and reject the record unless origin is explicitly `LIVE`, the instrument is active and enabled, the source-to-instrument mapping exists, and `market_source_status` is `ok` with a fresh timezone-aware `checked_at`.
- The gate requires timezone-aware provider and receive timestamps, rejects material future-clock skew, requires an explicit positive `max_age_seconds` policy, rejects stale observations, and validates finite positive price, optional bid/ask ordering, and optional reliability in the inclusive range 0–1.
- Missing reliability remains unknown (`None`); it is not silently converted to a score. A configured instrument with no provider-specific freshness limit is not displayable through this gate.
- This PR adds the contract and focused deterministic tests only. It does not bind `external_quotes` to the frontend, alter exchange crypto ingestion, or claim that a provider is live merely because a unit test passes. The caller must classify the result from the actual adapter outcome and supply the provider-specific freshness limit.


## CI evidence classification and skipped live checks — 2026-12-26

- The A0a Governance Gate run `51993410792` reported 27 skipped tests in its recorded regression output. Those skips are optional provider/live checks that were not executed under that run's configuration; **a skipped test is not a pass and provides no provider-reachability evidence**. The count is specific to that run and must not be treated as a permanent test count.
- The Unit 06 browser smoke test deliberately intercepts the same-origin metals API with HTTP 503 and serves a deterministic snapshot fixture. This is a `TEST_FIXTURE` exercise of fallback rendering only; it is not an external request and cannot establish LIVE status.
- The independent `gold-api-live-proof` job performs a real point-in-time probe of all five configured symbols. Its failure is not converted to success. A successful result proves only that the five responses passed validation at that probe time; it does not prove continuous availability, streaming, or future scheduled-run success.
- The separate `optional-live` pytest job remains opt-in and may be skipped. Its skipped state must be reported as SKIPPED / UNVERIFIED, never PASS.
- CI summaries and evidence ledgers must preserve these distinctions: deterministic tests, fixture/mock tests, point-in-time external probes, and optional integration/live tests are separate evidence classes.


## M-01 production read-boundary integration — PR #20 merged; CI complete (2026-12-26)

- SQLite migration `006_external_quote_origin.sql` adds explicit `external_quotes.origin`. Existing rows default to `ADAPTER_REQUIRED`; historical rows are never retroactively labelled LIVE.
- Successful validated MetalCharts, Goldprice.dev and Yahoo adapter responses carry an explicit `LIVE` provider-origin classification. The collector persists only the adapter-supplied classification; absent classification defaults to `ADAPTER_REQUIRED`.
- `GET /api/v1/markets/external/quotes/{instrument_id}` reads the newest stored quote and calls `ExternalDataGate.validate_quote` before returning it. Non-LIVE origin, stale quote/source health, inactive or disabled instrument, missing mapping, invalid timestamps or invalid price fail closed with HTTP 503. Missing records return HTTP 404.
- Explicit maximum ages come from existing adapter contracts: MetalCharts five-day maximum source age and Goldprice.dev 30-minute maximum computed age. Sources without an explicit supported freshness policy are not exposed by this endpoint.
- **Yahoo is currently fail-closed at this read boundary:** although the Yahoo adapter may preserve provider-origin `LIVE` provenance, `yahoo_finance` has no configured `_EXTERNAL_QUOTE_MAX_AGE_SECONDS` entry. The endpoint therefore rejects it with `external_freshness_limit_missing` (HTTP 503). Do not describe Yahoo quotes as served until an explicit, reviewed freshness contract and tests are added.
- `LIVE` describes provider-origin provenance only. It does not mean real-time/tick streaming, guaranteed availability, or continuous freshness beyond the checked timestamp.
- The change does not modify `backend/radar/quality/origin.py` or the crypto `DataGate`. Integration tests cover accepted LIVE data and rejection of MOCK, TEST_FIXTURE, ADAPTER_REQUIRED, stale and unmapped rows.


## Gold API display-only feed — provenance and persistence boundary

- The Gold API adapter backs only the dedicated read-only `/api/v1/markets/metals/spot/{symbol}` presentation endpoint.
- It is intentionally not a `MarketEngine` ingestion adapter and does not write to `external_quotes`, `external_ohlcv`, or `data_quality`. This is a deliberate presentation-versus-ingestion boundary, not missing provenance.
- The response exposes `updatedAt` and `source_ts` as the provider timestamp, `received_at` as the local UTC receive timestamp, and `fetch_latency_ms` separately. These fields describe the API response only; they are not persisted observations.
- A regression test verifies that a `gold_api` registry item cannot be collected by `MarketEngine` and creates no external quote or OHLCV row.
- The scheduled static snapshot is a separate presentation fallback. Its generated envelope and each source quote must both remain within the six-minute freshness ceiling. A failed snapshot build stops before Pages artifact upload/deployment, leaving the previously deployed site unchanged; the browser then hides a previously deployed quote once it exceeds the six-minute limit. A cached old snapshot would not bypass this freshness gate and is not used to extend quote availability.
