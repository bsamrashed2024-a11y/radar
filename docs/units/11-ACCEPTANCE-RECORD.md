# Unit 11 — Analysis Schools Acceptance Record

**Current status:** IN PROGRESS — NOT ACCEPTED  
**Implementation branch:** `feature/unit11-school-contract-foundation`  
**PR:** #118 (DRAFT / OPEN / UNMERGED)  
**Owner school:** BSAM ALARYQY  
**Compatibility identifier:** `owner.integrated_radar` (retained; no breaking rename)  
**Strategy reference:** Unit 12 `bsam.alaryqy.strategy` v1.0.0, RESEARCH_ONLY

## Delivered foundation (limited)

- 51 unique/versioned school rule IDs and categorical evaluators with observed-value lineage.
- Fail-closed evidence contracts for identity, timestamps, freshness, closed candles, duplicates and upstream verification state.
- Unit 10 read-only bridges: 23/51; the remaining 28 rule IDs require adapters and are not represented as implemented/ready.
- Relative-volatility classification requires an explicit positive threshold; no production 2% default is embedded.
- Both public school evaluator entry points default to UNVERIFIED; omitted upstream readiness does not silently become READY.
- Tests cover rule identity/versioning, missing/non-finite inputs, domain constraints, conservative swing interpretation, Fibonacci orientation and fail-closed bridge behavior.

## Exact-head CI evidence

Candidate SHA: `1c8899278fb3b88c1a7fabae13d51ed5d7135630`.

| Gate | Run ID | Result |
|---|---:|---|
| A0a Governance | 52987097855 | SUCCESS |
| A0b HTTP Status | 52987097930 | SUCCESS |
| A0c Source Provenance | 52987097950 | SUCCESS |
| Unit 04 | 52987097880 | SUCCESS |
| B02 Analytics (Unit 10/13) | 52987097921 | SUCCESS |

All five workflow families and their reported jobs/steps completed successfully on this exact candidate. A subsequent docs-only synchronization changes the tree and requires fresh exact-head CI. Optional-live checks remain UNVERIFIED where skipped; point-in-time connectivity is not continuous coverage.

## Outstanding acceptance gates

1. Implement and test the 28 missing Unit 10 adapters with explicit source/input contracts; no silent fallback or neutral result.
2. Complete all required school definitions beyond the current 51-rule foundation, with distinct methodology, provenance, invalidation and negative tests.
3. Integrate accepted upstream sources and preserve as-of/closed-candle/freshness semantics.
4. Independent code/research review and reproducible test evidence.
5. Unit 14 leakage-safe historical/out-of-sample validation before performance claims.
6. Unit 19 calibration before numeric probabilities/confidence are exposed.
7. Owner acceptance after scope and evidence review.

## Explicit non-claims

No claim of 50+ fully implemented schools, full 51/51 bridge coverage, predictive superiority, accuracy, calibrated probability, profitability, continuous LIVE data, trade instruction or execution. Missing/conflicting evidence must return BLOCKED / `أدلة غير كافية`.

## 2026-12-31 — BSAM ALARYQY code identity and exact-head verification

- Added explicit code constants: display name `BSAM ALARYQY`, strategy ID `bsam.alaryqy.strategy`, strategy version `1.0.0`, status `RESEARCH_ONLY`.
- Preserved `owner.integrated_radar` as the stable compatibility identifier; no breaking rename.
- Added regression assertions for all four identity/status constants.
- Tested code head: `d18653fd2b96eab0d19190c5e1edca90442bcb4c`.
- Exact-head workflow runs all completed SUCCESS:
  - A0a `52990752113` — governance, D6, ledger/map validation, retrospective and candidate deterministic regression.
  - A0b `52990752209` — focused HTTP policy and complete deterministic regression.
  - A0c `52990752090` — stream provenance and complete deterministic regression.
  - Unit04 `52990752155` — complete backend suite and point-in-time REST/WebSocket probes.
  - B02 `52990752089` — Unit10 indicator and Unit13 timeframe deterministic tests.
- All reported jobs and steps completed SUCCESS. This is exact-head CI evidence, not unit acceptance or continuous LIVE proof.
- This acceptance-record append changes the candidate tree; rerun exact-head CI after all ledger/matrix synchronization. Unit11 remains IN PROGRESS / NOT ACCEPTED; Unit12 remains RESEARCH_ONLY / NOT ACCEPTED.
