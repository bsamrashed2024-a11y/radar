# Unit 11 — Analysis Schools and Evidence-Based Methods

**Batch:** B04 (paired with Unit 12)  
**Specification:** DRAFT BASELINE — DEPENDENCY GATED  
**Implementation:** DISABLED CATALOG REGISTRY ONLY — METHOD EXECUTION DEPENDENCY-GATED  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## 1. Purpose
Provide a catalog of analytical schools that inspect the same instrument through versioned, reproducible methods. A school is not a trade recommendation. Its output must be reproducible from declared inputs, rules, parameters and evidence lineage.

The initial product target is 50 schools/method families. Catalog presence does not imply executable support: missing inputs remain ADAPTER_REQUIRED, UNTESTED or INSUFFICIENT_INPUT.

## 2. Scope
- Versioned catalog of 50 analytical methods.
- Machine-readable definitions: required inputs, timeframe, parameters, rules, outputs and failure semantics.
- Read-only analysis using eligible closed candles and verified inputs.
- Evidence lineage, timestamps, source quality, missing-input and conflict reporting.
- Deterministic fixtures, golden examples, negative tests and read-contract design.

Excluded: strategy execution (Unit 12), order placement, portfolio allocation, paid data sources, and forecast probabilities before calibration and out-of-sample validation.

## 3. Initial catalog — 50 method families

### Price, trend and chart structure
1. DOW_TREND — Dow trend/market structure.
2. ELLIOTT_WAVE — Elliott wave structure; interpretive counts must be explicitly qualified.
3. WYCKOFF — accumulation/distribution phases.
4. GANN_GEOMETRY — Gann angle/time-price methods with explicit conventions.
5. FIBONACCI_RETRACEMENT — retracement levels from declared swing anchors.
6. FIBONACCI_EXTENSION — extension levels from declared swing anchors.
7. CLASSICAL_CHART_PATTERNS — versioned geometric pattern rules.
8. CANDLESTICK_PATTERNS — named patterns with exact OHLC definitions.
9. PRICE_ACTION — swing, break, retest and rejection rules.
10. TREND_CHANNELS — regression/parallel channels with fit diagnostics.

### Volume, auction and order flow
11. VOLUME_PROFILE — volume-at-price where source granularity supports it.
12. MARKET_PROFILE_TPO — time-price opportunity profile.
13. VWAP_AUCTION — session VWAP and deviation context.
14. ORDER_FLOW_IMBALANCE — bid/ask flow from integrity-validated data.
15. FOOTPRINT_DELTA — trade-side delta only where classification is evidenced.
16. LIQUIDITY_SWEEP — sweep/reclaim candidates, not proof of manipulation.
17. SUPPLY_DEMAND_ZONES — reproducible zone construction and invalidation.
18. SUPPORT_RESISTANCE — pivot/swing levels with source-window lineage.

### Momentum, volatility and trend indicators
19. CLASSICAL_MOMENTUM — rate-of-change and momentum rules.
20. RSI_REGIME — RSI regime/divergence rules.
21. MACD_TREND — MACD state/cross rules.
22. ADX_TREND_STRENGTH — ADX and directional-index rules.
23. ICHIMOKU_CLOUD — Ichimoku state with display-shift separation.
24. BOLLINGER_VOLATILITY — band width, position and squeeze rules.
25. ATR_VOLATILITY — ATR-normalized movement context.
26. KELTNER_CHANNEL — channel position and expansion rules.
27. STOCHASTIC_CYCLE — stochastic regime and cross rules.
28. CCI_CYCLE — CCI threshold/mean-reversion states.

### Quantitative and statistical
29. STATISTICAL_MEAN_REVERSION — stationarity/half-life prerequisites.
30. LINEAR_REGRESSION — slope, residual and fit-quality rules.
31. CORRELATION_REGIME — rolling correlation with sample-size gates.
32. COINTEGRATION — tested cointegration, not correlation alone.
33. PAIRS_STATISTICAL — spread/z-score with pair and hedge-ratio versions.
34. FACTOR_MOMENTUM — documented factor construction and universe-bias controls.
35. VOLATILITY_REGIME — realized volatility and regime transitions.
36. MARKOV_REGIME — model version, training window and validation.
37. FRACTAL_MARKET — fractal/Hurst diagnostics with sample sufficiency.
38. SPECTRAL_CYCLE — Fourier/wavelet diagnostics with leakage controls.

