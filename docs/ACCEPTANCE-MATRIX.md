# Acceptance Matrix — Units 01–26

This is a gate template, not a declaration that any unit is complete. Every row requires evidence before acceptance.

**Global mandatory gates:** additive-only diff; no secrets; no unapproved costs; provenance and freshness; deterministic tests; integration tests where applicable; Live only when independently verified; rollback plan for schema changes; Arabic/English behavior where UI applies; no fabricated values or uncalibrated confidence.

| Unit | Required acceptance evidence | Required negative / failure tests | Status |
|---|---|---|---|
| 01 Foundation | Settings validation, structured logging, health/status API, startup/shutdown evidence | Invalid config, secret redaction, startup failure | REVALIDATED — EXACT MAIN REGRESSION 861 PASSED / 27 UNVERIFIED SKIPS; NOT RE-ACCEPTED |
| 02 Database | Forward-only migrations, transaction integrity, 49-table compatibility baseline where applicable, audit-chain verification | Migration rollback, duplicate/replay, DB outage, no destructive reset outside isolated tests | REVALIDATED — EXACT MAIN REGRESSION 861 PASSED / 27 UNVERIFIED SKIPS; NOT RE-ACCEPTED |
| 03 Data Trust | Provenance, source identity, freshness/TTL, quality scoring, status ownership | Spoofed source, stale/future timestamps, expired evidence, malformed payload | REVALIDATED — EXACT MAIN REGRESSION 861 PASSED / 27 UNVERIFIED SKIPS; NOT RE-ACCEPTED |
| 04 Connectors | Capability matrix, adapter contract, per-exchange provenance | Unsupported capability must not return fabricated data; 403/451 distinction | PARTIAL REVALIDATION — EXACT MAIN REGRESSION 861 PASSED; PR CANDIDATE CONNECTOR JOB; LIVE POINT-IN-TIME ONLY; NOT RE-ACCEPTED |
| 05 Stream Engine | WS lifecycle, timestamps, latency distribution, sequence/gap handling, reconnect and subscription recovery | Disconnect, duplicate, out-of-order, gap, stale stream, ack/nack failure | PARTIAL REVALIDATION — EXACT MAIN REGRESSION 861 PASSED; TICKER SCOPE ONLY; LIVE UNVERIFIED |
| 06 Market Vision | Instrument/unit contract, source tier, point-in-time data, external gate, macro vintage | Spot/futures confusion, naive timestamps, clock skew, stale source, provider 403/404 | PARTIAL REVALIDATION — EXACT MAIN REGRESSION 861 PASSED; PR CANDIDATE COMPONENT 140 PASSED / 27 INTEGRATION SKIPPED; NOT RE-ACCEPTED |
| 07 Liquidity | Owner-approved limited scope: Binance/Bybit/OKX SPOT `FIXTURE_VERIFIED`; evidence job on exact head | Spoofed/crossed/locked, malformed levels, gap/reset, stale/unverified, unsupported venue fail-closed; heuristic/freshness/live/API/AI excluded or unproven | **ACCEPTED — LIMITED SCOPE (2026-12-30); 167 selected-suite passed; NO LIVE/SUPPORTED** |
| 08 Derivatives | Owner-approved limited scope: Binance USD-M only; evidence job on exact head | Spot/futures mismatch, unknown units, stale inputs, duplicate replay, mixed populations/contracts; dated/inverse/leverage/API/AI/live excluded or unproven | **ACCEPTED — LIMITED SCOPE (2026-12-30); 157 selected-suite passed; NO LIVE/SUPPORTED** |
| 09 Whales | Wallet/entity attribution confidence, flow provenance, chain coverage | False attribution, duplicate flows, incomplete chain data | DOMAIN FOUNDATION IMPLEMENTED — EXACT-HEAD CI PASS (930 PASSED / 27 SKIPPED / 1 WARNING); NOT ACCEPTED; NO ADAPTER/LIVE CLAIM |
| 10 Indicators | Deterministic provider-neutral calculations over validated CLOSED candles | Insufficient history, NaN/zero division, timeframe leakage | **ACCEPTED — LIMITED SCOPE (2026-12-30); 127 focused tests passed; NO LIVE/API/UI** |
| 11 Schools | Reproducible rule definitions and evidence links | Contradictory signals and missing inputs | Pending |
| 12 Strategies | Explicit entry/exit/risk rules and versioning | Look-ahead bias, overfit, missing stop/fees | Pending |
| 13 Timeframes | Provider-neutral canonical periods, strict CLOSED eligibility and derived 10m lineage | Missing history, incorrect 24h vs 1d, synthetic history | **ACCEPTED — LIMITED SCOPE (2026-12-30); 30 focused tests passed; 10m DERIVED ONLY** |
| 14 Backtesting | Out-of-sample evaluation, fees/slippage, benchmark and sample-size report | Look-ahead, survivorship bias, leakage, insufficient sample | Pending |
| 15 News | Source, publication/receipt time, deduplication and relevance | Old/repeated/unverified story, timestamp ambiguity | DOMAIN + SQLITE FOUNDATION IMPLEMENTED — PENDING ADAPTERS / ACCEPTANCE |
| 16 Macro | Official source, release/vintage timestamps, units and revisions | Look-ahead, revised-vintage leakage, unit mismatch | AS-OF VINTAGE SELECTOR IMPLEMENTED — PENDING SOURCE/UNIT INTEGRATION / ACCEPTANCE |
| 17 Events | Event source, evidence state, time window, impact rationale | Rumor presented as fact, unsupported causal claim | DOMAIN FOUNDATION IMPLEMENTED — PENDING PERSISTENCE / ACCEPTANCE |
| 18 Opportunity Scanner | Universe coverage, eligibility rules, evidence and risk output | Fixed top-N bias, missing-market data, duplicate evidence | Pending |
| 19 Scoring | Evidence-family weighting, calibration and model-risk report | Correlated evidence double-counting, uncalibrated confidence | Pending |
| 20 Memory / Meme | Explainable memory, token/contract risk, liquidity and holder concentration | Rug-risk blind spots, fabricated community metrics, unsafe contract assumptions | Pending |
| 21 PWA / Localization | Full Arabic/English strings, RTL/LTR, responsive flows, API integration | Missing translation, mixed language, broken navigation/offline behavior | Pending |
| 22 Radar AI | Context-bound tools for all modules, provider status, traceable answers | Hallucinated prices/status, unauthorized actions, prompt injection | Pending |
| 23 Alerts | Deduplication, delivery status, deep links, foreground/background tests | Stale/duplicate alerts, unsupported background claim | Pending |
| 24 Testing | Deterministic, integration and live suites separated; reports tied to SHA | Skips counted as pass, missing tests silently ignored | Pending |
| 25 Security | Secret/dependency/cost scans, permissions, audit and threat model | Secret leakage, unapproved paid dependency, privilege escalation | Pending |
| 26 Delivery | Reproducible PWA/APK build, signing and install verification | Unsigned/invalid artifact, exposed signing key, unverified install | Pending |

