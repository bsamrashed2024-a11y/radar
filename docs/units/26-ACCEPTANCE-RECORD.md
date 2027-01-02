# Unit 26 — Delivery Acceptance Record

**Status: NOT STARTED / NOT ACCEPTED**

Packaging is blocked until Units 21–25 are accepted. PWA/APK builds must be reproducible from a pinned commit; installation/upgrade and offline/localization checks must pass. Release signing remains owner-controlled and outside the repository. No store publication or public release is authorized.


## 2026-12-30 — Units 24–26 exact-head governance verification

- Exact PR #100 head: 21ff43952ee5bda290a45830583e06c5f9df3fbf; base main: 333b2f38283d0bbccfa892dcca8bd7424a972299.
- A0a Governance Gate run 52786834515 completed SUCCESS on this exact head.
- This is documentation governance evidence only. Units 24–26 remain PENDING / NOT ACCEPTED. Unit 26 packaging remains blocked on Units 21–25 acceptance.
- No runtime packaging, SDK, signing key, paid build service, store publication or public release is implemented or approved.


## 2026-12-31 — Current-main implementation inventory

Baseline inspected: `main @ b4ead64ba4615a46846111388c09605f89a3c053`. Existing PWA manifest, service worker and static-shell workflow provide a web-installable foundation. They do not establish a reproducible Android APK, Capacitor/native wrapper, signing pipeline, installation/upgrade verification on supported devices, Play Store package or public release. Signing remains owner-controlled and no paid build service is approved. Unit 26 remains NOT STARTED / NOT ACCEPTED.


## 2027-01-01 — PR #127 experimental Android build scaffold

- Added minimal Java WebView Android project using JDK17, AGP8.7.3, Gradle8.9 and Android SDK35; no Android Studio or Flutter plugin required.
- Added asset-copy/debug build script and GitHub Actions workflow producing an debug-signed APK (not release-signed) artifact. No signing keys, paid build service or store publication.
- Security defaults: cleartext disabled, mixed content blocked, file-to-file and universal file access disabled; only INTERNET permission.
- Build/install/device evidence pending. This is not a release artifact or completed Unit26.
- Unit26 remains EXPERIMENTAL BUILD SCAFFOLD / NOT ACCEPTED pending exact-head APK build, APK inspection, emulator/device tests, WebView/PWA localization/offline validation, upgrade tests, Units21–25 acceptance and owner-controlled signing.


## Secure asset origin and emulator gate — 2027-01-01

- Replaced direct file:// loading with AndroidX WebViewAssetLoader (HTTPS-like appassets origin), enabling ES modules and service-worker-compatible secure local assets while keeping file access disabled.
- External HTTPS links are opened outside the app; non-HTTPS external navigation is blocked.
- Added APK metadata/permission inspection and an Android emulator install/launch/UI dump smoke gate. Exact latest-head build and emulator results pending.


## Emulator runner constraint — 2027-01-01

- Hardened WebViewAssetLoader APK built successfully on exact prior code head; aapt confirmed package com.bsamrashed.radar.debug, min SDK 23, target SDK 35 and INTERNET as the only declared permission. SHA-256: 0c9e6cdebbc23ca29aafd432ce3f6894366077c8d9623f61be1c16e1111ccc91.
- Emulator smoke could not boot because the runner lacks hardware CPU acceleration/KVM; emulator reported software CPU emulation disabled. Updated the runner to explicitly permit Android emulator TCG software fallback. Rerun pending; no device acceptance is claimed yet.


## Signing terminology correction — 2027-01-01

Gradle assembleDebug uses the generated Android debug signing identity. The APK is therefore debug-signed, not unsigned and not release-signed. The artifact must not be represented or distributed as a production release; owner-controlled release signing remains outside the repository and CI.


## 2027-01-01 — Exact-head CI revalidation (previous code head 6f02add5c0d0441c33fc119b6ed271ac4f979c4d)

- A0a run 53192416186 SUCCESS: D6/governance checks passed; regression 911 passed / 27 skipped on baseline and 1309 passed / 27 skipped on PR head.
- A0b run 53192416122 SUCCESS: focused HTTP policy 157 passed; full regression 1309 passed / 27 skipped.
- A0c run 53192416115 SUCCESS: provenance regression 18 passed; full regression 1309 passed / 27 skipped.
- Unit04 run 53192416117 SUCCESS: point-in-time REST+WS succeeded for OKX, Coinbase, KuCoin, Gate.io, Bitget, MEXC and HTX. Bybit REST 403 (WS responded); Kraken REST HTTP 200 invalid payload (WS responded); Binance stream ticker timed out. No continuity claim.
- Unit06 run 53192416100 SUCCESS: 140 component tests passed; browser freshness (90-second quote expiry), snapshot-envelope expiry and fallback matrix passed; full regression 1309 passed / 27 skipped. Optional-live job SKIPPED; Gold API evidence point-in-time only.
- B02 run 53192416107 SUCCESS: Unit11 183 passed, Unit12 17 passed, Unit13 30 passed, Unit18 6 passed; Unit10/14/19/20 jobs SUCCESS.
- B04 run 53192416120 SUCCESS: 182 passed; Ethereum RPC point-in-time range 26759672–26759676 returned 890 observations; continuity NOT_PROVEN.
- B01 run 53192416135 SUCCESS: Unit07 and Unit08 limited-scope evidence jobs SUCCESS.

These results apply only to the stated head. They are not owner acceptance, production certification, all-provider support, 51 validated school adapters, or proof of continuous LIVE feeds. Unit 09/11 and Units 21–25 remain partial; Unit 26 remains deferred. No APK built.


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
