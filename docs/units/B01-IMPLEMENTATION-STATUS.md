# B01 — Units 07 + 08 implementation status

**Baseline:** `main @ f1c221288e8c66508e69558bdebf959021e66d46`
**Prior merged PRs:** #24 (SQLite observation foundation), #25 (Binance Spot depth fixture profile)
**Current implementation stack:** #28 (writer/adapter hardening), #29 (derivative schema semantics)
**Status:** BUILD IN PROGRESS — Units 07 and 08 remain NO-GO
**Policy:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST.

## Delivered in merged baseline

- SQLite migration 007 creates eight observation/state/evidence tables; migration 008 adds leverage observations and explicit funding-rate kind; migration 009 adds two separate REST-only order-book tables. The 11 B01 tables are additive; migrations 001–008 and all legacy primary keys remain untouched.
- New observations use normalized decimal TEXT; legacy REAL columns remain compatibility-only.
- Book normalization rejects invalid/non-finite values, duplicate levels, invalid ordering and crossed/locked books.
- Connection epoch, sequence-gap invalidation, checksum state and versioned venue profiles are modeled.
- Ten exchanges now have fixture-tested REST snapshot shape normalizers and a separate REST-only persistence path. These snapshots are point-in-time, UNVERIFIED/PARTIAL and never receive invented exchange sequence IDs. Binance Spot also has a fixture-verified WebSocket diff-depth adapter plus a bounded one-session collector. The collector buffers diffs before snapshot acceptance, publishes only after a bridging event, and invalidates on sequence gaps or buffer overflow. Stored observations remain PARTIAL; the venue is not LIVE or SUPPORTED.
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
- Binance USDⓈ-M public adapter parses settled funding history, raw open interest, global all-account long/short ratios and sampled liquidation events.
- Binance funding interval remains unknown unless symbol-specific fundingInfo provides it. Binance OI endpoints do not specify the native unit in the returned schema, so raw OI is stored as OTHER until contract metadata establishes the unit; provider notional is not assigned a currency unless supplied explicitly.
- Binance liquidation snapshots are PARTIAL: the public stream reports only the largest liquidation order per symbol within each 1000 ms interval. No complete liquidation total is claimed.
- Adapter tests use payload fixtures and MockTransport; no API credentials or paid services are required.

## Explicitly not delivered / not LIVE

- Binance Spot has no independently proven live end-to-end depth synchronization or continuity evidence. No venue capability is marked SUPPORTED.
- Binance USDⓈ-M REST metrics and sampled liquidation events now have a callable collector that writes through the B01 writer and records per-metric connection/integrity state. REST observations remain PARTIAL/UNVERIFIED; the collector is not scheduled or exposed through a production API. The venue remains READY_FOR_TEST, not SUPPORTED.
- The other nine venues remain ADAPTER_REQUIRED for derivatives; their order-book profiles remain PROFILE_REQUIRED.
- No production bounded order-book resync/retry worker for all ten venues, approved freshness/clock thresholds, retention/compaction policy, request-budget scheduler or capability-evidence revalidation scheduler is enabled. Only Binance Spot has a one-session diff collector. The Binance Spot collector is one session only and stops fail-closed on a gap/overflow; it does not auto-reconnect. The Binance derivatives collector has no automatic retry/scheduler and does not claim continuous collection.
- No venue-reported leverage adapter or calibrated computed leverage is enabled; the schema and writer can represent those states without inventing values.
- No complete liquidation event tape, total liquidation-volume metric, or predicted funding claim is made.
- No production public API or Radar AI tool is added.
- No live continuity, live freshness or continuous-stream claim is made.
- PostgreSQL/Supabase migrations are not included; migrations 007–009 remain SQLite-only.

## Acceptance gates still open

1. A0a governance and complete deterministic regression on the exact latest PR head.
2. A0b/A0c and relevant Unit 04/06 regression workflows on the same head.
3. Writer transaction rollback, duplicate/replay idempotency, derivative observation writes and migration-upgrade compatibility.
4. Per-venue recorded payload fixtures and independent source evidence before any capability is SUPPORTED.
5. Unit 07 and Unit 08 separate acceptance matrices, evidence reports, known limitations and exact tested SHAs.
6. Explicit owner approval remains required for numeric freshness, depth, slippage, resync, clock-skew, retention, request-budget and capability-revalidation thresholds.

A passing CI run on the current stack is necessary but not sufficient to close either unit. Skipped optional-live tests are not passes.
