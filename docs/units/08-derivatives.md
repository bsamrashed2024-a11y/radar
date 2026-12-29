# Unit 08 — Derivatives and Independent Leverage Engine
**Batch:** B01 (implemented together with Unit 07)  
**Specification baseline:** `main @ d56a69c09da86458c6a949228a31956fb8b334d7`  
**Status:** `IMPLEMENTATION IN PROGRESS — LIMITED-SCOPE CANDIDATE — NOT ACCEPTED / NO-GO`  
**Governance:** `BASELINE-MASTER-LOCKED + ADDITIVE ONLY`

## 1. Purpose

Collect and normalize derivatives-market observations for perpetual swaps and dated futures, preserve venue-specific contract semantics, and calculate clearly labeled leverage/risk measures from verified inputs. Unit 08 is independent of spot-market calculations. It does not execute orders, recommend leverage, or provide financial advice.

## 2. Explicit scope

### In scope
- Derivatives market discovery and identity for perpetual swaps and dated futures.
- Funding rate and next funding timestamp.
- Open interest with explicit raw unit and contract multiplier.
- Long/short ratios with explicit population, denominator and sampling interval.
- Liquidation events with side, amount unit, price and provider event identity.
- Derivatives REST/WS capability evidence per venue and feature.
- A separate leverage calculation engine that labels calculated vs venue-reported values.
- Provenance, freshness, access/geo status, deduplication and read-only API/AI context.
- Deterministic, integration, negative and optional-live tests.

### Out of scope
- Spot order-book depth or liquidity metrics (Unit 07).
- Trading, margin changes, position opening/closing or account/private API access.
- Assuming leverage is available from public endpoints or from a symbol alone.
- Combining contract counts from unlike contract specifications without conversion.
- Numeric risk probability or liquidation prediction without separately validated models.

## 3. Confirmed current implementation at baseline

- Existing SQLite tables: `funding_rates(market_id, ts_utc, rate, next_funding_ts)`, `open_interest(market_id, ts_utc, oi_contracts, oi_usd)`, `liquidations(id, market_id, ts_utc, side, amount_usd, price)`, and `long_short(market_id, ts_utc, long_pct, short_pct, ratio)`.
- These tables do not currently encode complete per-observation source identity, origin, receive time, freshness, settlement interval, contract multiplier, OI unit semantics, long/short population or provider liquidation event ID.
- `markets` already has `market_type`, `contract_type`, `settle_coin_id`, `expiry_utc`, `is_linear` and `is_inverse`; these fields must be used and validated, not bypassed.
- `BaseConnector.fetch_derivatives` exists as an interface. At the audit baseline, adapter implementations do not provide a usable derivatives payload; re-test each venue and feature independently before assigning capability.
- `CapabilityMatrix` includes `futures_ohlcv`, `funding_rate`, `open_interest`, `liquidations`, `long_short_ratio`, `ws_derivatives`; missing values default to `UNTESTED`. Coinbase may be explicitly `UNSUPPORTED` for some derivatives capabilities; verify current adapter declarations at implementation time.
- Existing WS adapter layer is ticker-focused, not evidence of derivatives streams.
- `ConnectorWriter` currently writes funding/OI/liquidations/long-short through crypto `DataGate` and `validate_state`, but does not by itself prove correct units, contract identity, freshness or source event deduplication.
- The existing crypto `DataGate` must remain intact. Unit 06 `ExternalDataGate` is not applicable.

## 4. Market and contract identity

A derivatives observation must resolve to one exact `markets.id` and include:
- venue/exchange ID;
- canonical symbol and venue-native symbol;
- base asset, quote asset and settlement asset;
- `market_type` distinguishing spot, swap/perpetual and dated futures;
- `contract_type`, linear/inverse flag, expiry where relevant;
- contract size/multiplier, multiplier denomination and quantity unit;
- margin/settlement asset where publicly available;
- active/listing status and mapping version.

