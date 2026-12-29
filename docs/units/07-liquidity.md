# Unit 07 — Liquidity and Order-Book Integrity
**Batch:** B01 (implemented together with Unit 08)  
**Specification baseline:** `main @ d56a69c09da86458c6a949228a31956fb8b334d7`  
**Status:** `IMPLEMENTATION IN PROGRESS — LIMITED-SCOPE CANDIDATE — NOT ACCEPTED / NO-GO`  
**Governance:** `BASELINE-MASTER-LOCKED + ADDITIVE ONLY`

## 1. Purpose

Build a trustworthy crypto spot order-book and liquidity subsystem. It collects, validates, stores and exposes exchange depth observations and deterministic liquidity measurements. It does not create trade recommendations, forecasts, or uncalibrated probabilities.

The subsystem must never treat an unverified or stale book as a current book. A book with a sequence gap is invalid until a fresh snapshot and valid diff chain restore synchronization.

## 2. Explicit scope

### In scope
- Spot order-book snapshot acquisition and normalized depth representation.
- Venue-specific snapshot/diff sequencing, checksum where the venue provides it, gap detection and resynchronization.
- Provenance, source and receive timestamps, fetch/stream latency, capability evidence and freshness policy.
- Validation of prices, quantities, ordering, crossed/locked books, duplicate levels and market identity.
- Spread, depth-at-band, imbalance and slippage estimates with versioned formulas.
- Liquidity metrics persistence and read-only API/context contracts.
- A spoofing/wall-persistence heuristic clearly marked probabilistic and unverified.
- Deterministic, integration and optional-live tests.

### Out of scope
- Futures/perpetual order books (Unit 08 may consume separate derivatives market identity but must not reuse spot depth).
- Trade execution, order placement, routing or financial advice.
- Predictive probability or recommendation scoring (later units).
- Claiming all ten exchanges support depth streaming.
- Generalizing Unit 06 ExternalDataGate to crypto.

## 3. Confirmed current implementation at baseline

The following are code observations, not target behavior:
- SQLite `001_init.sql` defines `orderbook_snapshots` with `market_id, ts_utc, bid_depth, ask_depth, imbalance, top_bid, top_ask, spread_pct`. It has no explicit `source_id`, `origin`, `received_at`, sequence/update ID or raw depth-level payload.
- `liquidity_metrics` currently stores `wall_bid_json, wall_ask_json, spoofing_score, slippage_bps_1k, slippage_bps_10k`.
- `markets` already distinguishes `market_type`, `contract_type`, `settle_coin_id`, `expiry_utc`, `is_linear` and `is_inverse`. Unit 07 must only accept spot market rows.
- `BaseConnector.fetch_orderbook(symbol, limit)` exists; the ten exchange connector methods return raw venue-shaped responses. This is not proof of normalized correctness or capability support.
- `CapabilityMatrix` includes `spot_orderbook`, and missing capability entries default to `UNTESTED`. A method existing is not evidence to set `SUPPORTED`.
- Current WS adapters are ticker-focused. No accepted depth/diff sequence stream is implemented in the baseline.
- `StreamEngine` has generic order-book plumbing, but its current lifecycle does not prove snapshot/diff sequencing or recovery. The buffer's drop-oldest behavior can lose a diff.
- `ConnectorWriter.write_orderbook` writes summary fields through `DataGate` and `validate_state`; it does not currently validate raw levels, sequence continuity or freshness.
- `DataGate` checks `origin=LIVE`, registered exchange source and source status `ok`; it does not check age, receipt time or sequence.
- `ExternalDataGate` is for Unit 06 external quote tables only. Do not route crypto order-book reads through it.
- `spoofing.py` labels its result a probabilistic indicator, not proof, and requires historical snapshots plus a later snapshot.

## 4. Required architecture and data flow

