# Unit 13 — Timeframes and Candle Normalization Acceptance Record

**Status: ACCEPTED — LIMITED PROVIDER-NEUTRAL DETERMINISTIC SCOPE (2026-12-30)**

## Scope
Provider-neutral canonical UTC timeframe registry and strict candle validation. Canonical periods: 1m, 5m, 15m, 30m, 1h, 4h, 6h, 12h, 1d, 1w and 1M. The 10m period is derived only.

## Implementation boundary
- Fixed periods align to UTC boundaries; weekly periods align to Monday UTC and monthly periods to calendar month boundaries.
- CLOSED candles are rejected before their interval end; OPEN candles remain observable but are not eligible for indicator calculations or derived output.
- A 10m candle requires exactly two consecutive, valid, CLOSED native 5m parents with matching instrument/source identity, and evaluation at/after the complete 10m interval end.
- Missing/invalid parents preserve a GAP; incompatible volume semantics produce PARTIAL with volume unavailable.
- Parent IDs and derivation version are retained. No native 10m capability is implied.

## Evidence
- Code: `backend/radar/analytics/timeframes.py`
- Tests: `backend/tests/test_unit_13_timeframes.py`
- Exact-head CI evidence previously recorded on code head `27ba3ca086c775b122fc7810d811e665b08560d4`: A0a/A0b/A0c all SUCCESS, each full deterministic regression 798 passed, 27 skipped, 1 warning. Unit 04 workflow SUCCESS. Artifacts are listed in `docs/ACCEPTANCE-MATRIX.md`.
- Documentation-only ledger/record commits followed the tested code head; rerun exact-head CI on the final PR head before acceptance.

## Open gates
1. Independent review of alignment, UTC/calendar edge cases, parent validation, gaps, volume semantics and lineage is outstanding.
2. Per-venue native timeframe capability and any production data freshness are outside this domain-only slice and remain unverified.
3. The 27 optional live-market tests are skipped/UNVERIFIED; no continuous LIVE claim is made.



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

## Decision
**NOT ACCEPTED / NO-GO** until an independent reviewer records findings, any required fixes are applied, fresh exact-head CI succeeds, and the owner/acceptance process is completed. CI success alone is not acceptance.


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


## 2026-12-30 — Current-head CI and B02 workflow reconciliation

- Current implementation PR head before this documentation reconciliation: `680c3e67788fa4728d62b28d0a41aee7036f046c`; current main baseline: `333b2f38283d0bbccfa892dcca8bd7424a972299`.
- A0a Governance Gate run `52770254537`, A0b HTTP Status Policy `52770254439`, A0c Source Provenance `52770254438`, and Unit 04 Connector Tests `52770254521` all completed SUCCESS on that head.
- Added dedicated workflow `.github/workflows/b02-analytics.yml` to run Unit 13 timeframe tests independently and publish an HTML report. It has not yet produced a run on its new commit/head; exact-head evidence is pending.
- Unit 13 tests must verify UTC fixed/calendar boundaries, CLOSED-only eligibility, parent lineage, and 10m derivation from exactly two consecutive valid CLOSED 5m parents. No venue-native 10m capability is claimed.
- Unit 13 remains **NOT ACCEPTED / NO-GO** pending the dedicated exact-head test run, technical review closure, and explicit owner acceptance. No merge or LIVE/SUPPORTED claim is authorized.


## 2026-12-30 — Dedicated B02 exact-head CI result

- Exact PR head tested: `ff379095910a175cad1c5a01e1bd9eee539df697`.
- B02 Analytics Tests run `52773266575`: SUCCESS. Unit 13 timeframe job: **30 passed**, artifact `18250251561`.
- Shared required gates on the same head: A0a `52773266657` SUCCESS; A0b `52773266671` SUCCESS; A0c `52773266584` SUCCESS; Unit 04 `52773266606` SUCCESS.
- A0a exact-main retrospective regression: **691 passed / 27 skipped / 1 warning**. PR regression: **801 passed / 27 skipped / 1 warning**. The 27 skipped optional-live tests remain UNVERIFIED, not passes.
- This proves the deterministic Unit 13 test suite passes on this exact head; it does not prove native venue 10m support or live data availability. Unit 13 remains **NOT ACCEPTED / NO-GO** pending remaining review/owner gates and exact-head revalidation after any further code changes.


## 2026-12-30 — Current B02 implementation revalidation

- Exact tested head: `c44e9b6f0b258bf3036e21fe304a7dc52560f5ce`. B02 run `52774931086`: Unit 13 **30 passed**, SUCCESS; Unit 10 **93 passed**, SUCCESS.
- A0a `52774931036`, A0b `52774931026`, A0c `52774931059`, Unit 04 `52774931028` all SUCCESS on the same exact head. A0a regression: exact-main **691 passed / 27 skipped / 1 warning**; PR **814 passed / 27 skipped / 1 warning**.
- The lineage correction also changed the output `interval_start` to the first actual dependency candle; the Unit 10 exact-lineage tests cover the dependency-window and UTC VWAP reset behavior. No venue-native 10m support is claimed.
- 27 optional-live tests remain UNVERIFIED. Unit 13 remains **NOT ACCEPTED / NO-GO** pending final-head revalidation after documentation sync and explicit owner acceptance.


## 2026-12-30 — Final documentation-head CI reconciliation

