# Unit 14 — Backtesting Acceptance Record

**Status: NOT STARTED / NOT ACCEPTED**

Specification-only. Implementation is blocked until Units 10, 11, 12 and 13 are accepted and market/cost/execution contracts are available. No backtest performance claim, execution simulator, probability, paid source or trading capability is approved.

Acceptance requires point-in-time datasets/universe, no-look-ahead and survivorship controls, explicit costs, conservative fill semantics, chronological out-of-sample/walk-forward validation, reproducible reports, negative tests and exact-SHA regression.


## 2026-12-30 — B06 exact-head governance verification

- Exact PR #98 head: 3f144c862d9bb4ba512cbc7044a480a1b86fa566; base main: 333b2f38283d0bbccfa892dcca8bd7424a972299.
- A0a Governance Gate run 52785996854 completed SUCCESS on this exact head.
- This is documentation governance evidence only. Units 14, 18 and 19 remain NOT STARTED / NOT ACCEPTED; implementation remains blocked on upstream B01–B05 acceptance.
- No backtest performance, score weights, probability, opportunity ranking, data adapter, API, migration or trading capability is implemented or claimed.


## 2027-01-01 — PR #127 temporal split runtime increment

- Added chronological train/validation/test split primitive with UTC ordering, embargo checks, observed/available timestamp controls, no-look-ahead exclusion and lineage preservation.
- Added deterministic tests for valid chronological splits, late-arriving evidence exclusion, embargo violations, duplicate records/evidence and timezone validation.
- No trade simulation, fill assumptions, cost model, benchmark, performance metrics or probability output.
- Unit 14 status: PARTIAL TEMPORAL FOUNDATION — NOT ACCEPTED. Full backtesting remains blocked on accepted strategy/cost contracts and additional simulator, survivorship and reproducibility gates.