Rules:
1. Reject spot market rows from every Unit 08 calculation.
2. Do not map a perpetual swap to dated futures or vice versa.
3. Do not assume similarly named contracts across venues are economically identical.
4. Missing/ambiguous contract metadata means `ADAPTER_REQUIRED` or `UNVERIFIED`, not guessed conversion.
5. Record contract metadata as observed with source and timestamp; contract specs can change.

## 5. Metric contracts

### 5.1 Funding
Required fields: raw rate, normalized rate, source timestamp, received timestamp, next funding timestamp, documented settlement interval, rate convention (per interval vs annualized), market ID and source. Do not annualize unless interval and compounding convention are known. Validate finite values and venue-specific allowed range; range thresholds are owner decisions. A missing next-funding timestamp or interval must be exposed as incomplete, not fabricated.

### 5.2 Open interest
Required fields: raw provider value, unit kind (contracts/base quantity/quote notional), contract multiplier and denomination where applicable, normalized base quantity and/or quote notional only when conversion inputs are known, source/receive times and source ID. Keep raw and derived values separate. `oi_contracts` cannot be compared across venues without contract specs. `oi_usd` must identify price source, conversion time and currency; do not calculate it using an unrelated or stale ticker.

### 5.3 Liquidations
Required fields: provider event ID (or deterministic deduplication key), venue, market ID, event timestamp, received timestamp, side (long/short as defined by venue), raw amount and unit, price, settlement/quote asset, source ID and payload version. Do not assume all public APIs expose complete liquidation events. Missing event identity requires documented deduplication semantics; never silently count duplicate reconnect deliveries twice.

### 5.4 Long/short ratio
Required fields: raw long/short values, normalized percentages and ratio, population type (accounts, positions, top traders, global accounts, etc.), sample/window interval, venue endpoint/contract, timestamp and source. Do not combine different populations into one cross-venue ratio. Validate percentage totals and ratio arithmetic within a documented tolerance. Missing population metadata makes cross-source comparison unavailable.

## 6. Leverage engine — separate and transparent

The engine has two distinct data families:
- **Venue-reported leverage:** a value explicitly returned by a provider for a clearly identified public metric or account context. Record it as reported, with provider field semantics. Do not imply private account leverage is public.
- **Radar-calculated leverage/exposure:** a derived quantity computed only from explicitly supplied inputs and a versioned formula. Record input IDs, units, price reference, contract multiplier, linear/inverse model, settlement currency and calculation version.

The engine must never silently substitute reported leverage for calculated leverage or vice versa. It must reject missing/ambiguous inputs, non-positive equity/margin denominator, invalid contract multiplier, mixed settlement currencies, stale prices and incompatible contract types. The formula and output name must distinguish notional exposure, leverage ratio, margin ratio and liquidation-price estimate; these are not interchangeable.

No generic formula/threshold is locked in this specification because the supported contract types and owner intent must be agreed first. Formula choices, margin assumptions, maintenance-margin tiers, fees and liquidation mechanics are `OWNER_DECISION_REQUIRED`. Until approved, the engine may implement pure unit conversions and validated exposure calculations only; no liquidation price or risk probability.

## 7. Provenance, freshness and data-state policy

- Every observation retains source ID, origin, data state, source timestamp, received timestamp, retrieval latency, capability result, endpoint/contract type and raw-vs-normalized value.
- Existing crypto `DataGate` and `validate_state` are mandatory and must not be weakened. Add Unit 08 validation for market type, contract metadata, timestamp/freshness, unit conversion, event identity and data consistency.
- `ExternalDataGate` remains limited to external-market quote reads and is not used for crypto derivatives.
- Freshness is keyed by venue × market type × metric × transport. Funding cadence differs from liquidation event streams and OI snapshots. No universal max-age value is assumed.
- Each metric requires owner-approved max age and timestamp semantics. Until approved, it is not eligible for a fresh/LIVE display.
- HTTP 403 => `ACCESS_DENIED`; HTTP 451 => `GEO_BLOCKED`; 404/unsupported endpoint => feature-specific `UNSUPPORTED` only after independent confirmation; transient errors => `ERROR` with bounded retry. Never bypass geo restrictions.
- Origin, data state, source capability, freshness and completeness are separate fields. A provider status of `ok` does not prove a particular metric is supported or fresh.

