# Unit 12 — Strategy Engine

**Batch:** B04 (paired with Unit 11 — Analysis Schools)  
**Specification status:** DRAFT — OWNER / TECHNICAL REVIEW REQUIRED  
**Implementation status:** PARTIAL RUNTIME — INTEGRATED BRANCH PR #127 — NOT ACCEPTED  
**Dependencies:** Unit 11 plus Units 10 and 13 ACCEPTED — LIMITED SCOPE; consume only their documented deterministic contracts. Source quality from Units 03–08 remains mandatory.  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST STUDENT MODE.

## 1. Purpose and exclusions

Convert explicit, versioned analytical rules into deterministic strategy plans with entry conditions, invalidation, exit conditions and risk constraints. A strategy is a testable decision recipe, not a promise of profit or a live order.

The product target is at least **12 distinct strategy definitions**. Parameter variants alone do not count as distinct strategies. Strategy evaluation is read-only and must not place orders or connect to exchange trading endpoints.

## 2. Strategy definition contract

Every strategy must include:
- stable strategy ID, name, category, semantic version and lifecycle status;
- referenced Unit 11 school IDs and exact accepted versions;
- eligible instrument/market types, timeframes and candle-close policy;
- entry conditions, confirmation requirements and expiry;
- explicit invalidation conditions;
- exit conditions: target, trailing/structure exit, time exit and emergency invalidation where defined;
- stop/risk boundary and maximum permitted exposure only when supplied by an approved risk policy;
- fee, spread and slippage assumptions for research/backtesting, each versioned and source-labelled;
- cooldown, duplicate-signal suppression and state-reset semantics;
- missing-data behavior, evidence lineage, explanation and known failure modes.

No strategy may invent a stop distance, risk budget, leverage, fee, fill or position size. Missing owner-approved risk policy means the relevant strategy output is `BLOCKED_POLICY_REQUIRED`.

## 3. Minimum strategy coverage

The registry must support at least 12 distinct families, selected from trend-following, breakout, pullback, mean-reversion, momentum, volatility expansion/contraction, range trading, multi-timeframe confirmation, volume-confirmed continuation, structure-based reversal, event-aware avoidance and regime-filtered variants. Each must have meaningfully distinct entry/exit logic and independent tests.

## 4. Runtime output

A strategy evaluation returns:
- strategy ID/version and school dependency versions;
- instrument, market, timeframe and evaluation `as_of`;
- state: `READY`, `NO_SETUP`, `BLOCKED_INPUT`, `BLOCKED_POLICY_REQUIRED`, `STALE`, `CONFLICTED`, or `ERROR`;
- entry condition findings, invalidation, exit logic and risk-policy reference;
- exact source/indicator/school evidence IDs and timestamps;
- explicit assumptions for fees/slippage, without presenting assumptions as observed values;
- human-readable explanation and limitation list.

A READY setup is not an instruction to trade. It must not be described as a recommendation, expected return or probability.

## 5. Temporal and safety invariants

- No look-ahead: all conditions must be computable from information available at the evaluation timestamp.
- Closed-candle default; intrabar strategy modes are experimental and disabled by default.
- State machines must be deterministic, idempotent and reset on identity changes or invalid data gaps.
- Conflicting school outputs remain visible; a strategy cannot cherry-pick the favorable school while hiding contradictory evidence.
- Never infer short availability, borrow costs, funding, margin, leverage or liquidation rules.
- No order placement, private exchange credentials, wallet custody or autonomous execution.

## 6. Tests

Cover positive and negative entry transitions, invalidation, exits, gap/reset, duplicate evaluation, replay, missing/contradictory schools, stale/future inputs, fee/slippage assumptions, unsupported market type, no risk policy, and version migration. Property-style deterministic tests should verify state-machine invariants and absence of future-data access.

## 7. Acceptance gates

- At least 12 distinct strategies, each versioned and fully specified.
- Every strategy references reproducible Unit 11 outputs and accepted Unit 10/13 contracts.
- Entry, invalidation, exit and risk boundaries are explicit and explainable.
- Deterministic unit, negative, integration and full-regression evidence tied to exact SHA.
- Backtest evaluation is not claimed until Unit 14 passes its own gates.
- No probability/confidence percentages until Unit 19 calibration is complete.
- Owner acceptance is recorded separately; specification approval is not implementation acceptance.

## 8. Owner decisions

Risk budgets, stop/target defaults, allowed market types, default fees/slippage, signal expiry, alert thresholds and retention are `OWNER_DECISION_REQUIRED` unless already specified in an approved decision record. No defaults are invented in code.


## Unit 09 evidence input — BSAM ALARYQY

BSAM ALARYQY may consume public on-chain observations only as a separately identified evidence family. A large transfer is not proof of accumulation, distribution or intent. Every on-chain finding must include chain/block identity, source and adapter version, observed quantity/unit, confirmation/finality, as-of time, coverage, label provenance, alternative explanations and invalidation. Missing wallet-label coverage, stale indexer data, reorg uncertainty or unavailable valuation must block or downgrade the relevant finding; never substitute zero or a bullish/bearish default. Unit 09 is specification-only / NOT ACCEPTED, so production strategy output must mark this family ADAPTER_REQUIRED until its gates pass.


## 8. Integrated runtime increment — 2027-01-01

The integrated branch `integration/units-09-26` adds `backend/radar/analytics/strategies.py` and `backend/tests/test_unit_12_strategies.py`.

Implemented in this slice:
- Versioned registry of 12 meaningfully distinct strategy templates (trend, breakout, pullback, mean reversion, momentum, volatility squeeze, range, multi-timeframe, volume continuation, structure reversal, event avoidance, regime-filtered).
- Evaluator consumes the Unit 11 `OwnerSchoolResult` and explicit, lineage-bearing condition evidence; it does not recalculate upstream indicators or infer conditions from prose.
- Rejects unknown/duplicate conditions, duplicate evidence, future timestamps, invalid timeframes, missing lineage and malformed freshness limits.
- Preserves school status and family availability; PARTIAL/BLOCKED/CONFLICTED school results cannot become a ready strategy.
- Explicit entry, invalidation and exit findings are returned with evidence/source lineage.
- No probabilities, returns, fills, position sizes, leverage, fee assumptions or orders are generated.

Important fail-closed boundary:
- Every otherwise-qualified entry remains `BLOCKED_POLICY_REQUIRED` because an independently verifiable owner-approved risk-policy contract is not yet integrated. A caller-supplied string is deliberately not accepted as proof of approval.
- This registry is a research/runtime foundation, not evidence that all 12 strategies have validated live signal adapters, historical performance or calibrated confidence.

Remaining Unit 12 work: wire each strategy to validated school/indicator outputs; add explicit owner-approved risk-policy registry and versioned cost/slippage assumptions; implement deterministic strategy lifecycle/replay/cooldown semantics; test point-in-time invariants against Units 14 and 19; complete independent review and owner acceptance.
