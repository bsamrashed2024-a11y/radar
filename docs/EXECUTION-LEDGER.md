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


## 2026-12-31 — Unit 09 specification foundation created

- Created branch `spec/unit09-whales-onchain-foundation` from exact current-main SHA `b4ead64ba4615a46846111388c09605f89a3c053`.
- Added `docs/units/09-whales-onchain.md` and `docs/units/09-ACCEPTANCE-RECORD.md` as a documentation-only foundation for public on-chain and whale intelligence.
- Additively referenced Unit 09 in Unit 11 and Unit 12 specifications; synchronized the unit index, acceptance matrix and this append-only ledger.
- Reviewed existing `backend/radar/db/schema/sqlite/009_b03_intelligence.sql`, `backend/radar/connectors/smart_connection.py` and its tests. These are not a Unit 09 blockchain implementation; none were modified. Existing migrations remain untouched.
- No runtime adapter, schema migration, dependency, paid service, API/UI, alert, trade instruction or execution path was added.
- Unit 09 remains SPECIFICATION BASELINE ONLY — NOT STARTED / NOT ACCEPTED. Exact-head CI and owner review are pending.


## 2026-12-31 — PR #120 exact-head governance verification

- Exact source head `ca29d63a1d8ff418f56e2aaf7a7b003bf6117668`: A0a run `52988085399` completed SUCCESS; governance-and-regression job and all 17 reported steps SUCCESS.
- D6 guard, governance validation, retrospective main regression, full deterministic backend regression, artifact uploads and final repository-integrity evidence all completed successfully.
- This verifies only the documentation candidate and deterministic regression; Unit 09 remains specification-only, NOT STARTED / NOT ACCEPTED. No chain adapter, network support, live feed or wallet attribution is proven.


## 2026-12-31 — Unit 09 first runtime foundation (PR #123; acceptance pending)

- Implementation branch: `feat/unit09-onchain-observation-contract`; base main: `b4ead64ba4615a46846111388c09605f89a3c053`.
- Added pure domain package `backend/radar/onchain/` and immutable `OnchainObservation` contract.
- Preserves raw token quantities as integers and normalizes only with explicit decimals using Decimal; no float conversion or USD valuation.
- Separates block, first-seen, received, ingested and evaluated timestamps; rejects naive/non-monotonic timestamps.
- Adds chain/block/transaction/event identity, source and adapter provenance, payload digest, finality, completeness, freshness and explicit data state.
- Adds deterministic chain-scoped idempotency/observation identity and point-in-time availability based on first-seen + ingestion time.
- Explicitly prevents wallet identity and buy/sell intent inference; no transfer-direction interpretation.
- Added `backend/tests/test_unit_09_onchain_observations.py` with deterministic and negative cases (raw precision, identity, malformed hashes/numbers, timestamp validity, fixture/live isolation, reorg status, as-of availability).
- Exact implementation head before this documentation synchronization: `7ea4d9aa72d56cb3a80a0beb47d071fe68597ae5`.
- CI on that pre-synchronization head was still running at ledger append time: A0a `52994741179`, A0b `52994741342`, A0c `52994741155`, Unit04 `52994741211`. These runs do **not** verify the subsequent ledger/matrix/acceptance-record commit; rerun all required gates on the final exact head.
- No provider adapter, RPC access, migration, persistence, API/UI, paid service, USD valuation, wallet attribution, whale threshold, exchange-flow classification or LIVE claim is included in this increment.
- Unit 09 status: DOMAIN FOUNDATION IMPLEMENTED — CI PENDING / NOT ACCEPTED. Owner network/source scope, adapter, reorg replay, finality policy, downstream integration, review and explicit owner acceptance remain open.


## 2026-12-31 — Unit 09 implementation-head CI results (PR #123)

- Exact tested SHA: `0c56b6bf4f200220b648524b6fc27d9ef77a6bb2`.
- A0a run `52994861041`: SUCCESS; D6 PASS; exact-main retrospective regression **911 passed / 27 skipped / 1 warning**; candidate deterministic regression **930 passed / 27 skipped / 1 warning**; final repository clean.
- A0b run `52994861246`: SUCCESS; candidate deterministic regression **930 passed / 27 skipped / 1 warning**.
- A0c run `52994861058`: SUCCESS; candidate deterministic regression **930 passed / 27 skipped / 1 warning**.
- Unit04 run `52994861129`: both `unit04` full backend suite and `live-connectivity` point-in-time probe jobs SUCCESS. Connectivity is not continuous on-chain adapter proof.
- All four required workflow families completed SUCCESS on the exact implementation SHA. The 27 optional live-market skips remain UNVERIFIED, not passes; the one Python warning remains recorded.
- This verifies the domain contract/tests and regression only. Unit 09 remains NOT ACCEPTED; no blockchain adapter, network coverage, persistent storage, LIVE feed or wallet attribution is established.


## 2027-01-01 — PR #126 exact-head CI reconciliation (Unit 09 persistence + Ethereum ERC-20 adapter)

- Exact PR source head tested: `ffa7fc6aa200244f7c5d80c108f1f3b12adfb561`; PR #126 remains draft/open/unmerged.
- A0a Governance run `53134204597`: SUCCESS; D6 PASS; positive/negative governance fixtures and repository-integrity checks passed; exact-main baseline **911 passed / 27 skipped / 1 warning**; candidate regression **950 passed / 27 skipped / 1 warning**.
- A0b HTTP Status run `53134204584`: SUCCESS; complete deterministic regression **950 passed / 27 skipped / 1 warning**.
- A0c Source Provenance run `53134204577`: SUCCESS; complete deterministic regression **950 passed / 27 skipped / 1 warning**.
- Unit 04 run `53134204519`: SUCCESS; full backend suite and REST/WebSocket point-in-time connectivity jobs succeeded.
- Unit 06 run `53134204561`: SUCCESS; component, frontend/browser PWA, Gold API point-in-time proof, package and full-regression jobs succeeded; full regression **950 passed / 27 skipped / 1 warning**. Optional-live job was **SKIPPED**, not passed.
- B01 run `53134204635`: SUCCESS; Unit 07 **167 passed**, Unit 08 **157 passed**.
- The 27 optional-live market checks remain SKIPPED / UNVERIFIED. Public RPC adapter tests in the deterministic regression use fixtures; no external Ethereum RPC probe or continuous feed is claimed.
- These six workflow families validate the candidate head and its regression compatibility. Unit 09 remains **PARTIAL IMPLEMENTATION — NOT ACCEPTED** pending a separately controlled public RPC probe, deeper persistence/reorg/finality replay semantics, independent source/code review and explicit owner acceptance. No merge or scope expansion is authorized by CI.


## 2027-01-01 — Docs-synchronized head exact CI completed

- Exact PR #126 head validated: `b86038d86edab4a0954633ebd390cff7c940b2d1`.
- A0a Governance `53135528879`: SUCCESS; D6 PASS; candidate regression **950 passed / 27 skipped / 1 warning**.
- A0b HTTP Status `53135528884`: SUCCESS; **950 passed / 27 skipped / 1 warning**.
- A0c Source Provenance `53135528839`: SUCCESS; focused source/provenance suite **18 passed**; complete regression **950 passed / 27 skipped / 1 warning**.
- Unit 04 `53135528887`: SUCCESS; full backend job and REST/WebSocket connectivity job succeeded.
- Unit 06 `53135528901`: SUCCESS; component, frontend/browser PWA, Gold API point-in-time proof, integration job, package tests and full regression succeeded; full regression **950 passed / 27 skipped / 1 warning**. Optional-live job was **SKIPPED**.
- B01 `53135528795`: SUCCESS; Unit 07 **167 passed**; Unit 08 **157 passed**.
- The 27 optional-live market checks remain SKIPPED / UNVERIFIED. The Ethereum RPC adapter remains fixture-tested only; no external Ethereum RPC probe or continuous-feed claim.
- This confirms the docs-synchronized PR head did not introduce regression. It does not change Unit 09 acceptance: **PARTIAL IMPLEMENTATION — NOT ACCEPTED** pending controlled RPC probe, reorg/finality persistence replay, independent review and owner acceptance.


## 2027-01-01 — Integrated Units 09–12/22/23 runtime increment (PR #127)

- Cross-unit branch `integration/units-09-26`; latest strategy runtime adds Unit 12 `backend/radar/analytics/strategies.py` and tests `backend/tests/test_unit_12_strategies.py`.
- Unit 12 registry defines 12 distinct versioned strategy templates and evaluates explicit lineage-bearing conditions against Unit 11 OwnerSchoolResult. It rejects missing/duplicate/future/malformed evidence and blocks partial/conflicted school evidence.
- All otherwise-qualified strategy entries remain `BLOCKED_POLICY_REQUIRED`: an independently verifiable owner-approved risk-policy contract is not yet integrated. No caller-supplied string can authorize READY. No probabilities, returns, positions, leverage or order execution.
- Existing integrated path covers Unit 09 observation -> Unit 11 owner school -> Unit 22 read-only evidence context -> Unit 23 alert suppression; migration 014+015 reconciled without changing 001–013.
- Initial integrated CI identified stale migration expectations for additive migration 014 in `test_b01_writer.py` and `test_unit_02.py`; both expectations were corrected without production-schema rollback. Re-run exact-head gates required.
- Current Unit 12 runtime is PARTIAL / NOT ACCEPTED pending exact-head CI, strategy-to-signal adapter wiring, verified risk-policy contract, lifecycle/replay and integration with Units 14/19. Units 09–26 remain one integrated delivery target.


## 2027-01-01 — PR #127 integrated scanner runtime slice

