# Unit 13 — Timeframes and Multi-Timeframe Candle Lineage

**Batch:** B02 (paired with Unit 10 — Technical Indicators)  
**Specification status:** APPROVED BASELINE — SOURCE CAPABILITIES UNVERIFIED  
**Implementation status:** IMPLEMENTED — DOMAIN-ONLY; PENDING ACCEPTANCE (NO NATIVE 10m VENUE CLAIM)  
**Baseline:** `main @ c9975b4ff78c383f2c138d6a7b7f8e8761f562ae`  
**Governance:** `BASELINE-MASTER-LOCKED + ADDITIVE ONLY` / `FREE-FIRST STUDENT MODE`

## 1. Purpose

Define a canonical, provenance-preserving candle/timeframe contract for crypto analysis. Unit 13 is the authoritative input boundary for Unit 10 and later analytics. It must distinguish provider-native candles from Radar-derived candles and must never fabricate history or imply that a derived candle was directly supplied by an exchange.

## 2. Scope

### In scope
- Canonical timeframe registry with stable IDs, duration semantics, alignment rules, market-type eligibility, and source support state.
- Native candle ingestion metadata and deterministic derived-candle construction where explicitly permitted.
- Open/closed candle state and exact UTC interval boundaries.
- Source timestamp, received timestamp, evaluation timestamp, source identity, origin, data state, completeness, and lineage.
- Missing/duplicate/out-of-order interval detection; gap and partial-history states.
- Read-only historical/current candle query contract for Unit 10 and later consumers.
- Deterministic, negative, integration, and migration-upgrade tests.

### Out of scope
- Technical indicator formulas (Unit 10).
- Forecasting, recommendations, strategies, backtesting, or scoring.
- Claiming every venue supplies every timeframe.
- Treating a derived timeframe as provider-native.
- Paid data sources or new runtime dependencies without explicit approval.

## 3. Current baseline observations

At the pinned baseline:
- Legacy SQLite `ohlcv` stores `market_id`, free-form `timeframe`, `ts_utc`, OHLCV REAL values, and optional `source`; primary key is market + timeframe + timestamp.
- `OhlcvRepo` offers insert/latest only; it does not validate a canonical timeframe registry, candle closure, source/receive-time lineage, derived-candle ancestry, or gap completeness.
- Unit 06 external OHLCV uses separate external-market tables and normalization. It must not be mixed into crypto OHLCV or treated as an interchangeable source.
- Existing legacy candle rows must not be upgraded to verified provenance or assigned derived/native status without evidence.

These observations must be revalidated before implementation.

## 4. Canonical candle contract

Every accepted candle must be described by:
- market/instrument ID, exchange/source ID, symbol, market type, contract identity where applicable;
- canonical timeframe ID and duration;
- interval start and interval end in UTC;
- OHLCV values and explicit volume unit/semantics where known;
- source timestamp, received timestamp, and Radar evaluation timestamp;
- candle state `OPEN` or `CLOSED`;
- origin and data state, source capability status, and validation result;
- candle kind `NATIVE` or `DERIVED`;
- for derived candles: parent timeframe, ordered parent candle IDs, derivation algorithm/version, expected/observed parent count, and gap/completeness state;
- explicit missing-data/gap markers and provenance references.

No absent field is to be guessed. Unknown units remain unknown; they are not converted.

## 5. Time and interval rules

1. UTC-aware timestamps only; reject naive timestamps and malformed offsets.
2. Interval boundaries are deterministic and aligned to the approved timeframe registry, not to local device time.
3. A candle's start and end are explicit; a timestamp alone must not be ambiguously interpreted as open time or close time.
4. A closed candle is eligible only after its interval end and required source/receipt validation. An unfinished candle remains `OPEN`.
5. Duplicate or conflicting candles for the same source/market/timeframe/interval are rejected or preserved as a conflict; never silently overwrite a different observation.
6. Out-of-order arrivals may be stored only with their actual timestamps and must not corrupt chronological reads.
7. Gaps remain gaps. Do not forward-fill prices, interpolate volume, or invent candles by default.
8. Derived candles must use only complete, eligible parent candles, preserve parent lineage, and record the derivation version.
9. Derived candles cannot cross incompatible market types, symbols, exchanges, contract definitions, quote currencies, or volume units.
10. A derived candle is not automatically equivalent to a provider-native candle. Its origin and derivation lineage remain visible to every consumer.
11. Daily/weekly/monthly calendar intervals, if approved, require explicit UTC/calendar alignment rules; they must not be treated as arbitrary fixed-second durations without a decision.
12. Historical queries must preserve the data-quality state that applied to each candle, rather than substituting current source health.

## 6. Approved timeframe registry and derived 10m rule

