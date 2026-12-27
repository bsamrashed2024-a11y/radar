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
| 07 | Liquidity / order book | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
| 08 | Derivatives / leverage | Not implemented / not accepted | UNVERIFIED | UNVERIFIED | UNVERIFIED | — | — | TBC | Free-first |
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


## Live refresh — 2026-12-27 (append-only)

### Protected baseline and active implementation
- Current protected `main` observed at `618bb10a735c80f0284200bdf6aaeecb442be908` (commit: `docs(B01): refresh implementation status and link execution ledger`).
- PR #35 is OPEN, non-draft, mergeable, based on that exact main SHA; branch `fix/b01-utc-timestamp-writer-validation`, head `43c042a95938e2076c53479af0ef0d08b78e3a55`.
- PR #35 scope: enforce explicit UTC timestamps in B01 observation writes and stream state; changed files: `backend/radar/b01/writer.py`, `backend/tests/test_b01_writer.py` (2 files; 73 additions, 20 deletions).
- Exact-head workflows retrieved: A0a Governance Gate #130 — SUCCESS (run 52052095261); A0b HTTP Status Policy #95 — SUCCESS (52052095270); A0c Source Provenance Gate #98 — SUCCESS (52052095285); Unit 04 Connector Tests #340 — SUCCESS (52052095286).
- No push-event workflows were returned for this head. The retrieved exact-head pull_request workflow set did not include B01-focused, Unit 06 or full-regression runs. PR #35 therefore remains NOT READY for merge until these required exact-head checks are found/run and recorded. Passing A0a/A0b/A0c/Unit 04 alone is insufficient.
- No merge was performed and no main-branch changes were made by this documentation update.

### Documentation branch reconciliation
- Earlier documentation PR #11 remains OPEN/DRAFT on `docs/radar-master-blueprint`, head `0bda36d48c6384ddaa651c65c712ac27281f9da9`, based on old main `c8f2a713516c9b987d29a58334aaa54f14a5a22f`.
- Comparing that head with current main `618bb10a735c80f0284200bdf6aaeecb442be908` reports DIVERGED: 20 commits ahead and 230 behind. Do not merge the stale PR #11 branch as-is. Preserve its reference docs and Unit 06 specification as source material; carry the six references forward on a current-main-based branch.
- Fixed documentation target remains exactly 32 files: six shared references plus 26 standalone unit specifications. Exact titles/scopes/dependencies for every unit are NOT YET fully reconciled. Unit 01 remains BLOCKED pending its standalone specification. Do not invent titles or claim the 26-unit catalogue is complete.

### Next actions
1. Complete exact-head PR #35 test evidence, including B01-focused and Unit 06/full regression; repair only a reproducible failure.
2. Refresh/reconcile the six shared references on a branch based on current main; retain append-only history.
3. Recover exact unit titles/specifications from historical conversations and repository evidence; author missing unit files in approved batches, without exceeding 32 documentation files.
4. Do not begin a later unit when an upstream unit/specification/acceptance gate is BLOCKED.
5. No merge to main without explicit user approval.


## Documentation handoff PR — 2026-12-27
- PR #36: OPEN / DRAFT, branch `docs/radar-current-main-ledger`, base `main` at `618bb10a735c80f0284200bdf6aaeecb442be908`, current head `f3523e9fec9af9f5369abd3b695f29aadcf0150a`.
- Contents: six shared reference documents plus recovered `docs/UNIT-06-MARKET-VISION.md` (7 files total); documentation only, no application code or migrations.
- Purpose: provide an up-to-date, current-main-based review surface for the third-party reviewer while preserving the older PR #11 as historical source material. PR #11 is stale/diverged and must not be merged as-is.
- PR #36 remains draft and unmerged. The exact 26-unit catalogue and remaining 25 standalone unit specifications (including Unit 01 blocker) still require historical recovery and authoring; target remains 32 documentation files total.


## Exact-head evidence refresh — 2026-12-27 (append-only; supersedes earlier uncertainty where noted)

