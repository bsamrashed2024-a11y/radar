# Unit 08 — Limited-Scope Acceptance Record

**Status:** `ACCEPTED — LIMITED SCOPE (NO LIVE/SUPPORTED CLAIM)`  
**Record type:** limited-scope acceptance decision with evidence dossier  
**Selected candidate scope:** Binance USD-M only, with metric-specific raw/partial semantics  
**Verified implementation main:** `0b5d78f1b002821ff12d512536ed619618556635`  
**Relevant exact tested implementation heads:** PR #52 `2a11c6c128af311d75f91e005151214f9659d1fc`; PR #54 `bc222a9dc8ce5f46385758a627c18f7c22312f1a`; PR #70 `29889a3bf3e81f0e1517f28b525429ffb5e063d7`; PR #71 `e750af11997ab8448f2638cd3c0b83629ccc79b2`; PR #74 `755fc4222744cec29cc91e4f41cb440c7d61cd09`  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST

## 1. Candidate scope and registry state

| Venue | Derivatives registry | Candidate status |
|---|---|---|
| Binance USD-M | `READY_FOR_TEST` | Candidate only; not `SUPPORTED` |
| Bybit, OKX, Coinbase, Kraken, KuCoin, Gate.io, Bitget, MEXC, HTX | `ADAPTER_REQUIRED` | Excluded |

## 2. Metric-specific candidate boundary

- **Funding:** settled historical funding only. Predicted funding is not supported. Preserve raw rate and documented interval/convention; unknown interval stays unknown; no annualization is inferred.
- **Open interest:** preserve raw provider value/unit. Where native unit is not established by the endpoint/contract metadata, retain `OTHER`; no inferred base/quote/USD conversion.
- **Long/short:** global all-account population only, with population identity preserved. No mixing with top-trader, position-based or other endpoint populations.
- **Liquidations:** public stream represents the largest liquidation order per symbol per 1000 ms interval. This is sampled/partial evidence, not a complete liquidation tape or total liquidation volume.
- **Leverage:** computed leverage, liquidation price and liquidation-risk estimates are disabled in B01. No denominator, formula, maintenance tier or margin assumption is invented.
- **Contract coverage:** dated futures/inverse contracts are excluded unless exact contract identity, expiry, multiplier, denomination and settlement semantics are independently established.

## 3. Exact evidence currently recorded

