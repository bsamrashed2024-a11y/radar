# Unit 12 — Strategy Engine

**Batch:** B04 (paired with Unit 11 — Analysis Schools)  
**Specification status:** DRAFT — OWNER / TECHNICAL REVIEW REQUIRED  
**Implementation status:** NOT STARTED — NO ACCEPTANCE  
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


## 9. Owner strategy — BSAM ALARYQY

**Strategy name:** `BSAM ALARYQY`  
**Stable strategy ID:** `bsam.alaryqy.strategy`  
**Initial version:** `1.0.0`  
**Lifecycle:** `RESEARCH_ONLY` until the acceptance gates below pass.  
**Primary analytical dependency:** the proprietary `BSAM ALARYQY` school defined in Unit 11 (`owner.integrated_radar` compatibility ID).

This is the owner's distinct, multi-evidence strategy, not a cosmetic alias for another strategy and not a parameter variant counted toward the 12-strategy minimum. It must preserve all 12 Unit 11 evidence families and the individual school findings, and it must not hide contradictory evidence to manufacture a bullish or bearish consensus.

### Strategy pipeline

1. **Instrument identity and eligibility:** verify asset identity, market, venue, listing state, instrument type and available history. Unknown identity or unsupported market blocks evaluation.
2. **Market regime:** determine trend/range/transition/high-volatility state using only validated historical observations.
3. **Multi-timeframe structure:** evaluate closed-candle structure and alignment; disagreements remain explicit.
4. **Participation and liquidity:** examine volume semantics, spread/depth/market impact and liquidity quality; thin or suspect markets can block a setup.
5. **Derivatives and positioning:** use open interest, funding, basis, liquidations and long/short data only when source semantics and freshness are verified; never infer missing values.
6. **On-chain, supply and token risk:** consider holder concentration, unlocks, contract and network evidence only when independently sourced and identity-matched.
7. **News, sentiment, macro and events:** include timestamped, source-attributed evidence; unverified headlines cannot independently trigger a directional forecast.
8. **Challenge and contradiction pass:** detect stale data, source disagreement, manipulation indicators, correlation breakdown and event risk. Preserve each finding and block when required.
9. **Setup state machine:** emit a versioned research setup with trigger, confirmation, invalidation, expiry and exit conditions. All risk/position boundaries require an accepted owner risk policy.
10. **Outcome tracking:** record the forecast before the outcome window, then resolve it against the predeclared reference and scoring rules without retroactive edits.

### Output contract

Each evaluation records strategy/rule versions, instrument identity, `as_of`, forecast horizon, expected direction or `NO_DIRECTIONAL_EDGE`, evidence and source IDs, family-level findings, data quality, conflicts, trigger, invalidation, expiry, assumptions and a reproducible explanation. If required evidence is missing, stale, conflicted or unverified, the output is `BLOCKED` or `أدلة غير كافية`, not a fabricated forecast.

Probability fields remain absent until Unit 19 calibration has passed. A data-quality confidence indicator must never be presented as probability of price movement. No order execution, personalized financial instruction, guaranteed return or guaranteed superiority is permitted.

### Comparative validation and superiority claim

The owner's ambition is to make this strategy outperform other analytical schools. That is a research target, not an established result. Any claim of superiority must be earned by a pre-registered comparison:
- identical asset universe, timestamps, horizons, candle availability and test periods for every comparator;
- time-ordered walk-forward and untouched out-of-sample evaluation, with leakage and survivorship controls;
- simple baselines and the relevant Unit 11 schools/strategies included, not selected only after seeing results;
- fees, spread, slippage, liquidity and unavailable fills included under identical assumptions;
- directional metrics, calibration metrics when probabilities are eventually permitted, coverage/abstention rate, drawdown and risk-adjusted results reported together;
- confidence intervals, sample counts, regime-by-regime breakdowns and failure cases published;
- versioned forecasts stored before outcomes, with no retrospective rule tuning on the final test set.

The strategy may be described as outperforming a comparator only when the predeclared out-of-sample evidence supports that specific comparison and independent review confirms reproducibility. If results are inconclusive, the correct label is `NO_PROVEN_SUPERIORITY`.

### Implementation gates

The named strategy remains `RESEARCH_ONLY` until Unit 11 is accepted for its defined evidence scope, Unit 10/13 dependencies are accepted for the consumed contracts, Unit 14 historical validation and Unit 19 calibration gates are satisfied where applicable, risk-policy decisions are approved, and exact-head integration/regression evidence plus owner acceptance are recorded. The name is approved; performance and operational readiness are not.