### PR #35 — exact-head workflow and test-log reconciliation
- PR #35 remains OPEN, non-draft, unmerged, mergeable; base `main @ 618bb10a735c80f0284200bdf6aaeecb442be908`; head `43c042a95938e2076c53479af0ef0d08b78e3a55`.
- Exact-head A0a run 52052095261: SUCCESS. Retrieved job `governance-and-regression`; both retrospective main baseline and PR-head complete deterministic regression steps succeeded. Raw job log confirms the PR-head command `pytest tests -ra --tb=short --html=a0a-regression-report.html --self-contained-html` and result **601 passed, 27 skipped, 1 warning in 67.08s**. The 27 skips are opt-in live-market tests and remain UNVERIFIED, not passes. Regression HTML artifact: https://github.com/bsamrashed2024-a11y/radar/actions/runs/52052095261/artifacts/17952304546.
- Exact-head A0b run 52052095270: SUCCESS; focused HTTP policy tests and complete deterministic backend regression steps succeeded.
- Exact-head A0c run 52052095285: SUCCESS; stream provenance regression and complete deterministic backend regression steps succeeded.
- Exact-head Unit 04 run 52052095286: SUCCESS; both `unit04` and `live-connectivity` jobs succeeded. Live-connectivity here is a point-in-time probe, not proof of continuous connectivity.
- The A0a PR-head full `pytest tests` regression covers the repository's discovered test suite, including the changed test file `backend/tests/test_b01_writer.py`; however, the retrieved log does not provide a separate B01-only test count/report. No standalone Unit 06 workflow was found in the exact-head workflow set. Thus the previous statement that no full-regression evidence was present is superseded: full deterministic regression **is present and passed**. The remaining evidence gap is a separately identifiable B01-focused result (if required by the acceptance contract) and explicit Unit 06 workflow evidence (if required); do not represent either as a distinct successful workflow.
- D6 guard in A0a: PASS; 2 changed files; no matching hard-coded credentials in added lines; dependency manifests unchanged; protected migrations 001–004 unchanged; final repository status clean.
- Decision: PR #35 has strong exact-head deterministic regression evidence, but remains unmerged pending confirmation whether a dedicated Unit 06 gate is mandatory for this narrow B01 writer change and whether the acceptance checklist requires a standalone B01 report. No merge performed.

### PR #36 — current documentation handoff refresh
- PR #36 remains OPEN / DRAFT / unmerged / mergeable; branch `docs/radar-current-main-ledger`; base `main @ 618bb10a735c80f0284200bdf6aaeecb442be908`; current head observed as `7c4c9f4fbfd17502730373f3914eaf056ee8cb7e` (7 documentation files; 984 additions, 0 deletions).
- Exact-head A0a Governance Gate run 52053085925: SUCCESS; job `governance-and-regression` completed successfully. This is the governance/integrity check for the documentation branch head. It is not an application-unit acceptance run.
- A previous subsection above recorded PR #36 head as `f3523e9fec9af9f5369abd3b695f29aadcf0150a`; that was an intermediate head and is superseded by the latest PR metadata/head above.
- The older PR #11 remains historical source only and must not be merged as-is. The 32-file documentation target and recovery gaps remain unchanged; no unverified unit specification has been invented.

### Current decision snapshot
- PR #35: implementation change and broad deterministic regression pass on exact head; no merge authorization; Unit 06-specific gate requirement still to be resolved against the locked acceptance plan.
- PR #36: documentation handoff branch passes A0a governance; remains draft and unmerged.
- Protected `main` was not modified in this execution batch.


## B01 follow-up review — 2026-12-27 (append-only)

