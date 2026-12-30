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


## 2026-12-29 — PR #52 merged (liquidation reconnect replay deduplication)

- Base: main @ adb241d0b7ae5de4bd1f32fdd31d27633006f16c.
- Tested head: 2a11c6c128af311d75f91e005151214f9659d1fc.
- Changed file: backend/tests/test_binance_usdm_service.py (63 additions).
- Exact-head A0a 52548577255: SUCCESS; D6 PASS; baseline 627 passed, 27 skipped; PR-head 628 passed, 27 skipped, 1 warning.
- A0b 52548577372: SUCCESS, 628 passed, 27 skipped, 1 warning.
- A0c 52548577178: SUCCESS, 628 passed, 27 skipped, 1 warning.
- Unit 04 52548577294: SUCCESS (unit04 and point-in-time live-connectivity jobs).
- Artifacts: A0a regression 18155628060, baseline 18155064001, A0b 18154789258, A0c 18155544064, Unit 04 report 18156910870, connectivity evidence 18155782111.
- Merge method: squash. Merge commit / new main HEAD: 858cfc3821fd732c6028b6aa49b4e00aba3dee48.
- Test confirms a replayed liquidation event with the same composite dedupe identity is rejected across different connection epochs; exactly one event remains and the new stream epoch is marked DEGRADED/STALE rather than silently double-counted.
- Test-only; no schema/runtime/dependency/policy change. No complete liquidation tape or LIVE/SUPPORTED claim.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

## 2026-12-29 — PR #54 merged (historical observation read boundary)

- Base: main @ 858cfc3821fd732c6028b6aa49b4e00aba3dee48.
- Tested head: bc222a9dc8ce5f46385758a627c18f7c22312f1a.
- Changed files: backend/radar/b01/read_service.py and backend/tests/test_b01_read_service.py (147 additions; internal service and tests only).
- Exact-head A0a 52549510528: SUCCESS; D6 PASS; baseline 628 passed, 27 skipped; PR-head 631 passed, 27 skipped, 1 warning.
- A0b 52549510514: SUCCESS, 631 passed, 27 skipped, 1 warning.
- A0c 52549510651: SUCCESS, 631 passed, 27 skipped, 1 warning.
- Unit 04 52549510563: SUCCESS (unit04 and point-in-time live-connectivity jobs).
- Artifacts: A0a regression 18156987502, baseline 18156573477, A0b 18156247129, A0c 18157165825, Unit 04 report 18155358554, connectivity evidence 18155632914.
- Merge method: squash. Merge commit / current main HEAD: 7c0d43e5ce2ec4e6bccad04e9298fab40d728cce.
- Historical order-book reads use their own persisted observation integrity and do not inherit later mutable stream-state failures. Historical derivative reads explicitly report NOT_STORED continuity evidence rather than inferring it from current state. Both keep freshness UNASSESSED and production_eligible=false.
- This is an internal read boundary, not a public API, schema change, LIVE claim or Unit 07/08 acceptance. The 27 optional live-market tests remain skipped/unverified.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

### Next implementation checkpoint

1. Continue from main @ 7c0d43e5ce2ec4e6bccad04e9298fab40d728cce.
2. Unit 07: verify historical book read integrity against malformed/missing level sets, exact identity and source isolation; do not invent completeness thresholds.
3. Unit 08: add historical read coverage for each derivative metric family and ensure absent per-observation continuity remains explicitly NOT_STORED.
4. Any persisted continuity/provenance schema changes require ADR review before migration changes.
5. Keep all freshness/depth/slippage/retention/resync/request-budget/clock-skew/evidence-revalidation owner decisions unresolved until approved.
6. Keep separate Unit 07/08 acceptance matrices; neither is complete and no LIVE/SUPPORTED claim is authorized.


## 2026-12-29 — PR #56 merged (PR #52/#54 evidence ledger reconciliation)

- Base before merge: main @ 7c0d43e5ce2ec4e6bccad04e9298fab40d728cce.
- PR #56: docs(B01): record PR52 and PR54 exact merge evidence.
- Exact-head A0a Governance Gate run 52553674023: SUCCESS.
- Merge method: squash. Merge commit: 9dca14841159fb911ae9e4b2e8255d5b937d53ba.
- Scope: append-only documentation reconciliation for the already-merged PR #52 liquidation replay regression and PR #54 historical read boundary. No runtime/schema/migration/dependency/API/policy changes.

## 2026-12-29 — PR #58 merged (historical order-book fail-closed regression)