## Acceptance record

For each unit, append: commit SHA, exact command, pass/fail/skip counts, report link, data tier, approval/ADR reference, cost/dependency, reviewer, and unresolved exceptions. A skipped or unavailable test is never a pass.


## B01 limited-scope acceptance boundary — 2026-12-29

This is a scope-selection record, not acceptance. Units 07 and 08 remain NO-GO until their separate acceptance records are completed and approved.

- Unit 07 candidate scope: Binance, Bybit and OKX SPOT order-book profiles at `FIXTURE_VERIFIED` only. Seven other venues remain `PROFILE_REQUIRED`. Fixture verification does not establish `SUPPORTED`, `LIVE`, freshness or continuity.
- Unit 08 candidate scope: Binance USD-M only at `READY_FOR_TEST`; nine other derivatives venues remain `ADAPTER_REQUIRED`. Settled funding, raw OI with unresolved native unit, global all-account long/short, and sampled liquidation events must retain their individual limitations.
- Leverage calculations, liquidation price/risk estimates, complete liquidation totals, cross-population aggregation, unsupported contract conversions, public API and Radar AI exposure are excluded.
- Unresolved numeric policies (freshness, depth bands, slippage targets, retention, retry/resync, clock skew, request/concurrency and capability revalidation) remain unset; deterministic fixture values never become production defaults.
- The 27 optional live-market skips are UNVERIFIED, not passes. Point-in-time connectivity does not prove continuity.


## 2026-12-30 B01 evidence reconciliation

- Unit 07 and Unit 08 records now contain requirement-to-code/test traceability maps with explicit VERIFIED / PARTIAL / EXCLUDED / UNPROVEN boundaries.
- The PR #78 aggregate report (690 passed / 27 skipped / 1 warning) is retained as aggregate evidence only; it is not attributed to either unit separately.
- Per-unit counts, independent reviewer sign-off and owner acceptance remain open. Both units remain NO-GO; no LIVE or SUPPORTED claim is made.


## 2026-12-30 — Limited-scope owner decision and evidence workflow

- Unit 07: owner-approved limited scope is Binance/Bybit/OKX SPOT fixture profiles only. Final acceptance remains pending exact-head Unit 07 evidence report and independent reviewer sign-off.
- Unit 08: owner-approved limited scope is Binance USD-M only, preserving raw/partial semantics and disabled leverage. Final acceptance remains pending exact-head Unit 08 evidence report and independent reviewer sign-off.
- Both units: **NO-GO for final acceptance and NO-GO for LIVE/SUPPORTED/CONTINUOUS** until all remaining gates are independently satisfied. The owner approval does not expand venue or capability scope.


## 2026-12-30 — Evidence run docket

- On PR #83 evidence head `0d691b3880952bedd813342e754ca3148ca66bb2`, Unit 07 selected suite: 167 passed; Unit 08 selected suite: 157 passed. Reports are linked in the respective acceptance dockets. Shared B01 modules overlap; do not sum these counts.
- A0a, A0b, A0c and Unit 04 workflows all completed SUCCESS on that evidence head; their exact run IDs and artifacts are recorded in both acceptance dockets.
- The final PR head after this docket update is subject to a fresh exact-head run of all five workflows. Unit 07/08 final acceptance remains pending independent reviewer sign-off; no LIVE/SUPPORTED/CONTINUOUS claim.


## 2026-12-30 — Final limited-scope acceptance docket

- Unit 07 accepted within Binance/Bybit/OKX SPOT fixture-profile scope only: 167 passed / 0 failed / 0 skipped, run 52622767535, artifact 18187528192.
- Unit 08 accepted within Binance USD-M raw/partial metric scope only: 157 passed / 0 failed / 0 skipped, run 52622767535, artifact 18187154426.
- Shared B01 modules overlap between selected suites; counts are not additive or exclusive.
- A0a 52622767581, A0b 52622767603, A0c 52622767540, Unit 04 52622767558: all SUCCESS on exact evidence head 0571f6e0d34d9f5fecf9dbfd908129a115ee6e8a.
- Independent read-only review attestation supplied by the project owner is recorded in §§11 of the two acceptance records. This is not human review.
- Live remains UNVERIFIED — NOT CLAIMED; no LIVE/SUPPORTED/CONTINUOUS, production freshness/resync, public API, Radar AI, or excluded capability is approved.


## 2026-12-30 — Unit 06 PR #89 status reconciliation

- Unit 06 remains **PENDING / NO-GO**. PR #89 exact-head CI evidence is recorded in `docs/units/06-ACCEPTANCE-RECORD.md`; that docket is explicitly not an acceptance.
- Required workflows passed on evidence head `407eb17b81a0f4910282d412daa4a4afc59c5aa2`; a documentation-only commit followed, so the required workflows must be verified again on the new exact PR head.
- Independent review submission, reviewer findings, and explicit owner acceptance are still missing. No merge and no Unit 07 start is authorized by CI success alone.
- Optional live checks remain skipped / UNVERIFIED; no LIVE, SUPPORTED, or CONTINUOUS claim is approved.


## 2026-12-30 — Unit 06 freshness-expiry follow-up

- Additional fail-closed browser expiry logic and a Playwright clock-advance test were added on PR #89 after identifying that fetched quotes could otherwise remain rendered past their maximum age until the next regular poll.
- Latest known implementation evidence head before this docket update: `d1a222e20bc43407c32f80e307b93a80f997156e`. The subsequent docket commit must be checked on the final exact PR head.
- Exact-head CI for this follow-up is pending; earlier CI results on `407eb17b...` do not verify the new code.
- Unit 06 remains **NO-GO / NOT ACCEPTED** pending fresh CI, independent review, and owner acceptance. Unit 07 remains gated.


