# Unit 20 — Meme and New-Listing Intelligence Acceptance Record

**Status: NOT STARTED / NOT ACCEPTED**

Specification-only. Unit 20 requires verifiable instrument identity, source provenance, explicit low-history limitations and fail-closed risk semantics. Unit 09 on-chain and Units 15–17 event/social evidence remain usable only within their accepted scopes.

Acceptance requires identity/migration tests, point-in-time provenance, duplicate-source collapse, low-history insufficiency behavior, risk-evidence separation, security review, deterministic downstream contract tests and exact-head regression. No ranking, numeric score, probability, buy/sell instruction, execution or paid source is authorized.

## 2026-12-31 — Current-main specification batch
- Added Unit 20 scope alongside the B06/B07/B08 specification port.
- Unit 20 remains NOT STARTED / NOT ACCEPTED; this record is not implementation or owner acceptance.


## 2027-01-01 — PR #127 immutable listing evidence slice

- Added listing observation contract with chain-qualified asset identity, exchange/market identity, source provenance, payload hash and monotonic lifecycle timestamps.
- Added point-in-time reader, exact replay dedupe, payload conflict rejection, lifecycle conflict reporting and same-symbol/different-chain separation.
- Unit20 remains PARTIAL / NOT ACCEPTED; no provider adapter, token-risk model, social/news integration, legitimacy claim, score, ranking or trade intent inference.
- Dedicated Unit20 B02 test job added; exact-head CI pending.


## Lifecycle reconciliation refinement — 2027-01-01

- Corrected conflict detection: different listing states at different source timestamps are valid lifecycle observations, not conflicts. A conflict is surfaced only when the same exchange/market/asset identity has contradictory states at the same source timestamp.
- Added a test for both same-time conflict and later ACTIVE→SUSPENDED lifecycle transition. Origin/data_state consistency is enforced (e.g. TEST_FIXTURE cannot be labelled LIVE).