- Added bounded read-only scanner orchestration in `backend/radar/scanner/opportunities.py`; test file `backend/tests/test_unit_18_scanner.py`.
- Scanner consumes Unit 11 owner-school evidence and Unit 12 strategy conditions, enforces maximum 500 targets, rejects duplicate targets and market mismatches, preserves all states, sorts deterministically, and builds scan identity from as-of + school/condition evidence lineage and states.
- No provider polling, candidate ranking, probabilities, order execution or LIVE claim. All otherwise-qualified entries remain blocked by Unit 12 risk-policy gate; eligible_count is zero until verified owner policy integration.
- Dedicated B04 CI workflow added for Units 09/11/12/18/22/23 cross-unit tests. Exact-head validation pending.
- Unit 18 status: PARTIAL RUNTIME — NOT ACCEPTED. Remaining source universe/adapters, scheduling, persistence, UI/alerts, rate limits, observability, independent review and owner acceptance.


## 2027-01-01 — Unit 18 integrated CI wiring

- Extended the existing B02 Analytics workflow to include scanner/AI/alerts/on-chain code paths and an explicit Unit 18 integration job running `test_unit_18_scanner.py` plus `test_integrated_09_11_22_23_pipeline.py`.
- This avoids depending on a brand-new workflow file that may not execute until merged. Exact latest-head CI evidence is pending.
- Unit 12 dedicated tests had previously passed on SHA `8fa9a679379c7e6bf44190afe4103aa912d93b02`: **17 passed**; Unit 10 **137 passed**, Unit 13 **30 passed**, Unit 07 **167 passed**, Unit 08 **157 passed**. These are historical component results, not validation of subsequent scanner code.


## 2027-01-01 — Unit 18 scanner fixture correction

- First B02 Unit 18 integrated scanner job on the prior head reported **4 passed / 1 failed**. Failure was in the test fixture: the expected partial-school target had accidentally been constructed with the default `partial=False`, so both targets correctly remained BLOCKED_POLICY_REQUIRED.
- Corrected only the test setup to pass `partial=True` for the ETH target; production scanner/strategy code unchanged. Re-run exact-head B02 required.


## 2027-01-01 — Unit 14 temporal validation foundation

- Added `backend/radar/backtesting/splits.py` and tests `backend/tests/test_unit_14_backtesting_splits.py`.
- Chronological UTC train/validation/test partitions, embargo enforcement, observed/available timestamp controls, late-arriving evidence exclusion, lineage preservation, deterministic order and duplicate record/evidence rejection.
- This is dataset-splitting infrastructure only; no trade simulator, fill model, fees/slippage/funding/borrow, benchmark or performance metrics are implemented.
- Existing B02 workflow extended with a Unit14 temporal split job. Exact latest-head CI pending.
- Unit14 remains PARTIAL TEMPORAL FOUNDATION / NOT ACCEPTED pending accepted strategy/cost contracts, fill simulator, survivorship controls, replay and owner acceptance.


## 2027-01-01 — Unit 19 research evidence scoring foundation

- Added `backend/radar/analytics/scoring.py` and tests `backend/tests/test_unit_19_scoring.py`.
- Requires explicit research-only weight profile; no default weights; weights must be finite and sum exactly to one. Aggregates only fresh READY family scores with same market/timeframe and evidence/source lineage.
- Missing/unverified/stale/conflicted/error evidence and blocking challenge flags suppress score output; duplicate evidence, future timestamps, cross-market mixing and unknown challenges fail closed.
- Output is RESEARCH_ONLY; confidence is UNCALIBRATED; probability is null. No predictive performance is claimed.
- Existing B02 workflow extended with Unit19 deterministic test job. Exact-head CI pending.
- Unit19 remains PARTIAL / NOT ACCEPTED pending verified owner policy, correlation/dependence controls, calibration and Unit14 out-of-sample linkage, reporting and owner acceptance.


## 2027-01-01 — Unit 21 bilingual core-view runtime slice

- Added Arabic/English dictionary, persistent locale, immediate switch, `document.lang` and `document.dir` handling, and accessible language toggle.
- Localized home, coin, alerts, Radar AI, legal/privacy and metals views including dynamic source/freshness/status labels. Navigation now fits five routes and adds visible keyboard focus styles.
- Unit21 remains PARTIAL / NOT ACCEPTED: dynamic-string audit, all-route no-mixed-language verification, accessibility/screen-reader, crypto detail screens, offline and device/PWA install acceptance remain pending.
- Exact-head frontend/browser CI is pending.


## 2027-01-01 — Unit 20 immutable listing evidence foundation

- Added `backend/radar/meme/listings.py` and `backend/tests/test_unit_20_listings.py`.
- Listing identity includes exchange/market and chain-qualified base/quote assets; source reference/hash and lifecycle timestamps are mandatory.
- Point-in-time reader excludes observations not yet source-seen/ingested/evaluated; exact replay deduplicates, changed payload under same observation ID fails closed, conflicting lifecycle statuses are surfaced, and equal symbols on different chains remain separate.
- No listing providers, token legitimacy/contract safety/holder/liquidity scoring, social integration, probability, ranking or buy/sell intent.
- Existing B02 workflow extended with Unit20 listing-contract job; exact-head CI pending.
- Unit20 remains PARTIAL / NOT ACCEPTED pending adapters, token risk evidence, cross-source corroboration, scanner integration, security review and owner acceptance.


## 2027-01-01 — Integrated batch expansion through Units 24–26

- Unit 24: added backend/tests/test_integrated_09_11_12_14_18_19_20_22_23.py, one vertical pipeline test across on-chain evidence, owner school, strategy, scanner, research score, AI context, alert suppression, listing evidence and backtest no-lookahead split.
- Unit 25: added backend/radar/security/redaction.py and focused tests for key/value credentials, bearer tokens, secret query parameters, PEM private-key blocks, nested sensitive keys and bounded recursion. This is a helper, not a complete security audit.
- Unit 26: added minimal Java WebView Android wrapper, Gradle build scaffold (AGP 8.7.3 / Gradle 8.9 / JDK17 / SDK35), asset-copy script and unsigned debug APK workflow. No signing key or paid build service. APK/device validation pending.
- Unit 21: Arabic/English locale infrastructure and core views now have persisted switching, RTL/LTR document attributes and translated metals statuses. First frontend validation failed because old workflow greps expected an Arabic title in home.js and a self-matching optional-live guard; corrected the title assertion to i18n.js and rewrote the guard to exclude its own check line. Exact-head rerun pending.
- Historical focused tests on prior code head: Unit12 17 passed; Unit18 scanner 5 passed; B04 cross-unit 22 passed (earlier suite); Unit14 4 passed; Unit19 6 passed; Unit20 6 passed; Unit10 137 passed; Unit13 30 passed; Unit07 167 passed; Unit08 157 passed. These component results do not replace latest-head full regression.
- Unit 09 remains fixture-tested for RPC adapter; no live Ethereum probe/continuous feed. Unit06 optional-live market checks remain skipped/unverified.
- Units 24/25/26 and Unit21 remain partial/not accepted pending exact-head workflows, device/security/full integration evidence and owner acceptance.


## 2027-01-01 — Security, UI, listing and Android refinements

- Unit20 lifecycle conflict semantics corrected to distinguish different-time status transitions from same-time contradictory states; origin/data_state alignment enforced.
- Unit25 redactor extended to generic token fields. A0a D6 flagged a synthetic credential-shaped URL literal in a test; fixture now constructs query key/value at runtime. Exact latest-head D6 pending.
- Unit21 metals count wording is locale-aware; Unit06 real-browser smoke now toggles Arabic→English→Arabic and verifies lang/dir and localized navigation. Exact latest-head browser result pending.
- Unit26 moved from direct file URL loading to AndroidX WebViewAssetLoader (HTTPS-like local asset origin) with file access disabled; added APK metadata/permission inspection and emulator install/launch smoke. Prior unsigned APK build succeeded before this hardening, but the current secure-asset build and emulator validation are pending.


## 2027-01-01 — Unit21 regression and Unit26 emulator runner correction

- Unit21 shell test failed in A0b/A0c/Unit04 because it expected the Arabic disclaimer literal in legal.js after text was moved into i18n.js. Updated the test to assert the disclaimer key is used by the route and Arabic translation exists in the dictionary. Latest exact-head regression pending.
- Unit06 real-browser frontend validation succeeded on preceding head, including Arabic→English→Arabic switch, lang/dir, nav label, metals fallback and freshness checks. Localized numeric formatting/missing-key fallback then tightened.
- Unit26 secure WebViewAssetLoader APK build succeeded; aapt verified package, SDK 23/35 and INTERNET-only permission. Emulator runner lacked KVM and refused software emulation; added ANDROID_I_WANT_MY_TCG=yes for a controlled software fallback. Emulator validation remains pending.


## 2027-01-01 — Unit09 controlled live Ethereum RPC probe

- Exact code head `5796088d899c502e82f8bca08f97b6a6f576a888`; B04 run `53142019277`, job `164561721360`: SUCCESS.
- Actual Unit09 Ethereum ERC-20 adapter queried PublicNode Ethereum mainnet with an explicit USDC contract allowlist, bounded five-block recent range and one confirmation.
- Result: `ONCHAIN_RPC_POINT_IN_TIME=PASS chain=1 range=26757569-26757573 observations=240 continuity=NOT_PROVEN`.
- B04 deterministic integrated suite: 75 passed. This is point-in-time external RPC evidence only; no continuity, archive, multi-chain, wallet attribution or whale-classification claims.


## 2027-01-01 — Unit23 opt-in and quiet-hours policy foundation