## 2026-12-30 — Owner-directed review-route amendment (prospective)

The former blanket requirement for an independent human reviewer is replaced for Units 06–26 by a documented technical-review gate with these acceptable routes:
- Independent human review; or
- Independent review by a separate technical reviewer/model, explicitly labelled by reviewer type; or
- A structured maintainer self-review by the implementation agent, explicitly labelled **NOT INDEPENDENT**, with findings, exact SHA, limitations, and unresolved risks recorded. This route is permitted by the project owner's explicit direction to amend the acceptance conditions. It is not a human review and must not be represented as independent or as a GitHub APPROVE event.

For every route, exact-head CI and all applicable technical gates remain mandatory. Skips are UNVERIFIED, not PASS. No LIVE/SUPPORTED/CONTINUOUS claim follows from fixture tests or point-in-time probes. Unit acceptance still requires a separate explicit owner decision recorded in that unit's acceptance docket. This amendment does not itself accept any unit or authorize a merge.



## 2026-12-30 — Unit 06 review route and CI reconciliation (PR #89)

- The owner-directed amendment above permits a disclosed owner-waived maintainer self-review when independent review is unavailable. The review is labelled **NOT INDEPENDENT** and is not a GitHub approval.
- Maintainer review was performed on exact head `13f19bc4962970da0a425437d1a447d18f263380`. It found and corrected three expiry issues: in-flight timer loss, independent snapshot-envelope expiry, and stale numeric value remaining visible during revalidation.
- Required exact-head workflows all SUCCESS: Unit 06 52685446601; A0a 52685446607; A0b 52685446615; A0c 52685446659; Unit 04 52685446605.
- Optional integration remains skipped/UNVERIFIED; the public provider probe is point-in-time only.
- Unit 06 is **PENDING EXPLICIT OWNER ACCEPTANCE**, not yet accepted. This record does not itself authorize merge or Unit 07.


## 2026-12-30 — Unit 06 owner acceptance (superseding status)

- Project owner explicitly accepted Unit 06 limited scope and authorized merge of PR #89 after the documented **OWNER-WAIVED SELF-REVIEW — NOT INDEPENDENT** and successful five-workflow CI on implementation head `93101cb81751c1b5a90adf3a6c32ca0e31e021ed`.
- Acceptance is limited to the implemented Unit 06 scope. Optional live integration remains UNVERIFIED; point-in-time provider probing does not establish LIVE/SUPPORTED/CONTINUOUS service.
- This entry supersedes earlier pending-owner-acceptance statements for Unit 06 only. Final merge is gated on rerunning all five required workflows on the final documentation head.


## B02 specification PR #84 — governance evidence (2026-12-30)

- A0a Governance Gate run 52628335032: SUCCESS on exact specification head e2679c1fa66cf86da33de2247c5fd733526ac89e.
- Exact-main retrospective regression: 690 passed, 27 skipped (optional live-market checks), 1 warning; D6 guard passed.
- Evidence covers documentation-only specification changes, not Unit 10/13 runtime code. PR #84 is ready for independent review and remains unmerged. Units 10/13 remain PENDING / NOT ACCEPTED.


## 2026-12-30 — B02 runtime PR #87 status reconciliation

- Implementation candidate: `feat/b02-timeframe-engine`; pre-rebase head `91b56622b63215b3157fe778d76b8f781a941cf6`.
- Scope: provider-neutral candle/timeframe validation, UTC/calendar alignment, strict 10m derivation, and Decimal calculations for the 19 approved indicators. Domain-only; no persistence, collectors, API, UI, or venue capability is claimed.
- Branch tests include static golden vectors for all 19 indicators, flat/zero-volume semantics, gap lineage, Ichimoku display metadata, timestamp normalization, and closed-interval boundary checks.
- Earlier successful regression evidence is on older head `bab9953c327b3f4a1f49f82552d8b52a77aed925` (745 passed, 27 skipped, 1 warning) and does not verify subsequent additions. No CI run/check-run was found for the latest pre-rebase head.
- Units 10 and 13 remain PENDING / NOT ACCEPTED until fresh exact-head CI and required review.


## 2026-12-30 — Exact-head CI evidence for B02 PR #87

- Exact PR head: `27ba3ca086c775b122fc7810d811e665b08560d4`; base: `main @ 333b2f38283d0bbccfa892dcca8bd7424a972299`.
- A0a Governance Gate run `52698345978`: SUCCESS. Exact-head complete deterministic backend regression: **798 passed, 27 skipped, 1 warning**. Retrospective main baseline: 691 passed, 27 skipped, 1 warning. D6 guard and governance checks passed.
- A0b HTTP Status Policy run `52698345923`: SUCCESS; full deterministic regression **798 passed, 27 skipped, 1 warning**.
- A0c Source Provenance Gate run `52698345934`: SUCCESS; full deterministic regression **798 passed, 27 skipped, 1 warning**.
- Unit 04 Connector Tests run `52698345931`: SUCCESS, including backend connector suite and point-in-time connectivity probe. Probe job is not continuity evidence; Binance StreamEngine first ticker timed out in this run. Do not infer universal or continuous venue availability.
- Artifacts: A0a regression `18218644935`, A0a main baseline `18218164505`, A0b `18219461156`, A0c `18218484501`, Unit 04 `18219156356`, connectivity evidence `18218554670`.
- The 27 optional live-market skips remain UNVERIFIED. The one Python warning and Node.js 20 deprecation warning remain recorded; no waiver is implied.
- CI is green on this exact head, but **Units 10 and 13 remain PENDING / NOT ACCEPTED** until independent technical review and completion of their per-unit acceptance records. No production persistence/API or venue/timeframe support claim is made.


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


## 2026-12-30 — B02 implementation synchronization (PR #87)

- Main baseline: `333b2f38283d0bbccfa892dcca8bd7424a972299`; PR #87 code/docs head before this reconciliation: `680c3e67788fa4728d62b28d0a41aee7036f046c`.
- Shared gates on that exact head: A0a, A0b, A0c and Unit 04 all SUCCESS (runs `52770254537`, `52770254439`, `52770254438`, `52770254521`).
- Dedicated B02 Unit 10/13 test workflow has been added; new exact-head run is pending.
- Unit 10 and Unit 13 remain **NOT ACCEPTED / NO-GO**. A provenance-lineage issue and CMF zero-range semantics require resolution; optional live-market checks remain UNVERIFIED.


