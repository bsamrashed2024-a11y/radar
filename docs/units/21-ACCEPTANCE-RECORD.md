# Unit 21 — PWA and Localization Acceptance Record

**Status: NOT STARTED / NOT ACCEPTED**

Specification-only. Arabic RTL and English LTR must be complete across every screen, status, error, alert and accessibility label. Cached data must retain original timestamps and stale/offline labels. No live module integration is authorized without accepted read contracts.

Acceptance requires responsive/device, localization, accessibility, navigation, offline/cache freshness, service-worker and exact-head regression evidence.


## 2026-12-30 — B07 exact-head governance verification

- Exact PR #99 head: 78fe7955f052f5f163e01ed8fda400b1dbf51d80; base main: 333b2f38283d0bbccfa892dcca8bd7424a972299.
- A0a Governance Gate run 52786439691 completed SUCCESS on this exact head.
- This is documentation governance evidence only. Units 21–23 remain NOT STARTED / NOT ACCEPTED; module integration, Radar AI tools and alerts remain gated on accepted upstream read contracts.
- No paid AI provider, push/background delivery, live module integration, secrets or notification provider is implemented or approved.


## 2026-12-31 — Current-main implementation inventory (limited foundation)

Baseline inspected: `main @ b4ead64ba4615a46846111388c09605f89a3c053`.

Existing artifacts: `frontend/index.html`, `frontend/manifest.json`, `frontend/service-worker.js`, `frontend/js/router.js`, `frontend/js/views/home.js`, `frontend/js/views/coin.js`, and `backend/tests/test_unit_21_pwa_shell.py`. The test file contains seven shell/fallback checks covering service-worker scope, network-first navigation/dynamic data, cache build stamping, bounded metal API timeout/parallel snapshot start, legal route/cache and configurable API base.

This is a limited Arabic-first PWA shell, not completed Unit 21. The router and view strings are Arabic-only; full English translation, immediate language switching, complete RTL/LTR coverage, comprehensive screen/navigation accessibility, supported-device/offline validation and full-universe crypto views remain unimplemented or unverified. Existing metal display is not evidence of crypto-market integration. Status is therefore FOUNDATION EXISTS — NOT ACCEPTED, not a completed localization/UI unit.


## 2027-01-01 — PR #127 bilingual core-view slice

- Added Arabic/English translation dictionary, persisted language preference, immediate language switching and document RTL/LTR attributes.
- Localized home, coin, alerts, Radar AI, legal/privacy, metals cards/status/freshness and five-route navigation.
- Added language toggle and keyboard-visible focus styles; five-column mobile navigation.
- Unit21 remains PARTIAL / NOT ACCEPTED. Full dynamic-string audit, all-route RTL/LTR/accessibility, crypto detail coverage, offline/device/PWA install validation remain pending.
- Exact-head frontend/browser CI pending.


## Browser localization verification refinement — 2027-01-01

- Updated the metals snapshot count to retain localized Arabic wording (5 من 5) and English wording (5 / 5).
- Extended the Unit06 real-browser smoke to toggle Arabic→English→Arabic and assert document lang/dir plus localized navigation. Exact latest-head browser result pending.


## Cross-unit regression correction — 2027-01-01

- A0b/A0c/Unit04 regression identified a stale Unit21 shell assertion that expected the Arabic disclaimer literal inside legal.js. Since text now correctly lives in the shared i18n dictionary, the test now asserts the route references the disclaimer key and the Arabic translation exists in i18n.js. Exact latest-head regression pending.
- Browser smoke on the preceding code head passed the Arabic→English→Arabic toggle, document lang/dir and navigation label checks; localized numeric formatting and missing-translation fallback were subsequently tightened.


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
