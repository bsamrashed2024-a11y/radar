# Unit 11 — Analysis Schools

**Batch:** B04 (paired with Unit 12 — Strategy Engine)  
**Specification status:** DRAFT — OWNER / TECHNICAL REVIEW REQUIRED  
**Implementation status:** NOT STARTED — NO ACCEPTANCE  
**Dependencies:** Units 10 and 13 are ACCEPTED — LIMITED SCOPE; consume only their documented deterministic closed-candle/timeframe contracts. Units 03–06 source/provenance contracts remain mandatory, and no unsupported LIVE/API/UI capability may be inferred.  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST STUDENT MODE.

## 1. Purpose and boundary

Provide a versioned catalogue of reproducible analytical schools and methods. A school is an explicit, inspectable interpretation framework over validated evidence; it is not an autonomous source, a price feed, a guarantee, or a trade instruction.

The registry must support the product target of at least **50 distinct schools/method families**. Catalogue breadth must not be represented as 50 independently validated predictive models. Each entry carries its own evidence requirements, rule version, output state and limitations.

Unit 11 does not collect market data, infer missing values, execute trades, calculate portfolio sizing, or publish calibrated probabilities. It consumes validated candles, indicators and source-quality metadata from upstream units.

## 2. Required school record

Every school definition must be immutable/versioned and include:
- stable `school_id`, display name, family/category, semantic version and enabled/deprecated state;
- rule expression or deterministic evaluator identifier, parameters and parameter-schema version;
- required inputs by indicator ID, timeframe, market type, candle-closed requirement and minimum history;
- input provenance references, source timestamps, received/evaluation timestamps, origin, data state, freshness/completeness and quality state;
- warm-up and reset behavior across gaps, missing values, symbol changes and timeframe changes;
- output schema: `READY`, `INSUFFICIENT_HISTORY`, `UNVERIFIED`, `STALE`, `CONFLICTED`, `NOT_APPLICABLE`, or `ERROR`;
- explainability payload naming every rule evaluated, observed value, threshold, result and reason;
- explicit limitations, invalidation conditions and test vectors.

Unknown or invalid input must fail closed; it must never be silently converted to zero, neutral, bullish or bearish.

## 3. Catalogue coverage

The catalogue is expected to cover multiple independent families, including:
1. trend and trend-strength;
2. momentum and rate-of-change;
3. volatility and range expansion;
4. support/resistance and price structure;
5. volume and participation;
6. market breadth and relative strength;
7. mean reversion;
8. breakout and continuation;
9. multi-timeframe confluence;
10. market-regime classification;
11. candlestick/price-action pattern families;
12. market microstructure inputs only when upstream quality gates permit.

The catalogue must reach at least 50 separately versioned school/method definitions before product-wide completion. Similar parameter variants must not be counted as distinct schools merely to inflate the count. Each school must have a distinct rule contract and tests.

## 4. Determinism and temporal integrity

- Evaluate only closed candles unless a school explicitly declares an experimental intrabar mode; such mode must be disabled by default and visibly labelled.
- Every input must be available at the evaluation `as_of` time. No future candle, future revision, later event, or hindsight label may leak into the result.
- Align multi-timeframe inputs using Unit 13 canonical intervals and preserve the source candle IDs and formula versions.
- Reset state at data gaps according to the school contract; never bridge a gap silently.
- Decimal arithmetic is required for deterministic numeric thresholds where applicable.
- Results must be reproducible from the same immutable input snapshot and definition version.

## 5. Output contract

Each evaluation returns:
- school ID/version and evaluator version;
- instrument/market identity and timeframe;
- evaluation timestamp and exact evidence/input IDs;
- rule-by-rule findings with observed values, units and thresholds;
- final categorical interpretation only when all mandatory rules are evaluable;
- confidence state as a qualitative data-quality label, not an uncalibrated percentage;
- missing/contradictory evidence and limitations;
- stable result ID suitable for audit and downstream Unit 12 consumption.

Contradictory schools must remain separate findings. Unit 11 must not force a consensus or hide disagreement.

## 6. Negative tests

Required cases include: missing input, stale/future timestamp, open candle, mismatched instrument, mismatched timeframe, invalid unit, NaN/infinite value, insufficient warm-up, gap-crossing window, contradictory evidence, duplicate source evidence and a rule-definition version change. Tests must prove that unsupported input never becomes a valid directional output.