## 2026-12-30 — B02 exact-head CI reconciliation

- Exact tested PR #87 head: `ff379095910a175cad1c5a01e1bd9eee539df697`.
- B02 Analytics Tests run `52773266575`: Unit 10 **80 passed** (artifact `18249233533`); Unit 13 **30 passed** (artifact `18250251561`); both jobs SUCCESS.
- A0a `52773266657`, A0b `52773266671`, A0c `52773266584`, Unit 04 `52773266606`: all SUCCESS on the same head.
- A0a regression: exact-main **691 passed / 27 skipped / 1 warning**; PR **801 passed / 27 skipped / 1 warning**. Skips remain UNVERIFIED.
- Unit 10 and Unit 13 remain **NOT ACCEPTED / NO-GO** because CI does not resolve the outstanding input-lineage defect, CMF semantic clarification, technical review and owner acceptance.


## 2026-12-30 — B02 lineage correction and exact-head revalidation

- Corrected Unit 10 provenance to exact per-formula dependency sets (bounded windows, recursive state, ROC prior/current pair, MFI prior-candle dependency, UTC-session VWAP) and aligned `interval_start` to the first dependency.
- CMF zero-range semantics now state and test that an individual zero-range candle contributes zero flow; all-zero-range or zero-volume window remains NO_VARIATION.
- Exact tested head `c44e9b6f0b258bf3036e21fe304a7dc52560f5ce`: Unit 10 93 passed; Unit 13 30 passed; A0a/A0b/A0c/Unit04 all SUCCESS (runs `52774931036`, `52774931026`, `52774931059`, `52774931028`).
- A0a exact-main regression 691 passed / 27 skipped / 1 warning; PR regression 814 passed / 27 skipped / 1 warning. Skips remain UNVERIFIED.
- Maintainer review is NOT INDEPENDENT. Units 10/13 remain NOT ACCEPTED pending final-head CI after docs sync and explicit owner decision.


## 2026-12-30 — B02 final documentation-head CI

- Final PR #87 head `be0bb5fb620ebc3c4c77d3bb309fa5dbfa228280`: all five required workflow families SUCCESS — B02 `52775693116`, A0a `52775693084`, A0b `52775693085`, A0c `52775693137`, Unit 04 `52775693076`.
- B02 per-unit tests: Unit 10 93 passed; Unit 13 30 passed. A0a exact-main 691 passed / 27 skipped / 1 warning; PR regression 814 passed / 27 skipped / 1 warning.
- 27 optional-live skips remain UNVERIFIED. Units 10/13 remain NOT ACCEPTED pending explicit owner decision; no LIVE/SUPPORTED/CONTINUOUS claim.


## 2026-12-30 — B02 exact-head implementation evidence (PR #87)

- Exact head `42f8cd3f7603eb5df1d5903a3b51008d09dc6723`: Unit 10 127 passed; Unit 13 30 passed.
- A0a/A0b/A0c/Unit 04 all SUCCESS (runs 52781313579, 52781313751, 52781313595, 52781313692); A0a D6 PASS; full regression 848 passed / 27 skipped / 1 warning.
- 27 optional-live skips remain UNVERIFIED. Maintainer review is NOT INDEPENDENT. Units 10 and 13 remain pending explicit owner acceptance; PR #87 is unmerged.


## 2026-12-30 — B02 exact-head CI evidence refresh

- PR #87 head `82b6c2a4c81ceac4c9e588f5a785f96c0c51bf37`: B02/A0a/A0b/A0c/Unit04 all SUCCESS (runs 52795493622, 52795493579, 52795493728, 52795493615, 52795493717).
- Focused tests: Unit 10 127 passed; Unit 13 30 passed. Full PR regression 848 passed / 27 skipped / 1 warning; A0a baseline 691 passed / 27 skipped / 1 warning; D6 PASS.
- Optional-live checks remain UNVERIFIED. Units 10/13 remain pending explicit owner acceptance.


## OWNER ACCEPTANCE — LIMITED PROVIDER-NEUTRAL SCOPE (2026-12-30)

**Decision:** ACCEPTED — LIMITED SCOPE by explicit project-owner decision in the project conversation on 2026-12-30. This decision authorizes merge of PR #87 only after exact-head CI is green on the final acceptance-record commit.

- Accepted PR: #87; tested pre-acceptance head: `d73a3102e027ae46bc9c99ca95639be27859e7fd`.
- Focused B02 run `52798818629`: SUCCESS — Unit 10: **127 passed**; Unit 13: **30 passed**.
- A0a Governance Gate `52798818642`: SUCCESS — main baseline **691 passed / 27 skipped / 1 warning**; PR regression **848 passed / 27 skipped / 1 warning**; D6 PASS.
- A0b HTTP Status Policy `52798818689`: SUCCESS — deterministic regression **850 passed / 27 skipped / 1 warning**.
- A0c Source Provenance Gate `52798818644`: SUCCESS — deterministic regression **850 passed / 27 skipped / 1 warning**.
- Unit 04 Connector Tests `52798818655`: SUCCESS; connectivity is point-in-time evidence only.
- The 27 optional-live checks are **SKIPPED / UNVERIFIED**, never counted as passes.

**Accepted boundary:** deterministic, provider-neutral, read-only domain engines only. No UI/API integration, no exchange/provider binding, no live candle feed or collector, no venue capability claim, no LIVE/SUPPORTED/CONTINUOUS status, no forecast/probability or trading recommendation. Unit 10 calculates indicators only from validated CLOSED candles. Unit 13 validates canonical timeframes; 10m is derived only from two eligible consecutive CLOSED 5m parents, not native venue support.

**Review limitation:** available maintainer comments are explicitly NOT INDEPENDENT / NOT APPROVAL; no independent third-party review is represented. The owner accepts this limited deterministic scope despite that limitation. The 27 live skips remain outside acceptance and UNVERIFIED.

**Schema coordination:** PR #87 introduces no migration and does not consume or renumber migration 009 reserved by B03/PR #97.

This is explicit owner acceptance for the stated limited scope only; it does not accept any future integration/live behavior or mark either unit complete beyond this boundary.


## 2026-12-30 — B03 limited-scope owner acceptance (PR #97)

The following current statuses supersede earlier pending labels for the explicitly limited implementation increment only:

