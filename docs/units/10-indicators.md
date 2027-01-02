# Unit 10 — Technical Indicators

**Batch:** B02 (paired with Unit 13 — Timeframes)  
**Specification status:** APPROVED BASELINE — IMPLEMENTATION GATES REMAIN  
**Implementation status:** IMPLEMENTED — DOMAIN-ONLY; PENDING ACCEPTANCE (NO PERSISTENCE/API/UI INTEGRATION)  
**Baseline:** `main @ c9975b4ff78c383f2c138d6a7b7f8e8761f562ae`  
**Governance:** `BASELINE-MASTER-LOCKED + ADDITIVE ONLY` / `FREE-FIRST STUDENT MODE`

## 1. Purpose

Provide deterministic, reproducible technical-indicator calculations over validated crypto OHLCV candles. Indicators are analytical measurements, not trade recommendations, forecasts, calibrated probabilities, or proof of future price movement.

Unit 10 must consume the canonical candle contract from Unit 13. It must not invent missing candles, silently mix market types, or calculate from unverified/test-fixture data in production analysis.

## 2. Scope

### In scope
- A versioned indicator-definition registry: stable identifier, display name/localization key, input fields, parameters, formula/version, output unit, rounding policy, warm-up requirement, and missing-data behavior.
- Deterministic calculations with explicit decimal/numeric precision and reproducible outputs.
- Per-market and per-timeframe isolation; no accidental cross-symbol, cross-exchange, or cross-market-type mixing.
- Candle lineage on every output: instrument/market identity, source set, timeframe, candle range, source/received/evaluation timestamps, candle completion state, and input-quality status.
- Explicit warm-up/incomplete/insufficient-history states; never substitute zero for unavailable values.
- Read-only service/repository contract for later API, scoring, strategy, and Radar AI consumers.
- Unit, property-style, negative, persistence/integration, and regression tests.

### Out of scope
- Entry/exit recommendations, strategy execution, scoring/consensus, forecast probabilities, or AI-generated indicator values.
- Backtest optimization or parameter fitting (Unit 14).
- New paid data vendors, paid packages, paid hosting, or unapproved runtime dependencies.
- Replacing legacy indicator tables or changing accepted APIs without a separate reviewed compatibility plan.

## 3. Current baseline observations

At the pinned baseline:
- Legacy SQLite `ohlcv` uses REAL-valued OHLCV, a timeframe string, a timestamp, and optional source string. Its primary key is market + timeframe + timestamp. It does not itself prove source timestamp semantics, received timestamp, candle closure, provenance completeness, or freshness.
- `OhlcvRepo` provides basic insert/latest access only.
- Existing `indicators` and `indicator_values` tables predate this B02 specification. Their present shape and usage must be re-read before any migration or write-path change.
- The existing external-market OHLCV repository belongs to Unit 06 and must not be generalized to crypto candles or used as a substitute for crypto provenance.

These are baseline observations, not permission to trust every legacy row as valid indicator input.

## 4. Normative calculation and data-integrity rules

1. All calculations are deterministic for identical ordered input candles, parameters, formula version, and numeric policy.
2. Input candles must pass the canonical Unit 13 validation contract before calculation.
3. Timestamps are UTC-aware. Naive, future, duplicated, out-of-order, or contradictory candle records are rejected or returned as explicit invalid-input states.
4. A candle is either `OPEN` or `CLOSED`; the default analysis snapshot must not silently treat an open candle as closed. Open-candle provisional indicator calculations are disabled for this release.
5. Warm-up is indicator-specific and versioned. Until enough valid observations exist, return `INSUFFICIENT_HISTORY`; do not emit zero, carry-forward, or fabricated values.
6. Missing intervals are not synthetically filled by default. Any future gap policy must be explicit, versioned, and preserve the gap marker.
7. No look-ahead: an output at evaluation time may use only candles whose eligible close time is at or before the evaluation boundary, unless explicitly marked as an open-candle provisional result.
8. No silent mixing of SPOT, USD-M, COIN-M, inverse, or other contract populations. The market identity and unit semantics travel with every result.
9. Formula changes create a new formula version. Historical results are not silently rewritten.
10. Indicator outputs are not independent evidence families merely because multiple formulas use the same candles. Downstream scoring must retain input lineage and correlation grouping.

## 5. Approved initial indicator catalogue and parameters

The owner delegated technical selection for this batch. The initial catalogue and defaults below are therefore approved as the conservative B02 baseline; formula-by-formula golden vectors and implementation verification remain mandatory before acceptance.

