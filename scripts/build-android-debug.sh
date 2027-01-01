#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

mkdir -p android/app/src/main/assets
cp -R frontend/. android/app/src/main/assets/

gradle --no-daemon --stacktrace -p android assembleDebug

APK="android/app/build/outputs/apk/debug/app-debug.apk"
test -s "$APK"
sha256sum "$APK"
printf 'APK_PATH=%s\n' "$APK"