1. **Market identity:** resolve the exact exchange + market row + symbol + `market_type=spot`. Reject futures, swap/perpetual, inactive or ambiguous markets.
2. **Capability check:** require a current independent `spot_orderbook` test for the exact venue and market type. Default `UNTESTED`. Do not infer support from method presence or a successful generic REST ping.
3. **Acquire snapshot:** call the venue adapter and preserve the raw response in a bounded diagnostic sample (redacted; no secrets). Normalize levels without discarding source-specific sequence/checksum metadata.
4. **Validate snapshot:** timestamps, sequence fields, positive finite prices/sizes, descending bids, ascending asks, uniqueness/aggregation rules, and non-crossed book.
5. **Apply diffs:** use venue-specific sequence semantics. Apply updates only when the diff range is contiguous with the last accepted update ID; process snapshot/diff race according to venue documentation.
6. **Gap or integrity failure:** mark book `INVALID/UNSYNCED`, stop publishing derived metrics, record the reason, discard the affected in-memory book state and obtain a new snapshot. Never bridge a gap by guessing or sorting away the defect.
7. **Persist:** write validated snapshot/depth and provenance atomically. A failed persistence transaction must not mark the in-memory book as durably accepted.
8. **Compute metrics:** calculate deterministic metrics only from a valid, fresh, synchronized book; store formula version and calculation time.
9. **Expose:** read API and AI context must return data plus explicit freshness, sequence/sync, source, timestamps, capability and limitations. Invalid/stale data is blocked or explicitly unavailable, never silently served as current.

## 5. Sequence and synchronization state machine

Minimum conceptual states:
- `UNINITIALIZED`: no accepted snapshot.
- `SNAPSHOT_PENDING`: snapshot request in progress.
- `SYNCING`: snapshot received; buffered diffs are being reconciled.
- `SYNCED`: valid snapshot and contiguous updates; metrics may be computed subject to freshness.
- `GAP_DETECTED`: update range is discontinuous, duplicated incompatibly, or checksum fails.
- `RESYNC_REQUIRED`: book invalidated; no current metrics may be published.
- `STALE`: freshness limit exceeded.
- `UNSUPPORTED/UNTESTED`: no proven adapter capability.

Required sequence algorithm is venue-specific; no universal sequence comparison may be assumed. The adapter contract must define:
- snapshot sequence/update ID semantics;
- diff first/last update IDs or equivalent;
- bridging rule between snapshot and first diff;
- duplicate/out-of-order handling;
- checksum scope and canonicalization if supplied;
- snapshot/diff race buffering and maximum buffer size;
- resnapshot trigger and backoff;
- reconnect behavior and whether sequence survives reconnect.

On queue overflow or dropped diff, the book must be invalidated and resynchronized. For depth diffs, `drop_oldest` is forbidden unless it atomically raises an invalidation signal that prevents further use of that book. Prefer a dedicated no-drop/bounded queue; on overflow, fail closed and resnapshot rather than block indefinitely or silently lose continuity.

## 6. Normalized order-book contract

The logical record must include:
- `venue_id`, `market_id`, `symbol`, `market_type=spot`, quote/base assets;
- `source_id`, `origin`, `data_state`, `capability_status`;
- `source_ts` (provider event/snapshot time where available), `received_at`, `calculated_at`, all UTC-aware;
- `sequence_first`, `sequence_last` or venue-specific update ID, `sequence_kind`, `checksum` if applicable;
- `bids[]` and `asks[]` as normalized price/size pairs, plus documented aggregation precision;
- `snapshot_id`, `adapter_version`, `normalizer_version`, `formula_version`;
- `sync_state`, `is_valid`, `invalid_reason`, `fetch_latency_ms`, `stream_latency_ms`;
- depth truncation/limit metadata and whether the payload is a full snapshot or incremental diff.

Price and size are finite positive decimals. Binary float may be used internally only with an explicit precision/rounding policy; persistence and calculations must avoid silent precision loss. Do not assume all venues express size in the same unit: document base-asset quantity vs contract count and keep spot quantities in base-asset units.

### Required validation rules
- Bid levels strictly descend after deterministic aggregation; ask levels strictly ascend.
- Each price and quantity is finite and positive; no NaN, infinity, negative or zero quantity.
- Best bid must be strictly below best ask for a normal non-crossed spot book. A locked/crossed book is rejected or separately classified only if venue semantics explicitly justify it; default is fail closed.
- Source timestamp cannot be implausibly future-dated; received timestamp must be timezone-aware UTC.
- A book cannot be `SYNCED` without sequence/checksum rules being satisfied for that venue.
- An incomplete top-N snapshot is not full depth; expose requested/returned depth and truncation.
- Duplicate price levels must be aggregated deterministically or rejected according to the venue adapter contract.

## 7. Freshness and provenance

Freshness is a policy keyed by `(venue, market_type, data_metric/transport)`, not a single global number. Define separate windows for REST snapshots, WS diffs, and computed metrics. Each policy row must specify:
- owner-approved max age and rationale;
- source timestamp semantics and fallback policy if provider omits it;
- receive-time/clock-skew tolerance;
- status-check freshness;
- stale transition and recovery rules.

