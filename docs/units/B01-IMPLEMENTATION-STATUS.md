# B01 — Units 07 + 08 implementation status

**Implementation PR:** #24  
**Base:** `main @ 0e8460b222e936c46cde21817a0f0b9f6f061d21`  
**Branch:** `feat/b01-liquidity-derivatives-build`  
**Status:** BUILD IN PROGRESS — BOTH UNITS NO-GO  
**Policy:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST.

## Delivered in the current implementation branch

- SQLite migration 007 creates eight new observation/state/evidence tables. Existing migrations 001–006 and legacy table primary keys are untouched.
- New order-book observations are separate from the legacy `orderbook_snapshots` table; new funding, OI, long/short and liquidation records are separate from legacy derivative tables.
- New financial values use normalized decimal TEXT; legacy REAL columns remain compatibility-only.
- Order-book normalization rejects non-positive/non-finite values, duplicate price levels, invalid ordering and crossed/locked books.
- Book session identity is scoped by Radar connection epoch. Reconnect invalidates the prior book and requires a new snapshot. Gaps invalidate the book.
- Checksum state distinguishes VERIFIED, MISMATCH and UNSUPPORTED; unsupported checksum is never described as verified.
- Venue-specific sequence, checksum and diff mutation require an explicit profile; missing profile is fail-closed.
- Exact-decimal liquidity spread/depth/slippage primitives and a versioned metric registry are present. Slippage returns unavailable when available depth is insufficient.
- Derivatives primitives preserve funding interval/convention, raw OI unit and provider notional, comparability dimensions, leverage status, and liquidation dedupe method/version.
- Internal writer uses the existing crypto DataGate and DataState contract, stores observations transactionally, and does not use Unit 06 ExternalDataGate.
- Unit 02 migration/table inventory tests and Unit 06 table-count regression were updated additively.

## Explicitly not delivered / not LIVE

- Binance SPOT depth protocol is `FIXTURE_VERIFIED` against deterministic official-shape fixtures only; it is not LIVE or SUPPORTED. The remaining nine venue entries remain `PROFILE_REQUIRED` for order-book protocol. All ten venues remain `ADAPTER_REQUIRED` for derivatives. No capability is marked SUPPORTED.
- Binance SPOT has a fixture-tested REST snapshot parser and WebSocket diff-depth protocol adapter; no live end-to-end synchronization/continuity test has passed. The other nine venues have no validated depth profile.
- No production resync worker, bounded queue integration, freshness/clock policy, retention/compaction policy, request budget or evidence revalidation scheduler is enabled.
- No source adapter is enabled for funding, OI, liquidations or long/short populations.
- No production public API or Radar AI tool is added.
- No live continuity, live freshness or continuous-stream claim is made.
- PostgreSQL/Supabase migration is not included; migration 007 is SQLite only.

## Acceptance gates still open

1. A0a governance and complete deterministic regression on the exact latest PR head.
2. A0b/A0c and relevant Unit 04/06 regression workflows on the same head.
3. Focused B01 tests including writer transaction rollback, duplicate/replay idempotency, derivative observation writes and migration upgrade compatibility.
4. Per-venue recorded payload fixtures and explicit profile contracts before any venue is SUPPORTED.
5. Unit 07 and Unit 08 separate acceptance matrices, evidence reports, known limitations and exact tested SHAs.

A passing CI run on this implementation PR is necessary but not sufficient to close either unit. No skipped optional-live test is a pass.
