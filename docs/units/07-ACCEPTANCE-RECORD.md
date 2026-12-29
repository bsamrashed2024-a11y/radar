# Unit 07 — Limited-Scope Acceptance Record

**Status:** `ACCEPTED — LIMITED SCOPE (NO LIVE/SUPPORTED CLAIM)`  
**Record type:** limited-scope acceptance decision with evidence dossier  
**Selected candidate scope:** Binance + Bybit + OKX SPOT order-book fixture profiles only  
**Verified implementation main:** `0b5d78f1b002821ff12d512536ed619618556635`  
**Final adapter PR tested head:** `fc371467db546b1f4a4dceca1c80b64bff9c7dba` (PR #78)  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST

## 1. Candidate scope and registry state

| Venue | SPOT orderbook registry | Evidence tier | Included in candidate? |
|---|---|---|---|
| Binance | `FIXTURE_VERIFIED` | Deterministic fixture profile | Yes |
| Bybit | `FIXTURE_VERIFIED` | Deterministic fixture profile | Yes |
| OKX | `FIXTURE_VERIFIED` | Deterministic fixture profile | Yes |
| Coinbase | `PROFILE_REQUIRED` | No verified profile | No |
| Kraken | `PROFILE_REQUIRED` | No verified profile | No |
| KuCoin | `PROFILE_REQUIRED` | No verified profile | No |
| Gate.io | `PROFILE_REQUIRED` | No verified profile | No |
| Bitget | `PROFILE_REQUIRED` | No verified profile | No |
| MEXC | `PROFILE_REQUIRED` | No verified profile | No |
| HTX | `PROFILE_REQUIRED` | No verified profile | No |

`FIXTURE_VERIFIED` is not `SUPPORTED`, `LIVE`, freshness or continuity evidence.

## 2. Exact CI evidence available

PR #78 added the OKX profile and was tested on exact head `fc371467db546b1f4a4dceca1c80b64bff9c7dba`, based on `0b8522dcedf753de29e891b590ffb6931111d243`.

| Evidence | Run | Result | Notes |
|---|---:|---|---|
| A0a Governance Gate | [52614030414](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030414) | SUCCESS | D6 PASS; complete backend regression 690 passed / 27 skipped / 1 warning; baseline 674 passed / 27 skipped / 1 warning |
| A0b HTTP Status Policy | [52614030370](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030370) | SUCCESS | Exact-head deterministic regression |
| A0c Source Provenance Gate | [52614030526](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030526) | SUCCESS | Exact-head deterministic regression |
| Unit 04 Connector Tests | [52614030457](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030457) | SUCCESS | Backend suite and point-in-time connectivity job |
| Exact-head check runs | PR #78 | 5/5 SUCCESS | All check runs reference the exact tested head |

Artifacts:
- A0a regression report: [18183953869](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030414/artifacts/18183953869)
- A0a main-baseline report: [18184606916](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030414/artifacts/18184606916)
- Unit 04 report: [18183248243](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030457/artifacts/18183248243)
- Point-in-time connectivity evidence: [18185165138](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030457/artifacts/18185165138)

Observed environment: GitHub Actions hosted Linux runner, Python 3.11.18, pytest 8.3.3. A0a commands:
`PYTHONPATH=/tmp/radar-main/backend pytest tests -ra --tb=short --html=/tmp/a0a-main-baseline-report.html --self-contained-html` (baseline), then `pytest tests -ra --tb=short --html=a0a-regression-report.html --self-contained-html` (PR head). The aggregate report is not a Unit-07-only test count.

The 27 optional live-market tests are skipped/unverified, not passes. The connectivity probe is point-in-time and does not establish continuous order-book service.

## 3. Implementation evidence included in candidate

- Binance SPOT profile: fixture-tested snapshot/diff handling; registry remains fixture-only.
- Bybit V5 SPOT profile: fixture-tested REST snapshot and WebSocket orderbook delta handling; checksum remains unsupported.
- OKX V5 SPOT profile: REST snapshot and public `books` channel; `seqId`/`prevSeqId` bridge/chain validation; empty same-sequence heartbeat; non-empty same-sequence rejection; sequence rollback requires a new snapshot; zero-quantity deletion; checksum explicitly unsupported.
- Shared B01 writer/read service includes provenance, stream-state, orderbook-level structural validation, historical integrity boundaries and transactional persistence tests.
- OKX test correction: the gap fixture now first establishes the snapshot bridge, then introduces a real subsequent chain gap. The implementation was not weakened to satisfy an invalid test expectation.

## 4. Explicit exclusions and owner decisions

- No production `LIVE`, `SUPPORTED` or `CONTINUOUS` claim.
- Freshness, continuity window, resync/retry budget, clock-skew tolerance, request/concurrency budget, retention/compaction and capability-evidence revalidation remain unset.
- U07-OD-02 depth bands and U07-OD-03 slippage target sizes remain unavailable; no values are inferred from test fixtures or legacy field names.
- U07-OD-04 retains the fail-closed safe default: locked/crossed books are rejected; no venue exception is enabled.
- No production resync worker, scheduler, public route or Radar AI tool.
- Spoofing/wall-persistence is a probabilistic heuristic, not proof of manipulation.

## 5. Outstanding acceptance gates

| Gate | Current result | Required before partial acceptance |
|---|---|---|
| §11 traceability | COMPLETED — LIMITED-SCOPE MAP | Exact code/test names and excluded requirements are mapped in §7; remaining gaps are explicit |
| Structural integrity | PARTIAL — MAPPED | Covered structural cases are linked in §7; do not generalize beyond those tests |
| Sequence/snapshot bridge/gap/reset | FIXTURE EVIDENCE MAPPED | Binance/Bybit/OKX tests are linked in §7; no production continuity claim |
| Metrics | PARTIAL / POLICY-DEPENDENT | Spread/depth/slippage tests are linked in §7; depth bands/slippage remain unavailable absent explicit inputs |
| Historical read boundary | Implemented with tests | Complete exact identity/source isolation traceability |
| Stale/freshness | UNASSESSED | Keep production eligibility disabled; deterministic injected test policy only |
| Spoofing/wall persistence | EXCLUDED | No dedicated required heuristic test set identified; not part of limited candidate and never proof of manipulation |
| Internal AI context | OUT OF SCOPE | No AI tool exists in B01; do not claim one |
| Integration/live | POINT-IN-TIME ONLY | No continuity claim; optional-live skips remain unverified |
| Per-unit test counts | COMPLETED | Unit 07 selected suite: 167 passed / 0 failed / 0 skipped on evidence head `0571f6e0d34d9f5fecf9dbfd908129a115ee6e8a`; run 52622767535, artifact 18187528192. Shared B01 modules overlap with Unit 08; counts not additive |
| Independent acceptance | SATISFIED — REVIEW ATTESTATION RECORDED | Independent read-only review attestation supplied by project owner is recorded in §11; owner approval is recorded in §9 |

## 6. Merge and current status

- PR #78 merged by squash: `0b5d78f1b002821ff12d512536ed619618556635`.
- Registry marks Binance/Bybit/OKX orderbook `FIXTURE_VERIFIED`; remaining seven venues `PROFILE_REQUIRED`.
- **Decision: NOT ACCEPTED / NO-GO.** This docket records a limited-scope candidate and evidence, not completion. Upgrade only after the outstanding gates and separate approval are recorded.


## 7. Requirement-to-code/test traceability review — 2026-12-30

This section is an evidence map, not an acceptance decision. Test names below were read from the current `main` implementation tree (implementation baseline `0b5d78f1b002821ff12d512536ed619618556635`; subsequent changes through `470aa2d` were documentation-only).

| §11 requirement family | Code/test evidence | Result for the limited candidate | Boundary / remaining evidence |
|---|---|---|---|
| Binance/Bybit/OKX snapshot and adapter normalization | Binance SPOT adapter contract tests in `test_b01_contracts.py`; `test_bybit_spot_depth.py`; `test_okx_spot_depth.py` | FIXTURE-VERIFIED per registry | Fixture evidence only; no production support/live claim |
| Book ordering, duplicate levels, decimal precision, invalid/crossed structure | `test_b01_contracts.py::test_book_validates_order_duplicates_and_crossed`; `test_b01_read_service.py::test_historical_orderbook_fails_closed_on_malformed_multi_level_depth`; multi-level historical tests | PARTIAL/VERIFIED for covered structures | Do not infer coverage of every provider-specific depth truncation or malformed case beyond named tests |
| Snapshot/diff bridge, duplicates, gaps, reset, reconnect | Binance tests in `test_b01_contracts.py`; Bybit snapshot/delta/resync tests; OKX prevSeq/heartbeat/reset/reconciliation tests; `test_b01_contracts.py::test_resync_reconciles_only_contiguous_profiled_diff_chain` | FIXTURE-VERIFIED | No continuous reconnect/resync worker or production retry policy |
| Bounded queue/buffer and overflow | `test_binance_spot_service.py::test_spot_collector_requires_explicit_bounded_buffer`; `...::test_spot_collector_buffer_overflow_fails_closed_without_publishing` | VERIFIED for Binance collector | Bybit/OKX have adapter fixture tests, not a demonstrated production collector/queue |
| Checksum behavior | Binance checksum verdict contract tests; Bybit and OKX tests explicitly preserve unsupported checksum status | PARTIAL | No checksum verification claim for Bybit/OKX; no general checksum-capable venue expansion |
| Spread/depth/imbalance/slippage arithmetic | `test_b01_metrics.py` six metric tests; `test_b01_contracts.py::test_liquidity_metric_registry_and_metrics_are_exact`; `test_depth_at_explicit_mid_price_band_uses_quote_notional_and_no_default` | PARTIAL | Depth-band and slippage outputs remain unavailable unless explicit owner-supplied inputs are provided; no production defaults |
| Timestamp and writer integrity | `test_b01_writer.py::test_writer_rejects_naive_non_utc_or_invalid_observation_timestamps`; optional source/future timestamp tests | PARTIAL | No approved production freshness, clock-skew or stale-window policy |
| Persistence/read isolation and transaction rollback | `test_b01_writer.py` atomic rollback tests; `test_b01_read_service.py` exact observation/epoch/sequence/history tests | VERIFIED at internal persistence/read-boundary level | No public API route or end-to-end connector→API integration claim |
| Migration upgrade/legacy compatibility | `test_b01_migration_upgrade.py::test_migration_007_preserves_legacy_rows_and_primary_keys`; migration 008 compatibility tests in contracts/writer | PARTIAL | Evidence is split across tests; no separate Unit-07-only migration report/count |
| DataGate/ExternalDataGate and AI context | No Unit-07-specific full connector→DataGate→API→AI-context test is identified in the cited B01 suite | OUT OF SCOPE / NOT PROVEN | No public route or AI tool in B01; do not claim these integration criteria met |
| Spoofing/wall persistence heuristic | No dedicated B01 test proving the required insufficient-history/missing-next-snapshot/missing-trades cases was identified | EXCLUDED | Heuristic is not a manipulation detector and is not part of this candidate acceptance claim |
| Optional live provider probe | 27 optional live-market tests were skipped in the aggregate run | UNVERIFIED | Skipped is not pass; point-in-time probe is not continuity |

### Exact test-count disposition

The available PR #78 exact-head aggregate A0a report is **690 passed / 27 skipped / 1 warning** (run `52614030414`; report artifact `18183953869`). It is a complete backend aggregate, not a Unit-07-only count. The existing suite does not label every shared B01 test by unit, so a defensible Unit-07-only unit/integration/live count is **NOT AVAILABLE**. No aggregate count is relabelled as a per-unit count. The 27 optional-live skips remain UNVERIFIED.

### Updated gate disposition

- Traceability: completed for the named evidence above; uncovered and excluded items remain explicit.
- Structural integrity, sequence handling, metrics, historical reads and persistence: evidence exists at fixture/internal-boundary level, with the limits stated above.
- Freshness, continuous service, production resync, AI context, public API and spoofing heuristic: excluded or unproven; not silently passed.
- Per-unit test counts and independent reviewer/owner approval: OPEN.
- Final status remains `NOT ACCEPTED — NO-GO`.


## 9. Owner-approved limited-scope decision — 2026-12-30

- **Owner approval:** The repository owner explicitly directed execution of the limited-scope route on 2026-12-30. This records approval of the scope in this docket only; it is not approval of excluded capabilities or production operation.
- **Preliminary exact-head evidence:** run [52621233498](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52621233498), head `915b90e9c9c9500d98fdcb9b80d282ee5267fc6b`: **167 passed**; job SUCCESS; report artifact [18187026973](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52621233498/artifacts/18187026973). A final run will be recorded against the final PR head after the workflow configuration update.
- **Evidence:** The new Unit 07 job runs the shared B01 suite plus Binance SPOT, Bybit SPOT and OKX SPOT adapter tests. Initial exact-head command result: 167 passed, 0 failed, 0 skipped; final exact-head rerun is required after the workflow's explicit asyncio setting change. Shared B01 tests are reported as a shared suite and must not be represented as exclusive Unit 07 tests.
- **Independent review:** PENDING. The implementation/audit session cannot truthfully act as its own independent reviewer. Do not mark this gate APPROVED until a separate reviewer records a sign-off against the exact tested head.
- **Limited scope:** Binance + Bybit + OKX SPOT order-book fixture profiles and the specifically mapped internal persistence/read/metric evidence only.
- **Explicit exclusions remain:** seven other order-book venues; spoofing/wall-persistence heuristic; production freshness/continuity/resync/retry; public API; Radar AI context; LIVE/SUPPORTED/CONTINUOUS.
- Until the exact-head workflow succeeds and independent review is recorded, this docket remains **OWNER APPROVED — LIMITED SCOPE / FINAL ACCEPTANCE NO-GO**.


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


## 11. Independent review sign-off and final acceptance — 2026-12-30

- **Exact reviewed/evidence-bearing head:** `0571f6e0d34d9f5fecf9dbfd908129a115ee6e8a` (PR #83). The final documentation head is the PR head verified by CI before merge.
- **Reviewer attestation provenance:** the project owner supplied the following review declaration for the record: an independent, read-only AI audit session, separate from PR #83 authoring/implementation, examined the PR, workflow and records through the GitHub API. This record preserves that supplied attestation; it does not claim that this implementation session independently performed or authenticated that separate review.
- **Scope reviewed:** limited scope in §1 and §4 only.
- **Checks on exact evidence head:** B01 Acceptance Evidence run 52622767535, Unit 07 job 162841252471: 167 passed / 0 failed / 0 skipped; artifact 18187528192. A0a 52622767581; A0b 52622767603; A0c 52622767540; Unit 04 52622767558 — all SUCCESS on the exact same head. 27 optional live tests remain SKIPPED/UNVERIFIED.
- **Findings as supplied by reviewer:** no blocking finding within the limited scope. The documentation lag in prior preliminary-run citations is superseded by this final evidence docket; post-update CI is required before merge.
- **Limitations:** this is a read-only review attestation, not human review and not a LIVE/SUPPORTED/CONTINUOUS claim. It does not approve excluded capabilities.
- **Final decision:** ACCEPTED — LIMITED SCOPE (Binance/Bybit/OKX SPOT fixture profiles only), 2026-12-30, based on the owner approval in §9 and the review attestation above. All exclusions remain in force.