No max age is invented in this specification. Unresolved limits are `OWNER_DECISION_REQUIRED`. Until approved, the feature may run deterministic tests but must not publish production data as fresh/LIVE.

Provenance must pass the existing crypto `DataGate` and `validate_state` contract without weakening either. Add Unit 07-specific validation for timestamps, freshness, market identity, sequence and book integrity. Do not alter `ExternalDataGate` or use it for crypto. Origin and state remain separate: the existing `DataGate` requires origin LIVE; `validate_state` accepts LIVE/DELAYED/PARTIAL and blocks fixtures/unavailable. The final policy for DELAYED/PARTIAL display versus metric eligibility must be explicit and owner-approved.

## 8. Liquidity metric definitions (formula version required)

The following are semantic definitions; thresholds, bands, target sizes and precision remain owner decisions until approved.

- **Absolute spread:** `best_ask - best_bid`.
- **Mid price:** `(best_ask + best_bid) / 2`, only for valid non-crossed books.
- **Spread bps:** `((best_ask - best_bid) / mid_price) * 10,000`.
- **Spread percent:** `((best_ask - best_bid) / mid_price) * 100`. Document whether legacy `spread_pct` means percent or another convention before writing it.
- **Depth at price band:** sum of bid/ask notional or base quantity inside an explicitly named band relative to mid. Specify band basis (bps/percent/absolute) and side separately.
- **Imbalance:** `(bid_depth - ask_depth) / (bid_depth + ask_depth)` only when denominator > 0; return unavailable/null for zero denominator, never zero by substitution.
- **Slippage estimate:** simulate consuming levels for a specified order size and side; return expected average fill price and bps relative to a documented reference (mid or best quote). It is an estimate, not a guaranteed execution price.
- **Wall size/location:** descriptive size and price-band facts, not proof of intent.
- **Spoofing score:** probabilistic heuristic only; show inputs, sample sufficiency, time window and reason. Never label a wall as spoofing fact or convert score to calibrated probability without separate validation.

Each persisted metric must include or reference `formula_version`, source snapshot ID, calculation timestamp and completeness status. The target sizes currently represented by legacy columns `slippage_bps_1k` and `slippage_bps_10k` are historical naming conventions; verify their currency/quote denomination before reusing them.

## 9. Storage and migration requirements

- Reuse the existing crypto tables; do not put crypto depth in `external_*`.
- Historical SQLite migrations `001–006` are immutable. Any schema addition is forward-only, beginning at `007` only after confirming no newer migration exists on the implementation branch.
- A proposed B01 migration may add provenance, receipt-time, sequence, synchronization, raw-depth/level payload and formula metadata to existing tables, and source/unit/interval metadata to derivatives tables. Exact columns, nullability, indexes, retention and compatibility behavior require schema review and ADR before SQL is written.
- Preserve all existing rows and legacy readers. New columns must have safe migration defaults that do not relabel legacy observations as LIVE or synchronized. Legacy rows with missing provenance/sequence remain `UNVERIFIED/UNSYNCED`.
- Use transactional migration and test both fresh database and upgrade from a copy of the pre-migration schema. No destructive reset of user data.
- A migration rollback plan must state whether rollback is forward-fix only; SQLite DDL rollback may not be assumed after deployment.

## 10. API and AI read contract

The read API must:
- expose validated snapshot/metrics only, or return explicit unavailable/stale/unsynced status;
- include source, origin, data state, capability, source/received/calculated timestamps, age, max-age policy, sequence range, sync state, depth completeness, formula version and limitations;
- distinguish `NOT_FOUND`, `UNSUPPORTED`, `UNTESTED`, `STALE`, `GAP_DETECTED`, `INVALID_BOOK` and provider access errors;
- never call Unit 06 `ExternalDataGate` for crypto;
- be read-only to UI and Radar AI.

AI context is declarative and read-only. It must explain what spread/depth/slippage mean, state whether the book is synchronized and fresh, cite source/time, and say `UNVERIFIED` or `ADAPTER_REQUIRED` when evidence is missing. It must not infer intent or promise execution price.

## 11. Required tests and acceptance criteria