## 8. Storage and migration requirements

- Reuse existing crypto derivatives tables; do not create `external_*` derivatives tables.
- Never edit migrations 001–006. Confirm latest migration on the implementation branch; proposed B01 additions begin at 007 only if still next.
- One additive migration may cover Unit 07 and Unit 08 as they are one batch, but the schema design must be reviewed and approved before SQL is written.
- Candidate semantic metadata: `source_id`, `origin`, `data_state`, `source_ts`, `received_at`, retrieval latency, raw unit, normalized unit, contract multiplier/denomination, settlement interval, population/window metadata, provider event ID, and formula/normalizer version. Exact names, nullability, indexes, uniqueness and backfill policy are `OWNER_DECISION_REQUIRED` until ADR.
- Do not backfill legacy rows with invented provenance or units. Existing rows with absent metadata remain legacy/unverified.
- Upgrade tests must cover fresh DB, upgrade from 006, existing data preservation, uniqueness/deduplication and rollback/forward-fix behavior.

## 9. API and AI read contract

Every read response must identify:
- venue, market ID, market type and contract type;
- source and capability state;
- raw and normalized metric value with explicit unit;
- source and received timestamps, age and freshness policy;
- funding interval/next funding time, OI unit/multiplier, liquidation side/event ID, or long/short population/window as relevant;
- whether a value is provider-reported or Radar-calculated;
- formula and contract-metadata versions;
- limitations, missing inputs and error state.

Radar AI tools are read-only. They may explain the difference between spot and derivatives, funding and OI, and reported vs calculated leverage. They must cite evidence and timestamps, never fill missing fields with assumptions, and never execute trades or change positions/settings.

## 10. Required tests and acceptance criteria

### Deterministic unit tests
- Spot market rejected from all derivatives paths.
- Perpetual vs dated future mapping and expiry validation.
- Linear vs inverse contract conversion; missing/incorrect multiplier.
- Funding rate unit/interval, next funding timestamp missing/naive/future/stale.
- OI contracts vs base quantity vs quote notional; currency and price-source mismatch.
- Liquidation side mapping, duplicate event/reconnect replay, missing event ID and invalid amount.
- Long/short percentages, ratio consistency, population mismatch and time-window mismatch.
- Missing capability returns unavailable/ADAPTER_REQUIRED, never empty-but-valid fabricated data.
- 403/451/404/transient error classification and bounded retry.
- Leverage calculations: missing inputs, zero/negative denominator, stale price, mixed currency, wrong contract model, overflow/non-finite values.
- Reported leverage remains distinct from calculated exposure/leverage.
- Existing DataGate/state failures remain enforced; ExternalDataGate is not called.

### Integration tests
- SQLite migration upgrade from 006 and fresh install; old rows preserved and unverified.
- Adapter → contract normalizer → writer → repository → API read for each implemented metric.
- Correct market identity and no spot/futures cross-contamination.
- Liquidation deduplication across reconnect/replay.
- Source timestamp, receive timestamp, unit and contract metadata survive persistence/restart.
- AI context exposes raw/normalized values and limitations read-only.
- Regression of existing connector writer and DataGate behavior.

### Optional live tests
- Independently probe at least one venue + one metric before claiming any Unit 08 live capability. A single funding endpoint does not prove OI, liquidations, long/short or derivatives WS.
- For each live claim, capture exact venue, market/contract, endpoint, timestamp, receive time, latency, unit semantics, status and result.
- Missing credentials, network failures, 403/451, rate limits or skipped tests are not PASS. No geo bypass.

### Acceptance record
Append exact tested SHA, commands, pass/fail/skip counts, CI run IDs/links, artifacts, supported capability matrix, market/contract types tested, data tier, migration evidence, owner decisions, known limitations and reviewer approval. Separate deterministic/integration/live results.

**Unit 08 remains NO-GO until mandatory contracts/tests pass. Any unverified feature remains UNTESTED/ADAPTER_REQUIRED. A narrow, evidence-backed partial implementation may be accepted only if explicitly scoped and never represented as full derivatives coverage.**