- Final PR documentation head: `be0bb5fb620ebc3c4c77d3bb309fa5dbfa228280`; application/test code unchanged from tested code head `c44e9b6f0b258bf3036e21fe304a7dc52560f5ce`.
- All five required workflow families SUCCESS on the final documentation head: B02 `52775693116` (Unit 13 **30 passed**, Unit 10 93 passed); A0a `52775693084`; A0b `52775693085`; A0c `52775693137`; Unit 04 `52775693076`.
- A0a exact-main regression 691 passed / 27 skipped / 1 warning; PR regression 814 passed / 27 skipped / 1 warning. Optional-live skips remain UNVERIFIED.
- Unit 13 remains **NOT ACCEPTED** until explicit project-owner acceptance. The 10m implementation is derived from 5m parents and does not imply native 10m venue support.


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


## 2026-12-30 — Final post-Ichimoku exact-head verification

- Exact PR #87 head: `42f8cd3f7603eb5df1d5903a3b51008d09dc6723`; base `333b2f38283d0bbccfa892dcca8bd7424a972299`.
- Unit 13 timeframe engine: **30 passed** in B02 Analytics Tests run `52781313471`.
- A0a Governance Gate `52781313579`: SUCCESS; D6 PASS; full PR regression **848 passed / 27 skipped / 1 warning**.
- A0b `52781313751`, A0c `52781313595`, and Unit 04 `52781313692`: SUCCESS on this exact head.
- Optional-live tests remain SKIPPED / UNVERIFIED; point-in-time connectivity is not continuity evidence. 10m remains derived from eligible closed 5m parents only; no native 10m venue capability is claimed.
- Maintainer technical review remains **NOT INDEPENDENT**. Unit 13 remains **PENDING EXPLICIT OWNER ACCEPTANCE / NOT ACCEPTED**. PR #87 remains open and unmerged.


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


## 2026-12-30 — Exact-head verification refresh

- PR #87 documentation head: `215f41e868ebfabb3f4bdfade3a8e8f5ec0df477`.
- Required workflows on this exact head: B02 Analytics `52784421423`, A0a Governance `52784421431`, A0b HTTP Status `52784421407`, A0c Provenance `52784421441`, Unit 04 Connector `52784421435` — all completed SUCCESS.
- Unit 13 focused tests: 30 passed on code head `42f8cd3f7603eb5df1d5903a3b51008d09dc6723`; later commits through `215f41e` are documentation/evidence-only.
- No unresolved review threads were returned. Maintainer comments are NOT INDEPENDENT and NOT APPROVAL.
- 27 optional-live tests remain SKIPPED / UNVERIFIED. 10m remains a derived timeframe, not a native venue capability.
- Status remains **PENDING EXPLICIT OWNER ACCEPTANCE — NOT ACCEPTED**. PR #87 remains open and unmerged.

## 2026-12-30 — Exact-head CI result (PR #87)

- Tested documentation head: `82b6c2a4c81ceac4c9e588f5a785f96c0c51bf37`.
- All five required workflow families completed SUCCESS: B02 `52795493622`, A0a `52795493579`, A0b `52795493728`, A0c `52795493615`, Unit 04 `52795493717`.
- Unit 10 focused: 127 passed (artifact `18257879137`); Unit 13 focused: 30 passed (artifact `18259606519`).
- Full PR regression: 848 passed / 27 skipped / 1 warning. A0a baseline: 691 passed / 27 skipped / 1 warning; D6 PASS.
- Reports: A0a baseline `18260100526`; A0a PR regression `18258683126`; A0b regression `18257974172`; A0c regression `18259277556`; Unit 04 backend `18258449407`.
- Optional-live checks remain 27 SKIPPED / UNVERIFIED. Unit 04 connectivity job is a point-in-time probe only.
- Maintainer comments remain NOT INDEPENDENT / NOT APPROVAL; no unresolved review threads were returned.
- This evidence is technical CI evidence only. Units 10 and 13 remain **PENDING EXPLICIT OWNER ACCEPTANCE — NOT ACCEPTED**; PR #87 remains OPEN / UNMERGED.


## Exact-head limited-scope evidence reconciliation — PR #87 (2026-12-30)

- Verified PR head: `4949ae1e3485cf1e25915d6f5701830e1784cb04`.
- Focused B02 Analytics run `52796162069`: SUCCESS — Unit 10: **127 passed**; Unit 13: **30 passed**.
- A0a Governance Gate run `52796162084`: SUCCESS — baseline regression 691 passed / 27 skipped / 1 warning; PR regression 848 passed / 27 skipped / 1 warning; D6 PASS.
- A0b HTTP Status Policy run `52796162092`: SUCCESS.
- A0c Source Provenance Gate run `52796162240`: SUCCESS.
- Unit 04 Connector Tests run `52796162033`: SUCCESS. Its connectivity probe is point-in-time evidence only.
- All five workflow families above were returned as completed SUCCESS for this exact PR head. The 27 optional-live tests remain SKIPPED / UNVERIFIED, not passes.
- Review route remains maintainer technical review **NOT INDEPENDENT / NOT APPROVAL**. No independent human approval is recorded.
- This is exact-head technical evidence, not unit acceptance. Unit 10 and Unit 13 remain **PENDING EXPLICIT OWNER ACCEPTANCE — NOT ACCEPTED**. No LIVE/SUPPORTED/CONTINUOUS, native 10m venue support, or uninterrupted service claim is made.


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