### Deterministic unit tests
- Valid snapshot normalization for each supported adapter contract.
- Bid/ask ordering, duplicate levels, precision and depth truncation.
- Crossed/locked book rejection.
- NaN, infinity, zero/negative price and size rejection.
- Missing/naive/future source timestamp and receive timestamp.
- Stale snapshot and stale diff rejection.
- Snapshot/diff bridge, contiguous update, duplicate, out-of-order and sequence gap.
- Checksum mismatch (where venue supports checksum).
- Gap invalidates book; no metric or API response can claim current/synced until resnapshot.
- Queue overflow/drop causes invalidation and resync; no silent diff loss.
- Reconnect and resnapshot; snapshot/diff race; bounded buffer overflow.
- Spread, depth bands, imbalance zero denominator and slippage simulation with known fixtures.
- Spoofing insufficient history, missing next snapshot, missing trades, and probabilistic wording.
- DataGate rejection for non-LIVE origin/unknown exchange/source status; state rejection for fixtures/unavailable.
- No ExternalDataGate invocation on crypto path.

### Integration tests
- SQLite migration upgrade from 006 to 007 on a copied database; fresh install; old-row compatibility.
- Connector → normalizer → sequence manager → writer → repository → API read.
- Transaction rollback on invalid payload/write failure.
- Read API blocks stale, invalid and unsynchronized books.
- Evidence/provenance and timestamps survive persistence/restart.
- Unit 07 data contract is returned correctly to AI context without mutation access.

### Optional live tests
- Independent provider probe for at least one venue's spot depth REST and, if claiming streaming, depth WS/diff sequence.
- Store exact venue, symbol/market ID, endpoint class, test time, status, latency, source timestamp, sequence/checksum result and observation window.
- Live probe failure/skip due network, credentials, 403/451 or rate limits is not PASS. Do not bypass restrictions.

### Acceptance record (append after implementation)
- Exact implementation SHA and tested PR head.
- Commands, environment (redacted), counts: passed/failed/skipped; separate unit/integration/live.
- CI run IDs/links and report artifact.
- Venue/market/capability evidence matrix.
- Migration version and upgrade evidence.
- Data tier and freshness policy.
- Known limitations and owner decisions.
- Reviewer and approval reference.

**Unit 07 remains NO-GO until every mandatory deterministic/integration criterion is met and any LIVE claim has independent evidence.** A venue may remain `UNTESTED/ADAPTER_REQUIRED` without blocking truthful partial acceptance if the acceptance owner explicitly accepts the limited scope; it cannot be called LIVE.

## 12. Owner decisions required before implementation

| ID | Decision | Safe behavior until decided |
|---|---|---|
| U07-OD-01 | Freshness windows per venue and REST/WS metric | Do not expose as fresh; `OWNER_DECISION_REQUIRED`. |
| U07-OD-02 | Depth bands and basis (bps, %, absolute) | No production band metric. |
| U07-OD-03 | Slippage target sizes and denomination (quote currency or base quantity) | Do not infer meaning from legacy column suffixes. |
| U07-OD-04 | Locked-book policy and any venue-specific exception | Reject by default. |
| U07-OD-05 | Decimal precision/rounding and duplicate-level aggregation | No silent float/rounding behavior. |
| U07-OD-06 | Retention policy for raw depth snapshots/diffs and payload size | Keep existing retention; no new purge policy. |
| U07-OD-07 | Exact migration columns/indexes and whether raw depth JSON is retained | No SQL until ADR and migration review. |
| U07-OD-08 | Minimum live evidence window for any continuity claim | No CONTINUOUS claim. |

## 13. Implementation sequence (B01)

1. Re-audit all ten adapters and current tests at the branch HEAD; record per-feature status.
2. Approve U07 owner decisions and schema/ADR.
3. Implement the first proven venue adapter behind a stable adapter contract; do not implement ten superficially.
4. Implement snapshot/diff sequence state machine and fail-closed resync.
5. Implement normalization, storage migration and writer/repository/API read boundary.
6. Implement deterministic metrics and spoofing labeling.
7. Add tests and reports; verify no regression to Units 03–06.
8. Add independent live probe only where feasible and approved.
9. Update acceptance matrix and append-only execution ledger; request review before merge.


## 13. Approved integrity and operations amendments (normative)

### 13.1 Exchange profile and sequence epochs
- Require a declarative, versioned profile per venue × market type × feature. The profile defines snapshot/diff protocol, sequence start/end/previous-sequence rules, ordering, checksum algorithm/support, depth limits, race-safe resync and rate-limit behavior. Missing profile => `PROFILE_REQUIRED` and fail-closed; do not apply a generic exchange protocol.
- Radar generates `connection_epoch` per connection session (UUID or monotonic generation). Persist it on every snapshot/diff. Sequence comparison is valid only inside the same epoch. Every reconnect starts a new epoch; discard pre-epoch buffered diffs and require a fresh initial snapshot before declaring `SYNCED`. Do not use exchange-provided session identifiers as Radar's epoch.
- Record `capability_evidence` for each venue × capability × `exchange_profile_version` × tested SHA × evidence date. A capability is `SUPPORTED` only while evidence is valid; profile change or expired evidence downgrades it to `UNTESTED`. Revalidation period is `OWNER_DECISION_REQUIRED`.