## 11. Owner decisions required before implementation

| ID | Decision | Safe behavior until decided |
|---|---|---|
| U08-OD-01 | Freshness limits by venue × metric × transport | Do not display as fresh. |
| U08-OD-02 | Contract multiplier/unit source of truth and refresh cadence | Do not convert contract count. |
| U08-OD-03 | Funding rate convention and annualization policy | Show raw rate only. |
| U08-OD-04 | OI normalized quote currency and permitted price source | Keep raw OI; no USD conversion. |
| U08-OD-05 | Long/short population(s) eligible for comparison | Do not aggregate unlike populations. |
| U08-OD-06 | Liquidation event dedupe key and retention | No aggregate total from ambiguous events. |
| U08-OD-07 | Leverage formulas, margin assumptions and maintenance tiers | No liquidation price or risk probability. |
| U08-OD-08 | Exact migration columns, constraints and indexes | No SQL until ADR. |
| U08-OD-09 | Minimum live observation window for any continuity claim | No CONTINUOUS claim. |

## 12. Implementation sequence (B01)

1. Re-audit each venue's derivatives capabilities and provider docs; record endpoint/metric separately.
2. Resolve contract identity and unit metadata design; approve migration ADR.
3. Implement one proven public metric/venue at a time behind the stable connector interface.
4. Normalize raw values while preserving provider-specific semantics.
5. Implement storage, dedupe and API read contract.
6. Implement pure leverage/exposure calculations only after formula decisions.
7. Add unit, negative, integration and regression tests.
8. Add optional live probes for each claimed metric.
9. Update acceptance matrix and append-only execution ledger; stop for review and explicit merge approval.


## 13. Approved semantics and evidence amendments (normative)

### 13.1 Funding, population and liquidation semantics
- Persist settled/realized funding observations separately from predicted/indicative funding: `funding_rate_settled` and `funding_rate_predicted` are not interchangeable. Include `funding_interval_seconds` (e.g. 8h/4h/1h or provider-declared dynamic interval), next settlement time, source timestamp and provenance. Unknown interval remains unknown; never assume a universal interval.
- Every long/short metric must declare its population definition (accounts, positions, top traders, or another explicit provider-defined cohort), scope, sampling window and source. Unknown or incompatible population => unavailable/not comparable, not a generic long/short ratio.
- Liquidation records define side as long/short, original quantity unit (contracts/base/quote), normalized USD amount only when the conversion price and formula are explicit, and provider `source_event_id` where available. Idempotency/dedup policy and conflict behavior must be explicit; no silent replacement or double counting.

### 13.2 Contract identity and leverage provenance
- Linear/inverse contract normalization requires documented `contract_size`, `contract_multiplier`, settlement currency, base/quote currency, contract type and the exact provider unit convention. Missing required contract metadata blocks conversion and aggregation.
- Leverage has three explicit states: `VENUE_REPORTED / COMPUTED / UNAVAILABLE`. Include `as_of`, input source(s), margin/position assumptions and `formula_id/version`. Computed leverage must never be labelled official/venue-reported. If required inputs are absent or stale, return `UNAVAILABLE`; do not infer a value.
- Keep venue-reported leverage, calculated effective leverage and any account-level user setting distinct; do not imply account-specific leverage from public market data.

### 13.3 Comparability and aggregation
- Every comparable derivative metric carries a `comparability_key` containing at minimum contract type, settlement currency, contract multiplier/size, funding interval where relevant, population/metric definition, measurement unit and time window.
- Aggregate across venues only when every required comparability dimension matches and provenance/freshness gates pass. Otherwise return `NOT_COMPARABLE` and no aggregate numeric value. Never average raw rates or contract counts with unlike conventions.
- Central metric registry fields: `metric_id`, unit, `formula_id/version`, rounding policy and `comparability_key`. Units 19 and 22 consume the same canonical definition.