- Base before merge: main @ 7c0d43e5ce2ec4e6bccad04e9298fab40d728cce.
- PR #58: test(B01): align historical checksum test with persisted enum.
- Tested exact PR head: e7d5296869e45bcad424e154da4757bd1401267f.
- Changed file: backend/tests/test_b01_read_service.py. Test-only additions cover historical order-book reads hiding levels for GAP_DETECTED, MOCK origin, MISMATCH and UNVERIFIED checksum evidence; explicit UNSUPPORTED checksum remains distinguishable and non-production; derivative history rejects unapproved metric names and cross-exchange identity. Freshness remains UNASSESSED.
- The initial test fixture used checksum value FAILED, which is not a persisted enum. Exact-head CI exposed the schema CHECK constraint; the fixture was corrected to MISMATCH. No schema/runtime change was made.
- Exact-head CI (all completed SUCCESS):
  - A0a Governance Gate run 52555461043: 637 passed, 27 skipped, 1 warning; D6 PASS. Regression artifact 18159746899; baseline artifact 18158852500.
  - A0b HTTP Status Policy run 52555461084: 637 passed, 27 skipped, 1 warning. Artifact 18159347621.
  - A0c Source Provenance Gate run 52555461018: 637 passed, 27 skipped, 1 warning. Artifact 18159700859.
  - Unit 04 Connector Tests run 52555461098: unit04 job SUCCESS; report artifact 18157384437. Point-in-time live-connectivity job SUCCESS; evidence artifact 18158154985.
- Merge method: squash. Merge commit / new main HEAD: 87205ebe285e56cf51bb1989aa86a37633afae43.
- PR #58 was based on the PR #57 test branch and contains its historical fail-closed tests plus the corrected enum. PR #57 was closed as superseded; no coverage was discarded.
- The 27 optional live-market tests remain SKIPPED/UNVERIFIED. The point-in-time connectivity probe is not evidence of continuous production operation or venue capability.
- No schema, migration, runtime, dependency, public API, owner threshold or capability-status change. Units 07 and 08 remain BUILD IN PROGRESS / NO-GO; no LIVE/SUPPORTED claim is authorized.

### Next implementation checkpoint

1. Continue from main @ 87205ebe285e56cf51bb1989aa86a37633afae43.
2. Unit 07: add exact observation-to-level consistency tests (missing/orphaned/duplicate/mismatched levels and identity isolation) without inventing completeness or depth thresholds.
3. Unit 08: expand historical derivative reads/tests across funding, open-interest current/history, long-short and leverage; preserve raw semantics and NOT_STORED continuity where no per-observation continuity is persisted.
4. Review ADR decision status before any schema/migration change. Do not introduce production thresholds without owner approval.
5. Keep separate Unit 07/08 acceptance matrices and NO-GO status until all evidence gates pass.


## 2026-12-29 — PR #60 merged (order-book level structural integrity + derivative history coverage)

- Base before merge: main @ 87205ebe285e56cf51bb1989aa86a37633afae43.
- PR #60 tested exact head: ba682dca9d6904a5a074882b1702c53e522dc77b.
- Changed files: backend/radar/b01/read_service.py and backend/tests/test_b01_read_service.py.
- Unit 07: read boundary now checks that persisted levels contain both sides, contiguous indexes, finite positive decimal prices/quantities, strict BID/ASK ordering, exact best-level agreement with the observation header, and a non-crossed best quote. Structurally inconsistent levels are hidden for both historical and latest reads. The check is structural only; no depth/completeness/freshness threshold was added.
- Unit 08: historical read tests cover open-interest current/history, long-short and leverage, retaining raw fields and NOT_STORED continuity without borrowing mutable stream state.
- Exact-head CI (all SUCCESS):
  - A0a run 52557774762: PR regression 641 passed, 27 skipped, 1 warning; retrospective baseline 637 passed, 27 skipped, 1 warning; D6 PASS. Artifacts: regression 18158903719; baseline 18160915788.
  - A0b run 52557774773: 641 passed, 27 skipped, 1 warning. Artifact 18159547798.
  - A0c run 52557774817: 641 passed, 27 skipped, 1 warning. Artifact 18159454721.
  - Unit 04 run 52557774720: unit04 and point-in-time live-connectivity jobs SUCCESS. Artifacts: report 18160386496; connectivity evidence 18158893656.
- Merge method: squash. Merge commit / new main HEAD: 0acbbd34c0864d2c7807b41bcbc72518f98ae103.
- The 27 optional live-market tests remain SKIPPED/UNVERIFIED. Point-in-time connectivity does not establish continuous operation or venue support.
- No schema, migration, dependency, public API, production threshold or capability-status change. Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

### Next implementation checkpoint

1. Continue from main @ 0acbbd34c0864d2c7807b41bcbc72518f98ae103.
2. Unit 07: add tests for multi-level ordering, non-contiguous indexes, invalid decimal strings, crossed header quotes, and ensure latest/historical contracts report structural integrity separately from stream integrity.
3. Unit 08: review historical derivative query ordering and identity/metric separation across all observation families; test duplicate/replay and market-contract metadata isolation.
4. Preserve owner-controlled thresholds and separate Unit 07/08 acceptance matrices. No production eligibility or LIVE/SUPPORTED claims until their own gates pass.


## 2026-12-29 — PR #62 merged (multi-level order-book structural edge cases)