- A targeted read-only review of PR #35 found one remaining UTC-validation bypass in `write_leverage`: nested `source_timestamps` values were parsed and normalized when timezone-aware, but a non-UTC offset such as `+03:00` was accepted even though the PR contract requires explicit UTC timestamps. This was separate from the top-level `source_ts` validation.
- Corrective additive change pushed to the existing PR #35 branch (no main changes):
  - `backend/radar/b01/writer.py`: apply the shared strict UTC validator to every computed leverage input timestamp before age evaluation.
  - `backend/tests/test_b01_writer.py`: add deterministic rejection cases for timezone-naive and +03:00 input timestamps.
- New PR #35 head: `59b77eb8a89f76e4b470499efd07190f34a2988c`; 2 files; 94 additions / 20 deletions; 5 commits. The prior 601-passed / 27-skipped A0a regression was on the **previous** head `43c042a...` and must not be attributed to this new head.
- No pull_request or push workflow run and no combined status check was returned for new head `59b77eb...` at the time of this record. The GitHub Contents API commits used to make these additive changes did not yield a new workflow run. Therefore the correction is **UNVERIFIED by CI** and PR #35 must not be merged until tests execute on this exact head. Do not rerun or reuse the prior-head success as proof for the new head.
- PR #35 currently reports `mergeable=false` while checks are absent; re-fetch before any later decision.
- No Unit 06-specific run has been established for the corrected head. The full-suite evidence on the earlier head is retained as historical evidence only.


## Historical specification reconciliation — B01 already present on protected main (2026-12-27)

A repository check corrected the earlier documentation-recovery count. PR #22 was merged on 2026-12-26 (merge commit eab2507ab22a6810a36e3286ce0cdb7f3a3ef698) and its three documentation files are present on current main:
- docs/units/07-liquidity.md — blob 8363c8071661b9f4b9f089d5b91b7bf101031a1d; title: Unit 07 — Liquidity and Order-Book Integrity; explicitly SPECIFICATION DRAFT / NOT IMPLEMENTED / NO-GO.
- docs/units/08-derivatives.md — blob 635f853bfb4e4a023876cc2a45e05cade51df796; title: Unit 08 — Derivatives and Independent Leverage Engine; explicitly SPECIFICATION DRAFT / NOT IMPLEMENTED / NO-GO.
- docs/units/README.md — blob 7bc1d04cacd1afd77c75295a0ea0c89400dcccaa; master batch map and agent entry point, not a standalone unit spec.

PR #22 explicitly states docs-only, no runtime code/migration/schema/workflow/secret/dependency/branch-protection changes, and no implementation authorization. It preserves B01 NO-GO and owner decisions. The master map places Unit 24 Testing and Unit 25 Security as cross-cutting gates from B01 onward. Its approved B01 amendments include exchange profiles/capability evidence, connection epochs, separate connection health/order-book integrity, LEGACY_UNVERIFIED, UTC/time/history semantics, metric/version registry, per-source isolation, retry/rate-limit semantics, and the Unit 08 funding/population/liquidation/contract/leverage/comparability amendments. These specifications must be followed; do not recreate or replace them in PR #36.

The earlier note that 25 standalone unit specifications remained is superseded: Unit 06 exists on PR #36's documentation branch, and Units 07 and 08 already exist on current main. Thus three of the 26 standalone unit specs are confirmed (06, 07, 08); 23 remain to be located/recovered (01–05 and 09–26), subject to a complete repository inventory. Unit 01 remains BLOCKED until its own approved spec is recovered. Do not count docs/units/README.md as one of the 26 standalone unit specs. The six shared-reference + 26-unit target remains a separate planning inventory; do not silently add or delete inventory entries.

Current implementation gate remains NO-GO for B01 until all applicable Unit 07/08 acceptance requirements, owner decisions, exact-head test evidence and user acceptance are satisfied. The existing PR #35 writer timestamp change is a narrow correction, not completion of either unit.


## B01 gate applicability clarification — 2026-12-27

