# Radar Execution Ledger

**Project:** Radar Bsam Rashd ALAreeqi  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY  
**Mode:** FREE-FIRST STUDENT MODE  
**Baseline branch:** `main`  
**Baseline HEAD verified:** `cec9d30cea2819a94770e13ebf415f46e1c237ee`  
**Baseline commit date (UTC):** 2026-12-26 (measured from the verified main commit metadata)  
**Working branch:** `fix/h01-main-pull-request-governance`

## Rules

- Never delete, replace, weaken, or silently disable an accepted baseline capability.
- No production implementation in A0a; governance and evidence only.
- No paid service, paid package, hosting, or external dependency without explicit approval.
- No merge to `main`, force push, or history rewrite.
- A unit is complete only with implementation evidence, tests, integration evidence, and acceptance review.
- Distinguish Mock, deterministic Integration, and Live provider evidence. Missing credentials, 403/451, unavailable endpoints, and skipped tests are **UNVERIFIED**, never PASS.
- Every result must identify the exact commit, command, outcome, and evidence location.

## Evidence baseline

See [audit-baseline.md](audit-baseline.md). The original audit at `c8f2a71` and run `51688265729` are retained as historical evidence only. The current measured baseline is `cec9d30`; current Unit 06 CI evidence and scope limits are recorded in the reconciliation section below. No historical test count is re-attributed to the current baseline.

## Current main reconciliation — 2026-12-26

- **Measured baseline:** `main @ cec9d30cea2819a94770e13ebf415f46e1c237ee`.
- **Merged Unit 06 work included in this baseline:** PR #9 (MetalCharts/EIA/FRED/Yahoo ingestion and source coverage), PR #12 (FastAPI-backed metals price cards), and PR #13 (scheduled GitHub Pages snapshot fallback).
- **Current Unit 06 CI evidence:** [run 51905632161](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51905632161) for PR #13 head `217c701`; core jobs succeeded. This does not establish tick-by-tick streaming or complete coverage of every external market family.
- **Separate pending work:** PR #14 for C-01 is not part of this baseline and must remain independent of H-01.
- **Governance gap at baseline:** A0a/A0b/A0c did not yet provide general pull-request checks for `main`; H-01 proposes repository workflow changes only. GitHub branch-protection settings remain owner-controlled.

## Unit register

| Unit | Scope | Status at baseline | Mock | Integration | Live | Last verified | Approval Ref | Data Tier | Cost / External Dependency |
|---|---|---|---:|---:|---:|---|---|---|---|
| 01 | Foundation / settings / logging / API base | Previously implemented; revalidation required | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | Free-first |
| 02 | Database / migrations / audit | Existing implementation; compatibility guard required | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | SQLite / Supabase Free target |
| 03 | Data Trust / DataGate | Partial; critical gaps recorded | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | Free-first |
| 04 | Exchange connectors / capability matrix | Partial; derivatives adapters unverified | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | Exchange public APIs |
| 05 | Stream Engine / WebSocket | Merged to main; ticker scope only, continuity not proven | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | Exchange public WS |
| 06 | Market Vision / external markets | Partial; selected external-market ingestion plus metals API and scheduled snapshot display; not a complete market-family implementation | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | FRED/EIA credentials optional; no paid source |
| 07 | Liquidity / order book | Limited scope accepted 2026-12-30; evidence run 52622767535 on 0571f6e0 | FIXTURE_VERIFIED | 167 passed (shared B01 + Unit 07 adapters; run 52622767535) | UNVERIFIED — NOT CLAIMED | 2026-12-30 | 07-ACCEPTANCE-RECORD.md; ADR-0002 §15.2 | FIXTURE ONLY | Free-first; no new paid dependency |
| 08 | Derivatives / leverage | Limited scope accepted 2026-12-30; evidence run 52622767535 on 0571f6e0 | FIXTURE / READY_FOR_TEST | 157 passed (shared B01 + Binance USD-M; run 52622767535) | UNVERIFIED — NOT CLAIMED | 2026-12-30 | 08-ACCEPTANCE-RECORD.md; ADR-0002 §15.2 | RAW / PARTIAL | Free-first; no new paid dependency |
| 09 | Whales / smart money | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 10 | Technical indicators | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 11 | Analysis schools | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 12 | Strategies | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 13 | Timeframes / multi-timeframe | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 14 | Backtesting / model validation | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 15 | News intelligence | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free RSS / GDELT where available |
| 16 | Macro / economics | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free official sources |
| 17 | Events / geopolitics | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free sources; provenance required |
| 18 | Opportunity scanner | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 19 | Scoring / consensus | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Calibration required |
| 20 | Radar memory / meme engine | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 21 | PWA / localization / RTL-LTR | Partial shell; API integration and full localization not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | Static hosting currently |
| 22 | Context-aware Radar AI | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Provider adapter; free-first |
| 23 | Alerts / notifications | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Push infrastructure may require adapter |
| 24 | Quality / regression testing | Baseline evidence recorded; coverage gaps remain | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | TBC | GitHub Actions |
| 25 | Security / governance | A0a governance baseline validated on dedicated branch; no merge to main | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2026-12-25 | ADR-0001 | N/A | Free-first |
| 26 | Packaging / APK / delivery | Not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Signing key custody; no paid build service |

## Update protocol

Append a dated evidence row after every execution batch. Never overwrite prior outcomes. A later passing run does not erase a previous failure; it supersedes it only with a linked explanation and exact commit.


## A0a closure evidence — 2026-12-25

- **Validated branch HEAD:** `cd3be609b3189b7d56720a1212d74aedf4160737`
- **Workflow run:** [51846547123](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51846547123)
- **Exact-main retrospective regression:** 338 passed in 65.22s against `c8f2a713516c9b987d29a58334aaa54f14a5a22f`.
- **A0a branch deterministic regression:** 338 passed in 64.58s.
- **D6 guard:** PASS; 12 governance-only files; no matching hard-coded credentials in added lines; dependency manifests unchanged; protected migrations 001–004 unchanged.
- **Governance validator and isolated positive/negative D6 fixtures:** PASS.
- **Final CI repository status:** clean; `git status --porcelain` empty.
- **Reports:** [main baseline HTML](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51846547123/artifacts/17870889760) and [A0a regression HTML](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51846547123/artifacts/17870934983).
- **Scope:** A0a is validated on `chore/a0a-governance-baseline` only. No merge to `main`; no local workstation state is asserted.
- **Warnings:** pytest-asyncio configuration deprecation and GitHub Actions Node 20 deprecation were informational and did not fail the run.


## H-01 PR #15 evidence — 2026-12-26