- Base before merge: main @ 0acbbd34c0864d2c7807b41bcbc72518f98ae103.
- PR #62 tested exact head: 6866e0d28270d20b8ab1d082c4baaa2e76420393.
- Changed file: backend/tests/test_b01_read_service.py (test-only).
- Added a valid multi-level BID/ASK case and fail-closed cases for NaN decimal values, non-contiguous level indexes, crossed best quotes and incorrect ask-side ordering.
- Exact-head CI (all SUCCESS):
  - A0a run 52558772947: PR regression 646 passed, 27 skipped, 1 warning; retrospective baseline 641 passed, 27 skipped, 1 warning; D6 PASS. Artifacts: regression 18161261569; baseline 18159119560.
  - A0b run 52558772864: 646 passed, 27 skipped, 1 warning. Artifact 18160571839.
  - A0c run 52558772855: 646 passed, 27 skipped, 1 warning. Artifact 18160227454.
  - Unit 04 run 52558772852: unit04 and point-in-time live-connectivity jobs SUCCESS. Artifacts: report 18160946330; connectivity evidence 18160791419.
- Merge method: squash. Merge commit / new main HEAD: bb63c6489846c1233bc0c9cde648a4dccb6192ff.
- The 27 optional live-market tests remain SKIPPED/UNVERIFIED. Connectivity is point-in-time only.
- Test-only; no runtime/schema/migration/dependency/API/policy changes. Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.


## 2026-12-29 — PR #63 merged (PR #62 evidence ledger)

- Base before merge: main @ bb63c6489846c1233bc0c9cde648a4dccb6192ff.
- PR #63 documentation-only reconciliation records PR #62 exact-head tests and artifacts.
- Exact-head A0a Governance Gate run 52559541981: SUCCESS; PR and baseline regressions each 646 passed, 27 skipped, 1 warning; D6 PASS. Artifacts: regression 18160317885; baseline 18159274226.
- Merge method: squash. Merge commit: 0acbfabb961f721556e158fcc3ccd80903e36388.
- No runtime/schema/migration/dependency/API/policy changes.

## 2026-12-29 — PR #64 merged (historical derivative metric identity isolation)

- Base before merge: main @ bb63c6489846c1233bc0c9cde648a4dccb6192ff.
- Tested exact PR head: dc8e227a0ed8dfa1b8992ba63022b8395d533848.
- Changed files: backend/radar/b01/read_service.py and backend/tests/test_b01_read_service.py.
- Historical derivative reads now enforce the sequence identity prefix for open-interest current versus history. A historical observation from the other family is rejected with historical_derivative_metric_identity_mismatch; matching family reads preserve raw values. No continuity inference is introduced.
- Exact-head CI (all SUCCESS):
  - A0a run 52559665563: PR regression 647 passed, 27 skipped, 1 warning; retrospective baseline 646 passed, 27 skipped, 1 warning; D6 PASS. Artifacts: regression 18160627539; baseline 18162140328.
  - A0b run 52559665567: 647 passed, 27 skipped, 1 warning. Artifact 18160224942.
  - A0c run 52559665515: 647 passed, 27 skipped, 1 warning. Artifact 18162350567.
  - Unit 04 run 52559665585: unit04 and point-in-time live-connectivity jobs SUCCESS. Artifacts: report 18160563846; connectivity evidence 18160903212.
- Merge method: squash. Merge commit / new main HEAD: 6cf521dd7ecbb6d0a7faea8c81699c1284b38485.
- The 27 optional live-market tests remain SKIPPED/UNVERIFIED. Point-in-time connectivity is not continuous-service evidence.
- No schema, migration, dependency, public API, owner threshold or capability-status changes. Unit 08 remains BUILD IN PROGRESS / NO-GO.

### Next implementation checkpoint

1. Continue from main @ 6cf521dd7ecbb6d0a7faea8c81699c1284b38485.
2. Unit 07: review multi-level structural validation against the venue normalization contract, then complete writer/read transaction and migration-upgrade regression evidence.
3. Unit 08: audit historical read coverage, event replay/deduplication, raw-unit and contract identity isolation; keep non-comparable values unaggregated.
4. Maintain separate Unit 07/08 acceptance matrices and do not close either unit on CI alone.


## 2026-12-29 — PR #66 merged (order-book stream-state transaction atomicity)

- Base before merge: main @ 29f332e53355969101e477f0f2bd3b09c38a224d.
- Tested exact PR head: 7f0d8316fe33826dac1ac92782d86668ab9e927f.
- Changed file: backend/tests/test_b01_writer.py (test-only; 26 additions).
- Added deterministic failure injection at the final orderbook_stream_state insert, after observation header and depth-level writes. The test asserts the IntegrityError and verifies that orderbook_observations, orderbook_observation_levels and orderbook_stream_state all remain empty, proving transaction rollback across all three writes.
- Exact-head CI (all SUCCESS): A0a run 52605376827 (D6 guard and isolated positive/negative fixtures passed; retrospective main baseline and complete deterministic PR regression completed; artifacts: regression 18180057354 and baseline 18178724349); A0b run 52605376715 SUCCESS; A0c run 52605376773 SUCCESS; Unit 04 run 52605376763 SUCCESS (unit04 and point-in-time live-connectivity jobs).
- All five exact-head check runs completed successfully. The 27 optional live-market tests remain SKIPPED/UNVERIFIED; point-in-time connectivity is not continuous-service evidence.
- Merge method: squash. Merge commit / verified main HEAD: f5e0c9230ba2d189a0df59220bbcc712d12bda24.
- Test-only; no runtime, schema, migration, dependency, API, threshold, or capability-status changes. Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.