**Approved initial baseline (owner delegated selection to project execution):**
- Trend: SMA, EMA, MACD, ADX, Ichimoku.
- Momentum: RSI, Stochastic, Stoch RSI, CCI, Williams %R, ROC.
- Volatility: Bollinger Bands, ATR, Keltner Channels.
- Volume/flow: OBV, VWAP (with an explicitly defined UTC session reset), MFI, CMF, volume SMA.

Approved starting parameters: SMA/EMA 20/50/100/200 and EMA 9/21; MACD 12/26/9; RSI 14; Stochastic 14/3/3; Stoch RSI 14/14/3/3; ADX 14; CCI 20; Williams %R 14; ROC 12; Bollinger 20 with 2 standard deviations; ATR 14; Keltner EMA 20 with ATR 14 and multiplier 2; MFI 14; CMF 20; volume SMA 20; Ichimoku 9/26/52. These are the approved initial defaults for B02. Parameter overrides are allowed only within the bounds below and must be stored with each calculation.

The catalogue above is the initial approved baseline. It is additive: future indicators may be added through a separately reviewed versioned change; existing approved indicators and outputs must not be removed or silently redefined.

### Formula semantics — version 1

The implementation must use these definitions consistently; equivalent algebraic forms are acceptable only when golden vectors prove identical results under the numeric policy.

| Indicator | Version-1 calculation contract | Output |
|---|---|---|
| SMA(n) | Arithmetic mean of the latest n CLOSED close prices. | Price |
| EMA(n) | α = 2/(n+1); seed with SMA(n), then EMA = α·close + (1-α)·prior EMA. | Price |
| MACD(12,26,9) | EMA12(close) − EMA26(close); signal is EMA9 of MACD; histogram is MACD − signal. | Price |
| RSI(14) | Wilder RSI using gains/losses of close-to-close changes; seed averages with arithmetic means over 14 changes, then Wilder smoothing. | 0–100 |
| Stochastic(14,3,3) | Raw %K = 100·(close−lowestLow14)/(highestHigh14−lowestLow14); slow %K = SMA3(raw %K); %D = SMA3(slow %K). | 0–100 |
| Stoch RSI(14,14,3,3) | Apply 14-period RSI, then 14-period stochastic normalization over RSI values; smooth %K with SMA3 and %D with SMA3. | 0–100 |
| ADX(14) | Wilder +DM/−DM, true range, +DI/−DI, DX and Wilder-smoothed ADX. | 0–100 |
| CCI(20) | Typical price=(H+L+C)/3; (TP−SMA20(TP))/(0.015·mean absolute deviation over 20). | Dimensionless |
| Williams %R(14) | −100·(highestHigh14−close)/(highestHigh14−lowestLow14). | −100–0 |
| ROC(12) | 100·(close/close[12]−1). | Percent |
| Bollinger(20,2) | SMA20(close) ± 2·population standard deviation over the same 20 closes; middle band is SMA20. | Price |
| ATR(14) | True range=max(H−L, |H−priorClose|, |L−priorClose|); Wilder smoothing seeded by mean of 14 TR values. | Price |
| Keltner(20,14,2) | EMA20(close) ± 2·ATR14; middle line is EMA20. | Price |
| OBV | Start at zero at the beginning of the available contiguous calculation window; add volume when close rises, subtract when it falls, unchanged when equal. | Source volume units |
| VWAP | Cumulative ((H+L+C)/3 × volume) / cumulative volume, reset at 00:00 UTC; requires verified compatible volume units. | Price |

**VWAP session-completeness rule (fail-closed refinement):** A canonical UTC-day VWAP may be emitted only when the supplied contiguous calculation segment begins at 00:00 UTC for that day and the timeframe can represent intraday daily boundaries. A segment beginning mid-session (including after a detected gap) is `UNVERIFIED` until the next UTC reset; `1w` and `1M` inputs are `UNVERIFIED` because they cannot resolve daily session boundaries. Never label a partial-window cumulative value as the canonical daily VWAP.
| MFI(14) | Typical-price×volume flow; classify positive/negative flow by TP change; money ratio and 100−100/(1+ratio). | 0–100 |
| CMF(20) | Money-flow multiplier=((C−L)−(H−C))/(H−L); sum(multiplier×volume)/sum(volume) over 20 candles. A candle with H=L contributes zero money-flow volume; it does not invalidate other valid candles in the window. If every candle has H=L, or total volume is zero, return `NO_VARIATION`. | −1–1 |
| Volume SMA(20) | Arithmetic mean of the latest 20 CLOSED candle volumes. | Source volume units |
| Ichimoku(9,26,52) | Tenkan=(9-period high+low)/2; Kijun=(26-period high+low)/2; Span A=(Tenkan+Kijun)/2; Span B=(52-period high+low)/2. Spans are tagged to their source candle and plotted 26 periods forward only as a display transform; Tenkan and Kijun remain at shift 0. The output must expose per-value display shifts (`tenkan: 0`, `kijun: 0`, `span_a: 26`, `span_b: 26`); the legacy indicator-level shift is informational only. No future candle is read. | Price |