## 7. Acceptance gates

- Registry contains at least 50 genuinely distinct, versioned definitions.
- Every definition has machine-readable input/output contracts, explainability and deterministic fixtures.
- Formula/timeframe lineage is traceable to Units 10 and 13.
- Unit tests, negative tests, integration tests and full regression pass on the exact SHA.
- No numeric probability or performance claim without Unit 14 out-of-sample validation and Unit 19 calibration.
- No public API, UI, AI write tool or trade execution is implied by this specification.
- Acceptance remains separate from implementation and requires the project owner's explicit decision.

## 8. Unresolved owner decisions

Any school-specific thresholds, default timeframes, alert severity, retention, catalogue prioritization and user-configurable parameter bounds not already approved remain `OWNER_DECISION_REQUIRED`. Use conservative disabled/unverified defaults rather than inventing values.


## Unit 09 on-chain evidence dependency

The school catalogue may consume Unit 09 only through its versioned, read-only evidence contract. Whale/transfer observations are not direct buy/sell signals; exchange-flow and wallet labels require explicit coverage, provenance, as-of and counter-evidence. Correlated on-chain features must not be double-counted. Unit 09 is currently specification-only / NOT ACCEPTED; rules requiring it remain ADAPTER_REQUIRED or BLOCKED until an accepted adapter exists.


## Implementation progress — 2027-01-01 (append-only)

**Current implementation status:** PARTIAL — NOT ACCEPTED. This entry supersedes the earlier NOT STARTED status above without deleting the original specification history.

Added backend/radar/schools/engine.py and package exports, with five explicitly versioned research-only definitions: SMA alignment, RSI zones, ROC direction, MACD state and ADX strength. The evaluator consumes Unit 10 IndicatorPoint contracts, requires READY outputs, formula ID/version, non-empty input candle lineage and source/evaluation/received/interval-end timestamps no later than as_of. It exports source IDs, formula IDs and input count; ADX reads Unit 10's actual adx value field. Freshness remains UNASSESSED and production_eligible=false.

Tests added in backend/tests/test_unit_11_school_engine.py cover core interpretations, missing inputs, duplicate evidence, future evidence, non-ready/unversioned inputs, invalid numbers, contradictory findings, ADX field semantics and audit lineage. B02 includes a dedicated Unit 11 job. The exact-head CI result is pending at the time of this entry.

**Remaining acceptance gaps:** only 5 of at least 50 genuinely distinct schools exist; no approved catalogue breadth/owner thresholds, no stable persisted evaluation ID, no complete state taxonomy (STALE/CONFLICTED/NOT_APPLICABLE/ERROR), no direct Candle/Unit 13 multi-timeframe adapter, no gap-crossing integration acceptance, and no Unit 12 production composition. Do not mark accepted or production-ready.


## Canonical registry reconciliation — 2027-01-01 (append-only correction)

The authoritative Unit 11 catalogue is backend/radar/analytics/school_signals.py, not the supplementary prototype under backend/radar/schools/. SCHOOL_RULES contains at least 50 unique, versioned rule IDs (asserted by test_unit_11_school_expansion.py). Its pure evaluator is evaluate_school_signal; the evidence gate is backend/radar/analytics/schools.py; the Unit 10/Candle bridge is evaluate_indicator_school. The integrated owner framework BSAM ALARYQY remains separately implemented in owner_school.py and preserves the 12 evidence families without forcing consensus.

The new backend/radar/schools/engine.py is explicitly isolated under prototype.* IDs and is supplementary research code only. Its 16 entries are NOT counted toward the canonical 50 and are not the authoritative Unit 11 catalogue.

B02 has been expanded to run the canonical registry, school expansion, Unit 10 indicator integration, evidence gate, owner-school tests, and supplementary prototype tests together. Earlier notes in this document describing the five-entry prototype as the sole catalogue, or stating 5/50, are superseded by this correction.

**Current Unit 11 status remains PARTIAL — NOT ACCEPTED.** The canonical 50-rule registry exists, but not all 50 rules have a validated Unit 10 adapter; unwired rules deliberately fail closed with adapter-required errors. Multi-timeframe confluence, full invalidation/persistence and exact-head integrated acceptance remain outstanding. A registry count alone is not acceptance.