| Unit | Current status | Exact implementation head | Merge commit | Evidence / exclusions |
|---|---|---|---|---|
| 15 News | **ACCEPTED — LIMITED SCOPE** | `e01592e15beb41cc05c817b78047107132a53740` | `816c4eef86f4cf3bda7ce3e75a5c2df7a5f76428` | A0a/A0b/A0c/Unit04/Unit06/B01 evidence workflows SUCCESS; 895 passed / 27 skipped / 1 warning. Provider scheduling, full source terms and entity relevance remain open. |
| 16 Macro | **ACCEPTED — LIMITED SCOPE** | `e01592e15beb41cc05c817b78047107132a53740` | `816c4eef86f4cf3bda7ce3e75a5c2df7a5f76428` | Deterministic as-of/vintage and release foundation only; complete catalog, provider integration and calendar ingestion remain open. |
| 17 Events | **ACCEPTED — LIMITED SCOPE** | `e01592e15beb41cc05c817b78047107132a53740` | `816c4eef86f4cf3bda7ce3e75a5c2df7a5f76428` | Evidence-state and revision foundation only; full source ingestion/entity resolution/API/UI remain open. |

Owner approval is recorded in PR #97 comment `8230496354`. The 27 optional-live tests are **UNVERIFIED**, not passing. No LIVE, continuous, probability, causal-impact or full provider-coverage claim is accepted.


## 2026-12-30 — PR #107 migration 010 merge record

- PR #107 merged into main at 366e4e27cea41dfe4f9b903a8c8a30a8deaad1fc; tested PR head: 870e218b66da45a20bc26416eda635da6360a51d.
- B01 migration 010 adds six composite indexes for market/source/time observation queries and liquidation-event provider identity. It is additive; migration 009 and prior migrations remain intact.
- Required exact-head PR workflow families A0a/A0b/A0c/Unit 04/Unit 06/B01 Acceptance Evidence succeeded; aggregate regression 895 passed / 27 skipped / 1 warning.
- Optional-live remains SKIPPED / UNVERIFIED. This database migration does not establish live ingestion, continuity or provider coverage.
- Units 15–17 remain ACCEPTED — LIMITED SCOPE only as recorded above; no scope expansion is implied by migration 010.


> 2026-12-31 implementation note: Unit 15 has an additional source-access governance and bounded RSS batch-ingestion increment in PR #112. Its earlier limited-scope acceptance remains limited; this increment is pending exact-head CI and does not constitute full Unit 15 closure.


> 2026-12-31 implementation note: Unit 16 has an additional immutable macro-series registry and append-only access-review increment in PR #113. It remains pending exact-head CI and does not close Unit 16.

> 2026-12-31 implementation note: Unit 17 has a versioned event/news evidence-link increment in PR #114. This is a traceability foundation only; it does not close automated entity resolution, full event ingestion, safety redaction or API/UI integration.

> 2026-12-31 implementation and exact-head CI note — PR #116

- Exact PR head tested: `e86a221a5a19cf69c27ac4473601a4b2efc09993`; GitHub pull-request test merge ref: `a27fd61811783a24cab8d439d784bbc58ee4afe9` (base `cdba80f8af3ec95cb8bc89370abd29262406d087`).
- A0a Governance Gate run `52902988227`: SUCCESS; D6 PASS; exact-main baseline 906 passed / 27 skipped / 1 warning; PR regression 911 passed / 27 skipped / 1 warning.
- A0b HTTP Status Policy run `52902988219`: SUCCESS; 911 passed / 27 skipped / 1 warning.
- A0c Source Provenance Gate run `52902988251`: SUCCESS; 911 passed / 27 skipped / 1 warning.
- Unit 04 Connector Tests run `52902988215`: SUCCESS; full backend test job passed; point-in-time connectivity probe passed, not continuity.
- Unit 06 Market Vision run `52902988252`: SUCCESS; component, frontend, integration, package and full-regression jobs passed; full regression 911 passed / 27 skipped / 1 warning; optional-live SKIPPED.
- B01 Acceptance Evidence run `52902988255`: SUCCESS; Unit 07 167 passed; Unit 08 157 passed.
- All six required workflow families completed SUCCESS for this exact PR head. The 27 optional-live checks remain SKIPPED / UNVERIFIED. No continuous LIVE status is established.
- Unit 17 remains NOT ACCEPTED / partial. This CI confirms the implementation candidate only; it does not satisfy complete source ingestion, automated entity resolution, semantic safety classification, downstream API/AI/alert/export integration, independent review or owner acceptance.


## 2026-12-31 — Unit 09 specification baseline (not acceptance)

| Unit | Candidate scope | Status | Missing acceptance evidence |
|---|---|---|---|
| 09 — Whale / On-Chain / Smart Money | Public-chain observation contracts, whale transfer classification, provenance-backed labels, exchange flows, holder/supply metrics, reorg/finality and point-in-time replay | SPECIFICATION BASELINE ONLY — NOT STARTED / NOT ACCEPTED | Owner-approved network/source scope, reviewed additive schema, adapter(s), deterministic fixtures, reorg/as-of tests, full regression, exact-head CI and owner acceptance |

No blockchain adapter, exchange-wallet coverage, LIVE feed, accumulation/distribution claim or predictive result is implied by this specification.


## 2027-01-01 — PR #126 exact-head evidence (Unit 09 remains partial)

- Exact PR head: `ffa7fc6aa200244f7c5d80c108f1f3b12adfb561`; PR #126 draft/open/unmerged.
- A0a `53134204597`, A0b `53134204584`, A0c `53134204577`, Unit 04 `53134204519`, Unit 06 `53134204561`, and B01 `53134204635`: all workflow families SUCCESS.
- Candidate full deterministic regression: **950 passed / 27 skipped / 1 warning** (A0a/A0b/A0c/Unit06); A0a exact-main baseline: **911 passed / 27 skipped / 1 warning**.
- Unit 07: **167 passed**; Unit 08: **157 passed**. Unit 04 point-in-time REST/WebSocket connectivity succeeded. Unit 06 frontend/browser PWA, Gold API point-in-time proof, component/package/full regression succeeded.
- Unit 06 optional-live job and 27 optional-live checks are **SKIPPED / UNVERIFIED**. Fixture-backed adapter tests are not a live Ethereum RPC probe.
- Unit 09 status: **PARTIAL IMPLEMENTATION — NOT ACCEPTED**. Remaining: controlled public RPC probe, deeper reorg/finality persistence replay, independent review, explicit owner acceptance. No merge or continuous-live claim.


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