## 2026-12-29 — PR #68 merged (provider liquidation identity scope)

- Base before merge: main @ e78fd7528a1c961fbdc1e42ff52c7db9b5f5c090.
- Tested exact PR head: f8af729936fccb4ecb95b41aac36bc308e07ab12.
- Changed file: backend/tests/test_b01_writer.py (test-only; 59 additions).
- Added deterministic regressions for (1) replay of the same provider liquidation event ID across different connection epochs being rejected with one original row retained, and (2) identical provider event IDs being independently accepted for distinct market identities when dedupe keys are market-scoped.
- Exact-head CI: A0a run 52606480689 SUCCESS (D6/governance regression completed; artifacts: regression 18181486602, baseline 18181666368); A0b run 52606480812 SUCCESS; A0c run 52606480581 SUCCESS; Unit 04 run 52606480688 SUCCESS (unit04 and point-in-time live-connectivity jobs).
- All exact-head check runs succeeded. The 27 optional live-market tests remain SKIPPED/UNVERIFIED; point-in-time connectivity is not continuous-service evidence.
- Merge method: squash. Merge commit / verified main HEAD: cb6e9b8a490a7c1a31968e47511c5a0ff5edf1a1.
- Test-only; no runtime/schema/migration/dependency/API/threshold/capability-status changes. Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.


## 2026-12-29 — PR #70 merged (funding next-settlement timestamp validation)

- Base before merge: main @ 09bfec736cbeb5ba7567c09e0d89c57dcfc34068.
- Tested exact PR head: 29889a3bf3e81f0e1517f28b525429ffb5e063d7.
- Changed files: backend/radar/b01/writer.py and backend/tests/test_b01_writer.py.
- Writer now validates an optional funding `next_funding_ts` using the existing explicit UTC timestamp contract. Missing timestamps remain allowed; no value is inferred or fabricated.
- Added deterministic negative cases for naive, non-UTC-offset and malformed timestamps, plus a positive UTC persistence case. Invalid values are rejected before insertion.
- Exact-head CI: A0a run 52607951346 SUCCESS (D6 guard, isolated fixtures, governance checks, retrospective baseline and complete deterministic backend regression all succeeded; artifacts: regression 18182241563, baseline 18182625521); A0b run 52607951395 SUCCESS; A0c run 52607951281 SUCCESS; Unit 04 run 52607951214 SUCCESS (unit04 and point-in-time live-connectivity jobs).
- All five exact-head check runs completed SUCCESS. Point-in-time connectivity does not establish continuous service; optional live-market skips are not passes.
- Merge method: squash. Merge commit / verified main HEAD: 508f404f25c47f699dc712b959a1e7555dbf3ee4.
- Narrow validation and tests only; no schema, migration, dependency, public API, threshold, freshness policy or capability-status changes. Unit 08 remains BUILD IN PROGRESS / NO-GO.


## 2026-12-29 — PR #71 merged (historical liquidation event read boundary)

