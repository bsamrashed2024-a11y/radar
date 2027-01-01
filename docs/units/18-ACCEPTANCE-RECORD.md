# Unit 18 — Opportunity Scanner Acceptance Record

**Status: NOT STARTED / NOT ACCEPTED**

Specification-only. Implementation is blocked on accepted upstream data contracts and Unit 19 scoring. The scanner must cover the full discoverable universe without hidden top-N truncation and disclose coverage, exclusions, missing inputs and stale candidates.

No ranking weights, probability, buy/sell instruction, paid source or live coverage is approved.


## 2026-12-30 — B06 exact-head governance verification

- Exact PR #98 head: 3f144c862d9bb4ba512cbc7044a480a1b86fa566; base main: 333b2f38283d0bbccfa892dcca8bd7424a972299.
- A0a Governance Gate run 52785996854 completed SUCCESS on this exact head.
- This is documentation governance evidence only. Units 14, 18 and 19 remain NOT STARTED / NOT ACCEPTED; implementation remains blocked on upstream B01–B05 acceptance.
- No backtest performance, score weights, probability, opportunity ranking, data adapter, API, migration or trading capability is implemented or claimed.


## 2026-12-31 — Current-main dependency and readiness audit

- Unit 18 specification was ported to a branch based directly on current `main`; this is a documentation-only synchronization, not runtime implementation.
- Upstream status checked against current-main records:
  - Units 07 and 08: accepted limited scope.
  - Unit 09: pending.
  - Units 10 and 13: accepted limited scope.
  - Units 11 and 12: not accepted; the current Unit 11 implementation candidate remains an unmerged draft PR and does not satisfy the full 50+ school requirement.
  - Unit 14: not started / not accepted.
  - Unit 15: partial; full source adapters/scheduling and expanded acceptance remain open.
  - Unit 16: accepted limited scope; full provider integration/catalog/scheduling remain open.
  - Unit 17: accepted limited scope; full ingestion/entity resolution/safety and downstream integration remain open.
  - Unit 19: not started / not accepted; scoring and calibration contract is therefore unavailable.
  - Unit 20: not accepted; meme-token risk inputs are unavailable for scanner eligibility.
- **Decision: NOT READY FOR RUNTIME IMPLEMENTATION.** Unit 18 requires accepted consumed upstream contracts and Unit 19. Merged PRs, green CI, or limited-scope acceptance cannot be treated as full dependency acceptance.
- Prepared explicit fail-closed dependency states, candidate lifecycle, pagination/coverage invariants, identity and risk gates, scan-run/output lineage, and additional negative-test requirements in the specification.
- No runtime code, schema, migration, API, UI, data adapter, scoring, ranking, probabilities, alert, trading behavior, paid service or dependency was added.
- Unit 18 remains **NOT STARTED / NOT ACCEPTED**. The acceptance record is a readiness docket only; no implementation evidence or owner acceptance is claimed.


## 2026-12-31 — PR #119 exact-head governance verification

- PR #119 exact source head: `b7cb710a0b1590eab02fc04f467eefc0e1064fd5`.
- A0a Governance Gate run `52954341012` completed with conclusion **SUCCESS**; its `governance-and-regression` job also completed **SUCCESS** on this run.
- This verifies the governance workflow for the documentation-only PR head. It does not constitute Unit 18 runtime tests, scanner implementation, dependency acceptance, or owner acceptance.
- PR #119 remains a draft and unmerged. Unit 18 remains **NOT STARTED / NOT ACCEPTED**; implementation readiness remains **CLOSED** pending the upstream dependency docket and Unit 19.


## 2026-12-31 — Final PR #119 documentation-head verification

- Exact candidate: `d6644e21a52855d2be1a981be7fb1220a970af44`.
- A0a Governance Gate run `52954906768`: SUCCESS; governance-and-regression job and all reported steps SUCCESS.
- This is governance/regression evidence for the documentation-only specification and readiness record. It is not runtime scanner evidence, does not accept any dependency and does not change the readiness decision.
- Unit 18 remains NOT STARTED / NOT ACCEPTED; implementation gate remains CLOSED. PR #119 remains draft and unmerged.