- **Validated PR head:** `84bf1815cd14578112366f0fc8ba4b8cec068909` (PR #15; base `main @ cec9d30cea2819a94770e13ebf415f46e1c237ee`).
- **A0a Governance Gate:** [run 51989603047](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603047) — completed **success**. Job `governance-and-regression` passed exact-base resolution, D6 guard, isolated fixtures, governance validation, report uploads, and final integrity checks. Raw job log retrieved: exact-main retrospective regression **465 passed, 27 skipped**; PR-head deterministic regression **465 passed, 27 skipped**; D6 PASS.
  - [Main-baseline HTML artifact 17928725692](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603047/artifacts/17928725692)
  - [PR-head HTML artifact 17927524930](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603047/artifacts/17927524930)
- **A0b HTTP Status Policy:** [run 51989603016](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603016) — completed **success**. Raw job log retrieved: focused policy suite **155 passed**; full deterministic regression **465 passed, 27 skipped**.
  - [Regression HTML artifact 17927647769](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603016/artifacts/17927647769)
- **A0c Source Provenance Gate:** [run 51989603026](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603026) — completed **success**. Raw job log retrieved: focused provenance suite **18 passed**; full deterministic regression **465 passed, 27 skipped**.
  - [Regression HTML artifact 17928256249](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51989603026/artifacts/17928256249)
- **Evidence distinction:** the three check-run conclusions and the raw test totals above are supported by retrieved GitHub Actions job logs; they are not inferred from the green check-run badges alone. The 27 skipped tests in each full regression are opt-in live-provider tests and are **not passes**; these runs do not prove continuous live-provider connectivity.
- **Scope qualification:** these runs validate the code at PR head `84bf1815`. This ledger entry is a subsequent documentation-only evidence record; it does not retroactively change the tested code tree. The resulting ledger commit must receive its own A0a governance/integrity check before H-01 is recommended for final acceptance.


## Mainline evidence reconciliation — 2026-12-26

This section is an additive reconciliation of the H-02, H-03, H-04 and M-01 pull requests. Earlier baseline sections above remain historical records and are not rewritten.

### H-02 — PR #16: external-metal price wording and UI validation

- **Tested PR head:** `8dced0f64a136d2a5d55e57a4d1fb0fd126f8503`.
- **Merge commit:** `fde203e26feebe92f862f5b531df254065a9cdf1`.
- **Unit 06 run:** [51993410838](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51993410838) — completed success.
- **A0a run:** [51993410792](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51993410792) — completed success.
- **Other CI evidence:** component-tests, gold-api-live-smoke, frontend-validation, integration job, package-tests and full-regression completed successfully. The integration suite step is conditional and may be skipped when its opt-in flag is absent; it must not be described as an executed integration suite in that case.
- **Frontend guards:** the visible label is `أسعار المعادن — تحديث دوري`; the obsolete immediate/real-time wording is rejected. The display remains periodic, not streaming.
- **Raw-log classification:** A0a's recorded regression output was 467 passed / 27 skipped on its stated baseline. The 27 skips are optional live-provider tests, not passes. Do not transfer that count to another commit or run without its own raw log.

### H-03 — PR #17: bounded per-symbol Gold API cache and CI measurements

- **Tested PR head:** `0a2cfd77a2d4c0e47166d753bb8b4db544f3e712`.
- **Merge commit:** `9200f0256963a8221a184d4af8d1eead09e735f8`.
- **A0a:** [51994043717](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51994043717) — success.
- **Unit 04:** [51994043705](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51994043705) — success.
- **Unit 06:** [51994043713](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51994043713) — success, including full-regression.
- **A0b:** [51994043751](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51994043751) — success.
- **A0c:** [51994043806](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51994043806) — success.
- **Implementation scope:** bounded in-process per-symbol cache for validated FastAPI Gold API quotes, per-symbol request coalescing, cache metadata, and CI request/latency/elapsed measurements. It does not reduce the separate scheduled static snapshot workflow's provider requests.
- **Evidence limits:** a point-in-time successful probe does not prove continuous LIVE availability. CI measurements are not persisted as a long-term operational telemetry series. Optional-live skips are not passes.

### M-01 contract — PR #19: independent external-market provenance gate

- **Tested PR head:** `da46a2b3cddfa5d58da3331b9f3dee281d6f17ec`.
- **Merge commit / resulting main:** `d159566b56cae231a3196f6637b0c43b097cc7b0`.
- **A0a:** [51996535215](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51996535215) — success.
- **A0b:** [51996535185](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51996535185) — success.
- **A0c:** [51996535174](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51996535174) — success.
- **Unit 04:** [51996535175](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51996535175) — success.
- **Unit 06:** [51996535430](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51996535430) — success.
- **Implementation scope:** independent `ExternalDataGate` / `ExternalOrigin` contract and deterministic tests. It was not yet invoked at a production `external_quotes` read boundary in this PR; its status at this point was **contract ready, not activated**.
- **Evidence limits:** optional-live was skipped, not passed. The contract did not prove provider reachability or continuous streaming.

### H-04 — PR #18: explicit point-in-time Gold API proof classification

- **Tested PR head:** `c38d43936dffc16603636bea68764f97b0ab3723`, with first parent `d159566b56cae231a3196f6637b0c43b097cc7b0` and `behind_by=0` at validation.
- **Merge commit / resulting main at that stage:** `2ffc7cdff9e1868c5f20733e103d8c13ace95a5b`.
- **A0a Governance Gate:** [51997999216](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51997999216) — success.
- **Unit 06 Market Vision:** [51997999210](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51997999210) — success; frontend-validation, gold-api-live-proof, component-tests, integration-tests, package-tests and full-regression succeeded.
- **Trigger classification:** A0b, A0c and Unit 04 did not run for this PR because their `backend/**` path filters were not matched by its workflow/documentation-only changes. This was expected filter behavior, not a failed check. A0a's full `pytest tests -ra` regression supplied the broader deterministic regression for this head.
- **Raw-log caveat:** the reported 489 passed / 27 skipped totals were supplied as an extraction from workflow logs and were not independently re-extracted for this ledger entry. The 27 skips are optional live checks, not passes.
- **Evidence limits:** `gold-api-live-proof` is a point-in-time probe only and explicitly reports `continuity=NOT_PROVEN`. It does not establish continuous provider connectivity.

### M-01 production activation — PR #20: external quote read-boundary gate

- **Tested PR head:** `1a34e3012f8d79fec77a60aabe9ad72372dee1d1`.
- **Merge commit / current main at this reconciliation:** `c8d23c3643ea0141229ddd97830919b2c18e3601`.
- **A0a:** [51999717415](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51999717415) — success.
- **A0b:** [51999717432](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51999717432) — success.
- **A0c:** [51999717424](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51999717424) — success.
- **Unit 04:** [51999717416](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51999717416) — success (`unit04` and `live-connectivity` jobs).
- **Unit 06:** [51999717447](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51999717447) — success (`component-tests`, `integration-tests`, `frontend-validation`, `package-tests`, `full-regression`, and `gold-api-live-proof`). The `optional-live` job was skipped and is not counted as a pass.
- **Raw-log test counts:** the recorded A0c/full-regression extraction was 498 passed / 27 skipped; the Unit 06 package suite extraction was 139 passed. These counts are run-specific and are not inferred from check-run badges. The 27 skipped tests are optional live-provider tests, not passes.
- **Production change:** additive SQLite migration `006_external_quote_origin.sql` adds explicit `external_quotes.origin` with legacy rows defaulting to `ADAPTER_REQUIRED`; API `GET /api/v1/markets/external/quotes/{instrument_id}` calls `ExternalDataGate.validate_quote` before returning a quote; rejected/unverifiable records fail closed. Existing migrations 001–005 and crypto `backend/radar/quality/origin.py` / `DataGate` were not changed.
- **Freshness policy:** MetalCharts has a five-day maximum and Goldprice.dev a 30-minute maximum from their adapter contracts. Yahoo adapter provenance may be marked LIVE, but `yahoo_finance` has no explicit maximum-age entry in the API gate and is therefore rejected with `external_freshness_limit_missing` (503). Do not claim Yahoo quotes are served by this endpoint.
- **Scope limits:** the new endpoint protects the stored `external_quotes` read boundary; the home-page metal cards remain on the separate Gold API display adapter and are not yet bound to `external_quotes`. Here, LIVE means validated provider-origin provenance at the checked observation, not tick-by-tick streaming, continuous connectivity, or guaranteed freshness thereafter. The Gold API proof remains point-in-time only.

### Evidence classification summary

- **Check-run success** means the named GitHub Actions job completed successfully on the exact recorded PR head. It does not automatically reveal raw pytest counts.
- **Raw test counts** are included only where explicitly identified above as extracted from logs or supplied as an extraction. Counts are run-specific.
- **Skipped optional-live tests/jobs** are SKIPPED / UNVERIFIED and never PASS.
- **Point-in-time provider probes** demonstrate only that the configured probe passed at that time; they do not demonstrate continuity or a streaming service level.
- **Current main at this reconciliation:** `c8d23c3643ea0141229ddd97830919b2c18e3601`. Branch protection remains owner-controlled and was not changed by these PRs.


## B01 reconciliation checkpoint — 2026-12-29

- B01-specific verified main HEAD: `0b5d78f1b002821ff12d512536ed619618556635`, after squash merge of PR #78 (OKX SPOT order-book fixture profile).
- This is a B01 checkpoint only; the historical project-wide baseline above is not silently re-attributed to this commit and no full-project revalidation is claimed.
- PR #78 exact-head evidence: A0a run `52614030414` SUCCESS (D6 PASS; 690 passed / 27 skipped / 1 warning; baseline 674 passed / 27 skipped / 1 warning); A0b `52614030370`, A0c `52614030526`, Unit 04 `52614030457` all SUCCESS. Regression artifact `18183953869`; baseline artifact `18184606916`; Unit 04 report `18183248243`; point-in-time connectivity evidence `18185165138`.
- Registry after merge: Binance/Bybit/OKX orderbook `FIXTURE_VERIFIED`; seven other orderbook venues `PROFILE_REQUIRED`; Binance USD-M derivatives `READY_FOR_TEST`; remaining nine derivatives venues `ADAPTER_REQUIRED`.
- Units 07 and 08 remain BUILD IN PROGRESS / NO-GO. No `LIVE`, `SUPPORTED` or `CONTINUOUS` capability is established by fixture tests or point-in-time connectivity.


## 2026-12-30 — B01 limited-scope traceability reconciliation

- The Unit 07 and Unit 08 acceptance dockets now map the requirements to exact test names and state the limits of each evidence family.
- Unit 07 fixture tier covers Binance, Bybit and OKX SPOT order-book adapters only. Unit 08 fixture/raw tier covers Binance USD-M only; leverage remains disabled.
- PR #78 A0a aggregate result: 690 passed / 27 skipped / 1 warning; run [52614030414](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030414), report [18183953869](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52614030414/artifacts/18183953869). This count is aggregate and is not assigned to either unit individually.
- Per-unit unit/integration/live counts are unavailable because shared B01 tests are not completely tagged by unit. The 27 optional-live skips are UNVERIFIED, not PASS.
- Both units remain NO-GO pending separate counts, independent reviewer review and explicit owner acceptance. No LIVE/SUPPORTED/CONTINUOUS claim.


## 2026-12-30 — B01 limited-scope evidence workflow initiated

- PR #82 traceability reconciliation merged to main as `5ad63f03cf50970559db766a2c70ecd9dc47d54c`; its exact-head A0a Governance Gate run `52619136888` completed SUCCESS.
- Added separate Unit 07 and Unit 08 evidence jobs in `.github/workflows/b01-acceptance.yml`. Each job intentionally includes the shared B01 test modules plus its venue-specific adapter/service tests.
- Test counts will be recorded from the successful workflow reports on the exact final PR head. Shared B01 test modules overlap between the two jobs; counts must not be summed or described as mutually exclusive unit-only tests.
- Current status: owner-approved limited scope; exact-head evidence workflow pending; independent review pending. Live remains `UNVERIFIED — NOT CLAIMED`.


- Preliminary B01 Acceptance Evidence run `52621233498` on head `915b90e9c9c9500d98fdcb9b80d282ee5267fc6b`: Unit 07 `167 passed` (artifact `18187026973`); Unit 08 `157 passed` (artifact `18186763994`). These selected suites overlap in shared B01 modules. Final counts and artifact IDs must be re-recorded from the post-configuration final-head run.


## 2026-12-30 — B01 evidence counts and exact-head CI docket

- Selected Unit 07 suite: 167 passed (shared B01 + Binance SPOT/Bybit/OKX tests); selected Unit 08 suite: 157 passed (shared B01 + Binance USD-M tests). Run `52622000380`, source head `0d691b3880952bedd813342e754ca3148ca66bb2`; artifact IDs `18186498275` and `18185499463`.
- A0a `52622000569`, A0b `52622000455`, A0c `52622000431`, and Unit 04 `52622000516` all SUCCESS on the same source head. A0a/A0b/A0c each reported 690 passed / 27 skipped / 1 warning. Unit 04 point-in-time connectivity job succeeded; this is not continuous service.
- The 27 optional live-market skips remain UNVERIFIED. The 167/157 selected-suite counts overlap on shared B01 modules and must not be added together.
- The PR-head rerun after this ledger update is the merge gate. Independent reviewer sign-off remains pending; final unit acceptance is not declared.


## 2026-12-30 — Final limited-scope acceptance (PR #83 evidence head)

- Unit 07: accepted limited scope, 167 selected-suite passed (shared B01 + Binance/Bybit/OKX SPOT adapter tests), run 52622767535, artifact 18187528192.
- Unit 08: accepted limited scope, 157 selected-suite passed (shared B01 + Binance USD-M tests), run 52622767535, artifact 18187154426.
- Shared B01 tests overlap between selected commands; do not add the counts.
- A0a 52622767581, A0b 52622767603, A0c 52622767540 and Unit 04 52622767558 all SUCCESS on exact evidence head 0571f6e0d34d9f5fecf9dbfd908129a115ee6e8a.
- Independent read-only review attestation is owner-supplied and recorded in both acceptance records. Live remains UNVERIFIED — NOT CLAIMED. No LIVE/SUPPORTED/CONTINUOUS claim or excluded capability is approved.


## 2026-12-30 — Unit 06 independent review follow-up (PR #13)

- Read-only review findings were checked against current `main` and the merged PR #13 implementation. PR #9 and PR #12 are both merged into `main`; PR #13 is merged as `cec9d30cea2819a94770e13ebf415f46e1c237ee`.
- Confirmed C-2 separation at code level: `GoldApiSource` is used by the dedicated read-only `/api/v1/markets/metals/spot/{symbol}` endpoint; the `MarketEngine` collection/persistence branches do not include `gold_api`. It therefore does not write Gold API display quotes into `external_quotes` or `external_ohlcv`. A dedicated regression test is still desirable.
- C-1 and C-3 are being addressed on branch `fix/unit06-snapshot-freshness-guard`: scheduled snapshot maximum age is reduced from 900s to 360s, source quote age is bounded to 360s in the snapshot builder, browser fetch has a 10s timeout, and cards expose source-data age. This is a proposed change only until PR CI and review pass.
- No Unit 06 acceptance status is changed by this follow-up. No live provider availability or continuous freshness is inferred from deterministic checks.


## 2026-12-30 — PR #89 exact-head CI and independent review follow-up

- Exact PR #89 head `67e08bc8c8cfe60ba80cfab11a75683132eee1de`: Unit 06 Market Vision run `52679109462` SUCCESS; A0a Governance Gate run `52679109570` SUCCESS.
- Unit 06 component tests: 139 passed, 1 warning. Integration suite: 27 skipped (optional live checks disabled). Package tests: 139 passed, 27 skipped, 1 warning. Full backend regression: 690 passed, 27 skipped, 1 warning. Optional-live job was skipped. The independent Gold API probe passed for five symbols at one point in time only; it does not prove continuity.
- Artifacts: component `18211461309`, integration `18211181391`, package `18211056481`, full regression `18210709578`; A0a regression `18210039093`, baseline `18210039090`.
- Follow-up work is continuing on the same PR branch: a MarketEngine isolation regression test, Gold API `source_ts`/ `received_at` response provenance, and Playwright fallback coverage for HTTP 500/502/503/504/429, timeout and invalid JSON. These changes create a new head and therefore require fresh exact-head CI.
- H-3 review: the Pages workflow creates/uploads/deploys only after snapshot build and validation succeed. If the build exits before artifact upload, the previous deployment is left in place; the browser freshness gate hides the old quote after six minutes. Restoring an older cache entry would not make it valid under the same freshness gate, so no stale-cache fallback is added.
- M-1 decision remains fail-closed: keep the five-minute schedule and six-minute freshness ceiling. Delayed Actions runs may reduce availability, but must not extend the age limit or show stale prices.
- H-4 decision: Gold API is a display-only endpoint, not persisted market ingestion. It therefore does not create `data_quality` rows. The adapter now returns provider `source_ts`, local UTC `received_at`, and `fetch_latency_ms` distinctly; the boundary and test are documented.
- PR #89 remains unmerged; no Unit 06 or Unit 07 acceptance is declared.


## 2026-12-30 — PR #89 frontend smoke-test correction

- Exact-head CI on `d245d467b75065b1c26db13cf426ee9c65e091e8` exposed a real assertion mismatch in the Playwright smoke test: the rendered badge text is `<age> · عمر البيانات`, while the test incorrectly expected `عمر البيانات:`.
- Updated both browser assertions in `.github/workflows/unit06-market-vision.yml` to match the visible label without changing application behavior.
- Fix commit: `94a046b9cd01b5c95d66e1d131365bf846a678f1`.
- All follow-up CI must be evaluated against the new exact head. Unit 06 remains NO-GO until all required workflows complete successfully and the independent review/acceptance record is complete.


## 2026-12-30 — PR #89 exact-head verification (head 4b7423e4c0c3c95d7888955fa808611ff1dfe5ef)

- All five required workflows completed SUCCESS on this exact PR head: Unit 06 Market Vision (run 52680117471), A0a Governance Gate (52680117564), A0b HTTP Status Policy (52680117499), A0c Source Provenance Gate (52680117520), and Unit 04 Connector Tests (52680117558).
- Unit 06 deterministic component tests: 140 passed, 1 warning; browser PWA smoke test and scheduled snapshot failure matrix (HTTP 500/502/503/504/429, timeout, invalid JSON) both passed.
- Unit 06 package suite: 140 passed, 27 skipped, 1 warning. Skips are explicitly gated live integration checks (RADAR_RUN_LIVE_MARKET_TESTS=1).
- Full backend regression: 691 passed, 27 skipped, 1 warning. A0a baseline and regression each: 691 passed, 27 skipped, 1 warning. Unit 04 deterministic and public connectivity jobs succeeded.
- Gold API five-symbol live probe succeeded at this point in time only; it is not evidence of continuous availability. Optional-live Unit 06 job remains skipped.
- Artifacts: Unit 06 component 18211960522; package 18211837103; full regression 18211417931; A0a baseline 18211421983; A0a regression 18211109001.
- Review submissions and inline review threads on PR #89: none returned. Therefore external independent review and formal Unit 06 acceptance remain outstanding; PR #89 stays Draft and unmerged. No Unit 07 start or acceptance is authorized by this CI result alone.


## 2026-12-30 — PR #89 acceptance docket reconciliation

- Added `docs/units/06-ACCEPTANCE-RECORD.md` as an explicit **NO-GO — NOT ACCEPTED** docket. It records the exact-head CI evidence from `407eb17b81a0f4910282d412daa4a4afc59c5aa2`, test counts, artifact IDs, skipped-live limitations, and outstanding review/owner-acceptance gates.
- Rechecked PR #89: it is OPEN, READY FOR REVIEW (not Draft), and unmerged. Current PR head at this check remains `407eb17b81a0f4910282d412daa4a4afc59c5aa2`.
- GitHub review submissions: none. Inline review threads: none. The earlier entry above saying the PR "stays Draft" is stale and is superseded by this clarification; the PR was converted to Ready for review.
- The five required workflows are SUCCESS on the evidence head listed above. Because this docket adds a new documentation commit, all required workflows must be checked again on the new exact head before any merge decision.
- Unit 06 remains **NO-GO** pending independent review, explicit owner acceptance, and fresh exact-head CI. Unit 07 remains gated. No live/continuous availability claim is made.


## 2026-12-30 — PR #89 freshness-expiry hardening

- During a read-only review of the current browser implementation, identified a stale-display gap: a quote was validated against its maximum age when fetched, but could remain rendered past that age until the next five-minute polling interval.
- Added a per-render freshness-boundary timer in `frontend/js/metals.js`. It schedules a refresh at the earliest quote expiry, revalidates through the existing API/snapshot guards, and clears the timer on unmount. The existing five-minute regular refresh remains unchanged.
- `normalizeQuote` now retains the applicable maximum age (90 seconds for API, six minutes for scheduled snapshot) for expiry scheduling; no provider limit was relaxed and no data is synthesized.
- Added a Playwright workflow gate that uses the browser clock to advance beyond the 90-second API freshness ceiling and asserts that all expired provider cards become unavailable. Documented this fail-closed behavior in `docs/UNIT-06-DATA-SOURCES.md`.
- Commits in this additive follow-up: `f05a09cba3480447f1c75dbc5001fd542863b052` (browser expiry guard), `e278174b8f49564b381301a66bc11c8b1702de83` (expiry test), `c36ba376d3c04a8c9b2f8c9fd43d45d22f1cfd94` (source documentation).
- This is an implementation change and is **NOT ACCEPTED** until exact-head CI and independent review pass. The earlier CI evidence for head `407eb17b...` does not cover this change. No merge or Unit 07 start is authorized.


## 2026-12-30 — Owner-directed acceptance-policy amendment

- The project owner explicitly instructed that the recorded acceptance conditions be amended so work can proceed without an absolute independent-human-review dependency.
- Prospective review routes for Unit 06 and later units: independent human review OR documented independent technical review by a separate reviewer/model. If neither is available, the owner may explicitly waive independence and accept a clearly labelled maintainer/AI self-review; this is **NOT INDEPENDENT** and must not be represented as human or GitHub approval.
- No self-approval on GitHub. Record reviewer identity/method, exact SHA, scope, findings, limitations, unresolved risks, and the owner's explicit decision.
- All technical evidence gates remain: exact-head CI, tests, additive-only changes, provenance/freshness, fail-closed handling, no fabricated values, no unapproved costs/dependencies. Skips remain UNVERIFIED; point-in-time probes do not prove continuity.
- This policy amendment is prospective and does not retroactively pass checks, accept Unit 06, merge PR #89, or authorize Unit 07. Current Unit 06 state remains NO-GO pending fresh exact-head verification and the amended review/owner-decision record.



## 2026-12-30 — Unit 06 maintainer review and exact-head CI evidence

- Owner-authorized route used: **OWNER-WAIVED SELF-REVIEW — NOT INDEPENDENT**. This is not a human/independent review and not a GitHub APPROVE event.
- Exact reviewed PR #89 head: `13f19bc4962970da0a425437d1a447d18f263380`.
- Review scope: frontend metal freshness widget, Unit 06 workflow/tests, Gold API source/endpoint tests, MarketEngine persistence exclusion, and Unit 06 source/acceptance records.
- Findings fixed before this head: (1) expiry timer lost while refresh active; (2) snapshot envelope expiry not independently represented in per-quote scheduling; (3) expired numeric price remained rendered while revalidation was pending. Added retry, minimum absolute expiry, immediate value hiding, and Playwright coverage for API and envelope expiry.
- Required exact-head CI: Unit 06 run 52685446601 SUCCESS; A0a 52685446607 SUCCESS; A0b 52685446615 SUCCESS; A0c 52685446659 SUCCESS; Unit 04 52685446605 SUCCESS.
- Unit 06 artifacts: component 18212518773; package 18214315440; integration 18214111045; full regression 18213797101. A0a baseline 18213427086 and regression 18212279593. Unit 04 report 18212453969.
- Optional integration checks remain gated/skipped and UNVERIFIED. Gold API public probe is point-in-time only, not proof of continuity or streaming.
- Review outcome: no blocking defect identified in the stated scope. Residual limitation: review is self-review, not independent assurance. Unit 06 remains pending explicit owner acceptance; no merge/Unit 07 authorization is implied by this entry.


## 2026-12-30 — Unit 06 explicit owner acceptance and merge authorization

- Owner explicitly accepted Unit 06 within PR #89's limited scope and authorized merge after the owner-waived maintainer review, clearly labelled **NOT INDEPENDENT**.
- Implementation head reviewed: `93101cb81751c1b5a90adf3a6c32ca0e31e021ed`; required exact-head workflows all SUCCESS: Unit 06 `52685990957`, A0a `52685991128`, A0b `52685990925`, A0c `52685991020`, Unit 04 `52685990939`.
- This entry supersedes prior pending-owner-acceptance statements for Unit 06. The owner decision is limited to Unit 06's implemented scope and does not imply LIVE/SUPPORTED/CONTINUOUS capability. Optional live checks remain UNVERIFIED.
- The documentation commit produced by this decision requires fresh exact-head CI before merge. No Unit 07/08 status is changed by this entry.

## 2026-12-30 — B02 specification preparation (Units 10 + 13)

- Starting main baseline: `c9975b4ff78c383f2c138d6a7b7f8e8761f562ae` (post-PR #83 merge and post-merge ledger reconciliation).
- Created dedicated branch `spec/b02-indicators-timeframes`; no changes were made directly to main.
- Added draft contracts: `docs/units/10-indicators.md` and `docs/units/13-timeframes.md`; linked them from `docs/units/README.md`.
- Scope is documentation/specification only. No runtime code, schema, migration, dependency, API, connector, capability, or production behavior changed.
- Verified current candle baseline: legacy `ohlcv` stores REAL OHLCV, free-form timeframe and optional source; `OhlcvRepo` has basic insert/latest only. Existing rows do not establish full provenance, receive-time, candle closure or native/derived lineage.
- No new migration is proposed. Historical migrations remain untouched. Unit 06 external-market OHLCV remains separate from crypto OHLCV.
- Both specifications are explicitly DRAFT; Units 10 and 13 remain PENDING in the acceptance matrix. Definition of Ready is NOT MET.
- OWNER_DECISION_REQUIRED: approved indicator catalogue and parameters; exact canonical eleven timeframe IDs; whether 10-minute is derived/native; calendar alignment; open-candle exposure; volume units; retention/backfill. No guesses were encoded as approved requirements.
- No implementation or merge is authorized by this preparation entry. Next gate: owner review/approval of the exact B02 contracts, then additive implementation and exact-head tests on a dedicated implementation branch.

 
## 2026-12-30 — B02 timeframe decision reconciliation

- Retrieved the owner's prior explicit Unit 13 timeframe decision from project conversation context and corrected the initial draft (the earlier statement that the exact list was unavailable is superseded, not erased).
- Approved eleven periods: `1m, 5m, 15m, 30m, 1h, 4h, 6h, 12h, 1d, 1w, 1M`.
- `10m` is explicitly a derived timeframe, not an additional native period. Its parent interval(s), UTC alignment, aggregation boundaries, expected parent count and missing-parent behavior remain to be specified and tested; no implementation assumption is made.
- Unit 10's exact indicator catalogue and defaults remain unapproved/not found in prior user decisions; this remains OWNER_DECISION_REQUIRED.

 
## 2026-12-30 — B02 technical proposals (not approved)
 
- Added a nonbinding candidate indicator catalogue and conventional parameter suggestions to Unit 10 for owner review; none are treated as approved defaults or implemented.
- Added a deterministic 10m proposal to Unit 13: aggregate exactly two consecutive closed 5m parents on UTC 10m boundaries; derive OHLC from first/max/min/second parent values; sum volume only when units/semantics match; missing/invalid parent means no output and an explicit gap.
- These proposals do not resolve owner decisions, do not change the PENDING acceptance status, and do not authorize runtime code or migrations.


## 2026-12-30 — B02 owner delegation and approved design baseline

- The owner explicitly delegated the technical selection and execution decisions for B02 ("اعمل الاصح انا مةكلك انت"). This delegation is recorded as authority to choose conservative, reversible, evidence-driven defaults within the locked project governance; it does not waive tests, change-control, free-first constraints, or acceptance gates.
- Unit 10 initial catalogue approved for implementation: SMA, EMA, MACD, ADX, Ichimoku; RSI, Stochastic, Stoch RSI, CCI, Williams %R, ROC; Bollinger Bands, ATR, Keltner Channels; OBV, VWAP, MFI, CMF, and volume SMA. Conventional starting parameters are fixed in the Unit 10 specification, with explicit bounds and versioning.
- Unit 10 numeric policy: decimal arithmetic, 28 significant digits, ROUND_HALF_EVEN at final serialization only; CLOSED candles only; VWAP UTC-day reset; no provisional indicator outputs; no destructive history pruning or guessed backfill.
- Unit 13 confirms the eleven previously approved periods: 1m, 5m, 15m, 30m, 1h, 4h, 6h, 12h, 1d, 1w, 1M. 10m is derived from exactly two consecutive CLOSED 5m parents on UTC-aligned ten-minute boundaries. Missing/invalid parents create no derived candle and retain a gap marker.
- Calendar alignment: 1d at 00:00 UTC, 1w Monday 00:00 UTC (ISO week), and 1M on the first calendar day at 00:00 UTC. A one-year view is a history/display range, not a candle interval.
- Per-venue native availability, exact source volume semantics, and historical retention limits remain evidence/capability constraints; unknowns remain UNTESTED/ADAPTER_REQUIRED. No unsupported LIVE/SUPPORTED/CONTINUOUS claim.
- No runtime code, schema, migration, connector, paid service, or dependency is authorized by this specification-only change. Implementation remains gated by Unit 13 candle validation, golden vectors, negative tests, migration review if needed, and exact-SHA CI.


## 2026-12-30 — B02 indicator formula contract refinement

- Added deterministic version-1 formula semantics and output units for all 19 approved initial indicators in `docs/units/10-indicators.md`.
- Defined seeding/smoothing conventions, stochastic smoothing, population standard deviation for Bollinger Bands, UTC-day VWAP reset, Ichimoku display-only forward shift, OBV calculation-window origin, and explicit zero-denominator/flat-range statuses.
- These definitions are specification-only. No implementation, runtime behavior, schema, or production capability has changed.
- Formula golden vectors and edge-case tests remain mandatory before Unit 10 acceptance.


## 2026-12-30 — B02 specification PR governance check

- PR #84 was moved from draft to ready-for-review after review of its four documentation changes and confirmation that the scope remains specification-only.
- A0a Governance Gate run 52628335032 completed SUCCESS on exact specification head e2679c1fa66cf86da33de2247c5fd733526ac89e.
- Exact-main retrospective regression in that run: 690 passed, 27 skipped (optional live-market checks), 1 warning. D6 guard passed; protected migrations 001–004 and dependency manifests were unchanged.
- This evidence applies only to the specification PR/head, not the B02 runtime implementation. PR #84 remains unmerged and pending independent review; Units 10 and 13 remain PENDING / NOT ACCEPTED.


## 2026-12-30 — B02 runtime implementation reconciliation (PR #87)

- Candidate scope: new provider-neutral analytics domain modules and deterministic tests; no existing application paths, migrations or dependency manifests changed.
- Unit 13 covers canonical timeframe IDs, UTC fixed/calendar alignment, strict candle validation, open/closed eligibility, 10m derivation from two consecutive CLOSED native 5m parents, gap preservation, lineage and compatible-volume semantics.
- Unit 10 covers the 19 approved indicators using Decimal arithmetic, closed candles, per-market/timeframe isolation, gap-separated windows, explicit non-value states, formula versioning, output units, display-shift metadata and per-input provenance.
- Tests include independent static nominal golden vectors for all 19 indicators, flat/zero-volume semantics, gap/provenance serialization, timestamp-string normalization, Ichimoku display-only displacement, and candle close-boundary/derived-parent rules.
- Prior full deterministic CI evidence (745 passed, 27 skipped, 1 warning) was on older head `bab9953c327b3f4a1f49f82552d8b52a77aed925`. No workflow runs/check-runs were found on pre-rebase head `91b56622b63215b3157fe778d76b8f781a941cf6`; prior evidence does not cover later additions.
- Rebased candidate requires fresh exact-head CI and review. No migrations, persistence writers, collectors, API, UI, paid services or new dependencies are added in this slice.
- Units 10/13 remain PENDING / NOT ACCEPTED. No LIVE/SUPPORTED/CONTINUOUS or venue/timeframe support claim is made.


## 2026-12-30 — Exact-head B02 CI evidence (PR #87)

- Verified current exact head `27ba3ca086c775b122fc7810d811e665b08560d4` against base `333b2f38283d0bbccfa892dcca8bd7424a972299`.
- A0a run 52698345978 SUCCESS: exact-head deterministic regression 798 passed, 27 skipped, 1 warning; retrospective main baseline 691 passed, 27 skipped, 1 warning; D6 and governance validation passed.
- A0b run 52698345923 SUCCESS: 798 passed, 27 skipped, 1 warning.
- A0c run 52698345934 SUCCESS: 798 passed, 27 skipped, 1 warning.
- Unit 04 run 52698345931 SUCCESS. Point-in-time connectivity checks succeeded as a probe job, but Binance StreamEngine ticker first-message timed out; this is not continuous availability evidence.
- Exact-head artifacts: A0a regression 18218644935; A0a baseline 18218164505; A0b 18219461156; A0c 18218484501; Unit04 18219156356; connectivity 18218554670.
- 27 optional live-market tests remain skipped/UNVERIFIED. The single warning remains visible. CI success does not replace formula review or independent unit acceptance.
- Unit 10 and Unit 13 remain PENDING / NOT ACCEPTED. PR #87 remains open and unmerged pending independent technical review and per-unit acceptance record completion.


## 2026-12-30 — Final-head CI reconciliation (5fc853e40c946925f922ef79c900e827f560216f)

- All four required B02/global workflows completed SUCCESS on this exact final PR head (verified from workflow-run metadata and completed job steps):
  - A0a Governance Gate: run 52768618597 — SUCCESS. Exact-head full regression: 798 passed, 27 skipped, 1 warning; retrospective exact-main baseline: 691 passed, 27 skipped, 1 warning. D6 and governance validation steps passed.
  - A0b HTTP Status Policy: run 52768618600 — SUCCESS; exact-head full regression 798 passed, 27 skipped, 1 warning.
  - A0c Source Provenance Gate: run 52768618620 — SUCCESS; exact-head full regression 798 passed, 27 skipped, 1 warning.
  - Unit 04 Connector Tests: run 52768618598 — SUCCESS; complete backend test suite and point-in-time public connectivity probes completed.
- A0a artifacts: regression report 18248112893; retrospective main baseline report 18249120556. Both artifacts were present and unexpired at verification.
- The 27 optional live-market tests remain SKIPPED / UNVERIFIED. The point-in-time connectivity job does not prove continuous availability; prior probe evidence recorded a Binance StreamEngine first-ticker timeout. No LIVE/SUPPORTED/CONTINUOUS claim is made.
- Warnings remain visible (Python deprecation warning and GitHub Actions Node.js 20 deprecation notices); no test failure was reported.
- This final-head CI evidence supersedes the earlier statement that no workflow runs existed on the documentation head. It does not supersede the outstanding review and owner-acceptance gates. Unit 10 and Unit 13 remain **NOT ACCEPTED / NO-GO**.


## 2026-12-30 — VWAP fail-closed refinement and latest-head CI (b0234e6b92a667b140eec0f6e08875189f96035a)

- Added a fail-closed Unit 10 VWAP session rule: a segment must begin at 00:00 UTC to produce canonical daily VWAP; a mid-session start or post-gap restart remains UNVERIFIED until the next UTC-day reset; 1w and 1M inputs are UNVERIFIED because they cannot resolve daily intraday boundaries.
- Added regression tests for mid-session input and 1w/1M timeframe inputs, and updated the Unit 10 specification. This addresses the previously recorded session-completeness review finding; it does not claim independent formula validation.
- Latest-head workflows observed on this exact code head:
  - A0b HTTP Status Policy run 52769682391 — SUCCESS; full deterministic backend regression **801 passed, 27 skipped, 1 warning**. Artifact 18248763166.
  - A0c Source Provenance Gate run 52769682447 — SUCCESS; full deterministic backend regression **801 passed, 27 skipped, 1 warning**. Artifact 18248447704.
  - Unit 04 Connector Tests run 52769682528 — SUCCESS; backend test and live-connectivity jobs completed. Backend test artifact 18249360766; point-in-time connectivity evidence artifact 18247334698. Probe success is not continuity evidence.
  - A0a Governance Gate run 52769682459 remained PENDING with no jobs reported at the time of this record. It is not counted as passed; recheck before merge/acceptance.
- The 27 optional live-market tests remain SKIPPED / UNVERIFIED. Warnings remain visible, including pytest/Starlette deprecations and GitHub Actions Node.js 20 deprecation notices.
- The owner plans to arrange a third-party review after receiving this status report. No third-party review has yet been received or recorded. The earlier maintainer self-review is explicitly NOT INDEPENDENT.
- Unit 10 and Unit 13 remain **NOT ACCEPTED / NO-GO**. PR #87 remains open and unmerged. Do not merge until A0a is green, latest-head checks are reconciled, the third-party reviewer findings are recorded (or the explicitly documented owner-waiver path is invoked), and per-unit acceptance is completed.


## 2026-12-30 — A0a final status correction

- A0a Governance Gate run 52769682459 ultimately completed with conclusion **CANCELLED**, not SUCCESS. It has no job results available. A retry request through the available GitHub action was rejected with HTTP 403 ("This workflow run cannot be retried").
- Therefore the latest code head `b0234e6b92a667b140eec0f6e08875189f96035a` has A0b, A0c and Unit 04 SUCCESS, but A0a is CANCELLED / UNVERIFIED. Do not report all four gates green.
- This cancellation does not indicate a test failure, but it is an unresolved governance gate. Obtain a fresh A0a run on a suitable subsequent code/PR event or authorized workflow dispatch before merge/acceptance. No no-op code change was introduced just to force a run.
- Latest PR branch head remains documentation-only descendant `df7745478d5acafaf36402e7d5d6d8f4030b9bd1`; the tested code and VWAP fix remain unchanged.
- Units 10 and 13 remain **NOT ACCEPTED / NO-GO** pending A0a, independent third-party review, any required fixes, and owner acceptance.


## 2026-12-30 — B02 synchronization and review follow-up (PR #87)

- Reconciled against main `333b2f38283d0bbccfa892dcca8bd7424a972299` and PR #87 head `680c3e67788fa4728d62b28d0a41aee7036f046c`.
- Exact-head shared gate results: A0a `52770254537` SUCCESS; A0b `52770254439` SUCCESS; A0c `52770254438` SUCCESS; Unit 04 `52770254521` SUCCESS. These do not replace per-unit B02 tests.
- Added `.github/workflows/b02-analytics.yml` with separate Unit 10 and Unit 13 pytest jobs and HTML artifacts. Exact-head results remain pending until the new workflow runs.
- Review finding: `calculate_indicator()` currently records the full segment prefix as provenance for every formula. Bounded-window formulas need exact dependency lineage; recursive formulas must retain only the true recursive dependency history. Tests must verify input IDs/counts. CMF zero-range policy also needs an explicit spec decision and golden test.
- Unit 10 and Unit 13 remain PENDING / NOT ACCEPTED. PR #87 remains unmerged. No live capability is inferred from these tests or point-in-time probes.
- This entry is append-only; prior historical CI statements remain preserved and are superseded only where this dated reconciliation explicitly says so.


## 2026-12-30 — B02 exact-head test and regression evidence

- Tested PR #87 head: `ff379095910a175cad1c5a01e1bd9eee539df697`.
- Dedicated B02 workflow run `52773266575`: SUCCESS — Unit 10 80 passed (artifact `18249233533`); Unit 13 30 passed (artifact `18250251561`).
- A0a run `52773266657`: SUCCESS; exact-main retrospective regression 691 passed / 27 skipped / 1 warning; PR full regression 801 passed / 27 skipped / 1 warning.
- A0b run `52773266671`: SUCCESS. A0c run `52773266584`: SUCCESS. Unit 04 run `52773266606`: SUCCESS (unit04 and point-in-time live-connectivity jobs passed; connectivity is not continuous availability evidence).
- All five required workflow families, including the new B02 unit suites, passed on this exact head. The 27 optional-live tests remain SKIPPED / UNVERIFIED.
- CI success does not resolve the code-review finding: bounded-window indicator outputs currently retain full-prefix lineage. CMF zero-range semantics also need an explicit contract decision and golden test. Units 10/13 remain PENDING / NOT ACCEPTED; PR #87 remains unmerged.


## 2026-12-30 — Unit 10 dependency-lineage and CMF correction

- Fixed `calculate_indicator()` provenance: bounded windows now record exact contributing candles; ROC records only the prior comparison and current candle; MFI includes the prior candle needed for first-window flow direction; VWAP records the current UTC-day session; recursive/cumulative indicators retain segment history. Output `interval_start` now corresponds to the first dependency.
- CMF policy: a single zero-range candle contributes zero money-flow volume without invalidating the rest of the window; wholly zero-range or zero-total-volume windows return NO_VARIATION. Spec and tests updated.
- Added tests for rolling/recursive lineage, ROC pair, stochastic smoothing window, MFI, Ichimoku, VWAP day reset, and mixed zero-range CMF.
- Exact tested head `c44e9b6f0b258bf3036e21fe304a7dc52560f5ce`: B02 run `52774931086` SUCCESS (Unit 10 93 passed; Unit 13 30 passed). A0a `52774931036`, A0b `52774931026`, A0c `52774931059`, Unit 04 `52774931028` all SUCCESS.
- A0a: exact-main 691 passed / 27 skipped / 1 warning; PR 814 passed / 27 skipped / 1 warning. Optional live tests remain UNVERIFIED.
- Maintainer review is explicitly NOT INDEPENDENT. Units 10/13 remain PENDING / NOT ACCEPTED; exact-head revalidation is required after this append-only record update, and owner acceptance remains separate.


## 2026-12-30 — B02 final documentation-head CI reconciliation

- Final PR #87 head `be0bb5fb620ebc3c4c77d3bb309fa5dbfa228280` completed all five required workflow families SUCCESS: B02 `52775693116`, A0a `52775693084`, A0b `52775693085`, A0c `52775693137`, Unit 04 `52775693076`.
- B02 tests: Unit 10 93 passed; Unit 13 30 passed. A0a exact-main regression: 691 passed / 27 skipped / 1 warning; PR regression: 814 passed / 27 skipped / 1 warning.
- The 27 optional-live tests remain UNVERIFIED. These results do not prove live-market continuity or venue coverage.
- Unit 10/13 remain PENDING / NOT ACCEPTED pending explicit project-owner acceptance. This record does not authorize merge.


## 2026-12-30 — Exact current-head B02 verification (64c22a834523821fa9dbee3babfb6f88843836a3)

- Rechecked PR #87 current head against main: `64c22a834523821fa9dbee3babfb6f88843836a3`; base `333b2f38283d0bbccfa892dcca8bd7424a972299`. This is a documentation/evidence descendant of the corrected implementation; no runtime code change is introduced by this entry.
- Dedicated B02 Analytics Tests run `52776478692`: SUCCESS. Both Unit 10 indicator-engine and Unit 13 timeframe-engine jobs completed successfully; HTML artifacts `18251037917` and `18251598246` are present and unexpired.
- A0a Governance Gate run `52776478734`: SUCCESS; governance validation, D6 checks, exact-main retrospective regression, full deterministic PR regression and integrity steps completed successfully. Artifacts: `18251803071` (main baseline), `18251643631` (PR regression).
- A0b HTTP Status Policy run `52776478706`: SUCCESS. A0c Source Provenance Gate run `52776478741`: SUCCESS. Unit 04 Connector Tests run `52776478698`: SUCCESS, including backend suite and point-in-time public connectivity probes.
- Prior exact-code-head B02 result on `c44e9b6f0b258bf3036e21fe304a7dc52560f5ce` was Unit 10 93 passed / Unit 13 30 passed; current-head dedicated jobs reran successfully on this documentation head. Do not use this to claim optional-live coverage: 27 optional-live tests remain SKIPPED / UNVERIFIED and point-in-time probes do not establish continuity.
- Technical review findings on bounded-window provenance and CMF zero-range semantics have been addressed in code/spec/tests as recorded above. Maintainer review remains NOT INDEPENDENT; no human/third-party approval is represented.
- Unit 10 and Unit 13 remain **PENDING OWNER ACCEPTANCE / NOT ACCEPTED**. CI is green on this exact head but is not itself acceptance. PR #87 remains unmerged; no LIVE/SUPPORTED/CONTINUOUS or native 10m venue capability is claimed.


## 2026-12-30 — Expanded lineage regression and exact-head CI (PR #87)

- Exact tested PR head: 4d8225d14d9b7f0a599c9432fe56013dcede534e; base main: 333b2f38283d0bbccfa892dcca8bd7424a972299.
- Added bounded-window lineage assertions at two output positions for SMA, CCI, Williams %R, Bollinger, CMF, Volume SMA, Stochastic, Ichimoku and MFI. Each test checks exact first/last candle IDs, input_count, provenance IDs and interval boundaries.
- Added recursive/cumulative lineage assertions at two output positions for EMA, MACD, ADX, RSI, Stoch RSI, ATR, Keltner and OBV. Each test checks full contiguous-segment lineage, count and interval boundaries.
- Dedicated B02 Analytics Tests run 52779358713: SUCCESS; Unit 10 indicator-engine and Unit 13 timeframe-engine jobs both completed SUCCESS. Artifacts: Unit 10 18252158385; Unit 13 18251459562.
- A0a Governance Gate run 52779358780: SUCCESS. A0b HTTP Status Policy run 52779358708: SUCCESS. A0c Source Provenance Gate run 52779358735: SUCCESS. Unit 04 Connector Tests run 52779358691: SUCCESS, including backend suite and point-in-time connectivity probes.
- The CI evidence confirms the deterministic tests execute successfully on this exact head. Optional-live checks remain UNVERIFIED; point-in-time probes do not establish continuous availability. No LIVE/SUPPORTED/CONTINUOUS or native 10m venue capability is claimed.
- Review route: maintainer technical self-review is explicitly NOT INDEPENDENT under the owner-authorized review-route amendment. No human or external reviewer approval is represented.
- Unit 10 and Unit 13 remain **PENDING OWNER ACCEPTANCE / NOT ACCEPTED**. PR #87 remains unmerged. CI success does not constitute owner acceptance.


## 2026-12-30 — Final exact documentation-head CI confirmation (PR #87)

- Final documentation head: 7f8d0527a52d598a3ac9a865fbe53c601cfe1027. The implementation and expanded lineage tests are unchanged from tested code head 4d8225d14d9b7f0a599c9432fe56013dcede534e.
- B02 Analytics Tests run 52780023452: SUCCESS; Unit 10 and Unit 13 jobs both SUCCESS. Artifacts are recorded in the workflow run.
- A0a Governance Gate run 52780023533: SUCCESS; full deterministic regression, retrospective baseline, governance/D6 and integrity steps completed.
- A0b HTTP Status Policy run 52780023599: SUCCESS. A0c Source Provenance Gate run 52780023597: SUCCESS. Unit 04 Connector Tests run 52780023507: SUCCESS, including backend test and point-in-time connectivity jobs.
- These five workflow families passed on the exact final documentation head. Optional-live checks remain UNVERIFIED; point-in-time connectivity is not continuous availability evidence.
- Unit 10 and Unit 13 remain **PENDING OWNER ACCEPTANCE / NOT ACCEPTED**. Maintainer review is NOT INDEPENDENT. PR #87 remains open and unmerged; no LIVE/SUPPORTED/CONTINUOUS or native 10m venue capability is claimed.


## 2026-12-30 — Ichimoku per-value display shifts and exact-head CI (PR #87)

- Exact current PR head: 42f8cd3f7603eb5df1d5903a3b51008d09dc6723; base main: 333b2f38283d0bbccfa892dcca8bd7424a972299.
- Ichimoku metadata now distinguishes Tenkan/Kijun at display shift 0 from Span A/Span B at +26. The output serializes per-value display shifts; the legacy indicator-level shift remains informational. The Unit 10 specification and regression assertion match this contract.
- B02 Analytics Tests run 52781313471: SUCCESS; Unit 10 and Unit 13 jobs completed successfully. Artifacts: Unit 10 18253169333; Unit 13 18253407280.
- A0a Governance Gate run 52781313579: SUCCESS. A0b HTTP Status Policy run 52781313751: SUCCESS. A0c Source Provenance Gate run 52781313595: SUCCESS. Unit 04 Connector Tests run 52781313692: SUCCESS.
- All five required workflow families completed SUCCESS on this exact head. Optional-live checks remain UNVERIFIED; point-in-time probes do not establish continuity.
- The provenance-lineage correction, CMF zero-range policy, multi-position bounded/recursive lineage tests and Ichimoku per-value display-shift contract are now covered by the implementation/specification/test set.
- Review route remains maintainer self-review, explicitly NOT INDEPENDENT. Unit 10 and Unit 13 remain **PENDING OWNER ACCEPTANCE / NOT ACCEPTED**; PR #87 remains unmerged. No LIVE/SUPPORTED/CONTINUOUS or native 10m venue capability is claimed.


## 2026-12-30 — B02 exact-head implementation verification (PR #87)

- Exact branch head: `42f8cd3f7603eb5df1d5903a3b51008d09dc6723`; PR #87 remains OPEN / UNMERGED.
- Unit 10 focused suite: 127 passed. Unit 13 focused suite: 30 passed. B02 run: `52781313471`.
- A0a `52781313579`, A0b `52781313751`, A0c `52781313595`, Unit 04 `52781313692`: all SUCCESS on exact head.
- A0a full regression: 848 passed / 27 skipped / 1 warning; D6 PASS. A0b/A0c full regression: 848 passed / 27 skipped / 1 warning.
- 27 optional-live checks remain SKIPPED / UNVERIFIED; point-in-time connectivity does not prove continuity. No LIVE/SUPPORTED/CONTINUOUS or native 10m claim.
- Ichimoku per-value display offsets were clarified and regression-tested (Tenkan/Kijun 0; Span A/B +26).
- Maintainer review is NOT INDEPENDENT. Units 10/13 are implemented within domain scope but remain PENDING OWNER ACCEPTANCE. No merge was performed.


## 2026-12-30 — B02 documentation-head gate in progress

- Latest documentation head at this entry: `044612be866fecd19fb50f57d804ec2d0e330145`.
- On this exact head B02 Analytics `52782167585`, A0b `52782167773`, A0c `52782167659`, and Unit 04 `52782167667` completed SUCCESS.
- A0a Governance `52782167652` is still IN PROGRESS; therefore exact-head five-gate verification is not yet complete.
- Previous code-head test evidence remains: Unit 10 127 passed and Unit 13 30 passed on `42f8cd3f7603eb5df1d5903a3b51008d09dc6723`. Later commits in this branch are documentation-only.
- Units 10/13 remain implemented within domain scope, but NOT ACCEPTED pending exact-head A0a completion and explicit owner acceptance. PR #87 remains unmerged.


## 2026-12-30 — Final B02 exact-head reconciliation after Ichimoku metadata fix

- Exact current PR #87 head: 450011f6f2d61942d1747de35189a75ebdd91f9c; base main: 333b2f38283d0bbccfa892dcca8bd7424a972299. Commits after the tested code head are documentation-only.
- Dedicated B02 run 52782705931: SUCCESS; Unit 10 127 passed and Unit 13 30 passed on code head 42f8cd3f7603eb5df1d5903a3b51008d09dc6723.
- Exact current documentation-head shared workflows: A0a 52782705927 SUCCESS; A0b 52782705989 SUCCESS; A0c 52782705958 SUCCESS; Unit 04 52782705831 SUCCESS.
- A0a/A0b/A0c deterministic regression: 848 passed / 27 skipped / 1 warning. D6 governance checks passed. The 27 optional-live tests remain UNVERIFIED.
- Ichimoku per-value shifts are explicit and tested: Tenkan/Kijun 0; Span A/Span B +26. Bounded and recursive indicator provenance tests cover multiple output positions.
- Unit 10 and Unit 13 are IMPLEMENTED within the provider-neutral domain-only scope, but remain **PENDING OWNER ACCEPTANCE / NOT ACCEPTED**. Maintainer review remains NOT INDEPENDENT. PR #87 remains open and unmerged; no LIVE/SUPPORTED/CONTINUOUS or native 10m venue capability is claimed.


## 2026-12-30 — Final documentation-head CI verification after B02 reconciliation

- Exact PR #87 documentation head: 10f76627519986447e2df7356db7cd1ee3c737e7; implementation code unchanged from tested code head 42f8cd3f7603eb5df1d5903a3b51008d09dc6723.
- B02 Analytics Tests run 52783681942: SUCCESS; Unit 10 and Unit 13 focused jobs completed successfully. The latest recorded focused counts remain Unit 10 127 passed and Unit 13 30 passed from the identical code head.
- A0a Governance Gate run 52783681912: SUCCESS. A0b HTTP Status Policy run 52783682089: SUCCESS. A0c Source Provenance Gate run 52783682219: SUCCESS. Unit 04 Connector Tests run 52783681926: SUCCESS.
- All five required workflow families passed on this exact documentation head. Optional-live tests remain UNVERIFIED; no continuity claim is made.
- Unit 10 and Unit 13 remain **PENDING OWNER ACCEPTANCE / NOT ACCEPTED**. Maintainer review remains NOT INDEPENDENT. PR #87 remains open and unmerged; no LIVE/SUPPORTED/CONTINUOUS or native 10m venue capability is claimed.


## 2026-12-30 — B02 exact-head evidence refresh (PR #87)

- Exact PR documentation head: `215f41e868ebfabb3f4bdfade3a8e8f5ec0df477`; PR #87 OPEN / UNMERGED.
- Exact-head required workflow runs all SUCCESS: B02 `52784421423`; A0a `52784421431`; A0b `52784421407`; A0c `52784421441`; Unit 04 `52784421435`.
- Focused code suites on implementation head `42f8cd3f7603eb5df1d5903a3b51008d09dc6723`: Unit 10 127 passed; Unit 13 30 passed. Subsequent commits through `215f41e` changed documentation/evidence only.
- All available PR reviews are maintainer comments, NOT INDEPENDENT / NOT APPROVAL; no unresolved review threads were returned.
- Optional-live tests remain 27 SKIPPED / UNVERIFIED. Point-in-time connectivity does not prove continuity.
- Units 10/13 remain NOT ACCEPTED pending explicit owner decision. No merge performed.

## 2026-12-30 — Exact-head CI result (PR #87)

- Tested documentation head: `82b6c2a4c81ceac4c9e588f5a785f96c0c51bf37`.
- All five required workflow families completed SUCCESS: B02 `52795493622`, A0a `52795493579`, A0b `52795493728`, A0c `52795493615`, Unit 04 `52795493717`.
- Unit 10 focused: 127 passed (artifact `18257879137`); Unit 13 focused: 30 passed (artifact `18259606519`).
- Full PR regression: 848 passed / 27 skipped / 1 warning. A0a baseline: 691 passed / 27 skipped / 1 warning; D6 PASS.
- Reports: A0a baseline `18260100526`; A0a PR regression `18258683126`; A0b regression `18257974172`; A0c regression `18259277556`; Unit 04 backend `18258449407`.
- Optional-live checks remain 27 SKIPPED / UNVERIFIED. Unit 04 connectivity job is a point-in-time probe only.
- Maintainer comments remain NOT INDEPENDENT / NOT APPROVAL; no unresolved review threads were returned.
- This evidence is technical CI evidence only. Units 10 and 13 remain **PENDING EXPLICIT OWNER ACCEPTANCE — NOT ACCEPTED**; PR #87 remains OPEN / UNMERGED.


## 2026-12-30 — B02 exact-head evidence reconciliation (PR #87)

- PR #87 exact head: `4949ae1e3485cf1e25915d6f5701830e1784cb04`.
- B02 Analytics `52796162069`: SUCCESS — Unit 10 127 passed; Unit 13 30 passed.
- A0a `52796162084`: SUCCESS — baseline 691 passed / 27 skipped / 1 warning; PR regression 848 passed / 27 skipped / 1 warning; D6 PASS.
- A0b `52796162092`, A0c `52796162240`, Unit 04 `52796162033`: SUCCESS.
- 27 optional-live tests remain SKIPPED / UNVERIFIED. Unit 04 connectivity is point-in-time only.
- Maintainer review is NOT INDEPENDENT / NOT APPROVAL. Units 10/13 remain NOT ACCEPTED pending explicit owner decision. No live/continuous/native-10m capability claim.
- This append-only entry supersedes the older #87 exact-head evidence entries for the listed current run IDs only; prior entries are retained.


## 2026-12-30 — Explicit owner acceptance: Units 10 and 13 (limited scope)

- Owner decision: ACCEPTED — LIMITED PROVIDER-NEUTRAL DETERMINISTIC SCOPE for Units 10 and 13, explicitly given in the project conversation on 2026-12-30.
- PR #87 pre-acceptance tested head: `d73a3102e027ae46bc9c99ca95639be27859e7fd`; B02 run `52798818629`: Unit 10 127 passed; Unit 13 30 passed.
- A0a `52798818642`: SUCCESS; baseline 691 passed / 27 skipped / 1 warning; PR regression 848 passed / 27 skipped / 1 warning; D6 PASS.
- A0b `52798818689` and A0c `52798818644`: SUCCESS; deterministic regression 850 passed / 27 skipped / 1 warning. Unit 04 `52798818655`: SUCCESS; connectivity is point-in-time only.
- 27 optional-live tests remain SKIPPED / UNVERIFIED and are outside accepted scope.
- Scope: deterministic, provider-neutral, read-only engines only. No UI/API integration, provider binding, live candle feed, venue support, LIVE/SUPPORTED/CONTINUOUS status, forecast, probability, or trading recommendation. 10m remains derived from eligible 5m parents.
- No schema migration is introduced; migration 009 reserved by B03 is untouched.
- Maintainer reviews remain NOT INDEPENDENT / NOT APPROVAL. Owner accepts this limited scope despite absence of independent third-party review.
- Merge remains gated on fresh exact-head required workflows after these record changes. Owner acceptance does not waive CI.


## 2026-12-30 — PR #87 merge and exact-main Units 01–06 revalidation

- PR #87 owner limited-scope acceptance was recorded before merge. All five exact-head workflow families on final acceptance-record head `7b40a977b3d766495095ccb99682f734538ee61c` succeeded: B02 `52802836873`, A0a `52802838026`, A0b `52802836890`, A0c `52802836889`, Unit 04 `52802836920`.
- PR #87 squash merge commit: `8003d75e0ab38edfe6c624e0f8ab082d6ca2f177`; this is the new exact main head used for the revalidation below.
- A0a run `52804671092` on PR #105 explicitly checked out exact main `8003d75e0ab38edfe6c624e0f8ab082d6ca2f177` into a detached worktree. Exact-main baseline: **850 passed / 27 skipped / 1 warning**, D6 PASS; artifact `18264415298`.
- PR #105 candidate head `c12e6ac5192be89026fb09dd9670b3013751bf65`: A0a `52804671092`, A0b `52804671114`, A0c `52804671166`, Unit 04 `52804671161`, Unit 06 `52804671111`, B01 Acceptance Evidence `52804671091` all SUCCESS. Candidate full regression: 861 passed / 27 skipped / 1 warning. Unit 06 component 140 passed; integration 27 skipped; package 140 passed / 27 skipped; optional-live skipped. B01 selected suites: Unit 07 167 passed, Unit 08 157 passed.
- The PR-candidate results are supplementary and are not mislabeled as exact-main runs. Only the A0a detached-worktree baseline is exact-main evidence.
- Units 01–06 are revalidated in regression only / partial scope as detailed in `docs/units/00-REVALIDATION-RECORD.md`; none is newly owner-accepted. The 27 optional-live checks remain SKIPPED / UNVERIFIED; point-in-time probes do not establish continuity.


## 2026-12-30 — B03 Units 15–17 initial implementation foundation

- Branch: `feat/b03-news-macro-events`; based on `main` (no direct dependency on unmerged B02 PR #87).
- Additive SQLite migration `009_b03_intelligence.sql` introduces `news_sources`, `news_intelligence_items`, `news_item_revisions`, `event_intelligence`, and `event_intelligence_revisions`; historical migrations 001–008 are unchanged.
- Unit 15 domain foundation: deterministic source-scoped IDs, safe HTTP(S) URL canonicalization, aware UTC timestamp normalization, content hashing and duplicate-candidate identity. No provider adapter, scheduler, automatic merge, or truth assertion.
- Unit 16 domain foundation: point-in-time vintage selector over existing Unit 06 `macro_data`; requires source and receive timestamps at/before `as_of`; vintage-less series remain explicitly `UNVERIFIED_NO_VINTAGE`.
- Unit 17 domain foundation: independent source-family corroboration, primary-source evidence grade, constrained state transitions, and separation of facts from impact hypotheses. Uncalibrated numeric impact/probability is rejected.
- Added deterministic tests in `backend/tests/test_unit_15_17.py`; schema registry/count updated additively from 67 to 74 tables; append-only revisions retain news corrections, event changes and macro release reschedules.
- CI/test execution is pending; no test pass is claimed at this entry. Units 15–17 remain NOT ACCEPTED. No LIVE/CONTINUOUS claims or paid sources.


## 2026-12-30 — B03 acceptance dockets created

- Added separate pending acceptance records for Units 15, 16 and 17.
- All three remain NOT ACCEPTED. Unit 15 provider collection/terms/entity resolution remain outstanding; Unit 16 release-calendar and series-unit integration remain outstanding; Unit 17 source ingestion/entity resolution remain outstanding.
- No acceptance is inferred from the presence of domain code or schema. Full tests and exact-head CI are still required.


## 2026-12-30 — B03 parser and release-calendar increment

- Unit 15 now parses bounded RSS/Atom XML payloads (rejecting DTD/entity declarations and oversized payloads) and normalizes GDELT article payloads. Parsing is deterministic and makes no network requests.
- Unit 16 now validates explicit series unit/frequency/geography/seasonal-adjustment metadata and normalizes scheduled/actual release timestamps using named time zones. Release changes are recorded in append-only revisions.
- Unit 17 event persistence retains each evidence-state revision and rejects forbidden state regressions.
- CI exposed a legacy Unit 06 test hardcoding the pre-B03 table count 67. Updated that inventory assertion to 74 and explicitly assert the seven B03 tables; this is a test expectation update for additive schema growth, not a relaxation.
- Current exact-head CI must be rerun after these changes; previous failed runs are not considered current evidence.


## 2026-12-30 — B03 source governance and idempotency hardening

- Unit 15 RSS/Atom fetcher now reads only enabled, registered source URLs; it rejects redirects pending source review, unknown content types, oversized/empty payloads and classifies 403/429/451/timeout distinctly. Feed summaries are not stored unless explicitly permitted by caller policy.
- News correction detection now includes canonical URL and metadata changes, not only title/summary hash changes.
- Publisher source-family and primary-source tier are registered metadata. Unit 17 persistence resolves each evidence source against this registry and recomputes corroboration; unregistered or same-family reports cannot upgrade event state.
- Event evidence-state mismatch is rejected. DISPUTED/RETRACTED/RESOLVED require a reason, transitions are checked, and revision snapshots retain the resolved source evidence.
- News, macro-release and event duplicate deliveries are idempotent; corrections/state changes append revisions.
- Final CI is pending on the latest code head; no passing result is claimed until exact-head workflows complete.


## 2026-12-30 — B03 feed destination hardening

- RSS/Atom source URLs reject localhost, local/internal hostnames and non-global IP literals; redirects are not followed. Publisher terms URLs are canonicalized and source display names are mandatory.
- These controls complement the enabled-source registry. They do not replace controlled DNS/network egress policy for hostname resolution.


## 2026-12-30 — B03 migration-sequence regression repair

- Exact-head CI found seven expected failures in legacy tests that asserted migration history ended at version 8. The new migration 009 was correctly applied; the tests had stale version lists.
- Updated migration-version expectations in `test_unit_02.py`, `test_b01_migration_upgrade.py`, `test_b01_writer.py`, and `test_b01_contracts.py` to include version 9 while preserving all prior migration assertions and table/primary-key checks.
- No production migration or legacy table was changed to suppress these failures. Exact-head CI must rerun and demonstrate the repaired suite.


## 2026-12-30 — B03 exact-head verification (PR #97)

- Exact verified code head: `683e3be0639bd25db9f4be61b4c691ae3e46fe54`.
- A0a Governance Gate run `52788153173`: SUCCESS; full governance regression **691 passed / 27 skipped / 1 warning**; **D6 PASS**.
- A0b HTTP Status Policy run `52788153012`: SUCCESS; deterministic regression **725 passed / 27 skipped / 1 warning**.
- A0c Source Provenance Gate run `52788153144`: SUCCESS; deterministic regression **725 passed / 27 skipped / 1 warning**.
- Unit 04 Connector Tests run `52788153081`: SUCCESS; unit04 and point-in-time connectivity jobs passed. This is not continuity evidence.
- Unit 06 Market Vision run `52788153026`: component, frontend, integration, package and full-regression jobs SUCCESS; full regression **725 passed / 27 skipped / 1 warning**. Optional-live checks remained SKIPPED / UNVERIFIED.
- B01 Acceptance Evidence run `52788153275`: SUCCESS.
- The seven B03 schema tables are included in the 74-table inventory; the legacy migration-sequence assertions were updated to include migration 009.
- No skipped live tests are represented as passing; no LIVE/continuous feed claim follows from point-in-time probes.
- Units 15, 16 and 17 remain **NOT ACCEPTED**. Provider scheduling/GDELT network ingestion, publisher terms review, entity relevance, complete macro catalog/calendar ingestion, and product integration remain outstanding. PR #97 remains draft/open/unmerged.


## 2026-12-30 — PR #97 B03 exact-head evidence reconciliation

- PR #97 exact head verified: `7b0089b08d36531792d0b616c2ac09621f612ba9`.
- A0a `52788970694`, A0b `52788970734`, A0c `52788970692`, Unit 04 `52788970857`, Unit 06 `52788970935`, and B01 Acceptance Evidence `52788970666`: SUCCESS.
- Unit 06 component 140 passed; integration 140 passed / 27 skipped; package 140 passed / 27 skipped; full regression 725 passed / 27 skipped. Optional live checks remain SKIPPED / UNVERIFIED.
- The B03 test file has 31 test functions and is covered by full regression, but the workflow did not publish an isolated B03 execution count. Do not attribute the Unit 06 component count to B03.
- Units 15–17 remain NOT ACCEPTED; provider/source-term/entity-coverage and product integration gates remain open. This is aggregate verification evidence, not acceptance or live-coverage evidence.
- Append-only correction: this exact-head record supersedes the older PR #97 verification head `683e3be0639bd25db9f4be61b4c691ae3e46fe54` for the listed CI run IDs only.


## 2026-12-30 — Latest-main revalidation refresh after PR #105 merge

- Exact main head: `faf4dc654b55fd21ad0287b20086d41e5d65540a` (includes merged B02 #87 and B01 #105).
- A0a Governance Gate run `52806643285` on PR #97 explicitly checked out exact main `faf4dc654b55fd21ad0287b20086d41e5d65540a` into a detached worktree. Exact-main baseline: **861 passed / 27 skipped / 1 warning**; D6 PASS. Artifacts: main baseline `18264143400`, PR regression `18263163818`.
- PR #97 candidate head `6023dc6404a44f613a989ade033201fb33670784`: A0a `52806643285`, A0b `52806643233`, A0c `52806643314`, Unit 04 `52806643303`, Unit 06 `52806643331`, B01 Acceptance Evidence `52806643242` all SUCCESS. Candidate full regression: **895 passed / 27 skipped / 1 warning**. Unit 06 component 140 passed; integration 27 skipped; package 140 passed / 27 skipped; optional-live skipped. Unit 07 selected suite 167 passed; Unit 08 selected suite 157 passed.
- The 27 optional-live checks remain SKIPPED / UNVERIFIED. Point-in-time connectivity is not continuity evidence.
- Units 01–06 are revalidated in regression only / partial scope as detailed in `docs/units/00-REVALIDATION-RECORD.md`; none is newly owner-accepted.
- This entry supersedes the earlier exact-main baseline record at `8003d75e0ab38edfe6c624e0f8ab082d6ca2f177` for the current-main revalidation only; prior evidence is retained.


## 2026-12-30 — B03 owner-approved limited acceptance and merge

- PR #97 was merged after explicit owner approval comment `8230496354`.
- Tested PR head: `e01592e15beb41cc05c817b78047107132a53740`; merge commit and current `main` at time of entry: `816c4eef86f4cf3bda7ce3e75a5c2df7a5f76428`.
- Exact-head workflow runs: A0a `52807529655`, A0b `52807529741`, A0c `52807529791`, Unit 04 `52807529763`, Unit 06 `52807529745`, B01 Acceptance Evidence `52807529883` — SUCCESS.
- Aggregate PR regression: 895 passed / 27 skipped / 1 warning. Optional-live remains UNVERIFIED.
- Units 15–17 accepted only for deterministic domain/storage foundations and migration 009. Provider scheduling, complete ingestion, source-term review, entity relevance, API/UI integration and continuity remain unaccepted.
- Migration 010 composite indexes are proposed separately on branch `feat/b03-acceptance-migration-010`; not yet merged or accepted.
- Main branch protection is still disabled according to the branch endpoint (`protected=false`, protection disabled); owner action remains required.


## 2026-12-30 — PR #107 merged: B01 migration 010 composite indexes

- PR #107 (feat/db: migration 010 composite observation indexes) was squash-merged into main after all required exact-head workflows succeeded on PR head 870e218b66da45a20bc26416eda635da6360a51d.
- Squash merge commit / new main head: 366e4e27cea41dfe4f9b903a8c8a30a8deaad1fc.
- Migration 010_b01_composite_observation_indexes.sql adds six additive composite indexes for orderbook, funding, open-interest, long/short, leverage and liquidation-event provider identity lookups. Migration 009 and earlier migrations remain unchanged.
- The Unit 02 migration sequence assertion was updated to include version 10; the corrected test and migration file are present on main.
- Exact PR-head workflow families A0a Governance, A0b HTTP Status Policy, A0c Source Provenance, Unit 04, Unit 06 and B01 Acceptance Evidence all completed SUCCESS. B01 Acceptance Evidence includes Unit 07 and Unit 08 evidence jobs. The A0a governance-and-regression job ran pytest on the exact PR #107 head and reported 897 passed / 27 skipped / 1 warning (run 52814054748; job 163482853427).
- optional-live was SKIPPED and remains UNVERIFIED, not a pass. No LIVE, continuous-feed, source-coverage or paid-provider claim is introduced by this merge.
- Units 15–17 retain their previously owner-approved ACCEPTED — LIMITED SCOPE boundary for deterministic domain/storage foundations and migration 009; PR #107 does not expand that acceptance to full provider ingestion, API/UI integration or continuity.
- Main-branch governance workflows were not automatically dispatched by this squash merge in the observed push event; a Pages deployment run was waiting. Do not treat PR-head checks as a separately executed exact-main revalidation.
- Main branch protection remains a manual owner action; do not claim it is enabled.


## 2026-12-31 — PR #112: B03 source access governance and RSS batch ingestion

- Branch: `feat/b03-source-access-governance`; base: verified `main @ b14783c855defdca7523abe235d64a1379529a8f`.
- Added migration 011 with explicit source access review fields; default state is UNREVIEWED and existing rows are not auto-approved.
- Updated registered RSS/Atom fetch path to require terms URL + APPROVED review; a successful response is marked LIVE only for that point-in-time observation.
- Added bounded per-source RSS/Atom batch ingestion and idempotent persistence, with continuity explicitly NOT_PROVEN and source-level failures isolated.
- Added tests for access gating, approval prerequisites and repeated ingestion idempotence.
- CI and independent review are pending at this ledger entry; no acceptance expansion or unit closure is claimed.

- Additional fail-closed refinement: changing a registered feed endpoint, terms URL or source type invalidates its prior access approval and clears reviewer metadata; a fresh review is required. A regression test covers terms-URL change.

- First exact-head CI exposed **8 migration-sequence expectation failures** in Unit 02/B01 tests because those assertions still stopped at migration 010. Migration 011 itself applied in order; updated only expected forward migration lists/ranges in `test_unit_02.py`, `test_b01_contracts.py`, `test_b01_migration_upgrade.py`, and `test_b01_writer.py`. No production B01 behavior or historical migration was changed. A fresh exact-head CI run is required before acceptance.


## 2026-12-31 — PR #112 CI failure analysis and exact-head rerun

- First candidate head: `4b4b3409e8d37153083536b0622f62e980941a9d`.
- Unit 04 run `52897363838` failed because eight migration-order assertions in existing Unit 02/B01 tests still expected the sequence to end at 010. The run uploaded artifact `18302307664`.
- A0b run `52897363831` failed with **893 passed / 27 skipped / 8 failed**; all eight failures were the same stale migration-sequence expectations. Artifact `18301904727`.
- The test assertions were updated to include additive migration 011; no production B01 implementation or historical migration was modified.
- Corrected candidate head: `756d9a6c8bd8ac22de39bfb3f37d999613106d38`.
- Exact-head reruns started: A0a `52897650240`, Unit 04 `52897650224`, A0c `52897650221`, B01 Acceptance Evidence `52897650239`, A0b `52897650346`, Unit 06 `52897650219`.
- At ledger update time these reruns were queued/in progress; no pass is claimed. Wait for all required conclusions and inspect reports before advancing.


## 2026-12-31 — Exact-head CI evidence for PR #112

Tested candidate SHA: `b1ee9088efcfe0415400803eb24a6e82d4c5d8bd`.

| Gate | Run | Result | Evidence |
|---|---:|---|---|
| A0a Governance | 52897695979 | SUCCESS | D6 PASS; exact-main baseline 897 passed / 27 skipped / 1 warning; candidate 901 passed / 27 skipped / 1 warning. Artifacts: main 18302630742; candidate 18302461149. |
| A0b HTTP Status | 52897695963 | SUCCESS | 901 passed / 27 skipped / 1 warning. Artifact 18302596786. |
| A0c Source Provenance | 52897695991 | SUCCESS | SUCCESS on exact candidate SHA. |
| Unit 04 | 52897695926 | SUCCESS | Backend suite and point-in-time connectivity job passed; artifact 18301804448. Connectivity is not continuity. |
| Unit 06 | 52897695945 | SUCCESS | Component, frontend, integration, package and full regression passed; full regression 901 passed / 27 skipped / 1 warning. Artifact 18302536067. |
| B01 Unit 07/08 evidence | 52897695960 | SUCCESS | Unit 07: 167 passed (artifact 18301658546); Unit 08: 157 passed (artifact 18302591017). |

The 27 optional-live market checks remain SKIPPED / UNVERIFIED. These runs validate the current PR #112 candidate and its additive migration 011 integration; they do not establish continuous LIVE data, complete Unit 15 coverage, independent review, or full Unit 15 acceptance. Unit 15 remains partial.


## 2026-12-31 — Final exact-head CI rerun after evidence-log synchronization

Tested documentation/runtime candidate SHA: `7d07847437496bfaf7e1bfd6d4f82ad9ed4f9cf0`.

| Gate | Run | Conclusion | Measured result / artifact |
|---|---:|---|---|
| A0a Governance | 52898191581 | SUCCESS | D6 PASS; baseline 897 passed / 27 skipped / 1 warning; candidate 901 passed / 27 skipped / 1 warning. Artifacts 18301869380 and 18302825545. |
| A0b HTTP Status | 52898191571 | SUCCESS | 901 passed / 27 skipped / 1 warning; artifact 18302442425. |
| A0c Source Provenance | 52898191591 | SUCCESS | 901 passed / 27 skipped / 1 warning; artifact 18301864065. |
| Unit 04 | 52898191579 | SUCCESS | Full backend suite passed; point-in-time live connectivity probe passed (artifact 18302965431). No continuity claim. |
| Unit 06 | 52898191583 | SUCCESS | Component 140 passed; integration 27 skipped; package 140 passed / 27 skipped / 1 warning; full regression 901 passed / 27 skipped / 1 warning (artifact 18302552452). Optional-live job SKIPPED. |
| B01 | 52898191587 | SUCCESS | Unit 07 167 passed (artifact 18302244120); Unit 08 157 passed (artifact 18301329232). |

The 27 optional-live market checks remain SKIPPED / UNVERIFIED. All listed required workflows completed SUCCESS on this exact SHA. This is evidence for PR #112's current incremental implementation and regression compatibility only; Unit 15 remains partial and not fully accepted/closed.


## 2026-12-31 — PR #113: Unit 16 macro series registry

- PR #113 branch `feat/b03-macro-series-registry` is stacked on PR #112's B03 source-governance branch; base head at creation: `b1ee9088efcfe0415400803eb24a6e82d4c5d8bd`.
- Added migration 012 with two additive tables: `macro_series_registry` and `macro_series_access_reviews`; table inventory increased from 74 to 76.
- Added immutable versioned series registration, append-only access reviews, deterministic latest-review selection and approved-series read filtering.
- Updated migration-sequence and table-count expectations in Unit 02/B01/Unit 06 regression tests for migrations 011 and 012.
- Added Unit 16 deterministic tests. Exact-head CI has not yet been observed for PR #113; no acceptance expansion or unit closure is claimed.

- Additional refinement: canonicalized and persisted the macro series source URL, with a regression assertion covering uppercase host/default port/fragment normalization.

- Additional verification coverage: schema version expectations now include migrations 011 and 012; Unit 02 and Unit 06 table-count assertions were updated from 74 to 76, and the B03 table inventory includes both macro registry tables. Added an explicit migration-012 idempotence test.

- Fail-closed version selection refinement: the approved-series reader now returns only the latest registered definition version when that version's latest review is APPROVED; it never falls back to an older approved version if a newer version is unreviewed/rejected. Added regression coverage.

## 2026-12-31 — PR #115 first exact-head CI failure and correction

- Initial mainline-port candidate: `23c1a1b7bab7759a5a5e2efed11802cb4a9c6c4f`.
- A0b and Unit 04 failed on the same single regression assertion in `test_macro_series_definition_versions_are_immutable_and_validate_scale`: invalid URL input was correctly rejected, but URL and decimal-scale validation shared an exception wrapper, producing the wrong error identifier.
- Measured regression result: 905 passed, 27 skipped, 1 warning, 1 failed. The live connectivity probe passed point-in-time only. B01 Unit 07/08 evidence passed.
- Corrected validation to report URL errors separately from scale errors; fix commit: `d1f9a58f518bdb4de07add16eaf80b90960fb3a7`.
- Fresh exact-head reruns are required. No Unit 16 acceptance expansion or closure is claimed.

## 2026-12-31 — PR #115 exact-head CI after validation correction

Tested exact head: `1b23ce1df3829774d6971e10dc2f590fe4348915`.

| Gate | Run | Result | Evidence |
|---|---:|---|---|
| A0a Governance | 52901194364 | SUCCESS | D6 PASS; exact-main baseline 901 passed / 27 skipped / 1 warning; candidate 906 passed / 27 skipped / 1 warning. |
| A0b HTTP Status | 52901194332 | SUCCESS | 906 passed / 27 skipped / 1 warning. |
| A0c Source Provenance | 52901194317 | SUCCESS | 906 passed / 27 skipped / 1 warning. |
| Unit 04 | 52901194398 | SUCCESS | Full backend regression passed; point-in-time connectivity probe passed, not continuity. |
| Unit 06 | 52901194333 | SUCCESS | Component, frontend, integration, package and full-regression jobs passed; optional-live job SKIPPED. |
| B01 Unit 07/08 evidence | 52901194409 | SUCCESS | Unit 07 and Unit 08 evidence jobs both passed. |

The earlier failing candidate and correction remain recorded above. The 27 optional-live market checks remain SKIPPED / UNVERIFIED. This evidence validates the PR #115 candidate only; it does not close Unit 16 or establish complete macro-provider ingestion, scheduling, API/UI integration, or owner acceptance.

## 2026-12-31 — PR #114: Unit 17 versioned event/news evidence links

- PR #114 branch `feat/b03-event-news-evidence-links` is stacked on PR #113's Unit 16 branch.
- Added migration 013 and `event_news_links` table; registered schema inventory increased from 76 to 77.
- Added append-only link revisions, candidate/reviewed/rejected states, mandatory rationale, reviewer requirement for reviewed/rejected links, and source-family snapshot resolved from the source registry.
- Added deterministic tests for link persistence, idempotent duplicate, review gate, missing references and migration idempotence.
- Updated Unit 02/B01/Unit 06 migration sequence and table-count expectations to include migration 013.
- Exact-head CI, API/UI integration, automated entity resolution, complete event source ingestion and geopolitical safety redaction remain pending. Unit 17 is not closed.

- Added a conservative deterministic public-event-context redaction layer: structured operational fields are removed, marked free-text is replaced, and casualty fields are suppressed for multi-event rollups. The function labels its filter version and redaction paths; it explicitly is not a semantic safety classifier and still requires downstream integration and review.

## 2026-12-31 — PR #116 first exact-head B01 failure and correction

- First Unit 07/08 evidence run `52902709464` exposed two stale migration-sequence expectations: `test_b01_contracts.py::test_migration_008_preserves_legacy_funding_kind_as_unclassified` and `test_b01_migration_upgrade.py::test_migration_007_preserves_legacy_rows_and_primary_keys` still stopped at migration 012.
- Unit 07: 2 failed / 165 passed; Unit 08: 2 failed / 155 passed. Both failures were test expectations only; migration 013 applied in order and the expected result includes version 13.
- Corrected the remaining sequence assertions to include migration 013. No production migration or legacy schema was modified. Fresh exact-head CI is required.

## 2026-12-31 — PR #116 pre-rerun migration expectation audit

- A follow-up scan of Unit 02 found two additional migration-version assertions still ending at 12 (`test_unit_02.py`, legacy schema migration sequence and final schema version list). Updated both to include migration 013 before the next CI attempt.
- This is a test-expectation-only correction; no migration implementation or prior migration was changed. Fresh exact-head CI remains required.

## 2026-12-31 — PR #116 exact-head CI reconciliation

- Exact PR head tested: `e86a221a5a19cf69c27ac4473601a4b2efc09993`; GitHub pull-request test merge ref: `a27fd61811783a24cab8d439d784bbc58ee4afe9` (base `cdba80f8af3ec95cb8bc89370abd29262406d087`).
- A0a Governance Gate run `52902988227`: SUCCESS; D6 PASS; exact-main baseline 906 passed / 27 skipped / 1 warning; PR regression 911 passed / 27 skipped / 1 warning.
- A0b HTTP Status Policy run `52902988219`: SUCCESS; 911 passed / 27 skipped / 1 warning.
- A0c Source Provenance Gate run `52902988251`: SUCCESS; 911 passed / 27 skipped / 1 warning.
- Unit 04 Connector Tests run `52902988215`: SUCCESS; full backend test job passed; point-in-time connectivity probe passed, not continuity.
- Unit 06 Market Vision run `52902988252`: SUCCESS; component, frontend, integration, package and full-regression jobs passed; full regression 911 passed / 27 skipped / 1 warning; optional-live SKIPPED.
- B01 Acceptance Evidence run `52902988255`: SUCCESS; Unit 07 167 passed; Unit 08 157 passed.
- All six required workflow families completed SUCCESS for this exact PR head. The 27 optional-live checks remain SKIPPED / UNVERIFIED. No continuous LIVE status is established.
- Unit 17 remains NOT ACCEPTED / partial. This CI confirms the implementation candidate only; it does not satisfy complete source ingestion, automated entity resolution, semantic safety classification, downstream API/AI/alert/export integration, independent review or owner acceptance.

## 2026-12-31 — B04 clean-mainline specification port (PR #117)

- Current main baseline: `2e647fe6b56f0c9c2af9f96cd0dd0de162cb3e6c` (verified from `refs/heads/main`). The previous B04 documentation PR #111 was stacked on an older base and reported `mergeable=false`; its additive specification files were transplanted onto a clean branch based directly on current main rather than merging stale history.
- Ported Unit 11 analysis-schools and Unit 12 strategy-engine specifications only. The master map receives only the dated B04 section appended; no older map, acceptance matrix, ledger history, runtime code, schema, or migration was replaced.
- Scope is specification-only. No Unit 11/12 runtime implementation or acceptance is claimed. Unit 10 and Unit 13 are limited-scope dependencies; their excluded LIVE/API/UI capability remains excluded.
- Unit 11 catalogue target: 50+ genuinely distinct versioned methods; Unit 12 target: 12+ distinct versioned strategies. These are design targets, not implemented catalogues. Risk/fee/slippage/stop/target defaults remain owner-decision-gated where not already approved.
- No trade execution, numeric forecast probability, performance claim, or paid dependency is authorized.


## 2026-12-31 — PR #118: Unit 11 evidence-contract foundation

- Based on the approved B04 specification baseline `b4ead64ba4615a46846111388c09605f89a3c053`, PR #118 adds the first runtime slice for Unit 11: immutable school/evidence/result contracts and fail-closed evidence-eligibility validation.
- Validation covers required-indicator completeness, UTC-aware as-of timestamps, future/stale evidence, closed-candle policy, market/timeframe identity, duplicate evidence and unverified inputs.
- Added eight deterministic positive/negative tests. The implementation validates evidence eligibility only; it does not calculate direction, school findings, Radar scores, forecasts, probabilities, alerts or trade instructions.
- Exact candidate head: `38110103c2167df7d86938db3152cdd62b26e3f0`.
- A0a governance/regression: SUCCESS; D6 PASS; exact-main baseline 911 passed / 27 skipped / 1 warning; candidate 919 passed / 27 skipped / 1 warning. Artifacts: baseline 18305531800; candidate 18306270240.
- Unit 10 and Unit 13 deterministic workflows: SUCCESS. Unit 04, Unit 06 and live-connectivity workflow families: SUCCESS at workflow level; the 27 optional live market checks remain SKIPPED / UNVERIFIED and do not prove continuous connectivity or LIVE data.
- All seven reported check runs for this exact candidate completed SUCCESS. No new dependency, migration, API or UI was introduced.
- Unit 11 remains PARTIAL / NOT ACCEPTED: the 50+ distinct-school catalogue, school-specific evaluators, contradiction handling at analysis level, explainability integration, broader API/UI/AI/alerts integration, independent review and owner acceptance remain outstanding. Unit 12 is not implemented by this PR.


## 2026-12-31 — PR #118 additive contract hardening

- Hardened Unit 11 school-definition validation for string identities, tuple-based indicator/timeframe declarations, positive integer freshness limits, and boolean closed-candle policy.
- Hardened evaluator input validation for definition, collection, evidence item, evidence identity and boolean flags.
- Added global duplicate evidence-ID detection, including reuse across different indicator IDs; duplicate IDs fail as CONFLICTED.
- Added four deterministic negative tests covering duplicate cross-indicator evidence IDs, malformed collections/items, invalid identity/flags, and invalid definition types.
- This remains evidence-eligibility validation only. It does not implement school-specific analytical rules, the 50+ school catalogue, strategies, scores, forecasts, probabilities, alerts or trade execution.
- New code commits: `f4c9a55afa1286d51a90a13b41ee77c6ffa50d93` and `00b33705fbf02ecfbd225d31bb1cbfe60aa65d6d`. Exact-head CI has not yet been established for the resulting branch head.


## 2026-12-31 — PR #118 evidence vocabulary and identity hardening

- Added an explicit evidence-status vocabulary (READY, UNVERIFIED, MISSING, ERROR); unknown runtime status strings now produce UNVERIFIED with an explicit evidence_status_unknown reason rather than being silently treated as an ordinary known status.
- Rejected blank market and timeframe identifiers at the evaluator boundary instead of returning a misleading NOT_APPLICABLE result for malformed identity input.
- Added four test functions (five parameterized/executable cases) for unknown status, known non-ready status, and blank market/timeframe identity.
- Scope remains limited to evidence eligibility; no school-specific directional analysis, scores, forecasts, probabilities, alerts, or trading behavior is introduced.
- Exact-head CI for the new branch head must complete before readiness or acceptance can be considered. No local test execution is claimed.

## 2026-12-31 — Unit 11 evidence error-state hardening

- **PR:** #118 — additive changes on `feature/unit11-school-contract-foundation`.
- **Code commit:** `d56983e3f383096b71d16426317e314f9627b9a5`.
- **Test commit:** `5b7e7d87547ad5131de8ccbefd5e5ad8ac561154`.
- Explicit upstream evidence status `ERROR` now remains `ERROR` in the school evaluation result instead of being collapsed into generic `UNVERIFIED`. Conflict status retains precedence; evidence errors take precedence over stale/unverified/missing states.
- Added deterministic negative coverage for explicit evidence errors and malformed selected-evidence timestamps.
- Unit 11 school-contract test file now contains **17 test functions / 19 executable cases** (parameterized cases included).
- This is a semantic correctness hardening only: no directional finding, forecast, score, probability, alert, API/UI, or trading capability is added.
- Earlier exact-head CI on `7ffd5bf879631b9ec0fc112a9d5dda006c92e2cf` is historical for that head only. The new code/test/ledger head requires fresh exact-head CI; no passing result is transferred.
- Prior ledger content is retained unchanged; this entry is append-only.

## 2026-12-31 — Unit 11 exact-head CI reconciliation

- **Validated code/test head:** `919bb811ede18d4614475a8597958137a8f5ed92` (PR #118; base `b4ead64ba4615a46846111388c09605f89a3c053`).
- **A0a Governance Gate:** run `52946056766` — SUCCESS. Raw job log: exact-main retrospective baseline **911 passed / 27 skipped**; PR-head deterministic regression **930 passed / 27 skipped**. D6 PASS; no matching hard-coded credentials in added lines; dependency manifests unchanged; protected migrations 001–004 unchanged; final `git status --porcelain` empty. Artifacts: main baseline `18321557711`, PR regression `18322860319`.
- **A0b HTTP Status Policy:** run `52946056791` — SUCCESS. Focused policy suite **157 passed**; full deterministic regression **930 passed / 27 skipped**. Artifact `18320918507`.
- **A0c Source Provenance:** run `52946056796` — SUCCESS. Focused provenance suite **18 passed**; full deterministic regression **930 passed / 27 skipped**. Artifact `18322615362`.
- **B02 Analytics:** run `52946056829` — SUCCESS. Unit 10 **127 passed** (artifact `18320254811`); Unit 13 **30 passed** (artifact `18320629953`).
- **Unit 04 Connector Tests:** run `52946056707` — SUCCESS. Complete backend suite and point-in-time connectivity probe succeeded. Artifacts: backend report `18322445960`, connectivity evidence `18322315907`.
- The 27 optional-live tests remain **SKIPPED / UNVERIFIED**, not passes. A point-in-time public connectivity probe does not establish continuous availability or general LIVE-data status.
- These results apply only to the stated code/test head. This ledger reconciliation is a documentation-only descendant and requires its own exact-head governance/regression checks. No Unit 11 acceptance or merge is claimed.
- All entries above are append-only; no prior ledger content was edited.

## 2026-12-31 — Unit 11 specification/status traceability correction

- PR #117 was explicitly approved by the project owner and merged as `b4ead64ba4615a46846111388c09605f89a3c053`; the Unit 11 specification header's previous `DRAFT — OWNER / TECHNICAL REVIEW REQUIRED` label was therefore stale.
- Updated only the Unit 11 header to identify the specification as owner-approved and to state accurately that PR #118 supplies a foundation, while the full unit remains NOT ACCEPTED.
- No acceptance criterion was weakened, no catalogue completion is implied, and technical review of implementation remains required.
- This is documentation-only and additive in intent; all earlier ledger entries are retained. It creates a new exact-head CI requirement for the resulting branch head.

## 2026-12-31 — Unit 11 master-map status alignment

- Updated the Unit 11 status line in `docs/units/README.md` to distinguish the owner-approved specification, PR #118 evidence-eligibility foundation under review, and the still-outstanding 50+ school catalogue/full-unit acceptance.
- No unit scope or acceptance gate was changed. The map remains a planning/status index, not acceptance evidence.
- This documentation change is additive; prior records remain unchanged and exact-head CI must validate the new branch head.

## 2026-12-31 — Unit 11 negative-test coverage extension

- Added deterministic tests proving evidence from a different timeframe is classified `CONFLICTED`, and a nominal `READY` status without an actual value remains `UNVERIFIED`.
- School-contract test file now contains **19 test functions / 21 executable cases** (including three parameterized blank-identity cases).
- No production behavior changed. No directional findings, forecast, score, probability, alert, API/UI or trading behavior is introduced.
- This test-only change requires fresh exact-head CI; previous workflow results do not transfer to the new head.


## 2026-12-31 — Unit 11 first deterministic school-rule slice

- Added five versioned, distinct categorical school rules: EMA trend alignment, RSI momentum regime, MACD momentum confirmation, Bollinger-band position, and relative ATR volatility regime.
- Added explicit required-value contracts, finite-number validation, RSI range validation, Bollinger band-order validation, and fail-closed blocking when upstream evidence status is not READY.
- Findings include stable reason codes and the exact observed input values. No probabilities, forecast claims, score aggregation, alerting, API/UI integration, or trade execution were added.
- The school-signal evaluators are pure semantic rules; callers must first pass the evidence through the Unit 11 freshness, identity, and closed-candle eligibility gate. This PR does not yet wire the rules to a production data pipeline.
- Added deterministic positive and negative test coverage for the five rule families. Tests have been committed but have not yet been executed on this new head; exact-head CI is required.
- Code commit: `a0208849b9edcf0e1573dfe0c8c50e50905165bf`; test commit: `cdb5850e14c807ee1ec58336935d59c3e38411b7`.
- The five-rule slice is not the 50+ catalogue and does not constitute Unit 11 acceptance. Prior ledger entries are retained unchanged.


## 2026-12-31 — Owner-defined Integrated Radar School foundation

- Added the owner's distinct school identity `owner.integrated_radar@1.0.0` with twelve evidence families: price trend, momentum, volatility, volume/flow, market structure, liquidity/microstructure, derivatives, on-chain/whales, tokenomics/supply, sentiment/news, macro/events and cross-market regime.
- Six core families are required for READY. Optional/context families remain explicitly visible as unavailable or not applicable; missing data is never interpreted as neutral.
- Added family-level lineage, source-correlation grouping, freshness/as-of checks, market/timeframe identity checks, duplicate-evidence detection, closed-candle gating, preserved contradictions and challenge flags.
- Integrity-critical challenge flags block READY: suspected wash trading, spoofing, source conflict, manipulation risk, token-contract risk, exchange outage, clock skew, data gap and unverified volume semantics. Other challenge flags remain visible without invented numeric penalties.
- Recorded the user's previously approved stream-integrity principle: do not sacrifice trades or candles to maximize price-stream speed; preserve per-type buffering/deduplication, explicit volume semantics, monotonic latency/clock-skew detection and safe drain-on-shutdown.
- Added tests for all blocking challenge flags, missing core families, optional unavailable context, stale/future evidence, open candles, duplicate lineage, mismatched identity, correlation grouping and contradictory findings.
- Code commit: `884934c154027c9f166629f42ee23d2f09d9c902`; test commit: `fad4ae2d245327b330875449499a4388a71f3e9a`.
- This is a foundation only. It does not yet wire all source adapters/detectors or claim a completed 50+ school catalogue, integrated live analysis, predictions, alerts, or Unit 11 acceptance. Exact-head CI is required.
- Prior ledger entries are retained unchanged.


## 2026-12-31 — Owner-school malformed-input hardening

- Tightened runtime type validation for family identity, statuses, evidence/source lineage and challenge flags so malformed or unhashable values fail with stable contract errors instead of leaking Python type exceptions.
- Added negative tests for malformed identity, lineage, status and challenge-flag payloads.
- Code commit: `ead295b10520832b8e94ce38fe4b66160a6f18ca`; test commit: `91797e35382ac47a09e5641246d8a15120b76074`.
- Exact-head CI is required for the resulting branch head. Prior CI results do not transfer. No acceptance or merge is claimed.
- Append-only; all prior ledger entries remain unchanged.


## 2026-12-31 — Unit 11 school-to-indicator integration slice

- Added a read-only bridge from actual Unit 10 `IndicatorPoint` outputs and Unit 13 canonical CLOSED `Candle` records into the five initial deterministic school evaluators.
- EMA alignment requires distinct EMA(9) and EMA(21) points; RSI, MACD, Bollinger and ATR schools consume their registered indicator outputs. Candle/market/timeframe/interval identity is checked before evaluation.
- Non-READY indicator results and open candles fail closed. The caller must still supply the upstream Unit 11 evidence-eligibility state; this bridge does not bypass provenance/freshness checks.
- Added tests against the actual `calculate_indicator` function for all five school rules, plus identity mismatch, insufficient history, ambiguous EMA selection and open-candle rejection.
- Code commit: `d17e10f2b015758cfaa3b0de36e2d3a34e4cdf86`; integration test commit: `c6c92884ca3efd5e73fc95ee7f6598a7fee6abe0`.
- Exact-head CI is required. No local execution or passing CI is claimed for this new head. No full Unit 11 acceptance is claimed.
- Append-only.


## 2026-12-31 — Unit 11 expansion to eleven executable school rules

- Expanded the deterministic catalogue from five to eleven distinct versioned rules: added ADX trend strength, Stochastic regime, CCI regime, ROC direction, Williams %R regime and Keltner channel position.
- Added direct rule boundary/domain tests and read-only integration tests against the corresponding actual Unit 10 indicator outputs.
- All outputs remain categorical and explainable; these rules do not produce probabilities, predictive performance claims, trade calls or orders.
- The catalogue remains below the 50+ acceptance requirement. Exact-head CI must pass before any acceptance decision.
- Test commit: `271a21400feae463f3d0877c687840f618e7bb75`; preceding rule/integration code commit: `3c793152a83b054d8924fea650c0c4db714f3139`.
- Append-only; no prior ledger record was altered.

## 2026-12-31 — Unit 11 eleven-rule catalogue regression correction

- Latest CI on prior head `c4d9d6be6f9ea40cca59e927b138e17cf1c505f1` exposed one stale test assertion: the original five-rule catalogue test still expected 5 after the catalogue was expanded to 11.
- Updated only that assertion and test name to require eleven distinct school IDs, consistent with the eleven-rule registry and the separate expansion test.
- Failure was `test_unit_11_school_signals.py::test_catalog_contains_five_distinct_versioned_rules`; all three deterministic full-regression gates and Unit 04 reported the same single failure, with **1,020 passed / 27 skipped** otherwise. Unit 10 (127) and Unit 13 (30) passed; point-in-time connectivity probe passed.
- The failure is not treated as a pass. The correction is committed as `6e2d6ef975762f90a004bab12fb0ebadae53c20c`; fresh exact-head CI is required.
- No production logic or acceptance criteria changed. The catalogue is eleven rules, not the required 50+; Unit 11 remains NOT ACCEPTED.
- Append-only; previous records unchanged.

## 2026-12-31 — Unit 11 rerun scheduling after branch-head correction

- The first workflow set for the eleven-rule expansion at `c4d9d6be6f9ea40cca59e927b138e17cf1c505f1` completed with one stale test expectation failure: 1,020 passed / 27 skipped and one failed assertion expecting five rules instead of eleven. Unit 10 (127) and Unit 13 (30) passed; Unit 04's point-in-time connectivity probe passed, while its full backend test job failed on the same assertion.
- The stale assertion was corrected in `6e2d6ef975762f90a004bab12fb0ebadae53c20c`. A subsequent documentation-only ledger append advanced the branch to `848c9ec30eed3130dfab44dd31bd03aa73b274a5` before the new workflow set completed; the runs associated with the test-fix head were cancelled by the later branch update.
- Therefore, neither the test-fix head nor the current branch head is yet CI-validated. A fresh exact-head workflow set is required; no success is inferred from cancelled runs.
- The test correction changes only the stale expected catalogue count/name. No production code or acceptance criteria changed.
- Append-only; all prior records retained.

## 2026-12-31 — Unit 11 catalogue assertion follow-up

- The first correction renamed the five-rule test and updated its first expected count, but the adjacent uniqueness assertion still expected five. Exact-head CI on `6201496e41c3036c01d65b4ec05201b7c37db9cc` correctly caught the remaining stale assertion: **1,020 passed / 27 skipped, 1 failed** in A0b and Unit 04; A0a/A0c were still running at the time of this correction.
- Updated the uniqueness assertion to require eleven distinct IDs as well. No production code changed.
- Corrective test commit: `6a29304e9d9e9f51870d159963d39a07f8b9b32e`. A fresh exact-head workflow set is required; no passing status is claimed.
- Append-only.


## 2026-12-31 — Unit 11 seven-school expansion (exact-head CI pending)

- Expanded the deterministic, versioned school-rule catalogue from 11 to 18 genuinely distinct rule contracts.
- Added Ichimoku cloud position and conversion/base relationship, Stochastic RSI regime, MFI regime, CMF flow sign, session VWAP position, and volume participation versus its same-unit moving average.
- Added categorical boundary/domain tests and Unit 10/Unit 13 read-only integration tests for all seven added rules; added a negative partial-session VWAP test.
- Kept all rules fail-closed on missing/non-ready inputs and retained the existing canonical closed-candle/market/timeframe/interval identity checks.
- Corrected the participation bridge to read the current volume from the canonical Unit 13 candle and the comparison baseline from the Unit 10 volume-SMA point; no fabricated fallback value is used.
- Updated the Unit 11 specification status text to report 18 implemented rules while retaining the 50+ catalogue acceptance gate.
- Source commits in this additive sequence: `ddde3b2`, `d80523d`, `2a0bff6`, `4297858`, `ba3abf1`, `954235e`.
- Verification status: **PENDING** on the new branch head. The previous exact-head CI for `3f010850630da2720c03d0c55f437276b6c452e6` passed all five required workflows, but its results do not transfer to this changed head.
- Scope limits: 18 rules are not the required 50+; Unit 11 remains NOT ACCEPTED. No numeric probabilities, trading instructions, alerts, API/UI integration, paid services, or new dependencies are claimed.


## 2026-12-31 — Unit 11 eighteen-rule expansion: exact-head verification result

- Verified source head: `0c535d5bebd4c0ac3a58807fcbf5cc67a9d6dabd`.
- A0a Governance Gate run `52952808926`: SUCCESS. Exact-main retrospective regression: 911 passed, 27 skipped. Exact PR-head full deterministic regression: 1,055 passed, 27 skipped. D6 PASS; final worktree clean; dependency manifests and protected migrations unchanged.
- A0b HTTP Status Policy run `52952808873`: SUCCESS. Focused policy tests: 157 passed. Full deterministic regression: 1,055 passed, 27 skipped.
- A0c Source Provenance run `52952808903`: SUCCESS. Focused provenance tests: 18 passed. Full deterministic regression: 1,055 passed, 27 skipped.
- Unit 04 Connector Tests run `52952808817`: SUCCESS. Backend regression and point-in-time connectivity job completed. Connectivity evidence retains endpoint-level failures/partial states (including Binance geo-block/timeout, Bybit REST 403 and Kraken payload validation); successful workflow completion is not interpreted as all endpoints being available.
- B02 Analytics run `52952808899`: SUCCESS. Unit 10: 127 passed; Unit 13: 30 passed.
- The 27 optional-live tests remained SKIPPED / UNVERIFIED. Point-in-time probes do not prove continuous connectivity, data freshness, or a general LIVE capability.
- This verification applies only to source head `0c535d5`; it is recorded here before the append-only ledger commit. CI must be rerun on the resulting new head. No results transfer automatically.
- Unit 11 remains NOT ACCEPTED: the executable catalogue contains 18 rules, below the 50+ requirement; adapter/detector coverage, independent technical review and explicit owner acceptance remain open.


## 2026-12-31 — Unit 11 additive catalogue expansion

- Extended `backend/radar/analytics/school_signals.py` from 18 to 51 unique versioned rule IDs by adding 33 distinct deterministic methods across trend, structure, momentum, volatility, volume and breadth.
- Added explicit required-value contracts and categorical evaluators; results retain rule ID/version, observed values and explanation reasons. No score, probability, forecast, trade instruction or execution was added.
- Added parameterized tests for all 33 added rules, registry uniqueness/versioning, missing/non-finite inputs, swing flag domain validation and the Unit 10 bridge fail-closed boundary.
- Corrected the Unit 10 bridge so unsupported added methods raise `unit10_adapter_required_for_school`; they cannot fall through to the volume-participation mapping.
- Current branch head at this append: `3d90629155135d720c2adb28e1f15222ff189116`. This commit is a source/test expansion, not acceptance evidence. No CI runs were reported yet for the new head at ledger preparation time.
- Capability boundary: 18 original rules retain their existing Unit 10 bridge behavior; the 33 new rules are direct-value evaluators only until their indicator adapters and evidence contracts are implemented and tested.
- Unit 11 remains NOT ACCEPTED. No runtime capability beyond the explicitly tested pure evaluators is claimed.


## 2026-12-31 — Unit 11 rule interpretation hardening

- Follow-up review removed two avoidable assumptions in the 33-rule expansion: Fibonacci zone ordering no longer assumes a single trend orientation, and absence of higher-high/higher-low flags is no longer mislabeled as a confirmed lower-high/lower-low sequence.
- Added regression coverage for both edge cases.
- The new exact source head after this append-only record is subject to fresh CI; no test result from an earlier head is carried forward.


## 2026-12-31 — Unit 11 additional Unit 10 adapters

- Added read-only adapters for SMA alignment (SMA 9/21), Bollinger bandwidth and relative volume using existing Unit 10 indicator outputs plus the Unit 13 CLOSED candle.
- Added tests that calculate these real indicator outputs and exercise the adapter path with fixture candles.
- Three of the 33 added rules now have Unit 10 adapters; thirty remain explicitly adapter-required and fail closed. No unsupported indicator formulas or provider inputs were fabricated.
- The exact-head regression must be rerun after this source and ledger update.


## 2026-12-31 — Additive-only documentation audit correction

- The PR comparison had three documentation deletions caused by earlier status-line replacements (two in the Unit 11 specification header and one in the units README).
- Restored all three original baseline lines verbatim in clearly labeled historical audit notes; no baseline wording is now omitted from the branch's file contents.
- Recheck the final PR comparison for zero deletions before any acceptance or merge decision.


## 2026-12-31 — Unit 11 catalogue assertion reconciliation

- A review of the registered `SCHOOL_RULES` tuple confirmed exactly 51 entries and 51 unique school IDs.
- Found a stale unit-test assertion that still expected 18 entries despite the additive 33-rule catalogue expansion. Updated the test name and exact expected count to 51; no production rule, adapter, threshold or prior test was removed.
- The 51-entry registry remains a catalogue count only: three added methods have direct Unit 10 bridges, while thirty added methods remain adapter-required. No claim of 51 fully integrated or predictive models is made.
- The prior B02 success predates this assertion correction; fresh exact-head CI is required. Unit 11 remains NOT ACCEPTED until the remaining adapters, evidence fixtures, negative tests, independent review and owner acceptance are complete.


## 2026-12-31 — Unit 11 exact-head regression correction

- Exact-head CI on `a119d57c4d98eea8542492459a3e794612932275` exposed one stale negative test: it still classified `trend.sma_alignment` as unwired, although this school now has an explicit Unit 10 SMA(9/21) bridge.
- The implementation bridge was retained. The negative test was corrected to exercise `trend.wma_alignment`, which remains adapter-required, using an unrelated RSI point and asserting the fail-closed adapter-required error.
- Exact-head test evidence before correction: 1,094 passed, 27 skipped, 1 failed. The failure was an outdated test expectation, not a production runtime regression. No skips are represented as passes.
- On that same head, Unit 10 and Unit 13 focused jobs passed; live connectivity passed; full backend regression and Unit 04 failed solely on the stale negative test. A0a D6 guard passed, while overall A0a remained failed due to the same regression.
- The correction is committed separately; fresh CI on the new head is required. Unit 11 remains NOT ACCEPTED.


## 2026-12-31 — Unit 11 exact-head CI verification after adapter/test correction

- Verified source head: `caec7cedeb38f15f1a8a2520492248d403d13c4a`.
- A0a Governance Gate run `52978983689`: SUCCESS. Exact-main retrospective regression: 911 passed, 27 skipped. Exact PR-head full deterministic regression: 1,095 passed, 27 skipped, 1 warning. D6 PASS; final worktree clean; dependency manifests and protected migrations unchanged.
- A0b HTTP Status Policy run `52978983701`: SUCCESS.
- A0c Source Provenance Gate run `52978983666`: SUCCESS.
- Unit 04 Connector Tests run `52978983851`: SUCCESS; both unit04 and live-connectivity jobs passed for this point-in-time run. This does not establish continuous connectivity or universal endpoint availability.
- B02 Analytics Tests run `52978983572`: SUCCESS; Unit 10 indicator engine and Unit 13 timeframe engine jobs both passed.
- The 27 optional live-market tests remained SKIPPED, not passed. No live-data capability is inferred from these skipped tests or point-in-time connectivity checks.
- This verification is tied only to the exact source head above. The following ledger-only commit requires a fresh exact-head CI run; no results are transferred to it.
- Unit 11 remains NOT ACCEPTED: 51 registered rule IDs exist, but only 21 total rule IDs have documented Unit 10 bridges (18 original plus 3 added); 30 added rules remain adapter-required. Independent technical review and explicit owner acceptance remain outstanding.


## 2026-12-31 — Unit 11 exact-head CI verification on expanded catalogue

- Verified source head: `ee32cec19ef081e5ec4089d29919a77019e7d05b`.
- A0a Governance Gate run `52979555452`: SUCCESS; all governance, D6, retrospective-main regression, exact-PR-head deterministic regression and repository-integrity steps completed successfully.
- A0b HTTP Status Policy run `52979555414`: SUCCESS; focused HTTP policy and complete deterministic regression steps passed.
- A0c Source Provenance Gate run `52979555398`: SUCCESS; stream provenance regression and complete deterministic regression steps passed.
- Unit 04 Connector Tests run `52979555412`: SUCCESS; complete backend test suite and point-in-time REST/WebSocket connectivity probes completed successfully. This does not establish continuous connectivity or universal endpoint availability.
- B02 Analytics Tests run `52979555466`: SUCCESS; Unit 10 indicator engine and Unit 13 timeframe engine jobs passed.
- All five required workflows and their reported jobs completed successfully on this exact head. Optional live-market tests, if skipped by the workflows, remain skipped and are not represented as passed.
- This entry is append-only. The ledger commit created after this verification changes the head and therefore requires a fresh exact-head CI run; no results transfer to that new head.
- Unit 11 remains NOT ACCEPTED: 51 rule IDs are registered, but only 21 have Unit 10 bridges (18 original plus 3 added); 30 remain adapter-required. Independent technical review and explicit owner acceptance remain outstanding.

## 2026-12-31 — PR #118 Unit 11 exact-head CI synchronization (b86fd09)

- **Exact tested source head:** `b86fd09b2c97580fb7c0800149243e85e7dacc22` (PR #118; base `main @ b4ead64ba4615a46846111388c09605f89a3c053`).
- **A0a Governance Gate:** run `52981100274` — SUCCESS; job `governance-and-regression` completed successfully.
- **A0b HTTP Status Policy:** run `52981100277` — SUCCESS; job `deterministic-regression` completed successfully.
- **A0c Source Provenance Gate:** run `52981100282` — SUCCESS; job `deterministic-regression` completed successfully.
- **Unit 04 Connector Tests:** run `52981100271` — SUCCESS; both `unit04` and `live-connectivity` jobs completed successfully. The connectivity result is point-in-time only and does not prove continuous availability.
- **B02 Analytics Tests:** run `52981100336` — SUCCESS; both Unit 10 indicator-engine and Unit 13 timeframe-engine jobs completed successfully.
- All five required workflow families and their reported jobs completed SUCCESS on the exact source head above. These workflow summaries establish job completion only; no raw pytest totals are asserted in this entry.
- Optional-live tests, if skipped by workflow configuration, remain SKIPPED / UNVERIFIED and are not passes. No continuous LIVE capability is established.
- **Scope:** CI evidence only. Unit 11 remains NOT ACCEPTED: 51 rule IDs are registered, 21 have documented Unit 10 bridges (18 original + 3 added), and 30 expansion rules remain adapter-required. Complete evidence fixtures, remaining adapters, independent technical review and explicit owner acceptance remain outstanding.
- **Synchronization rule:** this ledger-only commit changes the branch head. Its new head requires fresh exact-head governance/regression checks; the five runs above are not transferred to the ledger commit.

## 2026-12-31 — PR #118 Unit 10/11 DEMA-TEMA implementation increment

- **Implementation source head before this ledger entry:** `fc4619b0492657b3c0785fb481f925294b69222d`.
- Added Unit 10 `dema` and `tema` as additive Decimal indicators using the existing EMA seed/recurrence:
  - DEMA = `2 × EMA(price, N) − EMA(EMA(price, N), N)`.
  - TEMA = `3 × EMA(price, N) − 3 × EMA(EMA(price, N), N) + EMA(EMA(EMA(price, N), N), N)`.
- Readiness begins at index `2N−2` for DEMA and `3N−3` for TEMA within each contiguous CLOSED segment. Recursive lineage retains the full contiguous segment. Gaps and excluded OPEN candles restart the nested EMA warm-up; incomplete values remain unavailable.
- Added Unit 11 read-only bridges for `trend.dema_alignment` and `trend.tema_alignment`, consuming Unit 10 periods 9 and 21 with the matching CLOSED candle.
- Added independent nested-EMA golden tests, first-ready boundary tests, full-lineage tests, gap/OPEN reset tests and school-bridge integration tests.
- The Unit 11 registry remains 51 rules. Documented Unit 10 bridge coverage rises from 21 to 23 (18 original + 5 added); 28 expansion rules remain adapter-required and fail closed.
- No existing indicator formula was changed; global formula version remains unchanged. No migration, API, UI, provider, dependency, score, probability, trade instruction or execution capability was added.
- **Verification status:** implementation and tests are committed, but no CI result is yet claimed for the new DEMA/TEMA commits. Exact-head A0a/A0b/A0c/Unit 04/B02 and full regression must complete on the final ledger head before this increment is called verified.
- Unit 11 remains **NOT ACCEPTED**; independent technical review and explicit owner acceptance remain outstanding.

## 2026-12-31 — PR #118 DEMA/TEMA first exact-head test failure

- Candidate merge head: `78795201c2d863d36b690b33db5a0a0c19ffa631` (PR source head `d70a83dbe1b81ef1880573f85a4609a105426340`).
- B02 Unit 10 job `164044728625` failed: **136 passed / 1 failed**. The sole failure was the independent TEMA golden test, where the oracle used Python Decimal's default precision (28) while the engine calculates at its configured higher internal precision and rounds final output to its declared output precision. The values differed by one unit in the last represented decimal place.
- This is a test-oracle precision mismatch identified from the raw GitHub Actions log, not evidence that the production TEMA recurrence is incorrect. The oracle must independently calculate at the engine's declared compute precision and apply the documented output rounding before exact comparison.
- No failure is hidden or overwritten. Fresh exact-head CI is required after the oracle correction; no Unit 10/11 acceptance or pass is claimed.

## 2026-12-31 — PR #118 DEMA/TEMA independent-oracle precision correction

- Corrected only the independent test oracle: its nested EMA recurrence now runs at precision 50, then rounds the expected result at precision 28 using ROUND_HALF_EVEN, matching the engine's declared compute/output precision contract.
- The production DEMA/TEMA formulas, warm-up boundaries, lineage and implementation are unchanged by this correction.
- Correction source head: `22d724eb6e42cfcc5ce75cb381506cff20ce0d3c`.
- The prior failure remains recorded above. Fresh A0a/A0b/A0c/Unit 04/B02 exact-head CI is required on the next ledger commit; no result is transferred.

## 2026-12-31 — PR #118 additive-import audit correction

- Preserved the pre-existing `from decimal import Decimal` import verbatim and added `ROUND_HALF_EVEN` / `localcontext` on a separate import line for the independent precision-controlled test oracle.
- No production logic or test assertions changed in this audit correction.
- Source head containing the additive-only import correction: `9ce9b2f092efa8adf9076d4d51db67787e58b5ed`.
- The next ledger commit is the current CI candidate; compare-to-base must remain zero deletions and all five required workflows must be rerun on its exact head.

## 2026-12-31 — PR #118 exact-head A0b regression failure after DEMA/TEMA bridge

- Source head: `e1076a4f42d5a9126e238c075c2b89ec7f5527d3`; A0b run `52982663879`, job `164045395587`.
- Full deterministic regression: **1,108 passed / 27 skipped / 1 failed**.
- Sole failure: `test_unwired_additional_school_does_not_fall_through_to_volume_adapter` still expected `trend.dema_alignment` to be adapter-required. The new DEMA bridge correctly reaches period-specific point selection, so the stale test expected the old state.
- Correct the negative test to use a still-unwired rule (for example `trend.supertrend_state`) while preserving the fail-closed assertion. This is a stale test expectation, not evidence that the new DEMA bridge is broken.
- The 27 optional-live checks remain SKIPPED / UNVERIFIED. A0b is FAILED on this exact head; other workflow families are still running/pending. No final CI pass or unit acceptance is claimed.

## 2026-12-31 — PR #118 stale negative-test correction for DEMA bridge

- Exact prior failing head: `e1076a4f42d5a9126e238c075c2b89ec7f5527d3`.
- The same stale negative assertion also failed the Unit 04 full-backend job `164045417726`; its raw log confirms the identical `trend.dema_alignment` adapter-required expectation.
- Corrected the negative test to use `trend.supertrend_state`, which remains intentionally adapter-required, preserving the fail-closed assertion without disabling or weakening DEMA/TEMA bridges.
- Correction source head: `5d79621fa4e271b2e6e6e6023703e0029617ad26`.
- Unit 10 and Unit 13 focused B02 jobs on the prior head succeeded (137 and 30 passed respectively). A0b and Unit 04 full regression failed only on the stale assertion; A0c was cancelled. The A0a run had not completed at the time of this entry.
- Fresh exact-head CI is required after this correction. The earlier failure remains preserved above.


## 2026-12-31 — PR #118 exact-head verification completion (016c237)

- **Exact tested source head:** `016c237848388a43e65542b9d4e2899c31b02ad3`; base `main @ b4ead64ba4615a46846111388c09605f89a3c053`.
- **A0a Governance Gate:** run `52983050343` — SUCCESS; job `164046749312`. Exact-main retrospective regression: **911 passed, 27 skipped**; PR-head deterministic regression: **1,109 passed, 27 skipped, 1 warning**; D6 guard **PASS**; final `git status --porcelain` empty.
- **A0b HTTP Status Policy:** run `52983050360` — SUCCESS; job `164046798116`. Focused Unit 03/06 policy suite: **157 passed**; full deterministic regression: **1,109 passed, 27 skipped, 1 warning**.
- **A0c Source Provenance Gate:** run `52983050244` — SUCCESS; job `164046677716`. Focused stream provenance suite: **18 passed**; full deterministic regression: **1,109 passed, 27 skipped, 1 warning**.
- **Unit 04 Connector Tests:** run `52983050317` — SUCCESS; backend job `164046798890` and point-in-time `live-connectivity` job `164046799155` both SUCCESS. Connectivity is a point-in-time probe only, not proof of continuous live operation or universal endpoint availability.
- **B02 Analytics Tests:** run `52983050235` — SUCCESS. Unit 10 job `164046672247`: **137 passed**; Unit 13 job `164046672781`: **30 passed**.
- All five required workflow families completed SUCCESS on this exact source head. The 27 optional-live tests remain **SKIPPED / UNVERIFIED**, never passes. The single pytest warning is recorded; it does not change the successful workflow conclusions.
- PR comparison: **107 commits ahead, 0 behind, 14 files changed, 2,477 additions, 0 deletions**. Additive-only comparison verified against the stated base.
- This is CI and governance evidence only. Unit 11 remains **NOT ACCEPTED**: 51 registered rule IDs are a catalogue count, not 51 integrated detectors; only 23 have documented Unit 10 bridges and 28 remain adapter-required. Remaining evidence adapters/fixtures, independent technical review and explicit owner acceptance are outstanding.
- This ledger append changes the branch head; all five required workflows must be rerun on the resulting new head. No run above transfers to that later commit.


## 2026-12-31 — Unit 11 threshold-governance correction

- Review of the 51-rule evaluator found one unapproved hard-coded classification boundary: relative standard deviation was labelled high/low using a fixed 2% threshold, despite Unit 11 specification §8 reserving unapproved school thresholds for owner decision.
- Corrected `volatility.stddev_regime` to require an explicit positive `relative_threshold` input. The evaluator records the configured threshold in observed values and rejects missing/non-positive thresholds; it no longer embeds a product default.
- Added negative tests for missing and zero thresholds. The 0.02 test value is fixture data only and is not an approved production default.
- Updated Unit 11 documentation to state that production defaults and configurable bounds remain `OWNER_DECISION_REQUIRED`.
- Source correction commits: `13e1553904473c6b569649ad6d38af461ee3150e`, `e29f5aa037f6be1dc7e40e837336ed367483c823`, `dfdc9bbff47819f990860f18ba88ccdc3ef66c8c`, `e3bf4ac67e802e5d4ead931953c020f26c70f38b`.
- The previous head `fd5a712e64a1b0b89c5b1d7408561ae7e89ae6bd` had all five required workflow families running at last observation; those results cannot validate this correction. Fresh exact-head A0a/A0b/A0c/Unit 04/B02 verification is required after this append-only ledger commit.
- Unit 11 remains NOT ACCEPTED; no adapter count or acceptance scope is expanded by this governance correction.


## 2026-12-31 — Unit 11 evidence-gate bypass hardening

- Cross-file review found both public school evaluator entry points defaulted `input_status` to `READY`. Although documentation required callers to run the evidence gate first, omitting the status argument could accidentally produce a READY categorical finding without that gate result.
- Changed both `evaluate_school_signal` and `evaluate_indicator_school` defaults to `UNVERIFIED`; omitted gate status now returns `BLOCKED/UNAVAILABLE`.
- Updated fixture tests to pass `input_status="READY"` explicitly as a test precondition and added negative tests proving both APIs fail closed when the caller omits the gate result.
- Added documentation requiring production integrations to pass the actual upstream `evaluate_school_inputs` result; hard-coded READY is not an acceptable production substitute.
- Source/test commits: `91681ce5b16021a15fa248bcb7632ae1edfd4046`, `2987a8db748ed4fe2687c58df99347e5c96af71f`, `9c3e1e1b8e9ef6143163e556ec52aa0eeb58272e`, `88eaf0852ac225fa49a0a2a8965c131c8ebd4524`, `14c2185a006d28bff25ccd84438aec6e781ee231`.
- This is a safety/integration-boundary correction; it does not add adapters or change the 23/51 bridge count. Fresh exact-head A0a/A0b/A0c/Unit 04/B02 verification is required on the new final ledger head.
- Unit 11 remains NOT ACCEPTED pending adapter coverage, complete integration evidence, independent technical review and explicit owner acceptance.


## 2026-12-31 — Unit 11 acceptance-matrix synchronization

- Appended the Unit 11 implementation status to `docs/ACCEPTANCE-MATRIX.md` without rewriting historical acceptance records.
- The matrix records Unit 11 as **IN PROGRESS — NOT ACCEPTED**, 51 registered rules, 23/51 Unit 10 bridges, 28 adapter-required rules, prior exact-head CI evidence and the current verification boundary.
- Matrix synchronization commit: `858f45c246885a1b818c8eb5cc6c607efb9a37dd`.
- The matrix append changes the candidate tree. The resulting final ledger commit requires a fresh exact-head A0a/A0b/A0c/Unit 04/B02 workflow set; prior runs do not transfer.


## 2026-12-31 — Exact-head CI failure, fail-closed correction, and BSAM ALARYQY strategy definition

- Exact candidate `746a4ba0683fef8a4ce62fd8d070e54dae7e6834` produced:
  - B02 Analytics Tests run `52984254395`: SUCCESS; Unit 10 and Unit 13 jobs SUCCESS.
  - A0a `52984254431`, A0b `52984254384`, A0c `52984254357`, Unit 04 `52984254365`: FAILURE.
  - Four failures shared the same deterministic regression defect: `evaluate_indicator_school` still defaulted to `input_status="READY"`; two new negative tests correctly exposed that the previous default-hardening edit had changed only `evaluate_school_signal`, not the indicator bridge.
  - Regression output: 1,111 passed, 2 failed, 27 skipped, 1 warning. A0a D6 guard and its 14 isolated self-tests passed. Unit 04 point-in-time live-connectivity probe succeeded; its overall workflow failed because the shared backend regression failed. The 27 optional-live tests remain skipped/unverified.
- Corrected the actual public `evaluate_indicator_school` default to `UNVERIFIED` in commit `9647db0bf32c7ba5a12521bd0e65deed200bd77b`. No test was weakened; the failing negative tests remain as regression protection.
- Added the owner's approved proprietary name **BSAM ALARYQY** to the Unit 11 school specification, while retaining `owner.integrated_radar` as the compatibility code ID until a safe additive ID migration is tested.
- Added a distinct Unit 12 strategy definition `bsam.alaryqy.strategy`, version `1.0.0`, lifecycle `RESEARCH_ONLY`. It preserves 12 evidence families, contradiction handling, multi-timeframe and challenge checks, forecast outcome tracking and a pre-registered fair comparative-validation plan.
- Explicitly recorded the aspiration to outperform other schools as a research objective only. No superiority, probability, accuracy or profit claim is made without Unit 14 validation, Unit 19 calibration where applicable, out-of-sample comparative evidence and independent reproducibility review.
- Updated `docs/ACCEPTANCE-MATRIX.md` to record the school/strategy naming and non-acceptance boundaries. Matrix commit: `29ed4aed605da877ef5e55cf58b216c9cb4fb509`.
- Current final ledger append changes the candidate tree; rerun A0a/A0b/A0c/Unit 04/B02 on the new exact head. The previous failing runs and B02 success do not validate later commits.
- No merge, no acceptance of Unit 11/12, no paid services, no new dependency, no deletions, and no execution capability added.


## 2026-12-31 — B04 master-map synchronization and final-head verification

- Updated `docs/units/README.md` with dated cross-links and status for the BSAM ALARYQY school/strategy, preserving the historical plan text and clarifying the current limited implementation status.
- README synchronization commit: `37941e80b3920677dd8e02da580812933f773330`.
- The final ledger commit itself changes the tested tree; exact-head CI must complete on the resulting HEAD. No earlier workflow result transfers.
- Current scope remains additive and documentation/code focused across Units 10, 11 and 12. Unit 11 is not accepted; Unit 12 remains research/specification only; no predictive superiority claim is established.


## 2026-12-31 — PR #118 exact-head CI completion

- Tested PR head: `1e1c54f6b3915442a189e83a4627deecbbd464c7` (the exact current PR head at verification time).
- Required workflow families all completed SUCCESS on this SHA:
  - A0a Governance Gate — run `52985319143`; D6 guard, isolated positive/negative fixtures, governance ledger/map/exception validation, exact-main retrospective regression and candidate deterministic regression all completed successfully.
  - A0b HTTP Status Policy — run `52985319106`; focused HTTP policy tests and complete deterministic backend regression completed successfully.
  - A0c Source Provenance Gate — run `52985319104`; stream provenance tests and complete deterministic backend regression completed successfully.
  - Unit 04 Connector Tests — run `52985319093`; complete backend suite and point-in-time public REST/WebSocket connectivity probes completed successfully. This is a point-in-time probe, not proof of continuous LIVE service.
  - B02 Analytics Tests — run `52985319141`; Unit 10 indicator-engine and Unit 13 timeframe-engine deterministic test jobs completed successfully.
- Every job and step returned SUCCESS in the five runs above. These results apply only to SHA `1e1c54f6b3915442a189e83a4627deecbbd464c7`; they do not transfer to later commits.
- The workflow set does not by itself accept Unit 11 or Unit 12, prove the 28 adapter-required rules, establish calibrated probabilities, predictive superiority, profitability, or continuous LIVE coverage. Unit 11 remains IN PROGRESS / NOT ACCEPTED; Unit 12 remains RESEARCH_ONLY / NOT ACCEPTED.
- PR #118 remains DRAFT / OPEN / UNMERGED. No merge or unit acceptance is inferred.


## 2026-12-31 — PR #118 exact-head verification after ledger/matrix synchronization

- Exact tested PR head: `1c8899278fb3b88c1a7fabae13d51ed5d7135630`.
- A0a Governance Gate run `52987097855`: SUCCESS; governance-and-regression job completed all reported steps, including D6, isolated fixtures, governance validation, exact-main retrospective regression, candidate regression, report uploads and final integrity evidence.
- A0b HTTP Status Policy run `52987097930`: SUCCESS; focused HTTP policy and complete deterministic regression steps completed.
- A0c Source Provenance Gate run `52987097950`: SUCCESS; stream provenance and complete deterministic regression steps completed.
- Unit 04 Connector Tests run `52987097880`: SUCCESS; full backend suite and point-in-time public REST/WebSocket probes completed. This is not continuous LIVE evidence.
- B02 Analytics Tests run `52987097921`: SUCCESS; Unit 10 and Unit 13 deterministic jobs completed.
- All five required workflow families and their reported jobs/steps completed SUCCESS on this exact SHA. No test-count claim is made because raw pytest totals were not extracted in this verification step.
- These checks do not accept Unit 11/12, prove all 51 school rules are bridged (28 remain adapter-required), establish Unit 12 operational readiness, calibrated probabilities, predictive superiority, profitability or continuous LIVE coverage. Unit 11 remains IN PROGRESS / NOT ACCEPTED; Unit 12 remains RESEARCH_ONLY / NOT ACCEPTED.
- This append changes the candidate tree; rerun exact-head CI before treating the updated documentation tree as verified. PR #118 remains draft/open/unmerged.

## 2026-12-31 — PR #118 BSAM ALARYQY code identity and exact-head CI

- Added code-level school display name `BSAM ALARYQY`, strategy ID `bsam.alaryqy.strategy`, version `1.0.0`, status `RESEARCH_ONLY`; retained compatibility ID `owner.integrated_radar`.
- Added regression assertions for these identifiers. Code commit sequence: `30ba59d94275a2d7d3b160ea4c64785467098a03` (school constants), `d18653fd2b96eab0d19190c5e1edca90442bcb4c` (identity test; tested code head).
- Exact-head CI on `d18653fd2b96eab0d19190c5e1edca90442bcb4c`:
  - A0a run `52990752113` SUCCESS.
  - A0b run `52990752209` SUCCESS.
  - A0c run `52990752090` SUCCESS.
  - Unit04 run `52990752155` SUCCESS (full backend suite plus point-in-time public REST/WebSocket probes; not continuous LIVE).
  - B02 run `52990752089` SUCCESS (Unit10 and Unit13 deterministic test jobs).
- All reported jobs and steps completed SUCCESS. No test-count assertion is made because raw pytest totals were not extracted here.
- Scope remains limited: Unit11 IN PROGRESS / NOT ACCEPTED; 23/51 Unit10 bridges, 28 adapter-required; Unit12 RESEARCH_ONLY / NOT ACCEPTED. No superiority, calibrated probability, profitability, execution, or continuous LIVE claim.
- Documentation synchronization commits following the tested SHA require another exact-head CI pass; earlier evidence does not transfer. No merge or unit acceptance is inferred.


## 2026-12-31 — Final exact-head CI completion record for PR #118 (8ebc9e15)

- Exact tested SHA: `8ebc9e15b63228991f21010e1d9233bd9c42a222`.
- A0a Governance Gate `52991780042`: SUCCESS; every reported step completed successfully, including D6, governance validation, exact-main and candidate regressions, artifact upload and final integrity.
- A0b HTTP Status Policy `52991780045`: SUCCESS; focused policy tests and complete deterministic backend regression succeeded.
- A0c Source Provenance Gate `52991780163`: SUCCESS; stream provenance tests and complete deterministic backend regression succeeded.
- Unit 04 Connector Tests `52991780058`: SUCCESS; complete backend suite and point-in-time public REST/WebSocket and StreamEngine ticker-adapter probes succeeded. Continuity remains NOT PROVEN.
- B02 Analytics Tests `52991780127`: SUCCESS; Unit 10 and Unit 13 deterministic jobs succeeded.
- All five workflow families and all reported jobs/steps were SUCCESS on this exact SHA. Raw pytest totals are intentionally omitted because they were not extracted from the available result payloads.
- These runs do not accept Unit 11/12, do not prove 51/51 rule adapters, and do not establish calibrated probability, predictive superiority, profitability, execution or continuous LIVE coverage. Unit 11 remains IN PROGRESS / NOT ACCEPTED; Unit 12 remains RESEARCH_ONLY / NOT ACCEPTED.
- Subsequent docs synchronization commits `1b78dcfc5f10685c8a557d12a07127f1eb319ede` and `bd0d124df23382ed910220fa55f61fc5d81d9319` change the tree; the final resulting head must receive a fresh exact-head workflow set before it is described as fully verified. PR #118 remains draft/open/unmerged.
