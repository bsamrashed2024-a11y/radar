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