## 2026-12-31 — Unit 09 dependency reconciliation

- Unit 09 now has a separate documentation-only draft PR #120, based on main, defining public on-chain observations, provenance-backed labels, exchange-flow coverage, reorg/finality and historical as-of contracts.
- PR #120 is not merged and Unit 09 is not accepted or implemented. The scanner must therefore treat all Unit 09-derived features as ADAPTER_REQUIRED/unavailable and must not silently rank, exclude or zero-fill candidates based on them.
- This update is documentation-only. It does not change Unit 18 runtime readiness: NOT STARTED / NOT ACCEPTED; implementation gate CLOSED.


## 2026-12-31 — PR #119 current documentation head governance verification

- Exact source head tested: `57f79d799c509eed97d8bc3bff135d081fa04898`.
- A0a Governance Gate run `52988177470`: workflow **SUCCESS**; job `governance-and-regression` **SUCCESS**. All 17 reported steps completed SUCCESS, including exact-base resolution, D6 change-control guard, isolated positive/negative fixtures, governance ledger/map validation, exact-main retrospective regression, full deterministic backend regression, report uploads and final repository-integrity evidence.
- This is governance and deterministic-regression evidence for the documentation-only scanner specification. It is not Unit 18 runtime evidence, dependency acceptance, full-universe coverage, scoring/calibration, or owner acceptance.
- PR #119 remains draft/open/unmerged. Unit 18 remains NOT STARTED / NOT ACCEPTED; implementation gate CLOSED.


## 2027-01-01 — PR #127 integrated scanner runtime slice

- Added bounded read-only scanner orchestration in `backend/radar/scanner/opportunities.py`; test file `backend/tests/test_unit_18_scanner.py`.
- Scanner consumes Unit 11 owner-school evidence and Unit 12 strategy conditions, enforces maximum 500 targets, rejects duplicate targets and market mismatches, preserves all states, sorts deterministically, and builds scan identity from as-of + school/condition evidence lineage and states.
- No provider polling, candidate ranking, probabilities, order execution or LIVE claim. All otherwise-qualified entries remain blocked by Unit 12 risk-policy gate; eligible_count is zero until verified owner policy integration.
- Dedicated B04 CI workflow added for Units 09/11/12/18/22/23 cross-unit tests. Exact-head validation pending.
- Unit 18 status: PARTIAL RUNTIME — NOT ACCEPTED. Remaining source universe/adapters, scheduling, persistence, UI/alerts, rate limits, observability, independent review and owner acceptance.


## CI wiring update — 2027-01-01

- Existing B02 workflow was extended (rather than relying only on a new workflow file in this PR) to execute Unit 18 scanner and cross-unit pipeline tests. The dedicated job runs `test_unit_18_scanner.py` and `test_integrated_09_11_22_23_pipeline.py`; it will provide exact-head evidence when the workflow run completes.


## 2027-01-01 — Unit 18 scanner fixture correction

- First B02 Unit 18 integrated scanner job on the prior head reported **4 passed / 1 failed**. Failure was in the test fixture: the expected partial-school target had accidentally been constructed with the default `partial=False`, so both targets correctly remained BLOCKED_POLICY_REQUIRED.
- Corrected only the test setup to pass `partial=True` for the ETH target; production scanner/strategy code unchanged. Re-run exact-head B02 required.


## Unit19 scoring integration — 2027-01-01

- Scanner now optionally consumes an explicit Unit19 research-only scoring profile and same-market/timeframe family evidence, returning an aligned score result with each strategy evaluation.
- Scan identity includes scoring profile version/weights and score evidence lineage/state. Score output remains RESEARCH_ONLY / UNCALIBRATED with probability null and does not promote strategy status or eligible_count.
- Added a scanner test proving a 72.00 research score remains uncalibrated and the strategy remains BLOCKED_POLICY_REQUIRED.
- Exact-head B02/B04 validation pending.
