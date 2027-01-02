# Unit 19 — Evidence Scoring, Consensus and Calibration

**Batch:** B06 (paired with Units 14 and 18)  
**Specification:** DRAFT BASELINE — EVIDENCE AND CALIBRATION GATED  
**Implementation:** NOT STARTED  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## Purpose
Provide a transparent, versioned evidence-scoring and consensus layer that combines accepted analytical outputs without double-counting correlated or duplicated evidence. A score explains evidence at a specific evaluation time; it is not automatically a forecast probability, investment recommendation or causal claim. Unit 19 owns cross-school evidence-family weighting and calibration semantics.

## Dependencies
Requires accepted contracts from Units 03, 07–17 and 20 as applicable. Unit 14 supplies out-of-sample validation and calibration evidence; Unit 18 consumes accepted scores. Unit 11/12 and Unit 22 must use the declared scoring contract rather than implement hidden parallel scoring. Numeric weights, thresholds and probability semantics remain OWNER_DECISION_REQUIRED until validated and approved.

## Evidence-family registry
Each item carries stable evidence ID, source lineage, formula/rule version, instrument/market/timeframe, event/evaluation time, source/received timestamps, data state, freshness, completeness and limitations.

A versioned family registry groups items by underlying information and transformation lineage. Multiple moving averages/RSI/MACD from the same candle series are not independent families. Several metrics from one order book share a liquidity family. Syndicated news copies are one story family. Multiple endpoints exposing the same underlying dataset are not independent without evidence. On-chain observations and wallet attribution are separate evidence dimensions.

Family IDs and dependency lineage are deterministic. A transformed or duplicated item cannot increase independent evidence count by appearing under another method name.

## Trust, freshness and conflicts
Use Unit 03 provenance/trust as input, not as a substitute for independence. Keep origin, data state, freshness, completeness, capability, integrity and source reliability separate. MOCK/TEST_FIXTURE never enters production scoring. ADAPTER_REQUIRED, unavailable, stale, malformed, future-dated or incompatible inputs are excluded or force unavailable/partial status with reasons. Unknown is never zero or neutral. Critical risk flags cannot be erased by unrelated positive evidence.

Preserve disagreement among methods and sources. Consensus exposes supporting/opposing/insufficient families, correlated items collapsed, unresolved conflicts, source coverage, approved weights and reason codes. A missing school is not a neutral vote. Do not infer spoofing, whale intent, manipulation or event causality without direct evidence.

## Score and probability separation
A descriptive Radar Score requires owner approval of scale, family weights, missing-data policy, caps/penalties and versioning. Until then score is NOT_ENABLED/UNAVAILABLE; no arbitrary defaults. A numeric probability requires separate chronological out-of-sample calibration, sufficient independent samples, reliability/calibration analysis, confidence intervals, regime analysis and model-risk disclosure. A score of X/100 is not X percent probability.

## Explainability and audit
Every output pins score/rule version and as-of time; included/excluded evidence IDs; family grouping and correlation rationale; contributions only when weights are approved; trust/freshness/completeness; conflicts, risks and reason codes; and calibration version/window if probability is later enabled. Reproduce output from the pinned evidence snapshot. Historical outputs are immutable; changed family registries or weights create new versions.

## Required tests
Duplicate/correlation collapse; same provider via multiple endpoints; syndicated stories; repeated indicators on same candles; missing/stale/future/partial data; unknown-not-zero; conflicting evidence; critical-risk preservation; unsupported source exclusion; deterministic replay; no hidden default weights; score disabled until owner approval; probability disabled until calibration; calibration leakage and chronological splits; version compatibility; exact-head regression.

## Definition of Ready and acceptance
Implementation is blocked until upstream evidence contracts are accepted and Unit 14 provides a valid out-of-sample calibration framework for any probability claim. Unit 19 remains PENDING until family registry, conflict semantics, owner-approved scoring policy, explainability, correlation tests, calibration report, exact-head regression and owner acceptance are complete.


## Integrated runtime increment — 2027-01-01

Added `backend/radar/analytics/scoring.py` and `backend/tests/test_unit_19_scoring.py`.

- Explicit research-only scoring profile; no hidden/default weights. Weights must be finite, non-negative, bounded and sum exactly to 1.
- Consumes timestamped family scores with market/timeframe identity, source/evidence lineage, freshness and challenge flags.
- Produces a deterministic weighted score only when every configured family is READY and fresh.
- Missing/unverified/stale/conflicted/error evidence or blocking challenge flags prevent score output.
- Cross-market/timeframe mixing, duplicate evidence, unknown challenge flags and future observations fail closed.
- Confidence is always labelled `UNCALIBRATED`; probability is always `None`. The score is research-only, not a forecast or recommendation.

This is an aggregation primitive, not the complete Unit 19 scoring/calibration system. Remaining: owner-approved scoring profile verification, source-family correlation/dependence controls, calibration dataset/outcome linkage, calibration curves and metrics, out-of-sample validation from Unit 14, versioned threshold policy, UI explanation and independent owner acceptance.