- Main before PR merge: 9b561c193b77b65c23610390c859eaccb1a0176b (PR base was refreshed after the independent docs-only PR #72 merge).
- Tested exact PR head: e750af11997ab8448f2638cd3c0b83629ccc79b2.
- Changed files: backend/radar/b01/read_service.py and backend/tests/test_b01_read_service.py.
- Added exact-identity historical liquidation read by event ID + market ID + source ID. Returns raw event/provider identity, side, amount/unit and stored event integrity; does not borrow mutable stream state. Freshness remains UNASSESSED and production_eligible remains false.
- Added deterministic tests for valid event reads, stored GAP_DETECTED status, missing event, blank event ID and cross-source rejection.
- Exact-head CI: A0a run 52608578687 SUCCESS (D6 guard, isolated fixtures, governance checks, retrospective baseline and full deterministic backend regression; artifacts: regression 18179994422, baseline 18180923233); A0b run 52608578742 SUCCESS; A0c run 52608578661 SUCCESS; Unit 04 run 52608578759 SUCCESS (unit04 and point-in-time live-connectivity jobs).
- All five exact-head check runs completed SUCCESS. Point-in-time connectivity is not continuous-service evidence; optional live-market skips are not passes.
- Merge method: squash. Merge commit / verified main HEAD: 4647403e6ae44044388ef0799d97cdc0a5704ba0.
- Additive read-service/test change only; no schema, migration, dependency, public HTTP route, threshold, freshness or capability-status changes. Unit 08 remains BUILD IN PROGRESS / NO-GO.


## 2026-12-29 — PR #74 merged (liquidation read structural integrity)

- Base before merge: main @ a40cf05c302b5a2332a4cad15a962ee5c4458901.
- Tested exact PR head: 755fc4222744cec29cc91e4f41cb440c7d61cd09.
- Changed files: backend/radar/b01/read_service.py and backend/tests/test_b01_read_service.py.
- Historical liquidation event eligibility now also requires structurally valid raw side, amount/unit, optional price and supported data state. Malformed raw values remain visible for diagnosis but cannot be marked event-integrity eligible.
- Added deterministic read-side regressions for NaN/zero amounts and infinite price. No freshness, stream-completeness or production eligibility is inferred.
- Exact-head CI: A0a run 52609736643 SUCCESS (D6 guard, isolated fixtures, governance checks, retrospective baseline and full deterministic backend regression; artifacts: regression 18183081441, baseline 18182701311); A0b run 52609736629 SUCCESS; A0c run 52609736738 SUCCESS; Unit 04 run 52609736620 SUCCESS (unit04 and point-in-time live-connectivity jobs).
- All five exact-head check runs completed SUCCESS. Point-in-time connectivity is not continuous-service evidence; optional live-market skips are not passes.
- Merge method: squash. Merge commit / verified main HEAD: 5c03c864500319b071e399d9f0d30f426f565039.
- Additive read validation and tests only; no schema, migration, dependency, API, threshold, freshness policy or capability-status changes. Unit 08 remains BUILD IN PROGRESS / NO-GO.

 
## 2026-12-29 — PR #76 merged (Bybit SPOT depth fixture profile)

- Base before merge: main @ 858f3ddae0fe1a7f917d7acf5f4fecbe4e43e3e8.
- Final tested exact PR head: 7ffb55ada683ff8d7a2dec44fafa59dc5e158266. The earlier superseded head dd4f5fc90f42873d7f0b3b4a11f8224a31cabc11 had one test-expectation failure: the test expected last_sequence to clear on a gap, while the shared BookSession deliberately retains the last accepted sequence for diagnostics. The test was corrected; the implementation still invalidates the book.
- Added backend/radar/b01/bybit_spot_depth.py and backend/tests/test_bybit_spot_depth.py; updated backend/radar/b01/profiles/registry.json and test_b01_contracts.py.
- Implements Bybit V5 SPOT REST 1000-level snapshot and WebSocket orderbook.1000.{symbol} fixture protocol: strict decimal-string/symbol/topic validation, timestamps, u continuity, stale duplicate handling, gap invalidation, u=1 resnapshot, zero-size deletion, buffered reconciliation and explicit checksum UNSUPPORTED.
- Registry state: Bybit orderbook FIXTURE_VERIFIED only; Bybit derivatives remain ADAPTER_REQUIRED; other eight venues remain PROFILE_REQUIRED for orderbook. No production auto-enable or live Bybit orderbook claim.
- Exact final-head CI: A0a run 52611055094 SUCCESS (D6 PASS; full deterministic regression 674 passed / 27 skipped / 1 warning; retrospective main baseline 660 passed / 27 skipped; artifacts: regression 18183251263, baseline 18182958273); A0b run 52611055105 SUCCESS; A0c run 52611055103 SUCCESS; Unit 04 run 52611055174 SUCCESS (full backend suite and point-in-time connectivity jobs).
- All five final exact-head checks completed SUCCESS. The 27 optional live-market tests remain SKIPPED/UNVERIFIED. The point-in-time connectivity job does not test or prove continuous Bybit orderbook service.
- Merge method: squash. Merge commit / verified main HEAD: d8d5d15870cc2b54316a5c4951a865f433d5938f.
- No schema, migration, dependency, public API, freshness threshold, production capability promotion or live-status change. Unit 07 remains BUILD IN PROGRESS / NO-GO.


## 2026-12-29 — Historical PR #47 and PR #50 evidence reconciled

These entries were present in the superseded open PR #55 but absent from the current main ledger. They are recorded here once, without duplicating PR #52/#54 entries already present above.

### PR #47 — Unit 08 per-metric persistence failure isolation

- PR: https://github.com/bsamrashed2024-a11y/radar/pull/47
- Tested exact head: `f6de0981f7cdcd05b4ce3a80103c990dc0438131`; base: `2eab2c12ab7e2b3c5a4a712ac86e306db7e12d15`.
- Changed file: `backend/tests/test_binance_usdm_service.py` (test-only).
- Added regression proving one current-OI semantic persistence failure does not block historical OI or long/short persistence; each metric retains its own state/reason.
- Exact-head workflows: A0a `52546901845`, A0b `52546902020`, A0c `52546901876`, Unit 04 `52546901880`; all completed SUCCESS.
- Recorded regression count: 625 passed / 27 skipped / 1 warning.
- Merge commit: `476e067f7b6f301e587013e09b7833939fcf09bd` (squash).

### PR #50 — explicit integer depth-limit validation

- PR: https://github.com/bsamrashed2024-a11y/radar/pull/50
- Tested exact head: `9b4e420c92836bfaccdfee0e0f559d62892b227f`; base: `476e067f7b6f301e587013e09b7833939fcf09bd`.
- Changed files: `backend/radar/b01/metrics.py`, `backend/tests/test_b01_metrics.py`.
- `compute_depth_metrics` rejects boolean, float and string depth limits explicitly; no default band, slippage target or production threshold was introduced.
- Exact-head workflows: A0a `52547626497`, A0b `52547626413`, A0c `52547626460`, Unit 04 `52547626420`; all completed SUCCESS.
- Recorded regression count: 627 passed / 27 skipped / 1 warning.
- Merge commit: `adb241d0b7ae5de4bd1f32fdd31d27633006f16c` (squash).

## 2026-12-29 — PR #78 merged (OKX SPOT books fixture profile)

- Base before merge: `main @ 0b8522dcedf753de29e891b590ffb6931111d243`.
- PR: https://github.com/bsamrashed2024-a11y/radar/pull/78
- Final tested exact head: `fc371467db546b1f4a4dceca1c80b64bff9c7dba`.
- Change: added `backend/radar/b01/okx_spot_depth.py` and `backend/tests/test_okx_spot_depth.py`; updated the fail-closed venue registry and its contract test.
- Protocol profile: OKX V5 SPOT REST `/api/v5/market/books` (depth 1..400) plus public `books` WebSocket snapshot/update; strict instrument identity, decimal-string four-field rows, deprecated field must be zero, timestamp and sequence validation.
- Sequence behavior: first buffered update must bridge the REST snapshot boundary; later updates require exact `prevSeqId` chain. Empty same-sequence messages are heartbeats; non-empty same-sequence updates fail closed; lower sequence requires a new snapshot; zero quantity deletes a level.
- Checksum is explicitly `UNSUPPORTED`; no checksum verification is claimed. Crossed pre-open books are not eligible. HTTP status classification preserves rate-limit/access/geo/degraded distinctions.
- An initial test incorrectly expected a sequence gap before the first update had bridged the snapshot. The fixture was corrected to establish the bridge first and then introduce a real chain gap. No production sequence rule was weakened.
- Exact-head CI (all five check runs SUCCESS): A0a run `52614030414` (D6 PASS; PR regression **690 passed / 27 skipped / 1 warning**; exact main baseline **674 passed / 27 skipped / 1 warning**; artifacts regression `18183953869`, baseline `18184606916`); A0b run `52614030370`; A0c run `52614030526`; Unit 04 run `52614030457` (unit04 and point-in-time live-connectivity jobs SUCCESS; artifacts report `18183248243`, connectivity evidence `18185165138`). The additional deterministic-regression check also completed SUCCESS.
- Merge method: squash. Merge commit / verified `main` HEAD: `0b5d78f1b002821ff12d512536ed619618556635`.
- Registry state after merge: Binance, Bybit and OKX orderbook profiles are `FIXTURE_VERIFIED`; the remaining seven venues are `PROFILE_REQUIRED`. All derivatives profiles other than Binance USD-M remain `ADAPTER_REQUIRED`; Binance USD-M remains `READY_FOR_TEST`.
- Fixture verification is not `SUPPORTED`, `LIVE` or continuity evidence. The 27 optional live-market tests remain skipped/unverified; the point-in-time connectivity job does not prove a continuous OKX order-book service.
- No schema, migration, dependency, public API, freshness threshold, retry budget or production capability promotion was introduced. Units 07 and 08 remain **BUILD IN PROGRESS / NO-GO**.

## Current B01 checkpoint after PR #78

- Verified main: `0b5d78f1b002821ff12d512536ed619618556635`.
- Candidate limited scope for later separate acceptance: Unit 07 fixture profiles for Binance/Bybit/OKX only; Unit 08 Binance USD-M only, and only the individually evidenced raw/settled/sampled metric semantics documented in the implementation status. This is a candidate scope, not an acceptance decision or a completion claim.
- Explicitly excluded: all production `LIVE`/`SUPPORTED`/`CONTINUOUS` claims; unapproved freshness/depth/slippage/retention/retry/clock/request/revalidation values; unproven venues and metrics; computed leverage; complete liquidation totals; cross-population or unlike-contract aggregation; public API and Radar AI tools.
- ADR §13.4–§13.5 remains the authority for already approved staged BUILD design. The unresolved decision IDs and their fail-closed behavior are restated in the current acceptance appendix; no numerical policy is inferred from test fixtures.
- Unit 07 and Unit 08 remain NO-GO until their own gap-by-gap acceptance records, reports and owner approval are complete.


### Governance verification limitation — main branch protection

- A read of the GitHub main-branch protection endpoint was attempted during this reconciliation and returned HTTP 403 `Resource not accessible by integration`.
- No branch-protection or ruleset setting was changed. The current protection state is therefore **NOT VERIFIED by this session**; do not repeat the third-party `protected: false` claim as independently rechecked.
- Repository owner should verify required reviews/status checks and prevent direct pushes in GitHub repository settings. This is a governance follow-up, not a B01 capability or acceptance pass.


## 2026-12-29 — PR #79 and PR #80 documentation reconciliations

- PR #79 merged by squash as `67a3967f1f4cc8eb749f693e1fbf4bfdee112ff0`; it added the separate Unit 07/08 limited-scope acceptance dockets, updated the B01/acceptance matrix/ADR/global ledger, and restored the unique historical PR #47/#50 evidence from superseded PR #55.
- PR #55 was closed unmerged after its unique #47/#50 evidence was preserved in the current ledger; its PR #52/#54 material was already present in main.
- PR #80 merged by squash as `2ba5e12729410ebe105af02da2db645908662136`; it corrected the status header to distinguish implementation baseline from later documentation-only changes. Exact-head A0a run `52616125148` SUCCESS, D6 PASS; 690 passed / 27 skipped / 1 warning; baseline 690 passed / 27 skipped / 1 warning. Artifacts: regression `18185605882`, baseline `18185836387`.
- These were documentation-only changes. They did not change B01 runtime, schema, migration, dependencies, public API, venue registry, production thresholds or capability states. Unit 07 and Unit 08 remain NO-GO.


## 2026-12-30 — Unit 07/08 acceptance traceability review

- Base: `main @ 470aa2d383795123e2d3a536ab7554fdaf01aeab` (documentation reconciliation; B01 implementation baseline remains `0b5d78f1b002821ff12d512536ed619618556635`).
- Added requirement-to-code/test maps to `docs/units/07-ACCEPTANCE-RECORD.md` and `docs/units/08-ACCEPTANCE-RECORD.md`.
- Unit 07 traceability covers Binance/Bybit/OKX fixture adapters, book structure, sequence handling, metric contracts, writer/read isolation and migration evidence. Explicit gaps: spoofing heuristic tests, production freshness/continuity/resync, full API/AI integration, and per-unit counts.
- Unit 08 traceability covers Binance USD-M funding, OI, global all-account long/short, sampled liquidation identity/replay, historical read boundaries and fail-closed leverage. Explicit gaps: dated/inverse coverage, other venues, full API/AI integration, and per-unit counts.
- Aggregate PR #78 A0a evidence: run `52614030414`, 690 passed / 27 skipped / 1 warning; artifact `18183953869`. Do not attribute aggregate totals to either unit. 27 live skips remain UNVERIFIED.
- No runtime, schema, migration, dependency, API, capability, freshness, threshold or production-policy change. Both units remain NOT ACCEPTED / NO-GO pending independent review and owner approval.


## 2026-12-30 — PR #82 merged; limited-scope evidence workflow added

- PR #82 (traceability reconciliation) merged to main: `5ad63f03cf50970559db766a2c70ecd9dc47d54c`.
- A0a Governance Gate on exact PR #82 head `9eec6427694d8ece5f5c06c0e02e9031b745b5b8`: run `52619136888`, SUCCESS; job `governance-and-regression` ID `162828991718`.
- New workflow: `.github/workflows/b01-acceptance.yml`; separate Unit 07 and Unit 08 test selections, each with an HTML artifact. Shared `test_b01_*.py` modules overlap and must be identified as shared evidence.
- New PR exact-head run and report IDs: PENDING. Do not infer test counts before successful completion.
- Owner-approved scope only. Independent reviewer sign-off remains PENDING; final acceptance remains NO-GO; live capability UNVERIFIED.


- Preliminary B01 Acceptance Evidence run `52621233498` on `915b90e9c9c9500d98fdcb9b80d282ee5267fc6b`: Unit 07 167 passed (job `162836016165`, artifact `18187026973`); Unit 08 157 passed (job `162836028801`, artifact `18186763994`). Both jobs SUCCESS. A final exact-head rerun follows the explicit pytest asyncio configuration update; independent review is still pending.


## 2026-12-30 — Exact-head B01 and regression evidence (initial completed pass)

- Evidence source head: `0d691b3880952bedd813342e754ca3148ca66bb2` (PR #83; final PR head will be rerun after this record update; see exact-head checks attached to PR #83).
- Unit 07 selected suite: **167 passed**, 0 failed, 0 skipped; B01 run [52622000380](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52622000380), job `162838602835`, report artifact [18186498275](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52622000380/artifacts/18186498275).
- Unit 08 selected suite: **157 passed**, 0 failed, 0 skipped; same B01 run, job `162838603307`, report artifact [18185499463](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52622000380/artifacts/18185499463).
- The two selections both include shared `test_b01_*.py` modules. Counts are per selected command and are **not mutually exclusive or additive**; do not label them as exclusive Unit-only totals.
- A0a Governance Gate: run [52622000569](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52622000569) SUCCESS; D6 PASS; retrospective main baseline 690 passed / 27 skipped / 1 warning; PR regression 690 passed / 27 skipped / 1 warning. Artifacts: regression [18187162417](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52622000569/artifacts/18187162417), baseline [18186753248](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52622000569/artifacts/18186753248).
- A0b HTTP Status Policy: run [52622000455](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52622000455) SUCCESS; full regression 690 passed / 27 skipped / 1 warning; artifact [18185699883](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52622000455/artifacts/18185699883).
- A0c Source Provenance: run [52622000431](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52622000431) SUCCESS; full regression 690 passed / 27 skipped / 1 warning; artifact [18187112092](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52622000431/artifacts/18187112092).
- Unit 04 Connector Tests: run [52622000516](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52622000516) SUCCESS; unit04 and point-in-time connectivity jobs SUCCESS. Artifacts: backend report [18186889585](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52622000516/artifacts/18186889585), connectivity evidence [18185784602](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52622000516/artifacts/18185784602). Point-in-time connectivity is not continuous-service evidence.
- The 27 skipped optional live-market tests remain **UNVERIFIED**, not passes. The one pytest warning is retained in the regression record; it does not change the successful exit status.
- Independent reviewer sign-off remains **PENDING**. This implementation/audit session is not an independent reviewer. Owner approval applies only to the bounded scopes stated above; final acceptance remains NO-GO until independent review is recorded.


## 2026-12-30 — PR #83 final limited-scope acceptance docket

- PR: #83, branch `acceptance/b01-unit07-08-evidence`; evidence-bearing head `0571f6e0d34d9f5fecf9dbfd908129a115ee6e8a`.
- Unit 07 selected suite: 167 passed / 0 failed / 0 skipped; run `52622767535`, job `162841252471`, artifact `18187528192`.
- Unit 08 selected suite: 157 passed / 0 failed / 0 skipped; run `52622767535`, job `162841251605`, artifact `18187154426`.
- Shared B01 tests are included in both commands; counts overlap and are not additive.
- Exact-head workflows: A0a `52622767581`, A0b `52622767603`, A0c `52622767540`, Unit 04 `52622767558` — all SUCCESS.
- Independent read-only review attestation was supplied by the project owner and is transcribed in the acceptance records; it is not a human sign-off and is not represented as performed by this implementation session.
- Decision: Unit 07 ACCEPTED — LIMITED SCOPE (Binance/Bybit/OKX SPOT fixture profiles only); Unit 08 ACCEPTED — LIMITED SCOPE (Binance USD-M raw/partial metrics; leverage disabled). No LIVE/SUPPORTED/CONTINUOUS, production freshness/resync, public API, Radar AI or excluded capabilities.
- Final documentation head and post-update CI outcomes must be added after the final documentation commit; no merge until all required exact-head checks succeed.


## 2026-12-30 — PR #83 merged; post-merge reconciliation

- PR #83 (`acceptance/b01-unit07-08-evidence`) was squash-merged after all five required workflows completed SUCCESS on the exact final PR head `d80bdd4aaa655dac884dc46abe3e3921b7abfe43`.
- Merge commit and resulting `main` head: `91a03447f78908ecb9f4cdc6ed85b3711c760b3b`.
- Exact final-head workflows: B01 Acceptance Evidence `52625312746`; A0a Governance Gate `52625312684`; A0b HTTP Status Policy `52625312675`; A0c Source Provenance `52625312685`; Unit 04 Connector Tests `52625312715`. All completed SUCCESS on `d80bdd4aaa655dac884dc46abe3e3921b7abfe43`.
- Final selected suites: Unit 07 167 passed / 0 failed / 0 skipped; Unit 08 157 passed / 0 failed / 0 skipped. Shared B01 modules overlap; counts are not additive or mutually exclusive.
- The merged main acceptance records and matrix retain ACCEPTED — LIMITED SCOPE. Unit 07 scope remains Binance/Bybit/OKX SPOT fixture profiles only; Unit 08 remains Binance USD-M raw/partial metrics only with leverage disabled.
- Live capability remains UNVERIFIED — NOT CLAIMED. The 27 optional live tests remain skipped/unverified; point-in-time connectivity is not continuous-service evidence. No LIVE/SUPPORTED/CONTINUOUS, production freshness/resync, public API, Radar AI, excluded venue, or paid capability is authorized.
- This post-merge entry supersedes any earlier pending-merge statements in this ledger for PR #83. Historical entries are retained unchanged for auditability.


## 2026-12-30 — Unit 09 readiness review (PR #86)

- Reviewed draft specification at head `9d58dc0bd33677a9cb5c214177c6dcf9acbce0c2`; review ID `6561828044` submitted as COMMENT, not APPROVE.
- Unit 09 Definition of Ready is NOT MET: first-wave chain/provider matrix, free-tier/rate-limit evidence, attribution policy, large-flow threshold/valuation policy, retention/reorg policy, and existing schema/repository inventory are not yet evidenced.
- Safe preparatory scope only: provider-neutral contracts and deterministic TEST_FIXTURE coverage for stable event identity, deduplication/idempotent replay, finality/reorg correction, and fail-closed unknown attribution/valuation. No live adapter, WHALE label, production threshold, paid RPC/indexer, dependency, migration, public API, or Radar AI exposure is authorized by the current draft.
- Unit 09 remains PENDING / NOT ACCEPTED. No chain coverage or production capability is claimed.
- The review is technical maintainer feedback; it is not an independent human review, GitHub APPROVE, or unit acceptance.
