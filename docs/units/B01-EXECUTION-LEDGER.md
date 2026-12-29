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


## 2026-12-29 — PR #47 merged (Unit 08 per-metric persistence failure isolation)

- Base: main @ 2eab2c12ab7e2b3c5a4a712ac86e306db7e12d15.
- Tested head: f6de0981f7cdcd05b4ce3a80103c990dc0438131.
- Changed file: backend/tests/test_binance_usdm_service.py (87 additions).
- Exact-head A0a 52546901845: SUCCESS; D6 PASS; baseline 624 passed, 27 skipped; PR-head 625 passed, 27 skipped, 1 warning.
- A0b 52546902020: SUCCESS, 625 passed, 27 skipped, 1 warning.
- A0c 52546901876: SUCCESS, 625 passed, 27 skipped, 1 warning.
- Unit 04 52546901880: SUCCESS (unit04 and point-in-time live-connectivity jobs).
- Artifacts: A0a regression 18156560796, baseline 18155566866, A0b 18154784410, A0c 18155995951, Unit 04 report 18154857658, connectivity evidence 18154363531.
- Merge method: squash. Merge commit / new main HEAD: 476e067f7b6f301e587013e09b7833939fcf09bd.
- Test proves one current-OI semantic persistence failure does not block historical OI or long/short persistence; each metric retains its own state/reason. Test-only; no runtime/schema/dependency/policy change.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

## 2026-12-29 — PR #49 superseded; PR #50 merged (depth-limit type validation)

- PR #49 was tested on base 2eab2c12ab7e2b3c5a4a712ac86e306db7e12d15; exact-head A0a 52547301124, A0b 52547301371, A0c 52547301250, Unit 04 52547301101 all succeeded. A0a/A0b/A0c each reported 626 passed, 27 skipped, 1 warning. It was closed unmerged after PR #47 advanced main; evidence retained.
- PR #50 rebased the same change onto current main 476e067f7b6f301e587013e09b7833939fcf09bd.
- Tested head: 9b4e420c92836bfaccdfee0e0f559d62892b227f.
- Changed files: backend/radar/b01/metrics.py, backend/tests/test_b01_metrics.py (2 files; 4 additions, 2 deletions).
- Exact-head A0a 52547626497: SUCCESS; D6 PASS; baseline 625 passed, 27 skipped; PR-head 627 passed, 27 skipped, 1 warning.
- A0b 52547626413: SUCCESS, 627 passed, 27 skipped, 1 warning.
- A0c 52547626460: SUCCESS, 627 passed, 27 skipped, 1 warning.
- Unit 04 52547626420: SUCCESS (unit04 and point-in-time live-connectivity jobs).
- Artifacts: A0a baseline 18156726282, A0a regression 18156521585, A0b 18156161313, A0c 18155747907, Unit 04 report 18156656172, connectivity evidence 18155257302.
- Merge method: squash. Merge commit / new main HEAD: adb241d0b7ae5de4bd1f32fdd31d27633006f16c.
- compute_depth_metrics now rejects boolean, float and string depth limits explicitly, instead of raising a later slice TypeError. No default depth/band/slippage target, schema, dependency or capability state was added.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

### Next checkpoint

1. Continue B01 deterministic acceptance work from main @ adb241d0b7ae5de4bd1f32fdd31d27633006f16c.
2. Unit 07: preserve fail-closed snapshot/diff sequencing and overflow behavior; continue historical integrity reads, deterministic metric coverage and operational telemetry. Any metric persistence schema requires ADR review first.
3. Unit 08: extend replay/reconnect liquidation dedupe, market/contract identity, metric-specific failure isolation and read-contract coverage.
4. Do not introduce production freshness, depth-band, slippage, retention, resync/request-budget, clock-skew or evidence-revalidation values without owner approval.
5. Keep separate Unit 07 and Unit 08 acceptance records. Neither unit is complete; no LIVE/SUPPORTED claims are authorized by these merges.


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
- Test confirms a replayed liquidation event with the same composite dedupe identity is rejected across different connection epochs; the database retains exactly one event and the new stream epoch is marked DEGRADED/STALE rather than silently double-counted.
- Test-only; no schema/runtime/dependency/policy change. No complete liquidation tape or LIVE/SUPPORTED claim.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

### Next checkpoint

1. Continue from main @ 858cfc3821fd732c6028b6aa49b4e00aba3dee48.
2. Unit 07: add historical observation reads that use the observation's own integrity evidence and never let later stream state rewrite historical truth; keep freshness UNASSESSED.
3. Unit 08: extend exact historical derivative reads, liquidation identity/replay evidence and source/market/metric isolation without inferring continuity from REST polling.
4. Review migration/metric persistence design through ADR before adding schema; do not change migrations 007/008.
5. Keep owner decisions for freshness, depth bands, slippage targets, retention, resync/request budgets, clock skew and evidence revalidation unresolved until approved.
6. Keep separate Unit 07/08 acceptance matrices; neither is complete or LIVE/SUPPORTED.


## 2026-12-29 — PR #54 merged (historical observation read boundary)

- Base: main @ 858cfc3821fd732c6028b6aa49b4e00aba3dee48.
- Tested head: bc222a9dc8ce5f46385758a627c18f7c22312f1a.
- Changed files: backend/radar/b01/read_service.py and backend/tests/test_b01_read_service.py (147 additions).
- Exact-head A0a 52549510528: SUCCESS; D6 PASS; baseline 628 passed, 27 skipped; PR-head 631 passed, 27 skipped, 1 warning.
- A0b 52549510514: SUCCESS, 631 passed, 27 skipped, 1 warning.
- A0c 52549510651: SUCCESS, 631 passed, 27 skipped, 1 warning.
- Unit 04 52549510563: SUCCESS (unit04 and point-in-time live-connectivity jobs).
- Artifacts: A0a regression 18156987502, baseline 18156573477, A0b 18156247129, A0c 18157165825, Unit 04 report 18155358554, connectivity evidence 18155632914.
- Merge method: squash. Merge commit / new main HEAD: 7c0d43e5ce2ec4e6bccad04e9298fab40d728cce.
- Historical order-book reads use the observation's own persisted integrity/origin/checksum and do not join mutable current stream state; later gaps cannot rewrite prior historical evidence.
- Historical derivative reads return raw rows and explicitly mark historical integrity NOT_STORED because the current derivative schema does not persist per-observation continuity. They never infer historical continuity from the latest stream-state row.
- Both historical read paths keep freshness UNASSESSED and production_eligible=false. Internal only; no public API route, schema, migration, dependency or policy change.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

### Next checkpoint

1. Continue from main @ 7c0d43e5ce2ec4e6bccad04e9298fab40d728cce.
2. Unit 07: add explicit historical gap/resync event evidence and safe telemetry without choosing owner-controlled resync/freshness budgets.
3. Unit 08: determine the ADR-approved path for persisting per-observation continuity for derivatives; current historical reads honestly report NOT_STORED.
4. Review any migration/schema extension through ADR first; preserve migrations 007/008 and all legacy rows/keys.
5. Keep freshness, depth bands, slippage targets, retention, resync/request budgets, clock skew and evidence revalidation owner-controlled and unresolved.
6. Keep Unit 07 and Unit 08 acceptance separate; neither is complete or LIVE/SUPPORTED.