- Added `backend/radar/alerts/preferences.py` with an immutable preference contract and deterministic eligibility evaluator.
- Enforces explicit user opt-in, optional alert-type allowlist, valid IANA timezone, and quiet-hour windows including windows that cross midnight. Invalid/missing allowlist input fails closed.
- Evaluator accepts only a CREATED alert decision; SUPPRESSED decisions remain ineligible. The policy has no delivery, queue, retry, push, email, or external messaging side effects.
- Added `backend/tests/test_unit_23_alert_preferences.py` covering opt-in denial, allowlist missing/denied/allowed cases, same-day and midnight-crossing quiet hours, timezone conversion, invalid preferences and naive timestamps.
- Extended B04 path filters and test command to run Unit22 context tests and Unit23 candidate, store and preference tests together with the integrated pipeline.
- This is a policy foundation only. It is not persistent user preference storage, delivery infrastructure, notification permission/consent UI, retry logic or end-to-end notification acceptance. Unit23 remains PARTIAL / NOT ACCEPTED.
- Follow-up commits: `d0b7230`, `3c42afa`, `cb185a8`, `968dd49`, `e5ec373`, `7caf802`. Exact-head CI for the final follow-up head is pending.


## 2027-01-01 — Unit22 concrete read-only handler integration

- Added `backend/radar/ai/handlers.py` with an explicit registration adapter for the existing B01 `latest_orderbook` read service under the allowlisted `market.snapshot.read` tool name.
- Handler requires exact `market_id` and `source_id` arguments; rejects extra/missing arguments; delegates market/source validation to B01; projects a bounded response rather than exposing arbitrary database columns.
- Response explicitly preserves integrity state and always reports `freshness=UNASSESSED` and `production_eligible=false`. Depth is withheld unless B01 reports verified integrity. Missing observations return UNAVAILABLE, never fabricated market data.
- Added `backend/tests/test_unit_22_ai_handlers.py` for registration, invalid arguments, domain rejection, unavailable records, unverified-depth suppression and verified-integrity/freshness separation.
- B04 now includes these handler tests in the Unit22/23 integrated gate. This registers one concrete handler only; indicator/school/source/alert-history handlers, production composition, authentication/authorization and AI UI/provider integration remain outstanding. Unit22 remains PARTIAL / NOT ACCEPTED.
- Follow-up commits: `96a8dc0`, `7930840`, `a7e3fb2`, `fddf802`. Exact-head CI pending.


## 2027-01-01 — Unit22 handler validation correction and exact-head B04 pass

- On preceding head `d8a4427d110d06f7ae594b7b25c7a96f644fd159`, B04 run `53185509567` exposed one test-contract mismatch: the test used the globally forbidden `sql` argument, so the read-only policy correctly rejected it before the handler's exact-argument schema. The implementation's fail-closed behavior was correct; the test was narrowed to an unknown non-forbidden argument so it exercises the handler boundary itself.
- Corrective commit: `255d32d468815af92e4b4b61798d78be94cc4e40` (`test(ai): assert handler rejects unknown arguments after policy validation`). No production authorization or policy was weakened.
- Exact-head B04 run `53185678151`, job `164699257658`: SUCCESS; integrated Unit09–25 test command reports **129 passed in 0.96s**. HTML report uploaded as artifact `18419952251`.
- This confirms the targeted integrated deterministic suite only. It does not accept Units22/23 as complete and does not prove continuous/live data, production AI composition, alert delivery, or end-to-end app behavior. Remaining exact-head governance/regression and other workflow results are tracked separately.


## 2027-01-01 — Exact-head regression and connector validation update

- Exact tested head for this batch: `13c9afec7b5aa6f598b58770a480c6e83e79e687`.
- B04 cross-unit integration run `53185759731`, job `164699510966`: SUCCESS; 129 passed. Its bounded Ethereum RPC check returned `ONCHAIN_RPC_POINT_IN_TIME=PASS chain=1 range=26759395-26759399 observations=501 continuity=NOT_PROVEN` — point-in-time only.
- B01 run `53185759729`: Unit07 and Unit08 jobs both SUCCESS (limited-scope acceptance only).
- B02 run `53185759741`: Unit10, Unit12, Unit13, Unit14, Unit18, Unit19 and Unit20 jobs all SUCCESS.
- A0b run `53185759819`: deterministic regression SUCCESS; focused Unit03/06 tests 157 passed; full regression **1251 passed, 27 skipped, 1 warning**.
- A0c run `53185759753`: deterministic regression SUCCESS; Unit05 integration tests 18 passed; full regression **1251 passed, 27 skipped, 1 warning**.
- Unit04 run `53185759773`: backend test job SUCCESS; live-connectivity probe job SUCCESS as a workflow, but provider-level results are mixed and must not be interpreted as all exchanges healthy. Point-in-time probe: OK REST+WS for OKX, Coinbase, KuCoin, Gate.io, Bitget, MEXC and HTX; Binance geo-blocked (HTTP 451); Bybit REST 403 with WS first message OK; Kraken returned invalid REST payload with WS first message OK. Binance StreamEngine ticker timed out. No continuous uptime claim.
- Unit06 run `53185759743`: frontend validation, gold API proof job, component tests, integration tests and package tests SUCCESS. Targeted Unit06 suite: 140 passed, 27 skipped, 1 warning. Browser checks confirmed quote expiry at 90s, snapshot-envelope expiry independently, and fallback matrix for HTTP 500/502/503/504/429, timeout and invalid JSON. Full-regression job remained in progress at the time of this ledger update.
- A0a governance/full-regression job also remained in progress; no A0a acceptance is claimed until its final result and logs are inspected.
- Skipped tests remain skipped, not passes; optional live checks and continuous data remain unproven. Unit22/23 and the overall project remain partial/not accepted. No merge and no APK build.


## 2027-01-01 — A0a governance rerun completed

- Exact tested code head: `13c9afec7b5aa6f598b58770a480c6e83e79e687` (the later branch-head changes recorded below were documentation-only).
- A0a Governance Gate run `53185759786`, job `164700894298`: **SUCCESS**. The D6 change-control guard, isolated positive/negative fixtures, governance ledger/maps/exception validation, measured repository-state step, exact-main retrospective regression step, and complete deterministic backend regression step all completed successfully; final job conclusion is success.
- Reports uploaded: PR-head regression artifact `18420995663`; exact-main baseline artifacts `18420341415` and `18419953156`. The run also uploaded a PR-head report artifact `18419909539` in an earlier attempt before the rerun completed; the completed-run artifact is `18420995663`.
- No raw pytest total is asserted here because the job summary available in this check did not expose the report's pass/skip counts. The artifact is retained for independent inspection.
- This closes the previously pending A0a status for the tested code head only. It does not validate documentation commits made after that code head, does not prove live continuity, and does not accept Units 09–26 as complete. No merge or APK build.


## 2027-01-01 — Unit22 source-status read adapter and B04 correction

- Added `register_source_status_handler` in `backend/radar/ai/handlers.py`, registering the allowlisted `source.status.read` tool against the existing `SourceStatusRepo`.
- The adapter accepts exactly `source_id`, projects only status/latency/timestamps, withholds raw `last_error`, and explicitly reports `capability_status=NOT_ASSESSED`, `freshness=UNASSESSED`, `production_eligible=false`. A legacy status value such as `ok` is not upgraded to LIVE or SUPPORTED.
- Added three tests for safe projection, unknown source, and strict argument schema in `backend/tests/test_unit_22_ai_handlers.py`.
- First exact-head B04 run `53186923980` exposed a test mismatch: the test supplied globally forbidden `sql`, which the shared policy correctly rejected before the handler. It reported 131 passed / 1 failed. Corrected the fixture to use a non-forbidden unexpected argument; production policy and handler were not weakened.
- Corrected code head: `52806a7a798caaf0a50652c51e5ab65e5c509953`. B04 run `53187008257`, job `164703459762`: SUCCESS; **132 passed in 1.07s**. Controlled Ethereum RPC point-in-time probe: `ONCHAIN_RPC_POINT_IN_TIME=PASS chain=1 range=26759446-26759450 observations=607 continuity=NOT_PROVEN`.
- This adds one more concrete Unit22 read handler only. Indicator, school, alert-history handlers, production composition, auth/authorization, AI model/provider and UI integration remain outstanding. Unit22 remains PARTIAL / NOT ACCEPTED. Other exact-head gates are still running; no merge and no APK.


## Unit 22/23 alert-history read adapter — 2027-01-01

