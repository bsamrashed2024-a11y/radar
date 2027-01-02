# Unit 14 — Backtesting and Model Validation

**Batch:** B06 (paired with Units 18 and 19)  
**Specification:** DRAFT BASELINE — DEPENDENCY GATED  
**Implementation:** NOT STARTED  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## Purpose and boundary
Evaluate versioned, read-only strategy hypotheses against historically available evidence. Backtesting is a measurement system, not a trading service. It must not place orders, access private exchange accounts, or present simulated fills as actual execution. TEST_FIXTURE data is for tests only and cannot produce user-facing performance claims.

## Dependencies
Implementation requires accepted contracts from Units 10, 11, 12 and 13 and all market/cost inputs actually consumed. Units 07/08, 09 and 15–17 may be used only within their accepted scopes. Unit 19 scoring/calibration semantics are required for score-based hypotheses. No dependency may be replaced with mock or guessed data.

## Dataset manifest and point-in-time integrity
Every run pins run ID, code SHA, strategy ID/version, parameters hash, instrument/market universe snapshot, source IDs, source/received/evaluation timestamps, data states, candle/timeframe/formula versions, lineage, contract/quote/settlement units, dataset bounds, missing intervals, corrections, costs, execution assumptions and benchmark definition.

Historical evaluation may use only information available at the simulated decision time. Revised macro vintages, late news, future-confirmed pivots, future universe membership and post-event labels must not leak backward. Missing or stale required inputs invalidate affected intervals; gaps are never silently filled.

## Universe and survivorship
Use point-in-time universe snapshots, not the current token list projected backward. Include delisted, failed, renamed and migrated instruments only when identity and history are verifiable. Preserve listing/delisting times, contract migrations, symbol collisions and coverage gaps. A surviving-only sample must never be described as the full historical market.

## Execution and fill model
Every run declares its supported mode: conservative OHLCV approximation, validated order-book replay, or verified trade-tick replay. A model cannot claim queue position, intrabar path, market impact or partial-fill realism without corresponding evidence. If a candle touches both stop and target and path is unknown, use a documented conservative rule or mark AMBIGUOUS; never choose the favorable path.

Limit/market/stop behavior, latency, gaps, partial/rejected fills, precision, lot size, minimum notional and venue constraints are versioned. Unsupported execution semantics block the run or make results explicitly partial.

## Cost model
Declare fees, maker/taker tier, spread, slippage, funding, borrow, conversion and applicable costs with source/version and correct timing/units. Unknown material costs block net-performance claims. No default leverage, account balance, risk budget or position size is invented.

## Validation
Use chronological train/validation/test splits, walk-forward evaluation and documented embargo/gap rules. Never shuffle time series. Prevent label, pivot, overlapping-target and revised-vintage leakage. Keep an untouched out-of-sample holdout. Record all parameter searches and trials to expose multiple-testing risk. Compare with declared passive and risk-matched baselines. Require owner-approved sample-size policy; insufficient samples return INSUFFICIENT_EVIDENCE.

## Metrics and reports
Potential metrics include net return, volatility, drawdown, Sharpe/Sortino with stated assumptions, win/loss distribution, profit factor, turnover, exposure, holding time, trade count, costs and benchmark-relative performance. Each metric defines formula, unit, annualization and missing-data behavior. A score is not a future probability. Probability/calibration requires independent out-of-sample samples, reliability analysis, confidence intervals and model-risk disclosure.

Reports pin data/code/strategy versions, assumptions, exclusions, costs, sample size, benchmark, coverage, warnings and limitations. Historical reports are immutable; changed formulas or assumptions create a new run.

## Required tests
No-look-ahead and point-in-time vintage; closed-candle eligibility; gap/stale/partial handling; delisted assets and survivorship; fee/spread/slippage/funding/borrow; contract-unit mismatch; ambiguous stop/target; conservative fills; partial/rejected fills; chronological split and embargo; parameter-search accounting; benchmark comparability; insufficient-sample fail-closed; deterministic replay; corrupted provenance; report-to-SHA linkage; exact-head regression.

## Definition of Ready and acceptance
Implementation is blocked until Units 10, 11, 12 and 13 are accepted and required market/cost/execution inputs have accepted contracts. Unit 14 remains PENDING until supported execution modes, costs, chronological validation, negative tests, reproducible reports and owner acceptance are complete. No trading execution or profitability guarantee is authorized.


## Integrated runtime increment — 2027-01-01

Added `backend/radar/backtesting/splits.py` and `backend/tests/test_unit_14_backtesting_splits.py`.

This increment implements chronological train/validation/test partitioning with:
- Strictly ordered UTC boundaries and configurable embargo gaps.
- Observed-time and available-time checks; records ingested after a partition end are excluded, not backfilled into that historical view.
- Immutable evidence/source lineage in each partition.
- Duplicate record/evidence rejection and deterministic ordering.
- Explicit exclusion reasons for records outside the selected windows or not available by partition end.

This is a temporal dataset-splitting primitive only. It does not execute strategy simulations, model fills, fees, spread, slippage, funding, borrow, stops/targets, benchmarks, returns, drawdown, win rate or probability. It must not be described as completed backtesting. Full Unit 14 remains NOT ACCEPTED pending accepted strategy and cost contracts, conservative fill simulator, survivorship controls, parameter-search accounting, walk-forward replay, reproducible reports and owner acceptance.