| Change | Exact tested head | CI evidence | Result |
|---|---|---|---|
| Liquidation reconnect replay dedupe (PR #52) | `2a11c6c128af311d75f91e005151214f9659d1fc` | A0a 52548577255; A0b 52548577372; A0c 52548577178; Unit 04 52548577294 | All SUCCESS; 628 passed / 27 skipped / 1 warning |
| Historical observation read boundary (PR #54) | `bc222a9dc8ce5f46385758a627c18f7c22312f1a` | A0a 52549510528; A0b 52549510514; A0c 52549510651; Unit 04 52549510563 | All SUCCESS; 631 passed / 27 skipped / 1 warning |
| Funding next-settlement UTC validation (PR #70) | `29889a3bf3e81f0e1517f28b525429ffb5e063d7` | A0a 52607951346; A0b 52607951395; A0c 52607951281; Unit 04 52607951214 | All SUCCESS; 1 additional test; aggregate count recorded in ledger |
| Historical liquidation event read (PR #71) | `e750af11997ab8448f2638cd3c0b83629ccc79b2` | A0a 52608578687; A0b 52608578742; A0c 52608578661; Unit 04 52608578759 | All SUCCESS; historical event read only |
| Historical liquidation structural integrity (PR #74) | `755fc4222744cec29cc91e4f41cb440c7d61cd09` | A0a 52609736643; A0b 52609736629; A0c 52609736738; Unit 04 52609736620 | All SUCCESS; regression 1 additional test family |

PR links: [#52](https://github.com/bsamrashed2024-a11y/radar/pull/52), [#54](https://github.com/bsamrashed2024-a11y/radar/pull/54), [#70](https://github.com/bsamrashed2024-a11y/radar/pull/70), [#71](https://github.com/bsamrashed2024-a11y/radar/pull/71), [#74](https://github.com/bsamrashed2024-a11y/radar/pull/74).

The current exact main after PR #78 also passed the complete backend regression at PR #78 head: A0a run [52614030414](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030414), 690 passed / 27 skipped / 1 warning; baseline 674 passed / 27 skipped / 1 warning. This is an aggregate repository count, not a Unit-08-only count.

## 4. Data integrity and historical limitations

- Derivative historical reads must use the stored observation identity and must not infer per-observation integrity from current mutable stream state.
- Historical derivative rows can explicitly return `NOT_STORED` for continuity/integrity where the schema does not persist that evidence; freshness remains `UNASSESSED` and production eligibility false.
- Liquidation event identity uses provider event ID where documented, otherwise a deterministic source/market-scoped composite identity with collision limitations. Reconnect replay tests reject duplicate identity across connection epochs.
- Per-metric persistence failures are isolated; a failure in current OI does not block historical OI or long/short writes.

## 5. Explicit exclusions and owner decisions

- Nine non-Binance derivatives venues remain `ADAPTER_REQUIRED`.
- No production `LIVE`, `SUPPORTED` or `CONTINUOUS` claim; no scheduler or automatic retry.
- U08-OD-02: no multiplier or denomination is guessed. Raw value/unit retained until versioned provider metadata is validated.
- U08-OD-05: global all-account population remains distinct; no cross-population or cross-venue aggregate.
- U08-OD-07: computed leverage, liquidation price and liquidation-risk calculations disabled in B01.
- Funding interval/convention unknown => no annualization. OI unit `OTHER` => no unsupported conversion. Liquidation samples => no complete totals.
- Freshness, retry, retention, clock-skew, request/concurrency and capability-revalidation policies remain unset.
- No public API or Radar AI tool.

## 6. Outstanding acceptance gates

| Gate | Current result | Required before partial acceptance |
|---|---|---|
| §10 traceability | COMPLETED — LIMITED-SCOPE MAP | Exact code/test names and excluded requirements are mapped in §8; remaining gaps are explicit |
| Contract identity | PARTIAL — MAPPED | Binance USD-M symbol/market identity tests are linked in §8; dated/inverse/expiry coverage excluded |
| Funding | VERIFIED AT RAW/SETTLED SCOPE | Raw/settled, unknown interval and no-annualization tests are linked in §8 |
| OI | VERIFIED AT RAW-UNIT SCOPE | Native unit preservation and no inferred conversion tests are linked in §8 |
| Long/short | VERIFIED AT GLOBAL-ACCOUNT SCOPE | Population/window identity tests are linked in §8; other populations remain incomparable |
| Liquidations | PARTIAL — MAPPED | Sampled semantics, replay identity and historical read tests are linked in §8; no complete tape/total claim |
| Leverage | EXCLUDED | Keep disabled; do not calculate or publish leverage/liquidation estimates |
| Historical integrity/freshness | PARTIAL | Keep `NOT_STORED`/`UNASSESSED` visible and production eligibility false |
| Live/integration | UNVERIFIED FOR CONTINUITY | Point-in-time connectivity is not continuous derivatives service; optional live skips are not passes |
| Per-unit test counts | COMPLETED | Unit 08 selected suite: 157 passed / 0 failed / 0 skipped on evidence head `0571f6e0d34d9f5fecf9dbfd908129a115ee6e8a`; run 52622767535, artifact 18187154426. Shared B01 modules overlap with Unit 07; counts not additive |
| Independent acceptance | SATISFIED — REVIEW ATTESTATION RECORDED | Independent read-only review attestation supplied by project owner is recorded in §11; owner approval is recorded in §10 |

## 7. Merge and current status

- Relevant implementation merges are recorded in `B01-EXECUTION-LEDGER.md`; latest main: `0b5d78f1b002821ff12d512536ed619618556635`.
- **Decision: NOT ACCEPTED / NO-GO.** This docket records a limited-scope candidate and existing evidence, not completion. Upgrade only after outstanding gates and separate approval are recorded.


## 8. Requirement-to-code/test traceability review — 2026-12-30

This is an evidence map, not an acceptance decision. Test names below were read from the current implementation tree (implementation baseline `0b5d78f1b002821ff12d512536ed619618556635`; subsequent changes through `470aa2d` were documentation-only).

| §10 requirement family | Code/test evidence | Result for the limited candidate | Boundary / remaining evidence |
|---|---|---|---|
| Spot market rejection from derivatives reads/writes | `test_b01_read_service.py::test_derivative_reader_rejects_spot_market`; `test_b01_writer.py::test_writer_rejects_derivatives_data_in_spot_market` | VERIFIED for these boundaries | Does not establish full contract discovery coverage |
| Binance USD-M contract/symbol identity | `test_binance_usdm_derivatives.py::test_symbol_normalization_handles_ccxt_settlement_suffix_and_rejects_unicode`; market-scoped identity tests in contracts/writer | PARTIAL | Candidate is USD-M perpetual only; dated futures, expiry validation and inverse contracts are excluded |
| Funding raw/settled semantics and interval | `test_binance_usdm_derivatives.py::test_funding_record_preserves_raw_settled_rate_and_interval_semantics`; missing-interval and no-annualization tests; writer UTC timestamp tests | VERIFIED for raw/settled semantics | Unknown interval/convention remains non-annualized; no extrapolation to expected funding |
| OI raw-unit preservation | `test_binance_usdm_derivatives.py::test_open_interest_preserves_unspecified_native_units_and_explicit_value_currency`; `...::test_open_interest_native_units_remain_unspecified_without_contract_metadata`; current/history identity tests | VERIFIED for preservation/fail-closed conversion | Native unit is unresolved; no contract multiplier conversion or USD inference |
| Long/short population and window identity | `test_binance_usdm_derivatives.py::test_global_long_short_accounts_are_population_labeled_and_time_windowed`; invalid range/period tests; `test_b01_read_service.py::test_long_short_reader_uses_collector_metric_identity` | VERIFIED for global all-account population identity | No comparison or aggregation with top-trader/position populations or other venues |
| Liquidation event identity, amount and sampled scope | `test_binance_usdm_derivatives.py` sampled-partial and invalid-unit tests; `test_b01_writer.py` provider replay/market-scope tests; `test_binance_usdm_service.py` reconnect replay test | VERIFIED for sampled/replay semantics | Samples are not a complete tape or total; raw amount/unit constraints remain |
| Missing capability and HTTP error classification | `test_b01_contracts.py::test_ten_venue_profile_registry_is_complete_and_fail_closed`; `test_binance_usdm_derivatives.py::test_http_error_classification`; rate-limit transport tests | PARTIAL | Test coverage is adapter-specific; no nine-venue derivatives capability |
| Leverage and liquidation estimates | `test_b01_contracts.py::test_leverage_never_invents_missing_inputs`; writer tests reject stale/missing freshness-policy inputs; provenance test | EXCLUDED / FAIL-CLOSED | Computed leverage, liquidation price and risk estimates remain disabled |
| Historical read identity and stored integrity | `test_b01_read_service.py` historical derivative, OI current/history and liquidation event identity tests | VERIFIED at internal read-boundary level | Historical continuity/freshness remains `NOT_STORED` / `UNASSESSED`; production eligibility false |
| Migration and legacy semantics | `test_b01_contracts.py::test_migration_008_preserves_legacy_funding_kind_as_unclassified`; writer migration-008 test; migration-007 upgrade test | PARTIAL | No standalone Unit-08-only migration report/count |
| Full adapter→normalizer→writer→repository→API and AI context | Internal writer/read tests exist; no public derivatives API or AI tool is present in B01 | NOT IMPLEMENTED / OUT OF SCOPE | Do not claim public API or AI-context integration |
| Optional live capability/continuity | 27 optional live-market tests skipped in aggregate PR #78 run | UNVERIFIED | Skips are not passes; point-in-time connectivity does not establish continuity |

### Exact test-count disposition

The available PR #78 exact-head aggregate A0a report is **690 passed / 27 skipped / 1 warning** (run `52614030414`; report artifact `18183953869`). It is a complete backend aggregate, not a Unit-08-only count. The current suite does not consistently label shared B01 tests by unit, so a defensible Unit-08-only unit/integration/live count is **NOT AVAILABLE**. No aggregate count is relabelled as a per-unit count. The 27 optional-live skips remain UNVERIFIED.

### Updated gate disposition

- Traceability: completed for the named evidence above; uncovered and excluded items remain explicit.
- Funding, OI, long/short, liquidation identity, historical read and fail-closed leverage semantics: evidence exists at the documented raw/partial scope.
- Dated/inverse contracts, cross-venue derivatives adapters, computed leverage, public API, AI context, production freshness and continuity: excluded or unproven.
- Per-unit test counts and independent reviewer/owner approval: OPEN.
- Final status remains `NOT ACCEPTED — NO-GO`.


## 10. Owner-approved limited-scope decision — 2026-12-30

- **Owner approval:** The repository owner explicitly directed execution of the limited-scope route on 2026-12-30. This records approval of the scope in this docket only; it is not approval of excluded capabilities or production operation.
- **Preliminary exact-head evidence:** run [52621233498](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52621233498), head `915b90e9c9c9500d98fdcb9b80d282ee5267fc6b`: **157 passed**; job SUCCESS; report artifact [18186763994](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52621233498/artifacts/18186763994). A final run will be recorded against the final PR head after the workflow configuration update.
- **Evidence:** The new Unit 08 job runs the shared B01 suite plus Binance USD-M derivatives adapter/service tests. Initial exact-head command result: 157 passed, 0 failed, 0 skipped; final exact-head rerun is required after the workflow's explicit asyncio setting change. Shared B01 tests are reported as a shared suite and must not be represented as exclusive Unit 08 tests.
- **Independent review:** PENDING. The implementation/audit session cannot truthfully act as its own independent reviewer. Do not mark this gate APPROVED until a separate reviewer records a sign-off against the exact tested head.
- **Limited scope:** Binance USD-M only, with settled/raw funding semantics, raw OI units, global all-account long/short population, sampled liquidation observations and disabled computed leverage.
- **Explicit exclusions remain:** nine other derivatives venues; dated/inverse contracts; predicted funding; unsupported unit/multiplier conversions; complete liquidation tape/totals; leverage/liquidation-risk estimates; production freshness/continuity/retry; public API; Radar AI context; LIVE/SUPPORTED/CONTINUOUS.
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
- **Scope reviewed:** limited scope in §1 and §5 only.
- **Checks on exact evidence head:** B01 Acceptance Evidence run 52622767535, Unit 08 job 162841251605: 157 passed / 0 failed / 0 skipped; artifact 18187154426. A0a 52622767581; A0b 52622767603; A0c 52622767540; Unit 04 52622767558 — all SUCCESS on the exact same head. 27 optional live tests remain SKIPPED/UNVERIFIED.
- **Findings as supplied by reviewer:** no blocking finding within the limited scope. The documentation lag in prior preliminary-run citations is superseded by this final evidence docket; post-update CI is required before merge.
- **Limitations:** this is a read-only review attestation, not human review and not a LIVE/SUPPORTED/CONTINUOUS claim. It does not approve excluded capabilities.
- **Final decision:** ACCEPTED — LIMITED SCOPE (Binance USD-M only, raw/partial metric semantics; leverage disabled), 2026-12-30, based on the owner approval in §10 and the review attestation above. All exclusions remain in force.
