# B01 — Units 07 + 08 implementation status

**Baseline:** `main @ f1c221288e8c66508e69558bdebf959021e66d46`
**Prior merged PRs:** #24 (SQLite observation foundation), #25 (Binance Spot depth fixture profile)
**Current implementation PR:** #28
**Status:** BUILD IN PROGRESS — Units 07 and 08 remain NO-GO
**Policy:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST.

## Delivered in merged baseline

- SQLite migration 007 creates eight new observation/state/evidence tables. Migrations 001–006 and legacy primary keys remain untouched.
- New observations use normalized decimal TEXT; legacy REAL columns remain compatibility-only.
- Book normalization rejects invalid/non-finite values, duplicate levels, invalid ordering and crossed/locked books.
- Connection epoch, sequence-gap invalidation, checksum state and versioned venue profiles are modeled.
- Binance Spot depth has a fixture-verified REST snapshot parser and WebSocket diff-depth adapter. It is not LIVE or SUPPORTED.
- The ten-venue manifest is fail-closed: Binance Spot is FIXTURE_VERIFIED; the remaining nine order-book profiles remain PROFILE_REQUIRED.

## Added in the current build PR

- Writer now binds every observation to the market's declared exchange source; cross-exchange writes are rejected.
- Duplicate observation identities are explicit failures; writes use a transaction wrapper and never silently replace prior observations.
- Order-book writes require explicit observation kind and connection health, and the session profile version must match the persisted version.
- A failed replacement snapshot invalidates the previous book before validation; unsupported checksum verdicts remain UNSUPPORTED.
- Until a freshness policy is owner-approved and measured, observation writers default DataState to PARTIAL rather than claiming LIVE.
- Funding interval/convention and leverage provenance are strict; unknown funding interval cannot be annualized, and computed leverage requires source plus versioned formula metadata.
- Binance USDⓈ-M public derivatives adapter parses settled funding history, raw open interest, global all-account long/short ratios and liquidation snapshot events.
- Binance funding interval remains unknown unless symbol-specific fundingInfo provides it. Binance OI endpoints do not specify the native unit in the returned schema, so raw OI is stored as OTHER until contract metadata establishes the unit; provider value is not assigned a currency unless supplied explicitly.
- Binance liquidation snapshots are PARTIAL: the public stream reports only the largest liquidation order per symbol within each 1000 ms interval. No complete liquidation total is claimed.
- All new adapter tests use recorded payload shapes and MockTransport; no API credentials or paid services are required.

## Explicitly not delivered / not LIVE

- Binance Spot has no independently proven live end-to-end depth synchronization or continuity evidence. No venue capability is marked SUPPORTED.
- Binance USDⓈ-M derivatives parsing is fixture-tested but is not yet wired into a production collection/persistence worker. It is READY_FOR_TEST only, not SUPPORTED.
- The other nine venues remain ADAPTER_REQUIRED for derivatives; their order-book profiles remain PROFILE_REQUIRED.
- No production bounded resync worker, approved freshness/clock thresholds, retention/compaction policy, request-budget scheduler or capability-evidence revalidation scheduler is enabled.
- No venue-reported leverage adapter or calibrated computed leverage is enabled.
- No complete liquidation event tape, total liquidation-volume metric, or predicted funding claim is made.
- No production public API or Radar AI tool is added.
- No live continuity, live freshness or continuous-stream claim is made.
- PostgreSQL/Supabase migration is not included; migration 007 remains SQLite-only.

## Acceptance gates still open

1. A0a governance and complete deterministic regression on the exact latest PR head.
2. A0b/A0c and relevant Unit 04/06 regression workflows on the same head.
3. Writer transaction rollback, duplicate/replay idempotency, derivative observation writes and migration-upgrade compatibility.
4. Per-venue recorded payload fixtures and independent source evidence before any capability is SUPPORTED.
5. Unit 07 and Unit 08 separate acceptance matrices, evidence reports, known limitations and exact tested SHAs.
6. Explicit owner approval remains required for numeric freshness, depth, slippage, resync, clock-skew, retention, request-budget and capability-revalidation thresholds.

A passing CI run on this PR is necessary but not sufficient to close either unit. Skipped optional-live tests are not passes.
