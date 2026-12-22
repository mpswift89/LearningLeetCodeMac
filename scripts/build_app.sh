#!/bin/sh
# Builds the app into build/ and prints only errors, warnings and the result.
cd "$(dirname "$0")/.." || exit 1
xcodegen generate --quiet || exit 1
xcodebuild -project Py150.xcodeproj -scheme Py150 -destination "platform=macOS,arch=$(uname -m)" -derivedDataPath build "${@:-build}" > build.log 2>&1
code=$?
grep -E "error:|warning:|BUILD|TEST (SUC|FAIL)|Executed" build.log | sort -u | head -60
exit $code
