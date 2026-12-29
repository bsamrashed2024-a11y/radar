# B01 — Units 07 + 08 implementation status

**Latest verified main:** `94b31801ca1cee29b7593b40af94850d0b37b512` (PR #37 squash merge; documentation-only reconciliation).
**Earlier implementation baseline:** `f1c221288e8c66508e69558bdebf959021e66d46`.
**Prior merged PRs:** #24 (SQLite observation foundation), #25 (Binance Spot depth fixture profile)
**Current implementation stack:** #28–#29 (combined writer/adapter hardening and Binance Spot + USD-M fixture adapters; PR #29 is a retry/integration PR over the reviewed #28 head), #30 (funding-kind and leverage-observation schema semantics), #33 (explicit liquidity depth bands), #34 (writer positive-metric validation and transaction rollback regression), #35 (explicit UTC timestamp validation).
**Status:** BUILD IN PROGRESS — Units 07 and 08 remain NO-GO. PRs #34, #35 and #37 are merged; see [B01 execution ledger](B01-EXECUTION-LEDGER.md) for exact SHAs and CI run IDs.
**Policy:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST.

## Delivered in merged baseline

- SQLite migration 007 creates eight new observation/state/evidence tables; additive migration 008 adds the ninth B01 table for leverage and classifies funding rates without guessing legacy rows. Migrations 001–007 and legacy primary keys remain untouched.
- New observations use normalized decimal TEXT; legacy REAL columns remain compatibility-only.
- Book normalization rejects invalid/non-finite values, duplicate levels, invalid ordering and crossed/locked books.
- Connection epoch, sequence-gap invalidation, checksum state and versioned venue profiles are modeled.
- Binance Spot depth has a fixture-verified REST snapshot parser and WebSocket diff-depth adapter plus a bounded one-session collector. The collector buffers diffs before snapshot acceptance, publishes only after a bridging event, and invalidates on sequence gaps or buffer overflow. Stored observations remain PARTIAL; the venue is not LIVE or SUPPORTED.
- The ten-venue manifest is fail-closed: Binance Spot is FIXTURE_VERIFIED; the remaining nine order-book profiles remain PROFILE_REQUIRED.

## Added in current implementation stack

- Writer binds every observation to the market's declared exchange source; cross-exchange writes are rejected.
- Duplicate observation identities are explicit failures; writes are transactional and never silently replace prior observations.
- Order-book writes require explicit observation kind and connection health, and the session profile version must match the persisted version.
- A failed replacement snapshot invalidates the previous book before validation; unsupported or invalid checksum verdicts fail closed.
- Binance Spot and USDⓈ-M WebSocket readers now respond to stop signals without waiting indefinitely for the next frame.
- Until freshness is owner-approved and measured, observation writers default DataState to PARTIAL rather than claiming LIVE.
- Funding observations explicitly distinguish SETTLED, PREDICTED and UNCLASSIFIED. Migration 008 leaves any pre-existing row UNCLASSIFIED rather than guessing.
- Leverage observations persist VENUE_REPORTED, COMPUTED or UNAVAILABLE with source IDs, as_of, formula ID/version and reason. Computed leverage requires a registered freshness policy plus per-source timestamps; the writer calculates age against as_of and rejects missing, future or stale inputs. The policy registry is empty by default, so no computed leverage can be persisted until an owner-approved policy is configured.
- Binance USDⓈ-M public adapter parses settled funding history, raw open interest, global all-account long/short ratios and liquidation snapshot events.
- Binance funding interval remains unknown unless symbol-specific fundingInfo provides it. Binance OI endpoints do not specify the native unit in the returned schema, so raw OI is stored as OTHER until contract metadata establishes the unit; provider notional is not assigned a currency unless supplied explicitly.
- Binance liquidation snapshots are PARTIAL: the public stream reports only the largest liquidation order per symbol within each 1000 ms interval. No complete liquidation total is claimed.
- Adapter tests use payload fixtures and MockTransport; no API credentials or paid services are required.

## Explicitly not delivered / not LIVE

- Binance Spot has no independently proven live end-to-end depth synchronization or continuity evidence. No venue capability is marked SUPPORTED.
- Binance USDⓈ-M REST metrics and sampled liquidation events now have a callable collector that writes through the B01 writer and records per-metric connection/integrity state. REST observations remain PARTIAL/UNVERIFIED; the collector is not scheduled or exposed through a production API. The venue remains READY_FOR_TEST, not SUPPORTED.
- The other nine venues remain ADAPTER_REQUIRED for derivatives; their order-book profiles remain PROFILE_REQUIRED.
- No production bounded order-book resync/retry worker, approved freshness/clock thresholds, retention/compaction policy, request-budget scheduler or capability-evidence revalidation scheduler is enabled. The Binance Spot collector is one session only and stops fail-closed on a gap/overflow; it does not auto-reconnect. The Binance derivatives collector has no automatic retry/scheduler and does not claim continuous collection.
- No venue-reported leverage adapter or calibrated computed leverage is enabled; the schema and writer can represent those states without inventing values.
- No complete liquidation event tape, total liquidation-volume metric, or predicted funding claim is made.
- No production public API or Radar AI tool is added.
- No live continuity, live freshness or continuous-stream claim is made.
- PostgreSQL/Supabase migrations are not included; migrations 007–008 remain SQLite-only.

## Latest verified change (2026-12-27)

- PR #34 merged to main as `bb484bc36c3d2ecdbab271452b74777a06f1e4af`; tested head `5456d12e01321ca15134d0a0d011803ebff28d70`.
- Exact-head workflows passed: A0a run `52051532960`, A0b run `52051532953`, A0c run `52051532940`, Unit 04 run `52051532919`. All listed jobs completed successfully.
- Added positive validation for non-null long/short ratio and liquidation amount; added injected-failure atomic rollback regression for order-book observation header, levels and stream state.
- This change is not Unit 07/08 acceptance and does not establish any new LIVE/SUPPORTED capability.

## Acceptance gates still open

1. A0a governance and complete deterministic regression on the exact latest PR head.
2. A0b/A0c and relevant Unit 04/06 regression workflows on the same head.
3. Writer transaction rollback, duplicate/replay idempotency, derivative observation writes and migration-upgrade compatibility.
4. Per-venue recorded payload fixtures and independent source evidence before any capability is SUPPORTED.
5. Unit 07 and Unit 08 separate acceptance matrices, evidence reports, known limitations and exact tested SHAs.
6. Explicit owner approval remains required for numeric freshness, depth, slippage, resync, clock-skew, retention, request-budget and capability-revalidation thresholds.

A passing CI run on the current stack is necessary but not sufficient to close either unit. Skipped optional-live tests are not passes.


## Latest verified change (2026-12-29) — PR #35

- PR #35 merged by squash into main as `0803f73ef523bd55e6f88b2f8798bcf255730cd5`; tested PR head `59b77eb8a89f76e4b470499efd07190f34a2988c`; base `618bb10a735c80f0284200bdf6aaeecb442be908`.
- Changed files: `backend/radar/b01/writer.py`, `backend/tests/test_b01_writer.py` (2 files; 94 additions, 20 deletions).
- A0a run `52053499318`: SUCCESS; D6 PASS; PR-head regression 603 passed, 27 skipped, 1 warning; baseline regression 597 passed, 27 skipped. Artifact: https://github.com/bsamrashed2024-a11y/radar/actions/runs/52053499318/artifacts/17953597457.
- A0b run `52053499277`: SUCCESS. A0c run `52053499282`: SUCCESS. Unit 04 run `52053499280`: SUCCESS (unit04 and point-in-time live-connectivity jobs).
- The 27 optional live-market tests remain SKIPPED/UNVERIFIED, not passes. The point-in-time connectivity job does not establish continuous service.
- PR #35 enforces explicit UTC-offset timestamps at observation writes and stream-state writes, including nested computed-leverage source timestamps. It does not change schemas, dependencies, APIs, operating thresholds, or capability status.
- PR #35 is a narrow shared-writer integrity fix, not Unit 07/08 acceptance and not evidence of LIVE/SUPPORTED capability.
- Main HEAD was verified after merge at `0803f73ef523bd55e6f88b2f8798bcf255730cd5`.



## Latest verified change (2026-12-29) — PR #50

- PR #50 merged by squash into main as adb241d0b7ae5de4bd1f32fdd31d27633006f16c; tested head 9b4e420c92836bfaccdfee0e0f559d62892b227f; base 476e067f7b6f301e587013e09b7833939fcf09bd.
- Hardened Unit 07 metric input validation: non-integer depth limits are explicitly rejected. Added float/string invalid-input tests; no default band, slippage target or production threshold was introduced.
- Exact-head A0a/A0b/A0c/Unit 04 all succeeded; A0a/A0b/A0c each reported 627 passed, 27 skipped, 1 warning. Point-in-time connectivity passed; skipped optional live-market tests remain unverified.
- PR #47 also merged a test-only Unit 08 per-metric persistence isolation regression; exact-head A0a/A0b/A0c/Unit 04 all succeeded (625 passed, 27 skipped, 1 warning in deterministic regressions).
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

## Next active work

- Continue exact-head, test-backed work on Unit 07 historical integrity/read telemetry and Unit 08 liquidation replay/deduplication.
- No public B01 API, no production freshness policy, no owner-controlled threshold, and no LIVE/SUPPORTED capability is enabled.


## Latest verified change (2026-12-29) — PR #52

- PR #52 merged by squash into main as 858cfc3821fd732c6028b6aa49b4e00aba3dee48; tested head 2a11c6c128af311d75f91e005151214f9659d1fc.
- Added a deterministic reconnect-replay regression for liquidation events. A duplicate composite identity across connection epochs is rejected and cannot double-count.
- Exact-head A0a/A0b/A0c/Unit 04 all succeeded; A0a/A0b/A0c each reported 628 passed, 27 skipped, 1 warning. Point-in-time connectivity succeeded.
- This is test-only evidence. It does not prove a complete liquidation tape or LIVE continuity.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

## Next active work

- Implement historical observation read boundaries with explicit historical integrity and UNASSESSED freshness.
- Continue derivatives historical read and evidence-family isolation without upgrading REST polling to continuity proof.
- No public B01 API, no production freshness policy, no owner-controlled threshold, and no LIVE/SUPPORTED capability is enabled.


## Latest verified change (2026-12-29) — PR #54

- PR #54 merged by squash into main as 7c0d43e5ce2ec4e6bccad04e9298fab40d728cce; tested head bc222a9dc8ce5f46385758a627c18f7c22312f1a.
- Added internal historical read methods. Order-book history uses per-observation integrity evidence and is not rewritten by mutable current stream state. Derivative history reports NOT_STORED for per-observation integrity because the current schema does not persist it.
- Exact-head A0a/A0b/A0c/Unit 04 all succeeded; 631 passed, 27 skipped, 1 warning in deterministic regressions. Point-in-time connectivity succeeded.
- Freshness remains UNASSESSED; production_eligible remains false. No public API or schema change.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

## Next active work

- Resolve derivative per-observation integrity persistence through ADR review before schema changes.
- Continue Unit 07 gap/resync history and telemetry evidence.
- No production freshness policy, owner-controlled threshold, or LIVE/SUPPORTED capability is enabled.