- **Exact tested code head:** `0b07b644b1fc8bc9a3cb68f52bd56a14e113500d` (PR #127 candidate; not merged).
- **Additive implementation:** `backend/radar/alerts/read_service.py` wraps the existing immutable Unit 23 alert-decision reader; `backend/radar/ai/handlers.py` registers the bounded `alert.history.read` tool. The handler accepts an explicit as-of timestamp, optional instrument filter and optional suppressed-record inclusion; it projects only a fixed set of persisted decision fields.
- **Safety behavior:** rejects naive/invalid timestamps and extra/unsafe arguments; expired records are omitted by the store; suppressed records are excluded unless explicitly requested; response always states `delivery_status=NOT_ATTEMPTED`, `delivery_claim=NONE`, `production_eligible=false`. It does not send, queue, retry or mutate alerts.
- **B04 exact-head result:** run `53187702380`, job `164705646433`: **135 passed in 0.87s**. Ethereum point-in-time RPC probe: `PASS`, 679 observations over the sampled range; continuity remains `NOT_PROVEN`.
- **Test correction history:** an earlier candidate run exposed missing test imports (not a production failure); imports were corrected additively and the exact head above passed the complete B04 selected integration suite.
- **Still not accepted:** Unit 22 remains partial; indicator/school context handlers, production composition, authentication/authorization, model/provider integration and UI remain outstanding. Unit 23 still lacks persistent user preference storage, consent UI and delivery/retry infrastructure.
- **Other exact-head gates at ledger update:** A0a queued; A0b/A0c and Unit 04/06 still running. Do not infer their results from prior heads. No merge, no APK, no continuous-live claim.


## 2027-01-01 — Unit 11 foundational school engine (append-only)
- Branch: integration/units-09-26; PR #127 remains open/unmerged.
- Added backend/radar/schools/engine.py, package exports, backend/tests/test_unit_11_school_engine.py and B02 job unit11-school-engine.
- Five research-only evaluators: SMA20/50 alignment, RSI zones, ROC sign, MACD configuration and ADX strength. Inputs are restricted to Unit 10 READY/versioned points with timestamp/provenance cutoffs; source/formula lineage is emitted; freshness is UNASSESSED and production eligibility false.
- ADX adapter corrected to consume Unit 10's values['adx'] field (not generic value).
- B04 on prior exact head 2b17177d940e6a496ee79a6454218be534d65794: 135 passed in 1.10s; point-in-time RPC probe 625 observations; continuity NOT_PROVEN. This is not the current code head.
- Current code head at this append: 9a0ec6b535854600af61404df45ce71952afb0de. B04 passed on this head. B02 Unit 11 job queued; no Unit11 pass claim yet. Other exact-head gates remain pending/in progress.
- Scope remains PARTIAL / NOT ACCEPTED (5/50 schools). No merge, no APK.


## 2027-01-01 — Unit 11 canonical registry reconciliation (append-only)
- Confirmed the authoritative registry is backend/radar/analytics/school_signals.py: SCHOOL_RULES has at least 50 unique versioned rule IDs, asserted by test_unit_11_school_expansion.py.
- Canonical layers: analytics.schools.py evidence eligibility; analytics.school_signals.py deterministic findings and Unit10/Candle bridge; analytics.owner_school.py integrated BSAM ALARYQY 12-family evidence orchestration.
- The newly added backend/radar/schools/engine.py is supplementary only, now namespaced prototype.* to avoid colliding with canonical IDs. Its 16 entries are not counted toward the 50.
- B02 Unit11 job now runs canonical expansion, indicator integration, evidence gate, owner-school tests, plus prototype regression. Exact-head result pending.
- Prior notes that described 5/50 or 16/50 as the canonical catalogue are superseded. Unit11 remains PARTIAL / NOT ACCEPTED because some canonical rules have no Unit10 adapter and multi-timeframe/invalidation/persistence gates remain open.


## 2027-01-01 — Unit09 B04 exact-head evidence (append-only)
- Exact PR #127 SHA: 83c76bfde851582a4ce40d443a642a3579b72818.
- B04 run 53190174765 / job 164713479292 SUCCESS: 174 passed in 1.05s, including Unit09 observations/store/PublicNode RPC fixtures and integrated cross-unit tests.
- Controlled Ethereum mainnet point-in-time probe PASS: blocks 26759577–26759581, 492 observations, continuity NOT_PROVEN.
- B02 Unit11 canonical registry/contracts job on the same SHA: 183 passed in 0.45s.
- These are scoped tests and one bounded point-in-time RPC sample, not continuous service or product acceptance. Other governance/connector/market gates were still running at ledger time. No merge, no APK.


## 2027-01-01 — Exact-head integrated gate closure (ef470103aee747d0225172dd6e12bb65b02e8953)

- A0a Governance Gate run `53191180153`: SUCCESS. Retrospective main baseline: **911 passed / 27 skipped**; full PR deterministic regression: **1309 passed / 27 skipped**. D6 governance, ledger/map validation and integrity checks completed successfully.
- A0b HTTP Status Policy run `53191180182`: SUCCESS; deterministic PR regression **1309 passed / 27 skipped**.
- A0c Source Provenance Gate run `53191180148`: SUCCESS; deterministic PR regression **1309 passed / 27 skipped**.
- Unit 04 Connector Tests run `53191180147`: backend and point-in-time public connectivity jobs SUCCESS. REST+WS both responded for OKX, Coinbase, KuCoin, Gate.io, Bitget, MEXC and HTX; Bybit WebSocket responded while REST returned HTTP 403; Kraken WebSocket responded while REST payload validation failed; Binance was geo-blocked (HTTP 451) and its StreamEngine ticker probe timed out. These are single point-in-time probes, not continuity or full adapter acceptance.
- Unit 06 Market Vision run `53191180179`: component, Gold API point-in-time proof, browser/PWA validation, integration, package and full-regression jobs SUCCESS. Full deterministic regression: **1309 passed / 27 skipped**. Browser freshness-boundary and fallback matrix checks passed. The 27 optional live market tests remain SKIPPED / UNVERIFIED; optional-live job was skipped.
- Unit 11 canonical school suite: **183 passed** in B02 run `53191180177`. Unit 09/strategy/scanner cross-unit B04 run `53191180183`: **182 passed**; Ethereum RPC point-in-time sample returned 380 observations, with continuity **NOT_PROVEN**.
- All results above belong only to the exact SHA stated in this entry. They do not grant owner acceptance or imply production readiness. Unit 09 remains PARTIAL; Unit 11 remains PARTIAL due missing adapters. Provider gaps and optional-live skips remain explicit.


## 2027-01-01 — Exact-head CI revalidation (6f02add5c0d0441c33fc119b6ed271ac4f979c4d)

All eight required workflows completed successfully on this exact documentation-updated head; no merge was performed:
- A0a Governance Gate run 53192416186: SUCCESS. D6 change-control, positive/negative fixtures, governance ledger/maps, integrity evidence passed; baseline regression 911 passed / 27 skipped; full PR deterministic regression 1309 passed / 27 skipped (1 warning).
- A0b HTTP Status Policy run 53192416122: SUCCESS. Focused HTTP policy suite 157 passed; complete deterministic regression 1309 passed / 27 skipped (1 warning).
- A0c Source Provenance Gate run 53192416115: SUCCESS. Stream provenance regression 18 passed; complete deterministic regression 1309 passed / 27 skipped (1 warning).
- Unit04 Connector Tests run 53192416117: SUCCESS. Live-connectivity probe completed. Point-in-time REST+WS succeeded for OKX, Coinbase, KuCoin, Gate.io, Bitget, MEXC and HTX; Bybit REST HTTP 403 with WS success; Kraken REST HTTP 200 but invalid payload with WS success; Binance stream ticker timed out. These are point-in-time results, not uptime or production certification.
- Unit06 Market Vision run 53192416100: SUCCESS. Component tests 140 passed; full regression 1309 passed / 27 skipped; browser checks confirmed 90-second quote expiry, independent snapshot-envelope expiry and fallback matrix (500/502/503/504/429, timeout, invalid JSON). Gold API proof is point-in-time only. Optional-live job was SKIPPED, not passed.
- B02 Analytics run 53192416107: SUCCESS. Unit11 canonical suite 183 passed; Unit12 strategy suite 17 passed; Unit13 timeframe suite 30 passed; Unit18 scanner 6 passed; Unit10, Unit14, Unit19 and Unit20 jobs SUCCESS.
- B04 integrated scanner run 53192416120: SUCCESS. 182 passed; Ethereum RPC point-in-time range 26759672–26759676 returned 890 observations; continuity NOT_PROVEN.
- B01 Acceptance Evidence run 53192416135: SUCCESS; Unit07 and Unit08 limited-scope evidence jobs SUCCESS.

Interpretation: these CI results prove deterministic test and bounded point-in-time behavior only. They do not close the documented coverage gaps, establish continuous LIVE feeds, validate all 51 school adapters, grant production eligibility, or constitute owner acceptance. Unit 09 remains PARTIAL; Unit 11 remains PARTIAL; Units 21–25 remain partial; Unit 26 packaging/device acceptance remains deferred. No APK was built.


## 2027-01-01 — Exact-head CI completion and Unit22 disposition (`b5a56359924430eaaa506686f1a3af9a522c63c2`)

All eight required workflows completed on this exact PR head; all required jobs concluded SUCCESS. The Unit06 optional-live job concluded SKIPPED (not passed). No merge or APK build was performed.
- A0a Governance Gate run `53193568270`: SUCCESS; D6 PASS, protected migrations 001–004 unchanged, no matching hard-coded credentials in added lines, dependency manifests unchanged. Full regression in the parallel Unit06 run: 1309 passed / 27 skipped / 1 warning.
- A0b HTTP Status Policy run `53193568367`: SUCCESS.
- A0c Source Provenance Gate run `53193568389`: SUCCESS.
- Unit04 Connector Tests run `53193568267`: SUCCESS for test suite and point-in-time REST/WS connectivity probes. Provider outcomes remain point-in-time only; they do not establish uptime or continuous availability.
- Unit06 Market Vision run `53193568336`: frontend/browser, component, package, integration and full-regression jobs SUCCESS; browser freshness boundaries and fallback matrix passed; 1309 passed / 27 skipped / 1 warning. Optional-live job SKIPPED.
- B02 Analytics run `53193568255`: all component jobs SUCCESS; Unit11 canonical school suite 183 passed; Unit10/12/13/14/18/19/20 jobs SUCCESS.
- B04 Integrated Scanner run `53193568361`: **182 passed**. Ethereum chain 1 point-in-time RPC probe covered blocks 26759719–26759723 and returned 642 observations; continuity remains `NOT_PROVEN`.
- B01 Acceptance Evidence run `53193568307`: Unit07 and Unit08 limited-scope evidence jobs SUCCESS; this does not expand their accepted scope.

Unit22 record added at `docs/units/22-ACCEPTANCE-RECORD.md`: PARTIAL / NOT ACCEPTED. Three concrete read-only handlers (market snapshot, source status, alert history) are covered, but indicator/school persisted read services, production composition/authentication, model/provider orchestration, and full UI remain open. Unit09 remains PARTIAL (single-chain point-in-time RPC, no continuity/reorg replay acceptance); Unit11 remains PARTIAL (canonical adapter coverage gaps). Units21–25 remain partial where documented; Unit26 APK/device acceptance remains deferred. These CI results are deterministic and bounded evidence only, not system acceptance.


## 2027-01-01 — Aroon cross-unit extension and exact-head CI (`47281bb4a76f16a0b86452cc7b278742fac6f87d`)

Implemented Unit10 Aroon (period configurable; closed-candle only; bounded 0–100 output; latest-equal-extreme tie rule; rolling lineage; gap reset) and connected its values to Unit11 canonical school `trend.aroon_state`. Added dedicated Unit10 warm-up/tie/gap/parameter tests and a Unit11 real-engine bridge test.

Exact-head workflows: A0a `53195240369`, A0b `53195240734`, A0c `53195240376`, Unit04 `53195240341`, Unit06 `53195240421`, B02 `53195240532`, B04 `53195240393`, B01 `53195240375` — all completed SUCCESS. Unit06 optional-live job was SKIPPED, not passed.
- A0a: D6 PASS; exact main baseline 911 passed / 27 skipped / 1 warning; PR deterministic regression 1313 passed / 27 skipped / 1 warning.
- A0b: focused HTTP policy 157 passed; deterministic regression 1313 passed / 27 skipped / 1 warning.
- A0c: stream provenance regression 18 passed; deterministic regression 1313 passed / 27 skipped / 1 warning.
- Unit06: component, frontend/browser, package, integration and full regression SUCCESS; full regression 1313 passed / 27 skipped / 1 warning. Gold API point-in-time proof SUCCESS; optional-live SKIPPED.
- B02: Unit10 **141 passed**; Unit11 canonical + integration suite **184 passed**; Unit18 **6 passed**; Unit12/13/14/19/20 jobs SUCCESS.
- B04: **182 passed**; Ethereum chain 1 bounded sample blocks 26759788–26759792, 720 observations; continuity remains `NOT_PROVEN`.
- B01: Unit07 and Unit08 limited-scope evidence jobs SUCCESS.
- Unit04: complete backend suite and live-connectivity probe jobs SUCCESS. Point-in-time exchange probe details: OKX, Coinbase, KuCoin, Gate.io, Bitget, MEXC and HTX REST+WS responded; Bybit REST 403 while WS responded; Kraken REST returned HTTP 200 with invalid payload while WS responded; Binance REST and WS were geo-blocked (HTTP 451). StreamEngine ticker probe received 9/10; Binance timed out, other nine received a ticker. These are one-time environment-specific probes, not continuous availability or full adapter acceptance.

Unit11 remains PARTIAL / NOT ACCEPTED: Aroon now has a real Unit10 adapter, but other canonical rules still require valid Unit10 adapters and full multi-timeframe/persistence/invalidation acceptance. Unit09 remains PARTIAL / NOT ACCEPTED (bounded Ethereum point-in-time sample only). Unit22 remains PARTIAL / NOT ACCEPTED. No merge, APK, release or continuous-LIVE claim.


## 2027-01-01 — Vortex cross-unit extension and exact-head CI (`9b2147449ef2e241bc13720b27ecd6478a67f4d2`)

Added deterministic Unit10 Vortex with configurable period (default 14), period+1 CLOSED-candle window, directional movement normalized by true-range sum, exact rolling lineage, gap reset and explicit `NO_VARIATION` on zero denominator. Connected its actual `vortex_plus`/`vortex_minus` values to Unit11 canonical `trend.vortex_state`. Combined with the prior Aroon extension, two additional canonical school rules now have real Unit10 adapters.

Exact-head workflows: A0a `53196347350`, A0b `53196347330`, A0c `53196347391`, Unit04 `53196347331`, Unit06 `53196347307`, B02 `53196347332`, B04 `53196347288`, B01 `53196347328` — all required jobs SUCCESS. Unit06 optional-live SKIPPED.
- A0a: D6 PASS; main baseline 911 passed / 27 skipped / 1 warning; PR regression 1318 passed / 27 skipped / 1 warning.
- A0b: HTTP policy 157 passed; regression 1318 passed / 27 skipped / 1 warning.
- A0c: stream provenance 18 passed; regression 1318 passed / 27 skipped / 1 warning.
- Unit06: browser/frontend, components, package, integration and full regression SUCCESS; 1318 passed / 27 skipped / 1 warning. Optional-live SKIPPED.
- B02: Unit10 **145 passed**; Unit11 **185 passed**; Unit12/13/14/18/19/20 jobs SUCCESS.
- B04: **182 passed**; Ethereum chain 1 bounded sample blocks 26759833–26759837, 668 observations; continuity `NOT_PROVEN`.
- B01 Unit07/08 limited-scope jobs SUCCESS.
- Unit04 full backend suite and point-in-time connectivity jobs SUCCESS. Probe remains environment-specific: Binance REST/WS HTTP 451 geo-block; Bybit REST 403 but WS responded; Kraken REST HTTP 200 invalid payload but WS responded; OKX/Coinbase/KuCoin/Gate.io/Bitget/MEXC/HTX REST+WS responded. StreamEngine received 9/10 tickers; Binance timed out and other nine responded. No uptime/continuity claim.

Unit11 remains PARTIAL / NOT ACCEPTED; many other canonical rules still lack real Unit10 adapters. Unit09 and Unit22 remain PARTIAL / NOT ACCEPTED. No APK, merge, release or continuous-LIVE claim.


## 2027-01-02 — Unit10/11 incremental adapter extension

Implemented Unit10 OLS linear-regression slope (default period 14; price-per-candle unit; exact bounded rolling lineage; gap reset) and bound its actual output to Unit11 canonical `trend.linear_regression_slope`. Focused B02 at code head `a4195dc8479b4e58d735b504bcbfabba9a8f15d8`: Unit10 147 passed; Unit11 198 passed. Unit12/13/14/18 succeeded; Unit19/20 still running at time of entry. No live-data or predictive-edge claim. Unit11 remains partial.


## 2027-01-02 — OBV slope volume-school adapter

Added a rolling OBV-slope indicator (default period 14) using directional volume deltas, explicit source-volume units, period+1 candle lineage, volume-semantics consistency checks and gap-reset behavior. Connected actual Unit10 output to canonical Unit11 `volume.obv_direction`. Tests include the registered-indicator warm-up matrix, bounded lineage, incompatible volume semantics and the canonical bridge. Exact code head `a6f721ce49ced3706cc6763a746f3861c003af2c`: Unit10 **150 passed**, Unit11 canonical + integration **199 passed**; B02 remaining Unit12/13/14/18/19/20 jobs SUCCESS. Unit11 remains PARTIAL / NOT ACCEPTED; other canonical adapters, persistence/replay/invalidation, multi-timeframe orchestration and owner review remain open.


## 2027-01-02 — true-range expansion volatility adapter

Added Unit10 `range_expansion`: current true range plus rolling true-range SMA, configurable period (default 14), explicit PRICE output, period+1 source-candle lineage (including prior-close dependency), contiguous-gap reset and `NO_VARIATION` handling. Connected the real outputs to Unit11 canonical `volatility.range_expansion`. Added warm-up, lineage, gap, flat-range and bridge tests. Exact code head `c4f5bdf2c730346c93007d34d8a1d6cc687907a8`: Unit10 **153 passed**, Unit11 canonical + integration **200 passed**; B02 Unit12/13/14/18/19/20 jobs SUCCESS. Unit11 remains PARTIAL / NOT ACCEPTED; other canonical adapters, multi-timeframe/persistence/replay/invalidation and owner review remain open.


## 2027-01-02 — ATR expansion volatility adapter

Added Unit10 `atr_expansion`, calculating Wilder ATR and its rolling average to provide both `atr` and `atr_sma` to canonical Unit11 `volatility.atr_expansion`. Recursive lineage is preserved from the start of the contiguous candle segment; warm-up requires two periods, and gaps restart the calculation. Tests cover the registered warm-up matrix, exact readiness boundary, recursive lineage, gap reset and school bridge. Exact code head `3cea91b8049ab76e73dcb444b3161059eee1e54d`: Unit10 **156 passed**, Unit11 canonical + integration **201 passed**; B02 Unit12/13/14/18/19/20 jobs SUCCESS. Unit11 remains PARTIAL / NOT ACCEPTED; remaining adapters, multi-timeframe persistence/replay/invalidation and owner review remain open.


## 2027-01-02 — volume oscillator school adapter

Added Unit10 `volume_oscillator` with configurable fast/slow volume means and signal period; output is percentage difference plus signal line. Volume unit/semantics are checked for each contributing window, zero slow-volume denominator fails closed, and lineage is bounded to slow+signal−1 candles. Connected actual values to canonical Unit11 `volume.volume_oscillator`. Exact code head `e8c0bd65cb3aa8fdf006a479036de2540d60c094`: Unit10 **159 passed**, Unit11 canonical + integration **202 passed**; B02 Unit12/13/14/18/19/20 jobs SUCCESS. Unit11 remains PARTIAL / NOT ACCEPTED; remaining adapters, persisted multi-timeframe evidence/replay/invalidation and owner review remain open.


## 2027-01-02 — accumulation/distribution slope adapter

Added Unit10 `ad_slope` using the accumulation/distribution money-flow multiplier and source volume, then calculated a rolling OLS slope over period+1 AD-line values. It enforces volume-unit/semantics consistency and preserves recursive segment lineage; zero-range candles contribute zero money-flow volume. Connected the actual output to canonical Unit11 `volume.accumulation_distribution`. Exact code head `d6fddd0990933bfaa87ea3ecf914cbd7faec3b27`: Unit10 **162 passed**, Unit11 canonical + integration **203 passed**; B02 Unit12/13/14/18/19/20 jobs SUCCESS. Unit11 remains PARTIAL / NOT ACCEPTED; other missing adapters, persistence/replay/invalidation, multi-timeframe orchestration and owner review remain open.


## 2027-01-02 — Exact-head integrated verification (`bf732c5c4d70c6b5940ffa475b56df5884d89116`)

The documentation/integration head was revalidated after the Unit10/11 adapter batch. The tested implementation head for the incremental indicator work is `d6fddd0990933bfaa87ea3ecf914cbd7faec3b27`.

All eight required workflow families completed successfully on the exact head:
- A0a `53248436921`: D6 PASS; main baseline **911 passed / 27 skipped / 1 warning**; PR regression **1356 passed / 27 skipped / 1 warning**.
- A0b `53248436981`: HTTP policy **157 passed**; regression **1356 passed / 27 skipped / 1 warning**.
- A0c `53248437037`: provenance **18 passed**; regression **1356 passed / 27 skipped / 1 warning**.
- Unit04 `53248436923`: complete backend suite and point-in-time live-connectivity jobs SUCCESS.
- Unit06 `53248436970`: component, Gold API live proof, frontend, integration, package and full regression jobs SUCCESS; full regression **1356 passed / 27 skipped / 1 warning**. Optional-live job was **SKIPPED**, not passed.
- B02 `53248436914`: Unit10 **162 passed**; Unit11 canonical/integration **203 passed**; Unit12/13/14/18/19/20 jobs SUCCESS.
- B04 `53248436975`: cross-unit suite **185 passed**; Ethereum chain 1 bounded sample returned **504 observations**; continuity remains `NOT_PROVEN`.
- B01 `53248436910`: Unit07 and Unit08 limited-scope evidence jobs SUCCESS.

This is deterministic regression and bounded probe evidence only. Optional-live remains skipped; on-chain continuous coverage/reorg replay, full Unit11 adapters and acceptance, Unit22 persisted indicator/school readers and production composition, and other unit-specific acceptance gaps remain open. No APK build, merge, release or full-system acceptance.


## 2027-01-02 — PPO indicator and school adapter exact-head evidence

Added Unit10 Percentage Price Oscillator (`ppo`, defaults fast=12/slow=26/signal=9), percent output, slow-EMA zero-denominator fail-closed behavior, recursive contiguous-segment lineage and gap reset. Connected the actual PPO output to Unit11 canonical `momentum.ppo_state`. Exact PR head `42026cf1cc1b37e1e8c8780cad1a4aa83d80c5b6`; B02 run `53292284603` SUCCESS: Unit10 **165 passed**, Unit11 canonical/integration **204 passed**; Unit12, Unit13, Unit14, Unit18, Unit19 and Unit20 jobs SUCCESS. B04 `53292284619` SUCCESS; B01 `53292284615` SUCCESS for limited-scope Unit07/08 only. A0a/A0b/A0c, Unit04 and Unit06 full-regression were still in progress when this entry was recorded; no closure claim for those gates. Unit11 remains PARTIAL / NOT ACCEPTED; this is deterministic calculation evidence, not live data, production acceptance or predictive edge.


## 2027-01-02 — Exact-head revalidation on `6eba5c09046ed7bdc74fbba2584427cbc4207e08`

All required workflow families completed on this exact documentation head: A0a run `53292498794`, A0b `53292498780`, A0c `53292498844`, Unit04 `53292498851`, Unit06 `53292498843`, B02 `53292498808`, B04 `53292498814`, and B01 `53292498849`. A0a/A0b/A0c/Unit06 full regression each report **1360 passed / 27 skipped / 1 warning**; A0a D6 PASS. B02: Unit10 **165 passed**, Unit11 **204 passed**, Unit12 **17 passed**, Unit13 job SUCCESS, Unit14 **4 passed**, Unit18 **6 passed**, Unit19 **6 passed**, Unit20 **6 passed**. B04 cross-unit suite **185 passed**; bounded Ethereum chain 1 sample blocks 26764320–26764324 returned 409 observations, continuity `NOT_PROVEN`. B01 Unit07 **167 passed** and Unit08 **157 passed**, limited scope only. Unit04 backend suite and point-in-time connectivity job SUCCESS. Unit06 optional-live job **SKIPPED**, not passed. These results do not close unit-level acceptance gaps or prove continuous LIVE operation. No APK build, merge, release, or owner acceptance.


## 2027-01-02 — TRIX Unit10/11 incremental implementation (CI pending)

Added Unit10 triple-EMA TRIX (default period 15, percentage output, recursive lineage and gap reset) and connected it to Unit11 canonical `momentum.trix_direction`. Added tests for warm-up, an independent triple-EMA formula oracle, gap reset, lineage, invalid parameters and the cross-unit bridge. Latest implementation/test head: `0f9d91e05b6fc848c9c143e6bf9157b6ce2086b4`. GitHub Actions returned no workflow runs for this exact SHA on either pull_request or push event at verification time. Therefore this change is **UNVERIFIED / CI PENDING**; no local or CI pass count is claimed. Unit10/11 acceptance boundaries remain unchanged.


## 2027-01-02 — TRIX CI failure diagnosis and corrective test commit

GitHub Actions on PR head `4570f6f3037d392ed3cdb83d8180cacb2be55220` completed with Unit10 failing **1 test / 168 passed**; A0c regression failed the same single assertion (**1 failed / 1364 passed / 27 skipped / 1 warning**), and A0b regression failed identically. The mismatch was confined to the test oracle's strict Decimal equality after serialization (engine: `0.1870339009576653046191076220`; oracle: `0.1870339009576653046191075705`). Updated only the TRIX test to allow `1e-25`, consistent with the established PPO serialization-tolerance test; no production calculation or prior migration was changed. Corrective commit `030812876bd8e098524bac43717d0d9dddba8dbf`. B02's Unit11/12/13/14/18/19/20 jobs succeeded on the failing head; B01 and B04 workflows succeeded. Unit04 and Unit06 were not green at this checkpoint (Unit04 backend job failure; Unit06 pending), and A0a/A0b/A0c failed due the TRIX assertion. The correction is **NOT YET VERIFIED** until all exact-head gates rerun. No APK, merge, or acceptance.


## 2027-01-02 — Unit10 DPO and Unit11 adapter implementation

Implemented DPO with period 20 default and configurable period: `close[i - (period // 2 + 1)] - SMA(close, period)[i]`; output unit PRICE. Readiness starts at `period - 1 + displacement`; dependency lineage is exactly the SMA window because the displaced close is within it. Added gap-reset, invalid-parameter, formula/lineage and school-bridge tests. Connected actual output to `momentum.dpo_regime`. Code/test commits: `870f22e55f6b71482f2c0e3f0194b6979d7299fe`, `8542b5bdf20713c74cf7e71926b1da85be816dc6`, `7fdccc54e1e86dc35dab24e888d095410dae27d3`, `3866783618344217fe8893a28518ca7113749b3c`, `14b7b23d403a0c995858727fdf071efa0b4df72a`. Exact-head Actions verification pending; no pass count is asserted.


## 2027-01-02 — Awesome Oscillator Unit10/11 increment

Implemented Awesome Oscillator using fast/slow SMA of median price (defaults 5/34), PRICE output, exact slow-window lineage, warm-up, gap reset and strict fast<slow validation. Connected actual output to canonical `momentum.awesome_oscillator`. Added formula/lineage/gap/parameter and school bridge tests. Commits: `0dc11658f2326e77c915b6c942557189e363b188`, `5dbe35a9911fcbe1eab5b126475fe2c140db0525`, `9fabe8f644cff9a4b2cc5940a78ba0f7f4592cbb`, `4c90656fa2e774d21802bada4fdfaa85da031f83`. Verification pending; no pass count claimed.


## 2027-01-02 — Cross-unit regression fixes (exact-head verification pending)

PR head `f1d13de62fca2c8a080b90c41404696ff2f14d9f` exposed two deterministic failures in A0b/A0c/Unit04 regression: (1) Awesome Oscillator test oracle used default Decimal precision and strict equality against the engine's 28-digit rounded result; (2) the DPO Unit11 adapter was missing from the shared bridge, causing the integration test to fail closed. Fixed by adding the actual DPO `IndicatorPoint` mapping in `school_signals.py` and using a bounded `1e-26` tolerance only in the AO test. No production AO formula changed. Fix commits `39e42778c374dd9c8317ebb9fc66ab899023bb69` and `24d5d006311a502220a77e807263cb18ba433417`. On the first failing head: A0c regression 2 failed / 1371 passed / 27 skipped; A0b regression had the same two failures / 1371 passed / 27 skipped; Unit04 backend suite had the same two failures; Unit04 live-connectivity job succeeded. Latest head is `24d5d006311a502220a77e807263cb18ba433417`; exact-head workflows are pending/in progress, so fixes remain UNVERIFIED until fresh Actions complete. No APK or merge.


## 2027-01-02 — CI follow-up: AO Decimal tolerance and external RPC isolation

Exact-head Actions for `c572a1d08eb6ac69dd99b67590fd3b90d4f2b02b` found one Unit10 failure: AO oracle difference `4.1e-26` against the too-tight `1e-26` tolerance (**1 failed / 174 passed**). Full regression inherited that same single failure (Unit06 **1 failed / 1372 passed / 27 skipped**); A0b/A0c/Unit04/A0a also failed their full deterministic regression on the same assertion. Corrected only the AO test tolerance to `1e-25` in commit `5a793cf91fea393e76db06fb2a6c2bb3163c618b`.

The B04 bounded public Ethereum RPC probe returned HTTP 403 from its external endpoint. This is provider/environment unavailability, not a deterministic code-test failure. Updated `.github/workflows/b04-integrated-scanner.yml` to catch only `EvmRpcError`, emit `ONCHAIN_RPC_POINT_IN_TIME=UNAVAILABLE` (never PASS), and continue to the deterministic cross-unit suite; successful probes still emit PASS with `continuity=NOT_PROVEN`. Workflow change commit `39ad74d95ea7ebd7b4a35040829a84946513278a`. Fresh exact-head Actions evidence is pending; no new gate pass is claimed. The earlier run's B01 Acceptance Evidence succeeded; Unit06 optional-live was skipped. No APK or merge.


## 2027-01-02 — Unit10 Fisher Transform and Unit11 canonical bridge

Implemented Unit10 `fisher` (period 10 default) using rolling median-price range normalization, recursive smoothing/clamping, Fisher logarithmic transform, and previous Fisher output as trigger. Flat rolling ranges fail closed with `NO_VARIATION`; warm-up requires a previous Fisher value; lineage is recursive over the contiguous candle segment and resets at gaps. Added independent recurrence/trigger, readiness, lineage, flat-range, gap and invalid-parameter tests. Connected actual values to Unit11 canonical `momentum.fisher_state` and added cross-unit assertions. Commits: `dca540cede580d288c3722db457912c866fcbaae`, `6f94865a8c2674b6a861f46d83d91914ee9e3e5a`, `714f38a7413e59ece50035eb1252181462061563`, `1cafa8f61fe5e8c46bfd7edc69918d599b7a6e1a`, `25ea9800ff691b29f54dd0b6078655337dd471fd`. Exact-head Actions pending; no pass count asserted. Unit10/11 acceptance remains PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Fisher verified; Ultimate Oscillator added

Fisher test oracle correction verified at exact PR head `a4ba82ecd2284f30da76347793b740bb55f5864e`: B02 `53296921222` SUCCESS (Unit10 **179 passed**, Unit11 **208 passed**, Unit12/13/14/18/19/20 jobs SUCCESS); B04 `53296921213` SUCCESS (**185 passed**) and point-in-time Ethereum probe **343 observations** at blocks 26764524–26764528, continuity `NOT_PROVEN`; B01 `53296921214` SUCCESS for limited-scope Unit07/08 only.

Added Unit10 Ultimate Oscillator (7/14/28 default periods), weighted buying-pressure/true-range formula, output bounds/unit, zero-range status, period order, period+1 lineage and gap handling. Connected actual output to Unit11 canonical `momentum.ultimate_oscillator`. Added formula/warm-up/lineage/edge/bridge tests. Commits: `c1ae47fbc1248a774f27d7c5208c9d0ef4ecb0f7`, `987643097f5c2a9b4ab38a33a3ff2551791452a0`, `e330cb9dd2183e37156ff5452b68d8f044efc9f2`, `29be914dfecbd6faee6102551bac915685625550`. New exact-head CI pending. Unit10/11 remain PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Unit10 Ultimate Oscillator and Force Index / Unit11 bridges

Added Ultimate Oscillator with 7/14/28 defaults, buying-pressure/true-range ratio windows and weighted 4:2:1 aggregation; zero denominators fail closed, output is `INDEX_0_100`, periods are order-validated and lineage includes the preceding close dependency. Connected to `momentum.ultimate_oscillator`. Added Force Index with EMA of close-change × source volume, period 13 default, explicit `PRICE_TIMES_SOURCE_VOLUME` unit, volume-unit/semantics consistency guard and recursive segment lineage/gap reset. Connected to `momentum.force_index`. Added formula, warm-up, lineage, flat/zero-range, gap, parameter, volume semantics and cross-unit tests. Commits: `c1ae47fbc1248a774f27d7c5208c9d0ef4ecb0f7`, `987643097f5c2a9b4ab38a33a3ff2551791452a0`, `e330cb9dd2183e37156ff5452b68d8f044efc9f2`, `29be914dfecbd6faee6102551bac915685625550`, `0ae524885fd3df63f91896a92b6937fae76c423f`, `2d8916ebf0d1be32411e29ea509919ecaeb57236`, `8a72bd880fcf2acdedac913dcb86bdaf5031a86a`, `0a03c4a937024fa046990946514657af9244cdec`. Exact-head CI pending; no pass count asserted. Unit10/11 remain PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Unit22 persisted indicator/school evidence path

Added SQLite migration 017 with append-only Unit10 indicator snapshots and Unit11 school findings, evidence-reference join table, lookup/as-of indexes, and UPDATE/DELETE protection triggers. No legacy migration or `indicator_values` table was changed; legacy indicator values are not exposed as verified evidence. Added snapshot writer/read functions and `AIEvidenceReadService`, retaining formula ID/version, parameters, market/source/timeframe/candle identity, source/received/evaluated timestamps, status/value/unit, input candle IDs and full provenance, origin/data/capability states. School finding writes require persisted indicator snapshots with exact same candle identity and write atomically using SAVEPOINT. Added allowlisted read-only handlers `indicator.snapshot.read` and `school.findings.read`, bounded to 50 rows and timezone-aware as-of queries; production eligibility remains false and freshness is not inferred. Added tests for round-trip, idempotency, append-only behavior, identity mismatch, evidence links, as-of and handler safety. Added the new test file to B04 CI. Commits: `639ce514988ae3ed62b274db3fbf701cc51c26bd`, `276826bb30e7f403a79776ef4db3405b35121761`, `2b2f8e8a4bf626115322e8af2e3139214d4623bc`, `96496f7661f1a11b6c0e288877b6ff03ca4d28a8`, `ce2bbab3dc8991b7be51e2b15df46066408f1ff6`, `6e8641b66426924c9d6738b1389fd8fbd375649d`, `239fcd201b6dae3eae8bfabb72d3cf4e0ca306e2`, `1e367aa4bd9564056a9145450156be857bd07880`, `579a4c251ba3e03a479e597f21c47b7466b7c7a1`, `d7e76545be15028acfa2c9d0c075957c76b8e137`. Exact-head CI pending; Unit22 remains PARTIAL / NOT ACCEPTED. No model integration, authenticated production composition or full UX is claimed.


## 2027-01-02 — Unit22 B04 verification; additive migration test expectations corrected

B04 exact-head run `53298364450` on `f1d27fdd4e88915ee9994345137610d52da9508b` SUCCESS: **190 passed**, including Unit22 persisted indicator/school evidence storage and read-handler tests. Controlled Ethereum public RPC probe PASS at blocks 26764589–26764593 with 559 observations; continuity `NOT_PROVEN`.

A0b run `53298364468` failed one unrelated migration inventory assertion: `test_unit06_migration_preserves_existing_and_additive_tables_after_b03` expected 80 tables but migration 017 additively creates 3 more (actual 83); focused tests otherwise **156 passed**. B01 run `53298364410` failed four assertions in Unit07/08 migration tests because expected migration list ended at 016; actual additive chain includes 017. Updated test expectations only: Unit06 table count 83, migration chain 001–017, and upgrade expectations 007–017. Commits `31035b2df478a961bd3ba2027a0296977baa2a12`, `6d3bde2cba985669bdffdeb0c647f81c20f1a431`, `9fca40fee2eff389ae2d564065a9aa9fa7f2b647`, `f8f27dcb420212d6d4c343dfd53f0fb8e3698e5a`. No existing migration was edited; fresh exact-head Actions pending. Unit22 remains PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Unit10 KST and Unit11 KST school bridge

Implemented the Know Sure Thing oscillator as four weighted, smoothed ROC components (10/15/20/30 ROC; 10/10/10/15 SMA; weights 1/2/3/4) plus 9-period signal SMA. Added parameter-order validation, 52-candle warm-up, exact bounded lineage and gap-reset behavior. Added independent formula/signal/lineage/validation tests and connected actual KST values to Unit11 `momentum.kst_state`. Commits: `72dc870edf8ccae8fb1208c1c6c78e5fc643cda9`, `6bf86ee3384b16ba2233a32a043303b0bd8ddebb`, `41dbb73fad6ed147a5b7ff0f6cbc45bf170e9df6`, `63f2ebccf3b3ad7b3df275bab415c24353ef74d7`. Exact-head Actions pending; no pass counts claimed. Unit10/11 remain PARTIAL / NOT ACCEPTED.


KST dependency audit correction: the signal SMA's earliest KST component depends on the first close used by the 30-period ROC. The first fully ready default output is index 52 (53 candles, zero-based), and its lineage now retains all 53 source candles. The independent test oracle was updated to assert this full dependency window. Fix commits: `281fff3dbc42d9bfa8dcc636c8e53266f96bea82`, `ade48ed7ca0800bcf4415f1f4caf9d79677c86a2`. Exact-head CI pending.


## 2027-01-02 — Unit22 context assembly and nested tool-boundary hardening

Added bounded `radar.ai.read-only.v1` context assembly: user intent remains separate from evidence and retrieved data; evidence is checked against as-of time and unique IDs; retrieved text is marked inert untrusted material; policy explicitly disallows policy override, write actions, and unsupported LIVE/confidence claims. Added size/count bounds. Generic read-tool validation now recursively rejects nested unsafe keys and excessive nesting, and handlers receive deep-copied arguments. Added targeted Unit22 tests. Commits: `4239c9b832f1065126382b6b6f1333bed42dace7`, `ee1e7615bc2f9d7b49cef66456b14900f2318f35`, `fe1ea1799f0eec8d0cedecb7bd8fb3b06cea415f`, `63a7cabeca023291524875c42b077553950cc631`. No model/provider or authentication integration is claimed; Unit22 remains PARTIAL / NOT ACCEPTED pending exact-head CI and remaining acceptance requirements.


## 2027-01-02 — Unit25 automated security workflow gates

Added GitHub CodeQL `security-extended` static analysis for Python/JavaScript with least-privilege permissions and a Dependency Review pull-request gate that fails on HIGH/CRITICAL dependency changes. No paid service or credentials introduced. Workflow commits: `0d7cd38a28d0d02719266f4980b51857179085c5`, `669a23a203b6a9a47bd9cb7ff638238aade36a10`. Scan evidence pending; Unit25 remains PARTIAL / NOT ACCEPTED pending findings review and broader security acceptance.


## 2027-01-02 — Unit25 pip-audit remediation

First free pip-audit run detected advisories in `python-dotenv==1.0.1`, `pytest==8.3.3`, and transitive `starlette==0.38.6`. Updated to `python-dotenv==1.2.2`, `pytest==9.0.3`, `pytest-asyncio==1.5.0`, and `fastapi==0.170.9` (patched Starlette dependency floor >=1.6.0). Removed the Dependency Review workflow after its first run confirmed GitHub Dependency Graph is disabled on this repository; replaced it with `pip-audit --strict -r backend/requirements.txt`. Requirements commit `2812199b37380caec2ed56c5ac8856e4c44d685b`; workflow commits `cad6be4c3a82e1a8f37a9b3078725ea2c4ff0729`, `3afb0293c894dc7bf38270a12068425b4a038add`. Clean audit and post-upgrade test regression pending; no security gate marked passed.


## 2027-01-02 — D6-02 explicit dependency-review enforcement

The A0a D6 guard originally rejected every dependency manifest edit even when a cost/dependency review existed. Added a machine-checkable `docs/DEPENDENCY-REVIEW.md` section requirement for the exact changed manifest, requiring APPROVED decision, zero-cost impact, recorded project-wide implementation delegation, security evidence, compatibility evidence and rollback. Added positive/negative isolated D6 fixtures and made governance validation require the dependency-review artifact. This permits reviewed upgrades while preserving fail-closed behavior when the review is absent/incomplete. Commits: `8469a4076231e547da09ba72061c5e5f02eef199`, `99913def9eaee308c721d409d4d4df59f02aaabd`, `ebb34e31f5c198564fef5cfaf38c3dd34871d541`, `3fab8322b68940ccafd0737e38f3f1cff69479b9`, `6a839fcf585fc93e5ea7ecd86ee5e8c18c7fb3bd`. Exact-head A0a and D6 self-tests pending; Unit25 remains PARTIAL / NOT ACCEPTED.


A0a follow-up: the dependency review gate and all 16 isolated D6 fixtures passed on head `d7cda598e8fa62ea4b772b5b38db0cea0438354c`, but the workflow's later integrity step still required `backend/requirements.txt` to be unchanged and therefore contradicted the new approved-review path. Replaced that stale assertion with a second execution of the D6 guard, so dependency changes pass only with the machine-checked review record. Workflow fix commit: `4fb68c847fdd97bd348aee3f4db630a9a4357928`. Exact-head A0a rerun pending.


## 2027-01-02 — Exact-head validation after dependency remediation and Unit22 hardening

Exact PR #127 head: `606902ab8663fdd1ff61a864c4bcb0153faffa56`.
- A0a run `53301979624` SUCCESS: D6 PASS; 16 isolated D6 cases PASS including reviewed dependency-manifest allow/deny; governance validation PASS; baseline regression 911 passed / 27 skipped; PR regression **1401 passed / 27 skipped / 1 warning**; final repository status clean.
- A0b run `53301979531` SUCCESS: focused HTTP policy 157 passed; full regression **1401 passed / 27 skipped / 1 warning**.
- A0c run `53301979596` SUCCESS: focused provenance 18 passed; full regression **1401 passed / 27 skipped / 1 warning**.
- Unit04 run `53301979577` SUCCESS: deterministic Unit04 and live-connectivity jobs SUCCESS; point-in-time/provider-specific evidence only, no continuity claim.
- B01 run `53301979602` SUCCESS: Unit07 and Unit08 limited-scope evidence jobs SUCCESS.
- B02 run `53301979567` SUCCESS: Unit10 **187 passed**, Unit11 **211 passed**, Unit12 17 passed, Unit13 30 passed, Unit14 4 passed, Unit18 6 passed, Unit19 6 passed, Unit20 6 passed.
- Unit06 run `53301979524` SUCCESS: component, frontend, integration and package jobs SUCCESS; full regression **1401 passed / 27 skipped / 1 warning**; optional-live SKIPPED; Gold API evidence remains point-in-time.
- Unit25 pip-audit run `53301979664` SUCCESS: **No known vulnerabilities found** in pinned backend requirements after the four existing dependency pins were upgraded.
- Unit25 CodeQL run `53301979510` SUCCESS: Python/JavaScript security-extended analysis completed and SARIF uploaded. Workflow success is not interpreted as zero alerts; findings require review in GitHub Security.
- B04 run `53301979563` was still pending/no job at inspection. The immediately prior head `a7ef5d59046c786fe37da6249ef48ad87cd8fe34` had B04 run `53301653661` SUCCESS with **197 passed**; Ethereum point-in-time probe returned 616 observations, continuity NOT_PROVEN. Await current-head B04 rerun.

This evidence does not grant owner acceptance, production eligibility, continuous LIVE coverage, complete Unit22 conversational/authenticated product, or Unit26 delivery acceptance. No merge or APK build.


## 2027-01-02 — Exact-head full CI confirmation (all configured workflows successful)

Exact PR #127 head: a0d517c811ebb9db3ff4e45ed8e3083b658ab79d.
- A0a 53302484816 SUCCESS: D6 PASS; 16 isolated D6 fixtures PASS; governance validation PASS; baseline regression 911 passed / 27 skipped; PR full backend regression 1401 passed / 27 skipped / 1 warning; final repository integrity PASS.
- A0b 53302484784 SUCCESS: HTTP policy focused suite 157 passed; full regression 1401 passed / 27 skipped / 1 warning.
- A0c 53302484885 SUCCESS: provenance focused suite 18 passed; full regression 1401 passed / 27 skipped / 1 warning.
- Unit04 53302484855 SUCCESS: deterministic backend and live-connectivity jobs both SUCCESS; this is point-in-time/provider-specific evidence only.
- B01 53302484815 SUCCESS: Unit07 and Unit08 limited-scope evidence jobs SUCCESS.
- B02 53302484889 SUCCESS: Unit10 187 passed; Unit11 211 passed; Unit12 17; Unit13 30; Unit14 4; Unit18 6; Unit19 6; Unit20 6.
- B04 53302484838 SUCCESS: cross-unit suite 197 passed; Ethereum point-in-time RPC probe blocks 26764777–26764781 returned 651 observations; continuity NOT_PROVEN.
- Unit06 53302484834 SUCCESS: frontend, component, integration, package and full regression jobs SUCCESS; full regression 1401 passed / 27 skipped / 1 warning; optional-live SKIPPED.
- Unit25 pip-audit 53302484809 SUCCESS: No known vulnerabilities found in backend pinned requirements.
- Unit25 CodeQL 53302484946 SUCCESS: Python/JavaScript security-extended analysis completed and SARIF uploaded; this does not imply zero findings.

All configured CI workflows for this exact head completed SUCCESS. Skips remain skips; point-in-time provider probes do not prove continuous operation. Units 09/11/22/24/25 remain PARTIAL / NOT ACCEPTED where their broader criteria remain open; Unit26 delivery remains deferred. No APK built and PR remains unmerged.


## 2027-01-02 — Unit22 explicit read-only registry composition

Added `radar.ai.registry.build_read_only_registry` as a composition root for the five allowlisted read handlers. It creates no database/provider/model and registers only services explicitly injected by the application; absent services remain unregistered and fail closed. Concrete registration functions validate supplied service types. Added tests for empty-by-default behavior, unregistered invocation, and invalid injected services. Commits: `94df9afbadaf8682ef012560e47d32047f072452`, `b5cc69f7da05ded8efe4d6671c04fdbf296c26ae`, `ce19b6308af6ef8b964c86dba3d8addb0e9e0d9d`. This is not authentication, model/provider integration, or conversational UX; Unit22 remains PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Unit22 registry composition exact-head verification

Exact PR #127 head `bd79ab32c1e18121451baac12652690a25347fe2`: B04 run `53303424692` SUCCESS, **199 passed**, including the new fail-closed registry composition tests. Ethereum point-in-time probe blocks 26764819–26764823 returned 724 observations; continuity NOT_PROVEN. A0a run `53303424595` SUCCESS with D6 PASS, 16 isolated D6 fixtures, governance validation PASS, baseline 911 passed / 27 skipped and PR full regression **1403 passed / 27 skipped / 1 warning**. Unit06 run `53303424629` SUCCESS: component/frontend/integration/package and full regression **1403 passed / 27 skipped / 1 warning**; optional-live SKIPPED. A0b, A0c, Unit04, B01, CodeQL and pip-audit also SUCCESS on this head. B02 run remained pending without jobs at inspection; prior head `4402f85839c164c75535ceb84a3d463f7e3543b4` B02 SUCCESS (Unit10 187 passed, Unit11 211 passed) with no intervening changes to Units10–20. Unit22 remains PARTIAL / NOT ACCEPTED pending authenticated API composition, model/provider adapter, conversational UX and owner acceptance.


## 2027-01-02 — Exact-head verification after Unit22 registry composition

Exact PR #127 head `2b3bc19b72c4ac11e7d1bbad6264b76bdbc464fe`; all configured workflows SUCCESS:
- A0a `53303864593`: D6 PASS; 16 isolated D6 cases PASS; governance validation PASS; baseline regression 911 passed / 27 skipped; PR full regression 1403 passed / 27 skipped / 1 warning; final repository integrity PASS.
- A0b `53303864625`: focused HTTP policy and full deterministic regression SUCCESS.
- A0c `53303864425`: focused provenance and full deterministic regression SUCCESS.
- Unit04 `53303864503`: backend and point-in-time connectivity jobs SUCCESS.
- B01 `53303864450`: Unit07/08 limited-scope evidence SUCCESS.
- B02 `53303864410`: Unit10 187 passed; Unit11 211 passed; Unit12 17; Unit13 30; Unit14 4; Unit18 6; Unit19 6; Unit20 6.
- B04 `53303864442`: cross-unit suite 199 passed; bounded Ethereum probe returned 530 observations over blocks 26764840–26764844; continuity NOT_PROVEN.
- Unit06 `53303864661`: frontend, component, integration, package and full regression SUCCESS; 1403 passed / 27 skipped / 1 warning; optional-live SKIPPED.
- Unit25 pip-audit `53303864463`: SUCCESS; no known vulnerabilities found. CodeQL `53303864525`: SUCCESS; Python/JavaScript security-extended analysis completed and SARIF uploaded; findings still require review.

Unit22 remains PARTIAL / NOT ACCEPTED pending authenticated API composition, model/provider adapter, conversational Arabic/English UX and owner acceptance. Other units retain their previously recorded limited scopes; this CI does not establish continuous LIVE coverage or production eligibility. No APK built; PR remains open/unmerged.