### Market context, sentiment and cross-domain evidence
39. MARKET_BREADTH — breadth only with known universe coverage and timestamps.
40. INTERMARKET_RELATIVE_STRENGTH — relative strength across comparable instruments.
41. SEASONALITY — calendar effects with survivorship/multiple-testing controls.
42. MACRO_REGIME — release/vintage-aware macro context.
43. EVENT_DRIVEN — sourced event context with fact/rumor distinction.
44. SENTIMENT_EXTREMES — sourced sentiment with coverage limitations.
45. FEAR_GREED_CONTEXT — fear/greed with source and observation timestamp.
46. ONCHAIN_FLOW — chain-native flows with finality and attribution limits.
47. WHALE_ACTIVITY — large-flow observations without assuming identity or intent.
48. DERIVATIVES_POSITIONING — OI/funding/liquidation with contract semantics.
49. LIQUIDITY_MICROSTRUCTURE — spread/depth/imbalance using Unit 07 integrity.
50. MULTI_TIMEFRAME_CONFLUENCE — timeframe agreement without duplicate evidence.

## 4. Mandatory method contract
Every method must define:
- stable school ID, version, display name and category;
- exact input IDs, source units, market identity and timeframe constraints;
- closed-candle eligibility, history and warm-up;
- parameter schema, defaults, bounds and approval state;
- deterministic rule expression and state transitions;
- output state: READY, PARTIAL, INSUFFICIENT_INPUT, STALE, UNVERIFIED, ADAPTER_REQUIRED or ERROR;
- evidence references, source/receive/evaluation timestamps and data age;
- limitations, invalidation conditions, reason codes and implementation version.

Missing, stale, contradictory or semantically incompatible required inputs produce no signal. Unknown is not zero or neutral.

## 5. Conflict and evidence controls
- Schools may disagree; preserve each result and expose conflict state.
- Indicators computed from the same candle series are correlated inputs, not independent evidence families.
- Reuse provenance/trust from Unit 03, capability from Unit 04, stream health from Unit 05, liquidity integrity from Unit 07, derivatives semantics from Unit 08, formula versions from Unit 10 and candle lineage from Unit 13.
- Unit 09 and Units 15–17 are optional consumers only after their contracts are accepted.
- No heuristic may be described as confirmed spoofing, whale intent, manipulation or causation.

## 6. Numeric and time safety
UTC-aware timestamps only. Use upstream Decimal/unit contracts. Never mix spot, derivatives, quote currencies, chains or instruments without an explicit comparable contract. No look-ahead; open candles are excluded from default outputs. Unapproved thresholds remain OWNER_DECISION_REQUIRED, not guessed production defaults.

## 7. Persistence and API
No migration is approved. Re-audit schema, repositories, API routes and consumers at the implementation SHA. Prefer versioned code/catalog definitions where possible. Any required migration must be forward-only, additive, portable and preserve legacy rows. Results are read-only and retain rule/input versions.

## 8. Required tests
Catalog uniqueness and immutable IDs; golden vectors for each enabled method; warm-up and insufficient-history boundaries; missing/stale/conflicting/malformed inputs; UTC/closed-candle/no-look-ahead; correlated evidence; deterministic repeatability; API/repository integration; exact-SHA full regression.

## 9. Definition of Ready
Runtime implementation is blocked until Units 10 and 13 contracts are accepted and upstream data contracts are revalidated. Catalog design may be reviewed in parallel. The 50-method target is a catalog target, not a claim that all methods have supported inputs on day one.

## 10. Acceptance
Unit 11 remains PENDING until all 50 IDs and schemas exist; every enabled method has reproducible rules and golden vectors; disabled methods expose missing-input reasons; conflict, correlation, provenance, freshness and no-look-ahead tests pass; integration/full regression pass on exact SHA; and the acceptance matrix and append-only ledger are updated.


## Catalog-only preparation

The 50 stable IDs are registered in backend/radar/b04/catalog.py with immutable metadata only. Every method remains CATALOG_ONLY_DISABLED; no formulas, signals or execution logic exist. See docs/units/11-ACCEPTANCE-RECORD.md.