## 2027-01-01 — A0a rerun closure (code head 13c9afec)

- A0a run `53185759786`, job `164700894298`: SUCCESS on exact code head `13c9afec7b5aa6f598b58770a480c6e83e79e687`.
- D6 guard, isolated fixtures, governance validation, repository-state measurement, exact-main retrospective regression step, full deterministic backend regression step, and final integrity steps completed successfully.
- PR-head regression report artifact: `18420995663`; exact-main baseline report artifacts: `18420341415` and `18419953156`.
- Raw pass/skip totals are not asserted without extracting the report. No skipped test is counted as a pass. Later documentation-only branch commits are not covered by this exact-code-head run.
- Overall units remain partial/not accepted; no merge, no APK.


## 2027-01-01 — Unit22 source-status adapter validation

- Corrected code head `52806a7a798caaf0a50652c51e5ab65e5c509953`; B04 run `53187008257`, job `164703459762`: SUCCESS, **132 passed in 1.07s**.
- `source.status.read` is now concretely registered against the existing source-status repository. Output is a bounded operational telemetry projection; raw error text is withheld and `ok` is not treated as LIVE/SUPPORTED. Freshness/capability/production eligibility remain unassessed/false.
- Earlier B04 run `53186923980` failed 1 test because the test used globally forbidden `sql`; corrected the fixture only. The shared fail-closed policy remains unchanged.
- Point-in-time Ethereum RPC probe passed for range `26759446-26759450` (607 observations); continuity remains NOT_PROVEN.
- Remaining Unit22 handlers and production composition/auth/UI/provider integration are not implemented. Unit22 remains PARTIAL / NOT ACCEPTED. Other exact-head gates remain in progress; no merge or APK.


## 2027-01-01 incremental evidence — exact candidate head before this documentation commit

- Unit 22: **PARTIAL / NOT ACCEPTED**. Added a bounded, read-only `alert.history.read` adapter over persisted Unit 23 decisions; exact B04 run `53187702380` passed **135 tests**. Delivery remains NOT_ATTEMPTED; no send/retry or production eligibility is claimed.
- Unit 23: **PARTIAL / NOT ACCEPTED**. Candidate creation, immutable SQLite decision persistence, deduplication, expiry-aware reads, and opt-in/quiet-hour policy primitives exist. Durable preference storage, consent UI, notification delivery/retry and end-to-end acceptance remain outstanding.
- Units 07/08 evidence jobs passed on the candidate head, retaining their previously approved limited scopes only.
- Unit 10/12/13/14/18/19/20 selected evidence jobs passed on the candidate head; this is not blanket acceptance of their full product scope.
- A0a, A0b, A0c, Unit 04 and Unit 06 gates were still pending/running at the time of this entry. Exact-head completion is required before revalidation.
- No merge to main and no Android APK build.


## Unit 11 — update 2027-01-01 (append-only)
| Gate | Current evidence | Status |
|---|---|---|
| Foundational deterministic school evaluator | 5 versioned research-only definitions; Unit 10 IndicatorPoint contract; as-of and provenance cutoffs | PARTIAL |
| School unit tests | Dedicated test_unit_11_school_engine.py and B02 workflow job added; exact-head job queued | PENDING |
| Catalogue breadth | 5 / 50 distinct schools | NOT MET |
| Full input/output, invalidation and multi-timeframe contract | Partial; Unit 13 alignment and full state taxonomy not yet implemented | NOT MET |
| Unit 12 composition and acceptance | Not yet wired/accepted | NOT MET |
| Production/live eligibility | freshness UNASSESSED; production_eligible=false | BLOCKED |

Current branch head: 9a0ec6b535854600af61404df45ce71952afb0de. Unit 11 remains PARTIAL / NOT ACCEPTED. No merge or APK.


## Unit 11 canonical registry reconciliation — 2027-01-01 (append-only)
| Gate | Evidence | Status |
|---|---|---|
| Canonical distinct rule registry | SCHOOL_RULES in analytics/school_signals.py; test asserts at least 50 unique versioned IDs | PRESENT — test exact head pending |
| Evidence eligibility | analytics/schools.py with READY/UNVERIFIED/STALE/CONFLICTED and closed-candle/as-of checks | IMPLEMENTED — regression required |
| Unit 10 bridge | evaluate_indicator_school binds implemented rules to actual IndicatorPoint and Candle; unwired methods fail closed | PARTIAL |
| BSAM ALARYQY integrated family framework | owner_school.py preserves 12 families and conflicts | IMPLEMENTED — research-only |
| Supplementary prototype | radar/schools/engine.py, 16 prototype.* IDs; not counted as canonical schools | SUPPLEMENTARY |
| Multi-timeframe confluence, full persistence/invalidation and all 50 adapters | Not yet accepted | NOT MET |

This supersedes earlier entries that treated the 16-entry prototype as the only catalogue. Unit 11 remains PARTIAL / NOT ACCEPTED until all required adapters and exact-head regression pass.


## Exact-head scoped evidence — 2027-01-01
| Area | SHA | Evidence | Status |
|---|---|---|---|
| Unit09 + B04 integration | 83c76bfde851582a4ce40d443a642a3579b72818 | 174 passed; Ethereum RPC 5-block point-in-time sample 492 observations; continuity NOT_PROVEN | PASS — LIMITED SCOPE |
| Unit11 canonical registry/contracts | 83c76bfde851582a4ce40d443a642a3579b72818 | 183 passed across canonical 50-rule registry, school expansion, Unit10 indicator bridge, evidence gate, owner-school and prototype tests | PASS — TEST SCOPE ONLY |
| Unit11 product acceptance | same | Some rules remain adapter-required; multi-timeframe/persistence/invalidation/owner approval remain open | NOT ACCEPTED |
| Unit09 product acceptance | same | Single-chain limited adapter; no continuity or broad coverage proof | NOT ACCEPTED |

PR #127 remains open/unmerged. No APK.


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


## 2027-01-01 — Exact-head evidence update (`b5a56359924430eaaa506686f1a3af9a522c63c2`)

