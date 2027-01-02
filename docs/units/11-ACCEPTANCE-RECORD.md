# Unit 11 — Analysis Schools Acceptance Record

## Current disposition
**PARTIAL / NOT ACCEPTED** for the full canonical school system. The deterministic school contract and a growing subset of real Unit10 indicator adapters are implemented and regression-tested. The 50-rule registry is not equivalent to 50 fully connected live/production schools.

## Implemented evidence
- Canonical `SCHOOL_RULES` registry contains 50 distinct, versioned rule identifiers.
- Deterministic categorical rule evaluation rejects missing, malformed and non-finite values.
- School evidence eligibility checks enforce identity, freshness, timeframe and closed-candle constraints.
- Unit10 indicator bridge binds actual calculated points to school findings, including EMA/SMA/WMA/DEMA/TEMA alignment, RSI/MACD, Bollinger/ATR, ADX, stochastic, CCI, ROC, Williams %R, Keltner, Ichimoku, Stoch RSI, MFI, CMF, VWAP, volume participation/relative volume, Donchian and now Aroon.
- BSAM ALARYQY owner school preserves 12 evidence families, source lineage, independence groups and contradictory evidence; it does not invent missing evidence or calibrated probabilities.

## Aroon extension — exact evidence
Code head: `47281bb4a76f16a0b86452cc7b278742fac6f87d`.
- Unit10 Aroon outputs `aroon_up` and `aroon_down`, configurable rolling period (default 25), values bounded to 0–100.
- Most-recent equal extreme wins, documented in code and tested.
- Rolling-window lineage is limited to the configured period; candle gaps reset the window; open candles are excluded by the common engine.
- Unit11 `trend.aroon_state` adapter consumes the real Unit10 Aroon point and validates candle identity via the shared bridge.
- B02 run `53195240532`: Unit10 **141 passed**; Unit11 canonical + integration suite **184 passed**.

## Remaining acceptance requirements
1. Implement real Unit10 calculations and bridge adapters for remaining canonical school rules; do not map rules to synthetic values or rename prototypes as canonical.
2. Validate each adapter's formula, parameter semantics, warm-up, lineage, gap behavior, domain boundaries and deterministic output.
3. Add multi-timeframe evaluation and persistence/invalidation/replay contracts.
4. Connect all 12 BSAM ALARYQY evidence families to validated upstream services; missing families remain explicitly unavailable.
5. Complete end-to-end UI/AI/strategy consumption, source status and owner review.

## Scope boundaries
- Rule findings are categorical technical evidence, not forecasts, probabilities or trading instructions.
- A passing deterministic suite does not establish live data, production eligibility, predictive edge or continuous operation.
- Strategy status remains RESEARCH_ONLY; no superiority claim is made.
- This record does not claim full Unit11 acceptance. Explicit owner acceptance is still required for the complete scope.


## 2027-01-01 — second real Unit10 adapter

Added Unit10 Vortex calculation and connected it to canonical school `trend.vortex_state`; together with the earlier Aroon adapter, two more canonical rules now consume real indicator-engine output. B02 run `53196347332` on code head `9b2147449ef2e241bc13720b27ecd6478a67f4d2`: Unit10 **145 passed**, Unit11 **185 passed**. Remaining canonical adapter gaps, multi-timeframe evaluation, persistence/invalidation/replay, full 12-family upstream integration and owner review remain open. Unit11 stays PARTIAL / NOT ACCEPTED.


## 2027-01-02 — third real Unit10 school adapter

Added OLS linear-regression slope as a real Unit10 indicator and connected it to canonical `trend.linear_regression_slope`. Tests cover exact OLS arithmetic, output unit, bounded lineage, gap reset, warm-up and invalid period. B02 exact head `a4195dc8479b4e58d735b504bcbfabba9a8f15d8`: Unit10 **147 passed**, Unit11 **198 passed**. Unit11 remains PARTIAL / NOT ACCEPTED: many canonical adapters, multi-timeframe evaluation, persisted evidence/invalidation/replay and owner review are still outstanding.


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


## 2027-01-02 — PPO momentum school adapter

Connected Unit10's actual `ppo` output to canonical Unit11 `momentum.ppo_state`. Added bridge coverage for canonical rule binding and observed PPO values. Exact head `42026cf1cc1b37e1e8c8780cad1a4aa83d80c5b6`; B02 run `53292284603`: **204 passed** across the canonical school/integration suite; Unit10 passed **165**. Unit11 remains PARTIAL / NOT ACCEPTED because remaining canonical adapters, multi-timeframe evaluation, persisted evidence/invalidation/replay and owner review remain outstanding.


## 2027-01-02 — TRIX canonical school adapter (CI pending)

