# B01 — Units 07 + 08 implementation status

**Latest verified B01 implementation main:** `0b5d78f1b002821ff12d512536ed619618556635` (PR #78 squash merge; OKX SPOT fixture profile). Subsequent PRs #79 and #80 were documentation-only and did not change this implementation baseline.
**Historical status baseline:** `94b31801ca1cee29b7593b40af94850d0b37b512` (PR #37 documentation-only reconciliation).
**Earlier implementation baseline:** `f1c221288e8c66508e69558bdebf959021e66d46`.
**Prior merged PRs:** #24 (SQLite observation foundation), #25 (Binance Spot depth fixture profile)
**Current implementation stack:** #28–#29 (writer/adapter hardening and Binance Spot + USD-M fixture adapters), #30 (funding-kind and leverage-observation schema semantics), #33 (explicit liquidity depth bands), #34–#35 (writer integrity and UTC validation), #47/#50 (derivatives metric isolation and depth-limit validation), #52/#54 (liquidation replay and historical read boundary), #58/#60/#62 (historical book integrity), #64/#66/#68/#70/#71/#74 (derivative identity, atomicity, replay and historical-read hardening), #76 (Bybit SPOT fixture profile), #78 (OKX SPOT fixture profile).
**Status:** UNITS 07 AND 08 ACCEPTED — LIMITED SCOPE (NO LIVE/SUPPORTED/CONTINUOUS CLAIM). Exact-head evidence run 52622767535 on 0571f6e0; independent read-only review attestation recorded in the acceptance dockets; final documentation head requires CI verification before merge. PRs #34, #35 and #37 are merged; see [B01 execution ledger](B01-EXECUTION-LEDGER.md) for exact SHAs and CI run IDs.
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



## Latest verified change (2026-12-29) — PR #54

- PR #54 merged by squash into main as 7c0d43e5ce2ec4e6bccad04e9298fab40d728cce; tested head bc222a9dc8ce5f46385758a627c18f7c22312f1a.
- Added internal exact-observation historical reads. Order-book history uses observation-level integrity and is insulated from later stream-state changes. Derivative history returns raw rows while explicitly marking continuity as NOT_STORED; it does not infer integrity from the current stream state.
- Exact-head A0a/A0b/A0c/Unit 04 all succeeded; PR-head deterministic regression 631 passed, 27 skipped, 1 warning. Point-in-time connectivity job succeeded; 27 optional live-market tests remain skipped/unverified.
- No schema, migration, public API, dependency or policy changes. No LIVE/SUPPORTED capability enabled.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

## Next active work

- Validate historical order-book observation/level consistency and exact source identity.
- Extend historical derivative tests across all metric families while preserving NOT_STORED continuity.
- Keep owner-controlled thresholds and all production capability decisions blocked pending approval.


## Latest verified change (2026-12-29) — PR #58

- PR #58 merged by squash into main as 87205ebe285e56cf51bb1989aa86a37633afae43; tested exact head e7d5296869e45bcad424e154da4757bd1401267f.
- Added historical order-book fail-closed tests for GAP_DETECTED, MOCK origin, MISMATCH and UNVERIFIED checksum states; UNSUPPORTED checksum remains explicitly distinguishable and does not enable production eligibility. Added derivative metric allowlist and cross-exchange identity rejection tests.
- Exact-head A0a/A0b/A0c and Unit 04 workflows all succeeded. Deterministic regression: 637 passed, 27 skipped, 1 warning; A0a D6 PASS. Optional live-market tests remain skipped/unverified; point-in-time connectivity does not prove continuous operation.
- An invalid test fixture enum (FAILED) was corrected to the persisted MISMATCH enum. No runtime, schema, migration, dependency, public API, threshold or capability changes.
- PR #57 was closed as superseded because PR #58 included its test additions and corrected fixture.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO. No LIVE/SUPPORTED capability is inferred.

## Next active work

- Unit 07: test exact observation-to-level consistency, missing/orphaned/duplicate levels and identity isolation without inventing depth/completeness thresholds.
- Unit 08: expand historical derivative coverage across funding, open-interest current/history, long-short and leverage; preserve NOT_STORED continuity where the schema does not persist per-observation continuity.
- Review ADR decisions before any schema/migration change; keep all unapproved production thresholds blocked.


## Latest verified change (2026-12-29) — PR #60

- PR #60 merged by squash into main as 0acbbd34c0864d2c7807b41bcbc72518f98ae103; tested exact head ba682dca9d6904a5a074882b1702c53e522dc77b.
- Historical and latest order-book readers now fail closed when stored depth levels are missing, malformed, unordered, inconsistent with the observation's top-of-book header, or crossed. Structural level integrity is reported separately from stream integrity; no freshness or depth-completeness threshold was invented.
- Historical derivative regression now covers funding (existing), open-interest current/history, long-short and leverage, and preserves NOT_STORED continuity.
- Exact-head A0a/A0b/A0c/Unit 04 succeeded. PR regression 641 passed, 27 skipped, 1 warning; baseline 637 passed, 27 skipped; D6 PASS. Optional live-market tests remain skipped/unverified.
- No schema, migration, dependency, public API, production threshold or capability status changes.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

## Next active work

- Unit 07: expand deterministic cases for multi-level order, index gaps, invalid decimal strings and crossed header quotes; preserve separate stream and level integrity evidence.
- Unit 08: audit historical derivative identity/query isolation, replay/deduplication and contract metadata semantics across each metric family.
- Keep unapproved production thresholds and all LIVE/SUPPORTED claims blocked.


## Latest verified change (2026-12-29) — PR #62

- PR #62 merged by squash into main as bb63c6489846c1233bc0c9cde648a4dccb6192ff; tested exact head 6866e0d28270d20b8ab1d082c4baaa2e76420393.
- Added deterministic multi-level order-book coverage: valid ordered depth is accepted; NaN decimal, non-contiguous level indexes, crossed best quotes and incorrect ask-side ordering fail closed.
- Exact-head A0a/A0b/A0c/Unit 04 succeeded. PR regression 646 passed, 27 skipped, 1 warning; baseline 641 passed, 27 skipped; D6 PASS. Optional live-market tests remain skipped/unverified.
- Test-only; no runtime, schema, migration, dependency, public API, threshold or capability change.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.


## Latest verified change (2026-12-29) — PR #64

- PR #64 merged by squash into main as 6cf521dd7ecbb6d0a7faea8c81699c1284b38485; tested exact head dc8e227a0ed8dfa1b8992ba63022b8395d533848.
- Historical derivative reads now reject cross-family open-interest observations: open_interest_current cannot read a history: sequence and open_interest_history cannot read a current: sequence. Matching reads preserve the stored raw values.
- Exact-head A0a/A0b/A0c/Unit 04 succeeded. PR regression 647 passed, 27 skipped, 1 warning; baseline 646 passed, 27 skipped; D6 PASS. Optional live-market tests remain skipped/unverified.
- No schema, migration, dependency, public API, threshold or capability changes. Historical derivative continuity remains NOT_STORED.
- Unit 08 remains BUILD IN PROGRESS / NO-GO.

## Next active work

- Unit 07: complete remaining writer/read transaction, migration-upgrade, adapter contract and evidence tests.
- Unit 08: validate replay/deduplication and raw-unit/contract identity isolation; do not aggregate incomparable observations.
- Preserve separate acceptance matrices and fail-closed LIVE/SUPPORTED policy.


## Latest verified change (2026-12-29) — PR #66

- PR #66 merged by squash into main as f5e0c9230ba2d189a0df59220bbcc712d12bda24; tested exact head 7f0d8316fe33826dac1ac92782d86668ab9e927f; base 29f332e53355969101e477f0f2bd3b09c38a224d.
- Added a test-only injected failure at the final orderbook_stream_state insert and verified rollback leaves zero observation headers, depth levels and stream-state rows.
- Exact-head A0a/A0b/A0c/Unit 04 checks all succeeded. A0a D6 guard and isolated fixtures passed; artifacts: regression 18180057354 and retrospective main baseline 18178724349. Unit 04 included successful unit04 and point-in-time live-connectivity jobs.
- Optional live-market tests remain SKIPPED/UNVERIFIED; point-in-time connectivity does not prove continuous service.
- No runtime, schema, migration, dependency, public API, threshold or capability-status changes. Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

## Next active work

- Unit 07: continue the adapter normalization contract and migration-upgrade/read-write evidence audit; add only uncovered regressions after inspecting existing tests.
- Unit 08: retain PR #52 reconnect-epoch replay evidence; inspect provider-event identity, raw-unit/comparability and market/contract isolation for genuinely uncovered cases.
- Keep both acceptance matrices separate; do not promote either unit to GO based on CI alone.


## Latest verified change (2026-12-29) — PR #68

- PR #68 merged by squash into main as cb6e9b8a490a7c1a31968e47511c5a0ff5edf1a1; tested exact head f8af729936fccb4ecb95b41aac36bc308e07ab12; base e78fd7528a1c961fbdc1e42ff52c7db9b5f5c090.
- Added test-only coverage for provider liquidation event replay across reconnect epochs and market-scoped identity allowing the same provider ID on distinct markets.
- Exact-head A0a/A0b/A0c/Unit 04 all succeeded. A0a D6/governance regression succeeded; artifacts: regression 18181486602 and retrospective baseline 18181666368. Unit 04 included successful unit04 and point-in-time live-connectivity jobs.
- Optional live-market tests remain SKIPPED/UNVERIFIED; point-in-time connectivity does not prove continuous service.
- No runtime, schema, migration, dependency, public API, threshold or capability-status changes. Units 07 and 08 remain BUILD IN PROGRESS / NO-GO.

## Next active work

- Unit 07: continue adapter normalization coverage, exact observation/source identity, and any uncovered read/write/migration regressions; inspect before adding tests.
- Unit 08: continue metric-family raw-unit, contract/comparability and historical identity audit; retain fail-closed behavior where semantic inputs or provider evidence are missing.
- Keep production freshness, retry, retention and continuity policies gated by owner-approved values; preserve separate acceptance matrices for Units 07 and 08.


## Latest verified change (2026-12-29) — PR #70

- PR #70 merged by squash into main as 508f404f25c47f699dc712b959a1e7555dbf3ee4; tested exact head 29889a3bf3e81f0e1517f28b525429ffb5e063d7; base 09bfec736cbeb5ba7567c09e0d89c57dcfc34068.
- Funding writer now rejects malformed, naive or non-UTC next-settlement timestamps while continuing to allow a genuinely missing optional timestamp.
- Added negative and positive persistence tests. Exact-head A0a/A0b/A0c/Unit 04 checks all succeeded; A0a D6 and full deterministic regression succeeded (artifacts: 18182241563 and 18182625521).
- No schema/migration/dependency/API/threshold/freshness/capability-status changes. Unit 08 remains BUILD IN PROGRESS / NO-GO.

## Next active work

- Unit 07: continue per-venue adapter normalization and acceptance evidence; Binance Spot remains the only implemented depth adapter, with other venue profiles fail-closed.
- Unit 08: add an exact historical liquidation-event read boundary; preserve stored event integrity, avoid borrowing current stream state, and keep freshness/production eligibility unassessed.
- Maintain separate Unit 07/08 acceptance matrices; no invented freshness, continuity, contract conversion or cross-venue comparability policy.


## Latest verified change (2026-12-29) — PR #71

- PR #71 merged by squash into main as 4647403e6ae44044388ef0799d97cdc0a5704ba0; tested exact head e750af11997ab8448f2638cd3c0b83629ccc79b2.
- Added an exact historical liquidation event read boundary scoped by event, market and source. Stored event integrity is preserved; current stream state is not borrowed; freshness and production eligibility remain unassessed/false.
- Exact-head A0a/A0b/A0c/Unit 04 checks all succeeded. A0a D6 and full deterministic regression succeeded; artifacts: 18179994422 and 18180923233.
- No schema/migration/dependency/public route/threshold/freshness/capability-status changes. Unit 08 remains BUILD IN PROGRESS / NO-GO.

## Next active work

- Unit 07: complete the remaining adapter normalization contract and venue-by-venue evidence. Binance Spot remains the only implemented depth adapter; other venues remain fail-closed / ADAPTER_REQUIRED.
- Unit 08: continue contract/raw-unit/comparability validation and the independent acceptance matrix; exact liquidation read boundary is now present, but it does not prove event-stream continuity or production readiness.
- Preserve owner decisions for freshness, retention, conversion and continuity; do not invent thresholds or broaden capability claims.


## Latest verified change (2026-12-29) — PR #74

- PR #74 merged by squash into main as 5c03c864500319b071e399d9f0d30f426f565039; tested exact head 755fc4222744cec29cc91e4f41cb440c7d61cd09; base a40cf05c302b5a2332a4cad15a962ee5c4458901.
- Historical liquidation read eligibility now validates side, amount/unit, optional price and data state in addition to stored SYNCED status and LIVE origin. Malformed raw values are retained for diagnosis but fail event-integrity eligibility.
- Added malformed amount/price regressions. Exact-head A0a/A0b/A0c/Unit 04 all succeeded; A0a D6 and full deterministic regression succeeded (artifacts: 18183081441 and 18182701311).
- No schema/migration/dependency/API/threshold/freshness/capability-status changes. Unit 08 remains BUILD IN PROGRESS / NO-GO.

## Next active work

- Unit 07: complete the remaining adapter normalization contract and venue-by-venue evidence; Binance Spot remains the only implemented depth adapter, with other venues fail-closed.
- Unit 08: continue raw-unit/contract/comparability and market identity checks, then build the separate acceptance matrix. Historical liquidation reads now validate raw structure but still do not establish stream completeness, freshness or production readiness.
- Keep owner-controlled freshness, retention, conversion and continuity policies unresolved until supported by evidence and explicit approval.

 
## Latest verified change (2026-12-29) — PR #76

- PR #76 merged by squash into main as d8d5d15870cc2b54316a5c4951a865f433d5938f; final tested head 7ffb55ada683ff8d7a2dec44fafa59dc5e158266.
- Added Bybit V5 SPOT 1000-level snapshot/delta fixture adapter. Bybit orderbook registry is now FIXTURE_VERIFIED only; no live/production support claim. Bybit derivatives remain ADAPTER_REQUIRED and eight other venues remain PROFILE_REQUIRED for orderbook.
- Exact final-head A0a/A0b/A0c/Unit 04 checks all succeeded. D6 PASS; regression 674 passed, 27 skipped, 1 warning; baseline 660 passed, 27 skipped. Artifacts: 18183251263 and 18182958273.
- No schema/migration/dependency/public API/freshness/production capability changes. Unit 07 remains BUILD IN PROGRESS / NO-GO.

## Next active work

- Unit 07: implement and fixture-test the next venue profile one at a time, then add venue-specific adapter normalization and evidence; do not mark live capability based on fixtures.
- Unit 08: continue raw-unit, contract identity, comparability and historical coverage acceptance; liquidation historical read now exists but remains non-production eligible.
- Keep all freshness, retry, retention, conversion and continuity thresholds evidence-backed and owner-approved.


## Latest verified change (2026-12-29) — PR #78

- Verified `main`: `0b5d78f1b002821ff12d512536ed619618556635`; PR #78 tested head `fc371467db546b1f4a4dceca1c80b64bff9c7dba`.
- Added the OKX V5 SPOT books fixture adapter. Registry states: Binance/Bybit/OKX orderbook `FIXTURE_VERIFIED`; seven other orderbook venues `PROFILE_REQUIRED`. Binance USD-M derivatives remains `READY_FOR_TEST`; nine other derivatives venues remain `ADAPTER_REQUIRED`.
- Exact-head A0a/A0b/A0c/Unit 04 and all five check runs succeeded. A0a D6 PASS; regression 690 passed / 27 skipped / 1 warning; baseline 674 passed / 27 skipped / 1 warning. Artifacts: regression `18183953869`, baseline `18184606916`, Unit 04 report `18183248243`, connectivity evidence `18185165138`.
- OKX checksum remains `UNSUPPORTED`; profile is fixture-verified only. No live continuity, freshness or production support claim is made.

## Limited-scope candidate — not accepted

**Selected work direction:** prepare separate limited-scope acceptance records rather than expanding immediately to all ten venues. This does not change either unit's NO-GO status.

- **Unit 07 candidate:** Binance + Bybit + OKX SPOT order-book fixture profiles only. The other seven venues remain `PROFILE_REQUIRED`. No production freshness, continuity, depth-band or slippage output is enabled without approved policy and evidence. Spoofing/wall persistence remains heuristic and is excluded from any claim of proven manipulation.
- **Unit 08 candidate:** Binance USD-M only, with funding settled/raw semantics, raw OI without unsupported unit conversion, global all-account long/short population kept distinct, and sampled liquidation observations explicitly partial. Nine other derivatives venues remain `ADAPTER_REQUIRED`.
- Computed leverage and liquidation-price/risk estimates are disabled in B01. No leverage formula, denominator, maintenance tier or cross-contract conversion is inferred.
- No public API, Radar AI tool, production scheduler, automatic retry/resync budget or continuous collection is enabled.
- The 27 optional live-market skips are not passes. Point-in-time connectivity is not continuous-service evidence.
- Acceptance remains blocked on the unit-specific §11/§10 traceability review, owner decision record, migration and contract checks, per-test-family counts, evidence links, and separate signed acceptance records.


## 2026-12-30 — limited-scope traceability review

The owner-directed limited-scope route has been carried into detailed evidence mapping; this is not a final acceptance signature.

- Unit 07: Binance/Bybit/OKX SPOT fixture profile tests, shared order-book contracts/metrics, writer/read isolation, bounded Binance collector buffer and migration evidence are mapped in `07-ACCEPTANCE-RECORD.md`. Spoofing heuristics, production freshness/continuity/resync, public API and AI context are excluded or unproven.
- Unit 08: Binance USD-M funding/OI/long-short/liquidation semantics, replay identity, historical reads and disabled leverage behavior are mapped in `08-ACCEPTANCE-RECORD.md`. Dated/inverse contracts, other venue adapters, public API and AI context are excluded or unproven.
- PR #78 exact-head aggregate A0a evidence remains 690 passed / 27 skipped / 1 warning (run `52614030414`, artifact `18183953869`). This is not a per-unit count. Per-unit counts remain OPEN; skipped live tests are UNVERIFIED.
- The global execution ledger now describes these implemented limited candidates rather than calling them unimplemented, while keeping acceptance and LIVE states unverified.
- **Status unchanged: BUILD IN PROGRESS / NO-GO for both units.** Independent reviewer sign-off and explicit owner acceptance are still required.


## 2026-12-30 — Owner-approved limited scope; final gates remain open

- Owner approval is recorded for the limited candidate scope only: Unit 07 Binance/Bybit/OKX SPOT fixture profiles; Unit 08 Binance USD-M raw/partial derivative evidence with computed leverage disabled.
- PR #82 traceability docs were merged to main as `5ad63f03cf50970559db766a2c70ecd9dc47d54c`.
- New separate test jobs are defined in `.github/workflows/b01-acceptance.yml`; exact-head counts/artifacts are pending their CI run.
- Independent reviewer approval remains pending. The implementation/audit session is not an independent reviewer.
- No `LIVE`, `SUPPORTED`, `CONTINUOUS`, production freshness/resync, public API or Radar AI capability is authorized by this limited-scope decision.


### Preliminary exact-head test evidence — 2026-12-30

- Unit 07 selected suite: 167 passed; B01 Acceptance Evidence run `52621233498`, artifact `18187026973`, tested head `915b90e9c9c9500d98fdcb9b80d282ee5267fc6b`.
- Unit 08 selected suite: 157 passed; same run `52621233498`, artifact `18186763994`, same tested head.
- These are selected-command counts with shared B01 modules in both selections, not disjoint unit-exclusive totals. Final exact-head rerun pending after workflow configuration refinement. Independent reviewer sign-off remains pending.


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


## 2026-12-30 — Final limited-scope acceptance

Units 07 and 08 are accepted only within the bounded scopes in their acceptance records. Exact evidence head: 0571f6e0d34d9f5fecf9dbfd908129a115ee6e8a (PR #83). B01 Acceptance Evidence: Unit 07 167 passed (artifact 18187528192); Unit 08 157 passed (artifact 18187154426). A0a 52622767581, A0b 52622767603, A0c 52622767540 and Unit 04 52622767558 all succeeded on that head. Independent read-only review attestation is owner-supplied and recorded in §§11 of the acceptance records. No LIVE/SUPPORTED/CONTINUOUS, production freshness/resync, public API, Radar AI or excluded capability is authorized. Final documentation commit must pass exact-head CI before merge.