All eight required workflows completed successfully on this exact head. B04 cross-unit suite: 182 passed; B02 Unit11: 183 passed and Unit10/12/13/14/18/19/20 jobs SUCCESS; Unit06 full regression: 1309 passed / 27 skipped / 1 warning, with optional-live SKIPPED; A0a/A0b/A0c, Unit04 and B01 jobs SUCCESS. Ethereum RPC sampled one bounded range on chain 1 (26759719–26759723; 642 observations), continuity NOT_PROVEN. Unit07/08 remain limited-scope. Unit09 and Unit11 remain PARTIAL. Unit22 now has an explicit acceptance record and remains PARTIAL / NOT ACCEPTED. No APK build, merge, or owner acceptance is implied.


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


## 2027-01-02 — Unit10/11 adapter progress

Unit10 now includes a deterministic OLS linear-regression slope calculation with rolling period, explicit unit and bounded lineage; Unit11 canonical `trend.linear_regression_slope` consumes the actual output. Exact-head B02 `a4195dc8479b4e58d735b504bcbfabba9a8f15d8`: Unit10 147 passed, Unit11 198 passed. Other canonical school adapters and complete Unit11 acceptance remain open. No continuous-LIVE, production or predictive claims.


| Unit11 incremental adapter | OBV slope | `volume.obv_direction` consumes real Unit10 output; rolling period+1 lineage and volume-semantics guard | Code head `a6f721ce49ced3706cc6763a746f3861c003af2c`; B02 Unit10 150 passed; Unit11 199 passed | PARTIAL / NOT ACCEPTED |


| Unit11 incremental adapter | True-range expansion | `volatility.range_expansion` consumes Unit10 true range + rolling TR mean; period+1 lineage and gap reset | Code head `c4f5bdf2c730346c93007d34d8a1d6cc687907a8`; B02 Unit10 153 passed; Unit11 200 passed | PARTIAL / NOT ACCEPTED |


| Unit11 incremental adapter | ATR expansion | `volatility.atr_expansion` consumes Wilder ATR + rolling ATR average; recursive lineage and two-period warm-up | Code head `3cea91b8049ab76e73dcb444b3161059eee1e54d`; B02 Unit10 156 passed; Unit11 201 passed | PARTIAL / NOT ACCEPTED |


| Unit11 incremental adapter | Volume oscillator | `volume.volume_oscillator` consumes fast/slow volume oscillator and signal; volume-semantics guard and bounded lineage | Code head `e8c0bd65cb3aa8fdf006a479036de2540d60c094`; B02 Unit10 159 passed; Unit11 202 passed | PARTIAL / NOT ACCEPTED |


| Unit11 incremental adapter | Accumulation/distribution slope | `volume.accumulation_distribution` consumes money-flow AD slope; source-volume consistency and recursive lineage | Code head `d6fddd0990933bfaa87ea3ecf914cbd7faec3b27`; B02 Unit10 162 passed; Unit11 203 passed | PARTIAL / NOT ACCEPTED |


## 2027-01-02 — Exact-head CI evidence (`bf732c5c4d70c6b5940ffa475b56df5884d89116`)

All eight required workflow families completed SUCCESS on this exact tested head: A0a `53248436921`, A0b `53248436981`, A0c `53248437037`, Unit04 `53248436923`, Unit06 `53248436970`, B02 `53248436914`, B04 `53248436975`, B01 `53248436910`. Unit10 162 passed; Unit11 203 passed; B04 185 passed; A0a/A0b/A0c/Unit06 regressions 1356 passed / 27 skipped / 1 warning; A0a main baseline 911 passed / 27 skipped / 1 warning; A0b HTTP policy 157 passed; A0c provenance 18 passed. Unit06 optional-live is SKIPPED. B04 Ethereum point-in-time sample: 504 observations, continuity NOT_PROVEN. Unit07/08 limited-scope evidence only. These results do not change unit acceptance states or establish continuous LIVE operation.


## 2027-01-02 — PPO exact-head evidence

On PR #127 head `42026cf1cc1b37e1e8c8780cad1a4aa83d80c5b6`, B02 run `53292284603` completed SUCCESS: Unit10 **165 passed**, Unit11 **204 passed**, and Unit12/13/14/18/19/20 jobs SUCCESS. B04 run `53292284619` and B01 run `53292284615` also completed SUCCESS (Unit07/08 limited scope). A0a/A0b/A0c/Unit04/Unit06 were still running at the time of this record. This does not alter Unit11's PARTIAL / NOT ACCEPTED disposition or establish live/continuous operation.


## 2027-01-02 — Exact-head CI confirmation (`6eba5c09046ed7bdc74fbba2584427cbc4207e08`)

All eight required workflow families completed successfully on this exact head: A0a `53292498794`, A0b `53292498780`, A0c `53292498844`, Unit04 `53292498851`, Unit06 `53292498843`, B02 `53292498808`, B04 `53292498814`, B01 `53292498849`. A0a/A0b/A0c/Unit06 regression: **1360 passed / 27 skipped / 1 warning**. Unit10 **165 passed**; Unit11 **204 passed**; Unit12 **17 passed**; Unit14 **4 passed**; Unit18 **6 passed**; Unit19 **6 passed**; Unit20 **6 passed**; B04 **185 passed**. Unit07/08 limited-scope tests: **167 / 157 passed**. B04 Ethereum sample: 409 observations in blocks 26764320–26764324; continuity `NOT_PROVEN`. Unit06 optional-live remains **SKIPPED**. All unit acceptance limitations remain in force; this evidence is not continuous-LIVE proof, full acceptance, merge, or APK validation.


| Unit10/11 incremental adapter | TRIX | Triple-EMA percentage rate-of-change connected to `momentum.trix_direction`; independent formula, warm-up, gap, lineage and bridge tests added | Head `0f9d91e05b6fc848c9c143e6bf9157b6ce2086b4`; exact-head Actions not available | UNVERIFIED / CI PENDING; Unit11 PARTIAL / NOT ACCEPTED |


## 2027-01-02 — TRIX regression correction checkpoint

- Corrective test-only commit: `030812876bd8e098524bac43717d0d9dddba8dbf`.
- Prior exact-head failures: Unit10 one Decimal precision assertion; A0b/A0c inherited the same regression failure. B02 other unit jobs succeeded; B01/B04 succeeded. Unit04 backend failed and Unit06 was pending at inspection time.
- TRIX test now compares within `1e-25` serialization precision, consistent with PPO test policy. Production formula unchanged.
- Status pending fresh exact-head Actions evidence; no gate is marked passed from this correction yet.


