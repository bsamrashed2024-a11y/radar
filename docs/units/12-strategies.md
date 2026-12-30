# Unit 12 — Strategy Library and Risk Rules

**Batch:** B04 (paired with Unit 11)  
**Specification:** DRAFT BASELINE — DEPENDENCY GATED  
**Implementation:** DISABLED TEMPLATE CATALOG ONLY — STRATEGY EXECUTION DEPENDENCY-GATED  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## 1. Purpose
Convert accepted analytical evidence into versioned strategy hypotheses with explicit entry, exit, invalidation and risk rules. This is a research/read-only unit: it does not place orders, connect to private exchange accounts or promise returns.

Initial library target: at least 12 distinct strategy templates. Fixed inputs and parameters must produce deterministic results.

## 2. Scope
Versioned strategy catalog; entry/exit/stop/risk schemas; dependencies on schools, indicators and timeframes; explicit fee/spread/slippage/funding assumptions; read-only candidate evaluation; deterministic and negative tests; hand-off to Unit 14.

Excluded: automated trading, private account credentials, order placement, portfolio allocation, backtest performance claims (Unit 14), and uncalibrated success/profit probabilities.

## 3. Initial catalog — 12 templates
1. TREND_PULLBACK — confirmed trend followed by pullback to a declared reference.
2. BREAKOUT_RETEST — confirmed structure break followed by retest and invalidation.
3. RANGE_MEAN_REVERSION — range reversion with explicit range-validity and stop.
4. MOMENTUM_CONTINUATION — continuation after momentum and volatility/liquidity checks.
5. VOLATILITY_SQUEEZE_EXPANSION — compression followed by confirmed expansion.
6. VWAP_RECLAIM — session VWAP reclaim/loss with verified volume semantics.
7. ICHIMOKU_TREND — multi-component cloud/trend alignment using closed candles.
8. RSI_DIVERGENCE_REVERSAL — divergence with confirmed swings and no future pivot leakage.
9. SUPPORT_RESISTANCE_REACTION — level reaction with exact invalidation.
10. MULTI_TIMEFRAME_ALIGNMENT — higher-timeframe regime plus lower-timeframe trigger, aligned by close time.
11. FUNDING_OI_EXTREME — derivatives hypothesis only with valid contract units, population and freshness.
12. PAIRS_SPREAD_REVERSION — spread/z-score only after cointegration/stationarity and pair comparability gates.

These are strategy families, not unconditional signals. No template is enabled until required inputs and risk parameters are configured. Additions and rule changes are versioned.

## 4. Mandatory strategy definition
Every strategy version must define:
- stable strategy ID/version, name and status;
- eligible instruments, market types, venues and timeframes;
- required Unit 10 indicator/formula versions and Unit 11 school versions;
- exact entry and exit predicates and the evaluation boundary;
- stop/invalidation rules and optional take-profit/scale-out rules;
- position-sizing interface and caller-supplied risk budget; no hardcoded account balance;
- fee, spread, slippage, funding and borrow-cost inputs where applicable;
- cooldown, duplicate-signal and re-entry policy;
- maximum signal age and stale-input behavior;
- output LONG_CANDIDATE, SHORT_CANDIDATE or NO_TRADE with reason codes, never an order;
- complete evidence lineage, timestamps, parameter schema and rule version.

## 5. Risk contract
- A strategy cannot emit a candidate without a stop/invalidation condition.
- Missing stop, invalid risk distance, stale inputs, unknown costs or incompatible units produce NO_TRADE with a reason.
- Position sizing is a pure calculation from caller-supplied risk budget, stop distance, contract multiplier and verified units. It does not read or store private account balances.
- Leverage is disabled by default; Unit 12 produces no leverage recommendation.
- Fees, slippage, spread, funding and borrow costs are explicit inputs or UNKNOWN. Unknown costs block performance claims and backtest eligibility.
- Risk-per-trade, exposure caps, leverage and numeric guardrails remain OWNER_DECISION_REQUIRED. No hidden defaults.
- Strategies do not infer risk tolerance, account size or objectives.

## 6. Time and look-ahead
Closed candles only. Higher-timeframe inputs are unavailable until their actual close is eligible. Pivot/swing/divergence rules account for confirmation delay and cannot read future bars. Gaps are not filled. Every evaluation records as_of, input timestamps, age and versions. Rule changes create new immutable versions.

## 7. Integration
Unit 10 supplies indicator values/statuses; Unit 13 supplies canonical candles/lineage; Unit 11 supplies method outputs/conflicts. Units 07/08 are optional only within accepted limited scope. Unit 09 and Units 15–17 are optional filters only after acceptance. Unit 14 consumes immutable strategy versions and owns all backtest metrics. Outputs remain read-only.

## 8. Persistence and API
No migration is approved. Re-audit schema/API/repositories at the implementation SHA. If persistence is necessary, use forward-only additive migrations, preserve legacy records and store rule versions/lineage. Never persist guessed costs or risk parameters as defaults.

## 9. Required tests
Catalog/schema/version validation; positive and negative golden vectors for all 12 templates; missing stop, zero/negative risk distance, unknown cost and stale-input fail-closed behavior; no-look-ahead for pivots/divergence/multi-timeframe alignment; fee/slippage/funding semantics; market/contract/pair comparability; duplicate/re-entry/cooldown behavior; deterministic outputs; Unit 14 hand-off; exact-SHA full regression.

## 10. Definition of Ready and acceptance
Implementation is blocked until Units 10, 11 and 13 contracts are accepted. Unit 12 remains PENDING until all 12 templates have exact rules, inputs, exits/stops, cost semantics, negative tests and golden vectors; risk decisions are resolved or safely disabled; integration/full regression pass on exact SHA; and acceptance matrix plus append-only ledger are updated.


## Catalog-only preparation

The 12 stable strategy template IDs are registered in backend/radar/b04/catalog.py with immutable metadata only. Every template remains DEPENDENCY_GATED_DISABLED; no entry/exit rules, risk defaults or candidate signals exist. See docs/units/12-ACCEPTANCE-RECORD.md.