### 13.2 Separate transport health from book integrity
- `connection_health` is one of `CONNECTED / DEGRADED / DISCONNECTED / RATE_LIMITED / ACCESS_DENIED / GEO_BLOCKED`.
- `orderbook_integrity` is one of `SYNCING / SYNCED / GAP_DETECTED / STALE / LEGACY_UNVERIFIED / UNVERIFIED`.
- Readable/current book requires both a valid connection state and `orderbook_integrity=SYNCED`, plus freshness and all structural checks. A connected socket does not prove a valid book.
- Scope failures and recovery independently per source × market × metric. No global circuit breaker. Resync retry count/duration limits are owner decisions; exhaustion results in `STALE` or `DISABLED` with reason.

### 13.3 Validation, checksum and clock
- Reject non-finite numeric values (NaN/±Inf), non-positive prices, invalid quantities, duplicate price levels, invalid ordering and crossed books. Use exact decimal semantics and venue tick/lot rules from the profile; do not infer missing precision rules.
- `checksum_status`: `VERIFIED / MISMATCH / UNSUPPORTED / UNVERIFIED`. `VERIFIED` only when the venue supports the defined checksum and the actual payload passes it. Unsupported venue checksum => `UNSUPPORTED`, not success.
- Use an injectable clock provider; UTC wall clock for timestamps and monotonic time for elapsed receive/fetch/latency measurements. Preserve source timestamp, receive timestamp and evaluation `as_of` separately. Clock-skew and freshness thresholds remain `OWNER_DECISION_REQUIRED`.
- Partial depth must be explicitly tagged `PARTIAL`. A slippage estimate requiring unavailable depth returns `null` with `insufficient_depth`, never extrapolated certainty.

### 13.4 Resynchronization, persistence and historical reads
- Resync must buffer incoming diffs while obtaining a REST snapshot, reconcile the snapshot boundary against buffered sequence ranges according to the venue profile, apply only a contiguous valid chain, validate the resulting book, and publish it only after all checks pass. Any race/gap/overflow invalidates the candidate and restarts bounded resync. Record gap/resync evidence in the existing gap mechanism where its schema supports it; any schema extension requires the approved forward migration.
- A dropped diff invalidates the whole book; never silently continue after drop-oldest. Preserve idempotency and uniqueness with source/market/epoch/sequence identity and provider event IDs where available. Never use silent `INSERT OR REPLACE` semantics.
- Snapshot/diff retention, compaction and reuse of existing hourly summary storage are `OWNER_DECISION_REQUIRED`; do not introduce unbounded storage or choose retention values without approval.
- Pre-007 rows default to `integrity_status=LEGACY_UNVERIFIED` without fabricated source_id/sequence/epoch and without destructive backfill. Preserve `origin=ADAPTER_REQUIRED` until actual source provenance exists.
- Historical reads report the integrity/freshness of that historical period; a later healthy snapshot must not mask a prior gap.

### 13.5 Capability and operational telemetry
- Distinguish HTTP 429 (`RATE_LIMITED`), 403 (`ACCESS_DENIED`) and 451 (`GEO_BLOCKED`). Honor `Retry-After`, bounded backoff and the existing rate limiter; 429 must never be classified as geographic blocking. Never bypass provider restrictions.
- Expose read-only counts/status for sequence gaps, resync attempts/results, rejected payloads, stale periods and 429 responses. Structured logs must not expose credentials or sensitive headers.
- Use recorded per-venue payload samples and deterministic standard-library property/fuzz-style tests, including reconnect/epoch reset, duplicate/replay, crossed/non-finite levels, checksum mismatch, diff overflow and snapshot/diff race. No new dependency.
- All request, resync, age, clock-skew, retention and storage limits remain `OWNER_DECISION_REQUIRED`. Do not weaken Unit 02 tests.

