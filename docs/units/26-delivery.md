# Unit 26 — PWA Packaging, Android Build and Delivery

**Batch:** B08 (final delivery)  
**Specification:** DRAFT BASELINE — B07 AND SECURITY DEPENDENCY GATED  
**Implementation:** EXPERIMENTAL ANDROID WEBVIEW DEBUG BUILD SCAFFOLD — PR #127 — NOT ACCEPTED  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## Purpose and release boundary
Produce reproducible, installable PWA and Android package artifacts after Units 21–25 pass. Packaging does not authorize public release, store publication, paid hosting or disclosure of signing credentials.

## PWA artifact
Pin source commit, build toolchain, dependency lock state, manifest/service-worker versions and build configuration. Verify installability, app identity, icons, offline shell, update flow, cache freshness, route fallback, locale assets and API origin configuration. A PWA build must not contain secrets or point to unapproved production endpoints.

## Android package
The packaging technology and build path remain OWNER_DECISION_REQUIRED until a free, maintainable and reproducible option is validated against the existing frontend. Prefer local/CLI builds that avoid mandatory paid services. Document required SDK/toolchain versions and environment; no new paid dependency or subscription.

Build the APK from a pinned commit in a clean environment. Record package ID, version, build metadata, source SHA, dependency manifest, artifact hash and signing certificate fingerprint. Debug and release signing are distinct.

## Signing-key custody
Release signing keys and passwords are owner-controlled, generated and stored outside the repository. They must never appear in Git history, CI logs, artifacts, screenshots or chat. CI may build unsigned/debug artifacts without release secrets; release signing requires explicit owner-controlled procedure. No store upload or public release without explicit approval.

## Installation and update verification
Test clean install, upgrade over prior version, uninstall/reinstall, permission prompts, deep links, Arabic/English direction, offline behavior, reconnect, service-worker/cache update and API compatibility on supported Android versions/devices. Record device/OS, install result, crash logs with secrets redacted and artifact hashes.

## Delivery manifest
Each release includes PWA/APK artifacts, SHA-256 hashes, source commit, build environment, dependency manifest, signing status, test report, known limitations, update/rollback instructions and release approval reference. Never claim an artifact is signed, installable or verified unless the corresponding check passed.

## Acceptance
Unit 26 remains PENDING until Units 21–25 are accepted, PWA/APK builds are reproducible, installation/upgrade tests pass on supported devices, signing-key custody is verified, security scans pass, artifacts/hashes are recorded and the owner explicitly approves release. No public publication or paid service is implied.


## Integrated runtime increment — 2027-01-01

PR #127 adds a minimal Java Android WebView wrapper that packages the existing frontend assets without Flutter plugins, Capacitor or Android Studio:
- Android Gradle project pinned to AGP 8.7.3 / Gradle 8.9 / JDK 17 / compile SDK 35.
- Native WebView wrapper with JavaScript/DOM storage enabled, file-to-file and universal file access disabled, cleartext traffic disabled and mixed content blocked.
- Build script copies the PWA frontend into Android assets and produces an debug-signed APK (not release-signed).
- GitHub Actions workflow installs the Android SDK platform/build tools and uploads the debug APK artifact. No signing key or paid build service is used.

This is a build scaffold, not a verified installable release. It still requires exact-head workflow success, APK inspection, emulator/device installation and navigation checks, PWA/locale/offline behavior validation inside WebView, upgrade/reinstall tests, release signing owned outside the repository and acceptance of Units 21–25. No store publication or public release is authorized.


## Signing terminology correction — 2027-01-01

Gradle assembleDebug uses the generated Android debug signing identity. The APK is therefore debug-signed, not unsigned and not release-signed. The artifact must not be represented or distributed as a production release; owner-controlled release signing remains outside the repository and CI.
