# Radar Android debug build

This is a minimal Android WebView shell for the existing PWA. It is a development/debug artifact, **not a release-signed APK** and not approved for store publication.

## Toolchain
- JDK 17
- Gradle 8.9
- Android SDK platform 35 and build-tools 35.0.0
- AndroidX WebKit 1.12.1 (free/open-source; used for WebViewAssetLoader)
- No Android Studio requirement; no paid build service.

## Build
From the repository root, with Android SDK and Gradle available:

```bash
bash scripts/build-android-debug.sh
```

The script copies `frontend/` into `android/app/src/main/assets/`, builds `assembleDebug`, and prints the APK SHA-256. Output:

`android/app/build/outputs/apk/debug/app-debug.apk`

The CI workflow also checks package ID, version, min/target SDK and declared permissions, then uploads a 14-day Actions artifact and attempts an emulator install/launch smoke test.

## Runtime security boundary
- Assets are served through `https://appassets.androidplatform.net/assets/` using AndroidX WebViewAssetLoader, not direct `file://` URLs.
- JavaScript and DOM storage are enabled for the PWA.
- File/content access, file-to-file access and universal file access are disabled.
- Cleartext HTTP and mixed content are disabled.
- Only INTERNET permission is declared.
- External HTTPS links open outside the app; non-HTTPS external navigation is blocked.

## Release boundary
The Gradle debug build uses the generated Android debug signing identity. It is not a production release signature. Release signing keys must remain owner-controlled and outside the repository and CI artifacts. Do not upload this debug APK to an app store or distribute it as a production release. Unit 26 remains unaccepted until device/install/upgrade/offline/localization tests and Units 21–25 acceptance are complete.
