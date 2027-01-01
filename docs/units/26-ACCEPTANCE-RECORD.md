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