Connected the actual Unit10 `trix` value to canonical Unit11 `momentum.trix_direction`, retaining the existing sign-based rule evaluation and candle-identity checks. Added a cross-unit test consuming the real Unit10 `IndicatorPoint`. Implementation is present on PR #127 head `0f9d91e05b6fc848c9c143e6bf9157b6ce2086b4`; exact-head CI is not yet available, so no pass count is claimed. Unit11 remains PARTIAL / NOT ACCEPTED; other missing adapters, persistence, replay/invalidation, multi-timeframe orchestration and owner review remain open.


## 2027-01-02 — DPO school adapter (verification pending)

Connected the existing canonical `momentum.dpo_regime` rule to the new deterministic Unit10 DPO output through the shared indicator-school adapter. Integration test verifies the school finding consumes the actual Unit10 output and observed value. This does not constitute complete Unit11 acceptance; exact-head CI and remaining canonical adapters/persistence/replay/invalidation/owner review remain open.


## 2027-01-02 — Awesome Oscillator school adapter (verification pending)

Connected canonical `momentum.awesome_oscillator` to Unit10 `awesome_oscillator` output via the indicator-school adapter. Integration test asserts the observed `ao` equals the actual Unit10 output. Unit11 remains PARTIAL / NOT ACCEPTED pending exact-head CI and remaining adapters/persistence/replay/invalidation/owner review.


## 2027-01-02 — DPO bridge correction and AO precision test correction (CI pending)

Exact-head regression on `f1d13de62fca2c8a080b90c41404696ff2f14d9f` exposed two failures across A0b/A0c/Unit04: the Unit10 Awesome Oscillator test compared a 28-significant-digit engine result with a lower-precision default-context oracle using strict equality; and the DPO adapter branch was absent from `evaluate_indicator_school`, so the DPO integration test failed closed with `unit10_adapter_required_for_school`. Corrected the DPO bridge to select the actual `dpo` IndicatorPoint and map its value to canonical `dpo`; changed only the AO test oracle comparison to a bounded `1e-26` Decimal tolerance consistent with engine output rounding. Commits: `39e42778c374dd9c8317ebb9fc66ab899023bb69`, `24d5d006311a502220a77e807263cb18ba433417`. New exact-head Actions are pending; no pass count is claimed. Unit11 remains PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Fisher canonical adapter (CI pending)

Added Unit11 `momentum.fisher_state` bridge to the actual Unit10 Fisher Transform `IndicatorPoint`, mapping both `fisher` and `trigger` values without synthetic values. Integration test asserts both observed values match the engine output. Implementation/test commits: `6f94865a8c2674b6a861f46d83d91914ee9e3e5a`, `25ea9800ff691b29f54dd0b6078655337dd471fd`; exact-head CI pending. Unit11 remains PARTIAL / NOT ACCEPTED pending the remaining canonical adapters, multi-timeframe evaluation, persisted evidence/invalidation/replay and owner review.


## 2027-01-02 — Fisher verification and Ultimate Oscillator adapter (CI pending)

Fisher Transform integration is verified on exact head `a4ba82ecd2284f30da76347793b740bb55f5864e`: Unit11 canonical/integration suite **208 passed** in B02 run `53296921222`. Added Unit10 `ultimate_oscillator` and connected its actual `uo` output to canonical Unit11 `momentum.ultimate_oscillator`; cross-unit test asserts observed value equality. Implementation/test commits: `c1ae47fbc1248a774f27d7c5208c9d0ef4ecb0f7`, `987643097f5c2a9b4ab38a33a3ff2551791452a0`, `e330cb9dd2183e37156ff5452b68d8f044efc9f2`, `29be914dfecbd6faee6102551bac915685625550`. Exact-head CI pending. Unit11 remains PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Ultimate Oscillator and Force Index school adapters (CI pending)

Connected actual Unit10 `ultimate_oscillator` output to canonical `momentum.ultimate_oscillator`, and actual Unit10 `force_index` output to canonical `momentum.force_index`; integration tests assert observed values equal the source IndicatorPoint outputs. Unit10 calculations include deterministic formulas, explicit units, bounded/recursive lineage, gap handling and fail-closed edge cases. Exact-head CI pending; Unit11 remains PARTIAL / NOT ACCEPTED.


## 2027-01-02 — KST canonical school adapter (CI pending)

Connected the actual Unit10 `kst` output (`kst`, `signal`) to canonical Unit11 `momentum.kst_state` and added cross-unit assertions for both values. Commits: `6bf86ee3384b16ba2233a32a043303b0bd8ddebb`, `63f2ebccf3b3ad7b3df275bab415c24353ef74d7`. Exact-head CI pending; Unit11 remains PARTIAL / NOT ACCEPTED.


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