### 13.4 Capability, time and version evidence
- Require a venue-specific versioned profile for each derivatives metric/market type. Missing profile => `PROFILE_REQUIRED`, fail-closed. Capability `SUPPORTED` requires `capability_evidence` bound to venue × capability × `exchange_profile_version` × tested SHA × date; changed profile or expired evidence returns to `UNTESTED`. Revalidation interval is `OWNER_DECISION_REQUIRED`.
- Inject a clock provider for deterministic tests. Keep source timestamp, receive timestamp, evaluation `as_of` and monotonic elapsed durations distinct. Freshness/clock-skew thresholds are owner decisions.
- Internal payloads and AI read tools include `exchange_profile_version`, `formula_version`, `contract_version`, `tool_contract_version`, source/state, units, timestamps, integrity and explicit limitations. AI tools are read-only.

### 13.5 Historical integrity and operational isolation
- Historical queries return the integrity/freshness state applicable to each observation; never backfill a current healthy state over historical gaps.
- Failures and rate limits are isolated per source × market × metric. Distinguish 429 `RATE_LIMITED`, 403 `ACCESS_DENIED`, and 451 `GEO_BLOCKED`; 429 is never geo-blocked. Respect `Retry-After` and bounded backoff through the existing rate limiter. Do not bypass restrictions.
- Resync/retry, freshness, clock-skew, request-budget and retention limits remain `OWNER_DECISION_REQUIRED`. Expose read-only health/reject/stale/rate-limit metrics and safe structured logs.
- Tests use recorded per-venue payloads and standard-library deterministic property/fuzz loops; no new dependencies and no weakening of Unit 02 schema/migration tests.

### 13.6 Legacy rows and storage migration
- Forward-only migration 007+ may add explicit semantic/provenance columns only after the migration ADR is approved. Migrations 001–006 remain immutable.
- Rows created before migration 007 default to `integrity_status=LEGACY_UNVERIFIED`; do not fabricate source_id, event ID, sequence, epoch, contract size, funding population or settlement semantics. Preserve `origin=ADAPTER_REQUIRED` until verified provenance is available.
- Snapshot/history storage, retention, and reuse of summary tables remain owner decisions. No guessed retention policy or unbounded writes.


## 14. Current implementation reconciliation — limited-scope candidate (2026-12-29)

The implementation includes a Binance USD-M fixture adapter and internal read/write boundaries. This is not full Unit 08 acceptance and does not establish a live or continuously operating derivatives service.

### Candidate scope

- Venue: Binance USD-M only; registry state `READY_FOR_TEST`, not `SUPPORTED`.
- Funding: settled historical funding observations only. Predicted funding is not supported; unknown interval/convention remains unknown and no annualization is inferred.
- Open interest: preserve the raw provider value and raw unit. Where the endpoint does not establish a native unit, retain `OTHER`; do not convert to base/quote/USD without verified contract metadata and valid same-contract/same-venue price lineage.
- Long/short: global all-account population only, explicitly identified. Do not combine with top-trader, positions or other population definitions.
- Liquidations: Binance public stream samples the largest liquidation order per symbol per 1000 ms interval. This is partial sampled evidence, not a complete event tape or total liquidation volume.
- Other nine derivatives venues remain `ADAPTER_REQUIRED`.

### Explicit exclusions and fail-closed rules

- Dated futures/inverse contracts are not included in this candidate scope unless their market identity, expiry, contract type, multiplier and settlement semantics are separately evidenced.
- Venue-reported leverage is not available in the current B01 scope. Computed leverage, liquidation price and liquidation-risk estimates are disabled; no denominator, maintenance tier or formula is invented.
- No cross-contract OI conversion, cross-population long/short aggregation, annualized funding, complete liquidation totals or predicted funding claim is made.
- No production scheduler, automatic retry policy, freshness limit, continuity claim, public API or Radar AI tool is enabled.
- The 27 optional live-market tests remain skipped/unverified; point-in-time connectivity does not prove continuous derivatives collection.
- Unit 08 remains NO-GO until §10 requirements are traced to exact tests and implementation, unresolved semantics are explicitly excluded, and a separate limited-scope acceptance record is approved.