For any zero denominator or flat range (including RSI with no gains/losses, stochastic with equal high/low, CCI with zero deviation, VWAP with zero volume, or a CMF window where every candle has zero range or total volume is zero), return an explicit `NO_VARIATION` or `INSUFFICIENT_INPUT` status according to the case; never emit NaN, infinity, or a fabricated neutral value. In CMF, an individual zero-range candle contributes zero money-flow volume while the remaining valid candles continue to contribute normally. Rolling windows may not bridge missing intervals. OBV's zero origin is local to the explicitly recorded calculation window and must not be presented as an exchange-provided absolute value.


### Exact input dependency lineage

For each output candle, `input_candle_ids`, `input_count`, and `input_provenance` must describe the actual transitive candle dependencies of that output, not merely every earlier candle supplied to the calculation:
- Bounded rolling formulas (SMA, Stochastic, Ichimoku, CCI, Williams %R, Bollinger, MFI, CMF, and volume SMA) record only the exact rolling window. ROC records only the prior comparison candle and the current candle. MFI also includes the immediately preceding candle needed to classify the first positive/negative money-flow observation in its window.
- Recursive/cumulative formulas (EMA, MACD, ADX, RSI, Stoch RSI, ATR, Keltner, and OBV) retain the contiguous segment history required by their recursive seed/state.
- VWAP records only candles in the current UTC-day session; a mid-session/incomplete session remains UNVERIFIED as specified above.
- Derived candle parent IDs remain included in the flattened lineage and per-candle provenance. A gap resets dependencies; no candle before a gap may be included after the reset.
- Tests must assert exact first/last IDs and counts at multiple output positions, including warm-up, post-gap, and session-reset boundaries.

### Parameter bounds and numeric policy
- Period parameters: integer 2–1000; MACD fast period must be less than slow period. MACD signal period is 2–1000.
- Stochastic and Stoch RSI smoothing periods: integer 1–100; Bollinger/Keltner multipliers: positive decimal greater than 0 and at most 10.
- Ichimoku periods must be positive integers with conversion < base < span B; the approved defaults remain 9/26/52.
- Default closed-candle calculation only. Open candles may be displayed separately as OPEN raw market data but are excluded from indicator outputs, default snapshots, and derived candles. No provisional indicator mode is enabled.
- Use decimal arithmetic with a documented precision of 28 significant digits and ROUND_HALF_EVEN for final serialization; do not round intermediate rolling calculations. Serialize numeric outputs as canonical decimal strings. Any implementation unable to preserve this policy must fail closed rather than silently use binary-float approximations.
- VWAP resets at 00:00 UTC per UTC calendar day. It is emitted only where price-volume units and volume semantics are compatible and verified; otherwise return UNVERIFIED/INSUFFICIENT_INPUT, never a guessed VWAP.
- Warm-up is based on the longest dependency chain in the formula (including nested indicators); the first valid output is emitted only after all required closed candles exist.
- Each formula has a stable formula ID/version and golden vectors. Formula changes require a new version and never rewrite historical outputs.
- History is append-only at this stage: no automated pruning, destructive retention enforcement, or fabricated backfill. Provider/API history limits and local storage constraints must be surfaced explicitly; future retention changes require a reviewed additive policy.

## 6. Required service contract

Every read-only calculation result must include:
- `indicator_id`, `formula_id`, `formula_version`, and normalized parameters;
- exact market/instrument identity and market type;
- timeframe and input candle start/end;
- `source_ts`, `received_at`, `evaluated_at`, UTC offset, and `OPEN/CLOSED` input status;
- output value and unit, or an explicit non-value status such as `INSUFFICIENT_HISTORY`, `INVALID_INPUT`, `STALE`, or `UNVERIFIED`;
- input count, expected count where defined, missing intervals, provenance references, and quality limitations;
- calculation implementation version.

