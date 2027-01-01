# Unit 19 — Evidence Scoring Acceptance Record

**Status: NOT STARTED / NOT ACCEPTED**

Specification-only. Implementation is blocked on accepted upstream evidence contracts. Evidence-family correlation/deduplication and conflict semantics are mandatory. Numeric score weights require owner approval; probability requires Unit 14 out-of-sample calibration.

No default score weights, percentage forecasts or confidence probabilities are approved.


## 2026-12-30 — B06 exact-head governance verification

- Exact PR #98 head: 3f144c862d9bb4ba512cbc7044a480a1b86fa566; base main: 333b2f38283d0bbccfa892dcca8bd7424a972299.
- A0a Governance Gate run 52785996854 completed SUCCESS on this exact head.
- This is documentation governance evidence only. Units 14, 18 and 19 remain NOT STARTED / NOT ACCEPTED; implementation remains blocked on upstream B01–B05 acceptance.
- No backtest performance, score weights, probability, opportunity ranking, data adapter, API, migration or trading capability is implemented or claimed.


## 2027-01-01 — PR #127 research scoring runtime increment

- Added explicit weighted research score aggregator with no default weights; profile weights must sum exactly to one.
- Requires same-market/timeframe evidence, provenance, freshness and configured family coverage. Missing/unverified/stale/conflicted/error or blocked challenge evidence suppresses score output.
- Output score is explicitly RESEARCH_ONLY; confidence is UNCALIBRATED and probability is null. No forecast or expected return is claimed.
- Unit 19 status: PARTIAL RUNTIME — NOT ACCEPTED pending verified owner scoring profile, correlation/dependence controls, calibration and out-of-sample validation, reporting and owner acceptance.
- Exact-head CI for the new Unit19 job is pending.
