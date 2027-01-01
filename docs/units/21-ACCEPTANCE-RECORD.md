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