### 13.6 Metric contract and AI output
Every metric has a registry entry: `metric_id`, unit, `formula_id/version`, rounding and `comparability_key`. API/AI output includes `exchange_profile_version`, `formula_version`, `contract_version`, `tool_contract_version`, source/provenance, epoch, integrity, freshness and `as_of`. AI access remains read-only and must disclose `PROFILE_REQUIRED`, `LEGACY_UNVERIFIED`, `GAP_DETECTED`, `STALE` and other unavailable states rather than filling gaps.

 
## 14. Bybit SPOT fixture profile (PR #76)

- Implementation: backend/radar/b01/bybit_spot_depth.py; profile version: bybit-spot-depth-v1.
- Supported fixture contract: REST GET /v5/market/orderbook?category=spot&symbol=...&limit=1000; WebSocket topic orderbook.1000.{symbol}.
- Snapshot and delta payloads are validated by exact symbol/topic, positive integer update ID u, decimal-string price/quantity, side ordering and uncrossed-book checks. The provider seq is preserved as cross-sequence metadata; continuity uses the venue update ID u.
- Normal deltas require the next consecutive u; stale duplicates are ignored; gaps invalidate the local book. A delta with u=1 invalidates the previous book and requires a fresh snapshot. A replacement snapshot resets the book.
- Delta quantity zero deletes a price level. Checksum state remains UNSUPPORTED; no checksum verification is claimed.
- Buffered snapshot/delta reconciliation is fail-closed. No automatic production enablement, no public route, and no continuous-live claim.
- Registry status FIXTURE_VERIFIED means deterministic fixture protocol tests only. It is not SUPPORTED live capability evidence. Bybit derivatives remain ADAPTER_REQUIRED.
- Official protocol references: https://bybit-exchange.github.io/docs/v5/market/orderbook and https://bybit-exchange.github.io/docs/v5/websocket/public/orderbook.
- Unit 07 remains BUILD IN PROGRESS / NO-GO until remaining venues, live evidence, normalization and the complete acceptance matrix pass.


## 15. Current implementation reconciliation — PR #78 (2026-12-29)

The current codebase now contains fixture-tested SPOT order-book profiles for Binance, Bybit and OKX. This section records implementation facts; it does not change the original acceptance requirements or declare Unit 07 accepted.

### OKX V5 SPOT books profile

- Module: `backend/radar/b01/okx_spot_depth.py`; tests: `backend/tests/test_okx_spot_depth.py`; profile version: `okx-spot-books-v1`.
- REST snapshot: `GET /api/v5/market/books`, explicit SPOT instrument identity and depth limit 1..400.
- WebSocket: public `books` channel; snapshot/update actions; strict instrument/channel validation; exact decimal-string four-field rows; deprecated field must be zero.
- Sequence: uses `seqId`/`prevSeqId`, not arithmetic increments. First buffered update must span the snapshot boundary; following updates must match the preceding accepted sequence. Empty same-sequence message is a heartbeat; non-empty same-sequence update fails closed; sequence rollback requires a fresh snapshot.
- Zero-size updates delete levels. The deprecated provider checksum is not validated; status is `UNSUPPORTED`. Crossed pre-open book is not eligible. HTTP failures preserve rate-limit/access/geo distinctions.
- Exact-head tests: PR #78 head `fc371467db546b1f4a4dceca1c80b64bff9c7dba`; A0a/A0b/A0c/Unit 04 all SUCCESS; A0a D6 PASS, 690 passed / 27 skipped / 1 warning; baseline 674 passed / 27 skipped / 1 warning. Merge commit `0b5d78f1b002821ff12d512536ed619618556635`.
- Registry: OKX orderbook `FIXTURE_VERIFIED` only; derivatives `ADAPTER_REQUIRED`.

### Limited-scope candidate boundary — not acceptance

- Candidate venue scope: Binance + Bybit + OKX SPOT fixture profiles only; remaining seven venues are `PROFILE_REQUIRED`.
- No venue is thereby `SUPPORTED` or `LIVE`; no freshness, continuity or continuous-stream claim is supported.
- Depth bands and slippage target sizes remain unavailable until their owner-controlled semantic/numeric decisions are approved. Test fixtures are not production policies.
- Locked/crossed books remain fail-closed under the documented safe default; no venue-specific exception is enabled.
- Spoofing/wall-persistence remains a probabilistic heuristic, not proof of manipulation, and is excluded from a proven-manipulation claim.
- No production resync/retry worker, scheduler, public route or Radar AI tool is enabled.
- Unit 07 remains NO-GO until §11 requirements are traced to code/tests, remaining required negative cases are closed or explicitly excluded, and a separate limited-scope acceptance record is approved.
