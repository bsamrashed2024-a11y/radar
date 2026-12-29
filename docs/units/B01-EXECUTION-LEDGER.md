# B01 Execution Ledger — Units 07 and 08

This file is an append-only handoff record for independent reviewers. Update it after each material B01 change. It records verified repository facts only.

## 2026-12-27 — PR #34 merged

- Repository: `bsamrashed2024-a11y/radar`
- Base before merge: `main @ acca8493a10e4ca57c5222bd6cd021f7be775f35`
- PR: [#34 — fix(B01): harden writer rollback and positive metric validation](https://github.com/bsamrashed2024-a11y/radar/pull/34)
- Branch: `fix/b01-writer-positive-metrics-atomicity`
- Tested PR head: `5456d12e01321ca15134d0a0d011803ebff28d70`
- PR commits: `ca35e9429512dc0bde36c14a85ebf3da81972888`, `5456d12e01321ca15134d0a0d011803ebff28d70`
- Changed files: `backend/radar/b01/writer.py`, `backend/tests/test_b01_writer.py`.
- Change summary: require positive non-null long/short ratios and positive liquidation amounts; add deterministic injected-write-failure regression proving atomic rollback across order-book observation header, levels and stream state.
- Merge method: squash.
- Merge commit / new main HEAD: `bb484bc36c3d2ecdbab271452b74777a06f1e4af` (verified from GitHub main branch after merge).
- Merge result: successful; PR #34 is merged.

### Exact-head CI evidence

All four workflow runs below completed successfully for the exact PR head `5456d12e01321ca15134d0a0d011803ebff28d70`:

| Workflow | Run ID | Result | Jobs |
|---|---:|---|---|
| Unit 04 Connector Tests | 52051532919 | success | live-connectivity, unit04 |
| A0b HTTP Status Policy | 52051532953 | success | deterministic-regression |
| A0c Source Provenance Gate | 52051532940 | success | deterministic-regression |
| A0a Governance Gate | 52051532960 | success | governance-and-regression |

Job summaries were fetched after completion; all listed jobs concluded `success`, with no failed steps. The passing live-connectivity job is only the workflow's probe result; it does not establish Unit 07/08 venue capability, freshness, or continuous production operation.

### B01 state after this merge — NOT UNIT ACCEPTANCE

- Units 07 (Liquidity/Order Book) and 08 (Derivatives) remain **BUILD IN PROGRESS / NO-GO**.
- PR #34 closes a writer-validation/transaction-rollback gap only. It does not complete either unit.
- Current documented implementation remains limited to the scope in `B01-IMPLEMENTATION-STATUS.md`.
- Binance Spot depth remains fixture-verified, not independently proven LIVE/SUPPORTED.
- Binance USDⓈ-M derivatives collection remains PARTIAL/UNVERIFIED and not production-scheduled.
- Other venue adapters/capabilities remain as stated in the status document; no support is inferred.
- No freshness, depth, slippage, resync, clock-skew, retention, request-budget or capability-revalidation thresholds were invented or approved in this change.
- No production public API or Radar AI read tool was added by PR #34.
- No PostgreSQL/Supabase migration was added by PR #34.

### Exact next handoff point

1. Start from `main @ bb484bc36c3d2ecdbab271452b74777a06f1e4af`.
2. Re-read `docs/units/07-liquidity.md`, `docs/units/08-derivatives.md`, and `docs/units/B01-IMPLEMENTATION-STATUS.md` before the next code change.
3. Continue the Unit 07/08 acceptance matrix, prioritizing remaining deterministic writer/replay/idempotency, migration-upgrade, adapter-contract, repository/API boundary and evidence gaps.
4. Keep Unit 07 and Unit 08 acceptance separate. Do not mark either complete from CI alone.
5. For each next PR, record exact base/head SHA, changed files, CI run IDs/results, merge SHA, test artifacts and remaining owner decisions here.
6. Keep all changes additive; do not modify owner-controlled thresholds or mark any capability LIVE/SUPPORTED without the evidence required by the specifications.

## Earlier verified baseline

- PR #33 added explicit liquidity depth bands and was merged before PR #34; the base of PR #34 was `acca8493a10e4ca57c5222bd6cd021f7be775f35`.
- PR #34 then advanced main to `bb484bc36c3d2ecdbab271452b74777a06f1e4af`.



## 2026-12-29 — PR #35 merged (UTC timestamp integrity)

- Repository: `bsamrashed2024-a11y/radar`.
- Base before merge: `main @ 618bb10a735c80f0284200bdf6aaeecb442be908`.
- PR: [#35 — fix(B01): enforce explicit UTC timestamps at observation writes](https://github.com/bsamrashed2024-a11y/radar/pull/35).
- Branch: `fix/b01-utc-timestamp-writer-validation`.
- Tested PR head: `59b77eb8a89f76e4b470499efd07190f34a2988c`.
- Changed files: `backend/radar/b01/writer.py`, `backend/tests/test_b01_writer.py` (2 files; 94 additions, 20 deletions).
- Merge method: squash. Merge commit / new main HEAD: `0803f73ef523bd55e6f88b2f8798bcf255730cd5`.
- Merge result: successful; PR #35 is merged.

### Exact-head CI evidence

| Workflow | Run ID | Result | Evidence |
|---|---:|---|---|
| A0a Governance Gate | 52053499318 | success | D6 PASS; PR-head regression 603 passed, 27 skipped, 1 warning; baseline 597 passed, 27 skipped; [HTML artifact](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52053499318/artifacts/17953597457) |
| A0b HTTP Status Policy | 52053499277 | success | Exact-head workflow completed successfully |
| A0c Source Provenance Gate | 52053499282 | success | Exact-head workflow completed successfully |
| Unit 04 Connector Tests | 52053499280 | success | unit04 and point-in-time live-connectivity jobs succeeded |

The 27 optional live-market skips are not passes. The connectivity job is point-in-time evidence only and does not establish continuous production service. No separate B01-only workflow was present; the changed writer tests were included in the A0a complete deterministic backend regression.

### Change and scope limits

- Observation and stream-state timestamp fields now reject malformed, timezone-naive and non-UTC-offset values; computed leverage input timestamps receive the same UTC validation.
- No schema, dependency, public API, freshness threshold, or capability-status change was made.
- This is a shared-writer data-integrity correction only. Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.
- Binance Spot remains FIXTURE_VERIFIED, not LIVE/SUPPORTED; Binance USD-M remains PARTIAL/UNVERIFIED / READY_FOR_TEST; no other venue support is inferred.

### Next handoff point

1. Start from `main @ 0803f73ef523bd55e6f88b2f8798bcf255730cd5`.
2. Reconcile the ADR decision register with the owner-approved design clarifications in §13; preserve all unresolved numeric and semantic decisions as OWNER_DECISION_REQUIRED.
3. Implement and test the remaining repository/read boundary, migration-upgrade/replay/idempotency, and separately scoped Unit 07/08 acceptance evidence.
4. Do not claim LIVE/SUPPORTED or close either unit without its own acceptance record and independent evidence.



## 2026-12-29 — PR #37 merged (B01 governance reconciliation)

- Base: `main @ 0803f73ef523bd55e6f88b2f8798bcf255730cd5`.
- PR #37: `docs(B01): reconcile status and approval ledger after PR #35`.
- Branch head tested: `2d6cf8c996509af71b6bd7c711b8ba2350b64027`.
- Changed files: `docs/adr/ADR-0002-b01-liquidity-derivatives-decisions.md`, `docs/units/B01-EXECUTION-LEDGER.md`, `docs/units/B01-IMPLEMENTATION-STATUS.md` (3 files; 65 additions, 6 deletions).
- Exact-head A0a Governance Gate run `52541729175`: SUCCESS; D6 and complete deterministic backend regression completed successfully. Regression and baseline HTML artifacts were uploaded and retained (run artifacts `18152633717` and `18152498014`).
- Merge method: squash. Merge commit / new main HEAD: `94b31801ca1cee29b7593b40af94850d0b37b512`.
- Scope: documentation-only; no runtime, schema, migration, dependency or capability change.
- Approval boundary: staged BUILD-first direction and selected design clarifications in ADR §13.4–§13.5 are approved for implementation planning only. Unselected BUILD decisions remain blocked; unresolved LIVE decisions remain fail-closed. No production numeric freshness/depth/slippage/retention/resync/clock/request limits are approved.
- Unit 07 and Unit 08 remain BUILD IN PROGRESS / NO-GO. No LIVE/SUPPORTED capability is inferred.

### Next implementation checkpoint

1. Start from `main @ 94b31801ca1cee29b7593b40af94850d0b37b512`.
2. Continue deterministic repository/read-boundary and migration-upgrade/replay/idempotency work without inventing owner-controlled thresholds.
3. Preserve separate Unit 07 and Unit 08 acceptance evidence; do not expose stale, unsynchronized or semantically incomplete observations as current.
4. Record exact-head CI, test artifacts, review outcome and merge SHA for every subsequent change.


## 2026-12-29 — PR #40 merged (legacy migration-upgrade preservation)

- Base: `main @ 3f4e4fcda5ea3b729d3773fa20807f878b3b926f`.
- PR #40: `test(B01): verify forward migrations preserve legacy data and keys`.
- Tested head: `251d2c645ab74a66ab212cf2e7e99655b381d235`.
- Changed file: `backend/tests/test_b01_migration_upgrade.py` (119 additions).
- Exact-head A0a run `52543417953`: SUCCESS; A0b `52543417946`: SUCCESS; A0c `52543418154`: SUCCESS; Unit 04 `52543418045`: SUCCESS (both unit04 and point-in-time connectivity jobs).
- Merge method: squash. Merge commit / new main HEAD: `721f84f5010cc3f4e6e0e9acfeb11a92b27be5c6`.
- Test coverage: starts from schema 006, applies 007/008, asserts legacy rows and composite primary keys remain unchanged, asserts new provenance tables are not populated from legacy records, and confirms replay applies no migrations twice.
- Scope is test-only. No schema/runtime/dependency/API changes or production threshold decisions.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO; migration compatibility test success is not unit acceptance.

## 2026-12-29 — PR #39 read-boundary implementation (pending exact-head A0a)

- PR #39: `feat(B01): add fail-closed internal observation read boundary`.
- Current head: `9560f20d38f3aa05e81f3585b9f1e8d3e2a05a9b`; original base `94b31801ca1cee29b7593b40af94850d0b37b512`.
- Changed files: `backend/radar/b01/read_service.py`, `backend/tests/test_b01_read_service.py`.
- A0b, A0c, Unit 04 and deterministic regression checks have completed successfully on the current head. A0a Governance Gate run `52543666607` remains in progress at the time of this ledger update.
- The read service is internal only; it introduces no public HTTP route. Order-book levels are withheld unless stored observation and stream-state integrity, connection health, epoch and sequence agree. Derivative reads retain raw semantics and expose continuity state without treating REST polling as continuous proof. Freshness remains `UNASSESSED`.
- No threshold, LIVE/SUPPORTED state, production schedule, semantic conversion or API exposure is introduced.
- Because PR #40 advanced main after PR #39 was opened, PR #39 must be refreshed/rebased onto the current main and exact-head gates rerun before merge. Do not merge the stale-base head.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.


## 2026-12-29 — PR #39 superseded; read-boundary checks completed

- PR #39 exact head `9560f20d38f3aa05e81f3585b9f1e8d3e2a05a9b` eventually passed A0a run `52543666607`, A0b `52543666561`, A0c `52543666612`, and Unit 04 `52543666566`.
- PR #39 was closed without merge because PR #40 advanced main after its base; its evidence is retained for audit.
- PR #42 replaces it on current base `721f84f5010cc3f4e6e0e9acfeb11a92b27be5c6`. PR #42 adds market-type/source identity checks, explicit MOCK isolation and explicit `production_eligible=false` while freshness remains `UNASSESSED`.
- PR #42 final recorded head at this update: `6a8bf1cc2f0a89f0339fc67cdd25dcb1c268fc13`; exact-head A0a/A0b/A0c/Unit 04 workflows are running. Only the point-in-time live-connectivity job has completed successfully so far; all other results remain pending.
- PR #42 adds no public route, no schema or migration, no dependency, no owner-controlled threshold, and no LIVE/SUPPORTED capability claim.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.