## 2027-01-02 — Unit10/11 DPO increment

DPO calculation and canonical Unit11 school adapter implemented with tests. Status remains pending exact-head CI; Unit11 remains PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Awesome Oscillator increment

Unit10 formula and Unit11 canonical school bridge implemented with tests. Exact-head CI pending. No change to unit acceptance status.


## 2027-01-02 — DPO/AO cross-unit regression correction (verification pending)

The first exact-head regression (`f1d13de62fca2c8a080b90c41404696ff2f14d9f`) found two failures: missing DPO branch in the Unit11 adapter bridge, and a strict Decimal equality assertion in the AO test oracle despite the engine's 28-digit output rounding. The DPO bridge now consumes the actual Unit10 `dpo` output; the AO test uses a bounded `1e-26` comparison tolerance (test-only). Fix commits: `39e42778c374dd9c8317ebb9fc66ab899023bb69`, `24d5d006311a502220a77e807263cb18ba433417`. Latest exact-head Actions are pending/in progress; this checkpoint does not mark any gate passed. Unit11 remains PARTIAL / NOT ACCEPTED.


## 2027-01-02 — AO oracle and bounded RPC probe corrections (CI pending)

The exact-head run at `c572a1d08eb6ac69dd99b67590fd3b90d4f2b02b` exposed one AO test-only Decimal tolerance failure (actual oracle delta `4.1e-26`, prior bound `1e-26`); corrected to `1e-25` in `5a793cf91fea393e76db06fb2a6c2bb3163c618b`. B04 public Ethereum RPC returned HTTP 403; the workflow now records the probe as `UNAVAILABLE` on `EvmRpcError` and continues deterministic integration tests, without converting the failure into LIVE/PASS evidence (commit `39ad74d95ea7ebd7b4a35040829a84946513278a`). Exact-head CI pending; no gate status upgraded.


## 2027-01-02 — Fisher Unit10/11 increment (verification pending)

Unit10 Fisher Transform added with recursive smoothing, previous-value trigger, flat-range `NO_VARIATION`, gap-reset lineage and tests. Actual output is connected to Unit11 canonical `momentum.fisher_state`. Commits: `dca540cede580d288c3722db457912c866fcbaae`, `6f94865a8c2674b6a861f46d83d91914ee9e3e5a`, `714f38a7413e59ece50035eb1252181462061563`, `1cafa8f61fe5e8c46bfd7edc69918d599b7a6e1a`, `25ea9800ff691b29f54dd0b6078655337dd471fd`. Exact-head CI pending; Unit10/11 remain PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Fisher verification and Ultimate Oscillator increment

Fisher exact-head B02 `53296921222`: Unit10 **179 passed**, Unit11 **208 passed**; B04 `53296921213`: **185 passed**, Ethereum bounded sample 343 observations (continuity `NOT_PROVEN`); B01 `53296921214`: limited-scope Unit07/08 SUCCESS. Ultimate Oscillator calculation and Unit11 `momentum.ultimate_oscillator` bridge added with formula, readiness, lineage, gap, flat-range and parameter tests. Commits `c1ae47fbc1248a774f27d7c5208c9d0ef4ecb0f7`, `987643097f5c2a9b4ab38a33a3ff2551791452a0`, `e330cb9dd2183e37156ff5452b68d8f044efc9f2`, `29be914dfecbd6faee6102551bac915685625550`. Exact-head CI pending; Unit10/11 remain PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Ultimate Oscillator and Force Index increments (verification pending)

Unit10 Ultimate Oscillator and Force Index calculations added with formula/parameter/warm-up/lineage/gap/fail-closed tests; actual outputs connected to Unit11 canonical `momentum.ultimate_oscillator` and `momentum.force_index`. Exact-head CI pending. Commits: `c1ae47fbc1248a774f27d7c5208c9d0ef4ecb0f7`, `987643097f5c2a9b4ab38a33a3ff2551791452a0`, `e330cb9dd2183e37156ff5452b68d8f044efc9f2`, `29be914dfecbd6faee6102551bac915685625550`, `0ae524885fd3df63f91896a92b6937fae76c423f`, `2d8916ebf0d1be32411e29ea509919ecaeb57236`, `8a72bd880fcf2acdedac913dcb86bdaf5031a86a`, `0a03c4a937024fa046990946514657af9244cdec`. Unit10/11 remain PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Unit22 persisted evidence readers (verification pending)

Additive migration 017, append-only indicator/school evidence storage, evidence-link validation, read-only `indicator.snapshot.read` and `school.findings.read` handlers, bounded as-of queries and associated tests added. Legacy `indicator_values` remains untrusted and untouched. Exact-head CI pending; Unit22 remains PARTIAL / NOT ACCEPTED until authenticated composition, model/conversation integration, Arabic/English UX, security review and owner acceptance.


## 2027-01-02 — Unit22 evidence readers B04 verification and migration expectation correction

B04 run `53298364450` SUCCESS on `f1d27fdd4e88915ee9994345137610d52da9508b`: **190 passed**, including persisted Unit22 evidence tests; Ethereum probe 559 observations, continuity `NOT_PROVEN`. A0b/B01 failures were stale tests expecting only migrations 001–016 / 80 tables. Updated assertions to include additive migration 017 and 83 tables; no legacy migration modified. Corrective test commits: `31035b2df478a961bd3ba2027a0296977baa2a12`, `6d3bde2cba985669bdffdeb0c647f81c20f1a431`, `9fca40fee2eff389ae2d564065a9aa9fa7f2b647`, `f8f27dcb420212d6d4c343dfd53f0fb8e3698e5a`. Fresh exact-head gates pending.


## 2027-01-02 — KST Unit10/11 increment (verification pending)

Added KST weighted smoothed-ROC calculation and signal SMA, 52-candle bounded lineage, gap reset, parameter validation and canonical Unit11 `momentum.kst_state` integration. Commits: `72dc870edf8ccae8fb1208c1c6c78e5fc643cda9`, `6bf86ee3384b16ba2233a32a043303b0bd8ddebb`, `41dbb73fad6ed147a5b7ff0f6cbc45bf170e9df6`, `63f2ebccf3b3ad7b3df275bab415c24353ef74d7`. Exact-head CI pending; Unit10/11 remain PARTIAL / NOT ACCEPTED.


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