Unit 06 is not automatically a required gate for B01. The approved Unit 07/08 specification explicitly says crypto order-book/derivatives must use the existing crypto DataGate and must not use Unit 06 ExternalDataGate, which is limited to external-market quote reads. B01 is a crypto exchange-data batch. Therefore a Unit 06 workflow is not a direct acceptance prerequisite unless a later, explicit dependency is demonstrated. Relevant gates are the B01 deterministic/unit tests, full regression, Unit 04 connector/capability evidence, applicable stream/provenance checks, and cross-cutting Unit 24/25 controls. Keep any separately requested Unit 06 check as informational only, not a fabricated requirement. This clarification supersedes the earlier tentative phrasing that Unit 06 evidence was necessarily required for PR #35.


## Corrected B01 writer PR — exact-head acceptance evidence (2026-12-27)

- Current PR #35 head: 59b77eb8a89f76e4b470499efd07190f34a2988c; base main remains 618bb10a735c80f0284200bdf6aaeecb442be908. PR OPEN, non-draft, unmerged, mergeable at final check.
- The follow-up strict-UTC correction for computed leverage source_timestamps and its two negative cases are included in this exact head.
- A0a Governance Gate #135, run 52053499318: SUCCESS. D6 PASS. Exact PR-head full regression: 603 passed, 27 skipped, 1 warning in 68.39s. Exact main-baseline regression in the same run: 597 passed, 27 skipped, 1 warning in 68.57s. PR-head regression artifact: https://github.com/bsamrashed2024-a11y/radar/actions/runs/52053499318/artifacts/17953597457.
- A0b HTTP Status Policy #96, run 52053499277: SUCCESS; full regression 603 passed, 27 skipped, 1 warning.
- A0c Source Provenance Gate #99, run 52053499282: SUCCESS; stream provenance regression and full regression 603 passed, 27 skipped, 1 warning.
- Unit 04 Connector Tests #341, run 52053499280: SUCCESS; both unit04 and live-connectivity jobs succeeded. Live-connectivity artifact 17952903940 is point-in-time exchange/stream evidence, not proof of continuous connectivity.
- The 27 skips are opt-in live-market tests and are not passes. The 1 warning is recorded; it did not fail the run. The changed B01 writer test module is part of the full pytest tests suite; the two new parametrized leverage timestamp rejection cases account for the increase from the earlier 601-pass run to 603 passes.
- Unit 06 is not a direct B01 prerequisite because B01 uses crypto DataGate and excludes Unit 06 ExternalDataGate. Units 07/08 themselves remain NO-GO as complete units; PR #35 is only a narrow timestamp-integrity correction.
- No merge to main was performed. User approval is still required before merge.

### Documentation PR #36 governance run state
- PR #36 latest head at this checkpoint: 0e502552da8c5b79e3867cdc7c490787e6e277bc, draft/open/unmerged; its A0a run 52053666368 was still in progress at the time this append was prepared. This run is for that exact documentation head only. Any later ledger commit creates a new head and requires its own exact-head governance check.


## B01 current-main implementation reconciliation — 2026-12-27 (append-only)

### Verified existing implementation on protected main
A fresh repository search/read corrected the assumption that B01 was still only a writer skeleton. The current main baseline used by PR #35 is `618bb10a735c80f0284200bdf6aaeecb442be908`. On that baseline, the following B01 implementation artifacts already exist:
- `backend/radar/b01/writer.py`, `derivatives.py`, `binance_usdm_derivatives.py`, `binance_usdm_service.py`, Binance Spot depth adapter, decimal/metric/profile modules, and `backend/radar/db/schema/sqlite/007_b01_observations.sql` plus `008_b01_derivative_semantics.sql`.
- `backend/tests/test_b01_contracts.py`, `test_b01_writer.py`, Binance Spot depth tests, and Binance USDⓈ-M adapter/service tests.
- `docs/units/B01-IMPLEMENTATION-STATUS.md`, `docs/units/B01-EXECUTION-LEDGER.md`, and `docs/adr/ADR-0002-b01-liquidity-derivatives-decisions.md`.