Project planning records a target of eleven analysis periods and a derived 10-minute interval has been mentioned in prior project context. The owner-approved canonical eleven periods retrieved from the prior project decision are: **1m, 5m, 15m, 30m, 1h, 4h, 6h, 12h, 1d, 1w, 1M**. The **10m** interval is explicitly **derived**, not a twelfth native timeframe.

Accordingly:
- These eleven IDs are locked as the required analysis periods; do not add, remove, or silently rename them.
- 10m must be represented as a derived timeframe with explicit parent lineage; it must not be labelled provider-native.
- **Approved derivation rule:** build each 10m candle from exactly two consecutive, closed 5m candles aligned to UTC 10-minute boundaries. Open = first parent open; high = max(parent highs); low = min(parent lows); close = second parent close; volume = sum only when both parent volume units and semantics match. Require both parents, identical instrument/source/market identity and compatible units. If either parent is absent/invalid, emit no 10m candle and preserve a gap marker. This is the approved implementation rule; it requires golden vectors and exact-head tests before acceptance.
- For every period, the implementation record must state canonical ID, interval/alignment semantics, per-venue native-source capability evidence, derivation eligibility, parent timeframe (if derived), expected parent count, and missing-parent behavior. Unknown venue support remains UNTESTED/ADAPTER_REQUIRED until verified.
- A one-year view is a display/history range, not a candle interval. No 1y candle is added to the canonical registry.

## 7. Proposed read contract

A read result should include:
- requested market and canonical timeframe;
- ordered candles with explicit start/end and `OPEN/CLOSED` state;
- `NATIVE/DERIVED` kind and full parent lineage for derived candles;
- source identity, source/receive/evaluation timestamps, origin, data state, capability, and quality status;
- missing interval list/count, expected/observed candle count, and completeness state;
- pagination/cursor semantics and stable chronological ordering;
- explicit status when no eligible candles exist: `ADAPTER_REQUIRED`, `UNVERIFIED`, `INSUFFICIENT_HISTORY`, or `UNAVAILABLE`.

## 8. Persistence and migration policy

No migration is approved by this draft. Before proposing one:
- inspect all candle writers/readers and consumers, including Unit 06 external-market code;
- preserve legacy `ohlcv` table, keys, columns, and existing behavior;
- prefer additive metadata/table design with an explicit legacy boundary;
- add a forward-only SQLite migration only after a portable repository contract and PostgreSQL/Supabase portability review;
- preserve old rows as legacy/unverified when required; never fabricate source, received time, native/derived status, or parent lineage.

## 9. Required tests

- Canonical registry validation and rejection of unknown timeframe IDs.
- UTC boundary/alignment tests, including daylight-saving/local-time independence.
- Open/closed candle transition tests and no premature closure.
- Native vs derived lineage, parent count, and deterministic aggregation golden vectors.
- Gap, missing-parent, duplicate, conflicting, out-of-order, and late-arrival tests.
- Reject invalid OHLC relationships, non-finite values, negative volume, and incompatible units/market identities.
- Prove no cross-symbol, cross-exchange, spot/derivative, or contract-population mixing.
- Historical reads preserve historical quality state.
- Repository integration and migration-upgrade tests if persistence changes.
- Full regression on the exact PR head.

## 10. Definition of Ready — approved policy and remaining engineering gates

- 10m derivation: APPROVED as two consecutive CLOSED 5m candles within UTC-aligned 10-minute buckets; no output if either parent is absent or invalid.
- Calendar alignment: daily starts at 00:00 UTC; weekly starts Monday 00:00 UTC (ISO week); monthly starts on the first calendar day at 00:00 UTC. These are calendar intervals, not fixed-second approximations.
- Open candles: may be retained/displayed with OPEN state, but are excluded from derived-candle aggregation and default downstream indicator calculations.
- Volume: preserve provider-declared units and semantics; aggregate only when both parents match exactly and are verified. Unknown or incompatible units prohibit aggregation.
- History: no pruning or destructive retention policy is enabled. Do not fabricate or extrapolate backfill; expose provider limits, pagination gaps, and local storage limitations.
- Per-venue native availability remains an evidence gate: every unverified venue/timeframe pair is UNTESTED/ADAPTER_REQUIRED. Never infer support from method presence or a single payload.

The timeframe registry and 10m rule are approved for implementation. Production collectors, derived-candle writers, schema migrations, or indicator consumers still require implementation-level validation and exact-head tests. Safe default: unknown timeframe/source combinations return `UNTESTED/ADAPTER_REQUIRED`.

## 11. Acceptance boundary

Unit 13 remains `PENDING` until implementation acceptance. Acceptance requires the approved timeframe registry and 10m rule, deterministic native/derived tests, candle lineage and gap semantics, negative tests, integration evidence where persistence/API is involved, full regression, exact-SHA reports, updated acceptance matrix, and append-only ledger entry. No fabricated candle history or unsupported source coverage is authorized.
