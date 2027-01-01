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
| 09 Whales | Wallet/entity attribution confidence, flow provenance, chain coverage | False attribution, duplicate flows, incomplete chain data | Pending |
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


## 2026-12-31 — Unit 11 implementation status synchronization (PR #118)

| Unit | Status | Current implementation candidate | Verified scope | Remaining acceptance gates |
|---|---|---|---|---|
| 11 Analysis Schools | **IN PROGRESS — NOT ACCEPTED** | PR #118; current candidate head at synchronization: `a88218c7980909b34e9b07b5febd0bbccf271ac0` | 51 unique versioned rule IDs; immutable evidence contract; categorical explainable evaluators; 23/51 Unit 10 bridges; DEMA/TEMA/WMA/Donchian additions; explicit owner-defined 12-family Radar school foundation. | 28 adapters remain; evidence gate and evaluator orchestration integration; complete per-rule fixtures/negative tests; final exact-head CI; independent technical review; explicit owner acceptance. |

- Exact prior source head `016c237848388a43e65542b9d4e2899c31b02ad3`: A0a/A0b/A0c/Unit04/B02 all SUCCESS; PR regression 1,109 passed / 27 skipped / 1 warning; Unit 10 137 passed; Unit 13 30 passed; A0a D6 PASS. Run IDs: A0a `52983050343`, A0b `52983050360`, A0c `52983050244`, Unit 04 `52983050317`, B02 `52983050235`.
- The above evidence applies only to `016c237`; it does not validate later threshold-governance or fail-closed default changes.
- Threshold correction: `volatility.stddev_regime` now requires an explicit positive `relative_threshold`; no 2% production default is embedded. Evaluator correction: both school evaluation entry points default to UNVERIFIED and require explicit upstream readiness.
- Current candidate `a88218c7980909b34e9b07b5febd0bbccf271ac0` is **pending exact-head CI**. The 27 optional-live tests remain SKIPPED / UNVERIFIED; point-in-time connectivity is not continuous LIVE evidence.
- This entry records implementation progress only. It is not owner approval and does not change Unit 11 acceptance status.


## 2026-12-31 — BSAM ALARYQY naming and strategy authorization

| Item | Approved name / ID | Status | Boundary |
|---|---|---|---|
| Proprietary analysis school | **BSAM ALARYQY** / proposed ID `bsam.alaryqy.school` | DESIGN DEFINED — NOT ACCEPTED | 12 evidence families; distinct from the 51-rule catalogue. Existing `owner.integrated_radar` code ID retained for compatibility until an additive migration is implemented. |
| Owner strategy | **BSAM ALARYQY** / `bsam.alaryqy.strategy` | RESEARCH_ONLY | Distinct multi-evidence strategy, versioned forecast tracking and pre-registered comparative validation. No proven predictive superiority or operational readiness is claimed. |

- The owner's aspiration that the strategy become more predictive than all other schools is recorded as a research objective, not a result. Superiority claims require fair out-of-sample comparative evidence, uncertainty reporting and independent reproducibility review.
- Probability output remains gated by Unit 19 calibration; historical validation remains gated by Unit 14. Missing/conflicted evidence yields BLOCKED / `أدلة غير كافية`.
- Naming is approved by the owner. Unit 11 and Unit 12 implementation/acceptance states are not changed by naming approval.


## 2026-12-31 — Unit 11/12 candidate exact-head CI (PR #118)

| Gate | Run ID | Result | Scope |
|---|---:|---|---|
| A0a Governance Gate | 52985319143 | SUCCESS | D6, governance/ledger/map validation, exact-main retrospective regression and candidate deterministic regression jobs all passed. |
| A0b HTTP Status Policy | 52985319106 | SUCCESS | Focused HTTP policy tests and full deterministic backend regression jobs passed. |
| A0c Source Provenance Gate | 52985319104 | SUCCESS | Stream provenance tests and full deterministic backend regression jobs passed. |
| Unit 04 Connector Tests | 52985319093 | SUCCESS | Complete backend suite and point-in-time public REST/WebSocket probes passed; not continuous LIVE evidence. |
| B02 Analytics Tests | 52985319141 | SUCCESS | Unit 10 and Unit 13 deterministic test jobs passed. |

All five workflow families above ran against exact PR #118 head `1e1c54f6b3915442a189e83a4627deecbbd464c7`; all jobs/steps completed SUCCESS. This evidence does not transfer to subsequent commits. It does not establish Unit 11/12 acceptance, full adapter coverage, predictive superiority, calibrated probability or continuous LIVE coverage. PR #118 remains draft/open/unmerged; both units remain NOT ACCEPTED.


## 2026-12-31 — PR #118 exact-head verification after evidence synchronization

| Gate | Run ID | Result | Evidence scope |
|---|---:|---|---|
| A0a Governance Gate | 52987097855 | SUCCESS | D6, governance validation, exact-main retrospective and candidate regression, artifacts and final integrity steps. |
| A0b HTTP Status Policy | 52987097930 | SUCCESS | Focused HTTP policy and complete deterministic regression. |
| A0c Source Provenance Gate | 52987097950 | SUCCESS | Stream provenance and complete deterministic regression. |
| Unit 04 Connector Tests | 52987097880 | SUCCESS | Full backend suite and point-in-time REST/WebSocket probes; no continuity claim. |
| B02 Analytics Tests | 52987097921 | SUCCESS | Unit 10 and Unit 13 deterministic test jobs. |

All five workflow families completed SUCCESS on exact PR #118 head `1c8899278fb3b88c1a7fabae13d51ed5d7135630`. The new evidence-sync commit itself requires fresh exact-head CI. Unit 11/12 remain NOT ACCEPTED; 28 Unit 11 adapters remain adapter-required; no superiority or calibration claim is established.

## 2026-12-31 — BSAM ALARYQY code identity and exact-head CI (PR #118)

- Code-level display name `BSAM ALARYQY`; strategy ID `bsam.alaryqy.strategy`, v1.0.0, `RESEARCH_ONLY`; compatibility ID `owner.integrated_radar` retained.
- Regression test asserts the identity constants. Tested code SHA: `d18653fd2b96eab0d19190c5e1edca90442bcb4c`.
- Exact-head CI: A0a `52990752113`, A0b `52990752209`, A0c `52990752090`, Unit04 `52990752155`, B02 `52990752089` — all SUCCESS, all reported jobs/steps successful.
- Unit04 includes point-in-time public REST/WebSocket probes only; it does not prove continuous LIVE. These runs do not constitute Unit11/12 acceptance or establish strategy performance.
- This matrix append changes the tree; fresh exact-head CI is required after the remaining documentation sync. No merge or unit acceptance is implied.


## 2026-12-31 — PR #118 exact-head CI completion

- Exact tested SHA: `8ebc9e15b63228991f21010e1d9233bd9c42a222`.
- A0a `52991780042`, A0b `52991780045`, A0c `52991780163`, Unit 04 `52991780058`, and B02 `52991780127`: all workflow families SUCCESS; every reported job and step completed SUCCESS.
- Unit 04 includes the full backend suite and point-in-time public REST/WebSocket and StreamEngine ticker-adapter probes only; continuous LIVE remains NOT PROVEN.
- Unit 10 and Unit 13 deterministic jobs in B02 passed. This does not expand their previously accepted limited scope.
- Unit 11 remains IN PROGRESS — NOT ACCEPTED; 28/51 school rules remain adapter-required. Unit 12 remains RESEARCH_ONLY — NOT ACCEPTED. No predictive superiority, probability, profitability, or execution claim.
- This evidence applies only to `8ebc9e15...`; subsequent documentation commits require new exact-head CI.