The implementation-status document records prior merged work #24, #25, #28, #29, #33 and #34. It describes Binance Spot as fixture-verified (not LIVE/SUPPORTED), Binance USDⓈ-M derivatives as READY_FOR_TEST with PARTIAL/UNVERIFIED REST observations, and the other nine venues as PROFILE_REQUIRED / ADAPTER_REQUIRED. It also records no production resync/retry worker, scheduler, approved freshness/clock thresholds, retention/compaction policy, request-budget scheduler, capability revalidation scheduler, public API or Radar AI tool. These limits remain in force unless newer exact-head evidence changes them.

### ADR-0002 approval boundary
The current ADR-0002 is still headed `PROPOSED — OWNER APPROVAL REQUIRED`. Its later section 13 records the owner's staged BUILD-first direction and selected design decisions (new observation tables; exact decimal semantics; deterministic source/market-scoped liquidation identity; preserve raw funding/OI semantics; internal read-only service boundary; conditional forward migration; per-source/market/metric isolation; shared metric/comparability registry). It explicitly keeps production numeric values and LIVE policies unresolved. Remaining owner-controlled decisions include U07 depth bands/slippage targets/locked-book exceptions and freshness/retention/continuity, U08 unit/contract mapping and several comparison/freshness policies, plus shared resync/clock-skew/request budgets/capability revalidation. Do not treat every row in ADR tables as approved merely because a recommendation is present. Only section 13's explicit selections are approved design clarifications.

### PR #35 corrected writer guard — final exact-head proof
- Current head `59b77eb8a89f76e4b470499efd07190f34a2988c`, OPEN / non-draft / unmerged / mergeable; base `main @ 618bb10a735c80f0284200bdf6aaeecb442be908`.
- A0a run 52053499318, A0b run 52053499277, A0c run 52053499282 and Unit 04 run 52053499280 all completed SUCCESS on this exact head.
- A0a log confirms baseline regression 597 passed / 27 skipped and PR-head regression 603 passed / 27 skipped / 1 warning. The 27 skips are the opt-in tests in `tests/test_integration_06.py` requiring `RADAR_RUN_LIVE_MARKET_TESTS=1`; they are live-market probes, not deterministic failures or passes. The warning includes Starlette/AnyIO deprecation and the workflow reports deprecated Node 20 actions; no failing test resulted.
- The strict UTC timestamp validation now also covers nested computed-leverage input timestamps. No separate B01-only workflow is needed to substantiate this patch because the changed writer tests are included in the full deterministic suite; the complete B01 units still remain NO-GO.

### PR #36 exact-head governance result
- PR #36 head `35296cd551fd219ff2ed99478343b8d0d1eb3a84`, OPEN / DRAFT / unmerged / mergeable; 7 documentation files, no runtime code or migration changes.
- A0a Governance Gate run 52053875612 completed SUCCESS on this exact head. Job `governance-and-regression`: D6 PASS, 14 isolated D6 self-tests PASS, 597 passed / 27 skipped / 1 warning for the documentation-head regression; changed files = 7.
- This result validates the documentation branch's governance and regression only. It is not Unit 07/08 acceptance.

### Documentation freshness discrepancy
`docs/units/B01-IMPLEMENTATION-STATUS.md` still identifies `bb484bc36c3d2ecdbab271452b74777a06f1e4af` as latest verified main, which predates the current PR #35 base `618bb10...`. Treat its implementation inventory as a useful prior snapshot, not a current-main SHA attestation. Reconcile that file and the B01-specific ledger only in a later focused docs update after refreshing current main and preserving the fixed PR #36 seven-file scope; do not silently change its historical entries.

### Next safe execution boundary
- No merge to main has been performed; user approval remains required.
- PR #35 is a narrow writer-integrity correction with exact-head CI proof, not full B01 acceptance.
- Continue only deterministic BUILD work that is within section 13's explicit approvals and does not select unresolved production thresholds. Any further feature depending on unresolved BUILD decisions must remain blocked or unavailable. No production LIVE/SUPPORTED/CONTINUOUS claim, scheduler, retry budget, public API or AI tool is authorized by the existing evidence.