A missing value must remain null with a reason; it must never be converted to zero.

## 7. Persistence and migration policy

No migration is approved by this specification. Any future migration must: Before proposing one:
- inspect the exact current schemas and all call sites for `indicators` and `indicator_values`;
- determine whether additive columns/tables are necessary for formula version, parameters, input lineage, candle state, and provenance;
- preserve every historical migration and existing row;
- write a forward-only migration with upgrade/rollback-risk and legacy-row tests;
- do not populate historical provenance or formula versions by guessing.

## 8. Required tests

- Golden test vectors for every owner-approved indicator and parameter set.
- Determinism across repeated runs and stable ordering.
- Boundary tests for warm-up, first valid output, flat/zero-volume series, and numerical edge cases.
- Reject NaN, infinity, invalid OHLC relationships, negative volume, duplicate/out-of-order timestamps, and mixed market identities.
- Prove no future-candle leakage and no use of an unfinished candle in the closed-candle path.
- Missing-candle behavior and explicit gap-state propagation.
- Formula-version isolation; changing a formula version must not mutate prior results.
- Repository integration and migration-upgrade tests if persistence changes.
- Full regression on the exact PR head.

## 9. Definition of Ready — unresolved owner decisions

- Catalogue and defaults: APPROVED for the initial baseline in Section 5; future additions are additive and versioned.
- Parameter bounds, decimal precision and rounding: APPROVED as specified in Section 5.
- Open-candle policy: CLOSED candles only for all indicator calculations; provisional values disabled.
- History: no pruning or destructive retention policy is enabled; provider limits and storage constraints must be explicit.
- Formula golden vectors, output-unit metadata, and implementation-level verification remain implementation gates, not unresolved owner decisions.

Production implementation may begin against this approved baseline only after Unit 13's canonical input contract is implemented and all remaining engineering gates are satisfied. Safe default: no unsupported indicator output.

## 10. Acceptance boundary

Unit 10 remains `PENDING` until implementation acceptance. Acceptance requires the approved catalogue, deterministic golden tests, negative tests, validated Unit 13 input lineage, integration evidence where persistence/API is involved, full regression, exact-SHA reports, updated acceptance matrix, and append-only ledger entry. No forecast probability or trading recommendation is authorized.


## 2026-12-30 — Baseline reconciliation

This specification was rebased additively onto the post-Unit-06 main baseline. Unit 06 owner acceptance and its evidence remain preserved in the current main records. This documentation reconciliation does not change Unit 10 implementation or acceptance status.


## 2027-01-02 — Additive formula contracts: Fisher, Ultimate Oscillator, Force Index

The following indicator additions are version 1, provider-neutral, CLOSED-candle only, and do not modify earlier formula contracts.

| Indicator | Formula and defaults | Output / dependency |
|---|---|---|
| Fisher Transform (10) | Median price M=(H+L)/2; normalize X=2×((M−lowest(M,10))/(highest(M,10)−lowest(M,10))−0.5); recursively smooth V=0.33×X+0.67×V(previous), clamp V to [−0.999,0.999]; Fisher=0.5×ln((1+V)/(1−V))+0.5×Fisher(previous); trigger is previous Fisher. First row is withheld until a prior Fisher value exists. | Dimensionless; recursive contiguous-segment lineage. Equal rolling high/low returns NO_VARIATION; gaps reset recursion. |
| Ultimate Oscillator (7,14,28) | True Low=min(L, previous close), True High=max(H, previous close), Buying Pressure=close−True Low, True Range=True High−True Low. For each period P, average ratio=sum(BP,P)/sum(TR,P). UO=100×(4×avg7+2×avg14+avg28)/7. | INDEX_0_100; long window plus prior-close dependency (29 candles for default final outputs). Any zero denominator fails closed as NO_VARIATION. Periods must satisfy short < medium < long. |
| Force Index EMA(13) | Raw force=(close−previous close)×source volume; output is EMA(raw force,13), seeded by the first 13 valid force observations. | PRICE_TIMES_SOURCE_VOLUME; recursive contiguous-segment lineage. Volume unit and volume semantics must remain consistent; incompatible observations are UNVERIFIED and reset EMA readiness. |

These additions are wired to canonical Unit 11 school rules momentum.fisher_state, momentum.ultimate_oscillator, and momentum.force_index using actual Unit 10 IndicatorPoint outputs. Deterministic tests and exact-head CI remain required acceptance evidence; no predictive-edge, production, or LIVE claim follows from formula implementation alone.
