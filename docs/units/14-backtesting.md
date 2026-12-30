# Unit 14 — Backtesting and Model Validation

**Batch:** B06 (paired with Units 18 and 19)  
**Specification status:** DRAFT — OWNER / TECHNICAL REVIEW REQUIRED  
**Implementation status:** NOT STARTED — NO ACCEPTANCE  
**Dependencies:** accepted Units 03–13 and 15–17 as applicable; Unit 11/12 strategy contracts; B01 market-integrity limits.  
**Governance:** FREE-FIRST; BASELINE-MASTER-LOCKED + ADDITIVE ONLY.

## 1. Purpose and scope

Evaluate versioned strategies on historical, point-in-time evidence without look-ahead, survivorship or data leakage. Backtesting is research evidence, not proof of future performance and not a live trading engine.

Unit 14 does not collect missing historical data, invent delisted symbols, execute orders, guarantee fills, or produce calibrated probabilities. It consumes immutable candles, source lineage, strategy definitions, fee/slippage assumptions and approved benchmarks.

## 2. Dataset and experiment manifest

Every run must persist:
- immutable experiment ID, code SHA, engine version, strategy/school/formula versions;
- instrument universe snapshot and inclusion/exclusion rules as known at the historical time;
- candle/source IDs, origin/state, timestamps, quality, gap and completeness status;
- train/validation/test windows and walk-forward split definitions;
- benchmark identity and version;
- fee, spread, slippage, funding/borrow and fill assumptions, each explicitly classified as observed or hypothetical;
- random seed where stochastic methods are used;
- run parameters, environment and output report hash.

Missing historical universe membership or delisting information must be disclosed; do not claim survivorship-free testing without evidence.

## 3. Execution and accounting model

Model entries/exits only after their signal becomes available. Default fills must be conservative and documented; no use of candle high/low in a way that assumes an impossible intrabar order. Apply fees and slippage consistently. Funding, borrow, short availability, leverage, margin and liquidation must remain disabled unless their raw data and contract semantics are verified and separately approved.

A candle's close cannot be used to decide and fill at the same close unless the execution convention explicitly models that timing and evidence supports it.

## 4. Validation methodology

Require chronological train/validation/test separation and walk-forward evaluation. Prevent parameter tuning on the final holdout. Report sample count, period coverage, missing data, exposure, turnover, fees, slippage, drawdown, volatility, benchmark comparison and sensitivity to assumptions.

Small samples, short periods, high concentration or missing regimes must result in `INSUFFICIENT_EVIDENCE`, not a performance claim. Report distributions and uncertainty honestly; do not convert metrics into a probability of future profit.

## 5. Leakage and bias controls

Explicitly guard against:
- future candle and future indicator leakage;
- revised macro/news/event vintage leakage;
- survivorship and delisting bias;
- duplicate or correlated evidence;
- selection bias and repeated holdout tuning;
- impossible fills, hidden spread/fees and optimistic slippage;
- cross-symbol contamination and timezone/interval misalignment;
- data gaps bridged by interpolation or forward-fill without approved policy.

## 6. Required outputs

A report includes exact manifest, strategy and data versions, sample size, temporal splits, excluded periods/symbols, assumptions, costs, benchmark, performance and risk statistics, sensitivity analysis, warnings and reproducibility instructions. Every output links to input lineage.

## 7. Tests and acceptance

Tests must include synthetic leakage traps, future-data rejection, same-bar fill traps, revised-vintage traps, delisted/missing-universe cases, gaps, duplicate candles, fee/slippage application, funding/contract mismatch, insufficient sample, split boundaries and reproducible reruns.

Acceptance requires deterministic engine tests, independent golden cases, integration with actual historical-data boundaries, full regression, exact-head artifacts, leakage/bias report and explicit owner acceptance. No strategy ranking, opportunity probability or live performance claim is enabled by this unit alone.
