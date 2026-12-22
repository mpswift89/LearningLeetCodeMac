#!/bin/sh
# Builds into build/check and runs the app tests in parallel groups, together with the core tests.
cd "$(dirname "$0")/.." || exit 1
logs=$(mktemp -d "${TMPDIR:-/tmp}/py150-tests.XXXXXX")
xcodegen generate --quiet || exit 1
xcodebuild -project Py150.xcodeproj -scheme Py150 -destination "platform=macOS,arch=$(uname -m)" -derivedDataPath build/check build-for-testing > "$logs/build.log" 2>&1
code=$?
grep -E "error:|warning:" "$logs/build.log" | grep -v appintents | sort -u
[ $code -eq 0 ] || { echo "build failed: $logs/build.log"; exit 1; }
run=$(ls build/check/Build/Products/*.xctestrun | head -1)
pids=""
group() {
  name=$1; shift
  xcodebuild test-without-building -xctestrun "$run" -destination "platform=macOS,arch=$(uname -m)" "$@" > "$logs/$name.log" 2>&1 &
  pids="$pids $!"
}
group layout -only-testing:Py150Tests/LayoutTests
group keyboard -only-testing:Py150Tests/KeyboardTests -only-testing:Py150Tests/MenuTests
group rest -skip-testing:Py150Tests/LayoutTests -skip-testing:Py150Tests/KeyboardTests -skip-testing:Py150Tests/MenuTests
swift test --package-path Packages/Py150Core --parallel > "$logs/core.log" 2>&1 & pids="$pids $!"
fail=0
for p in $pids; do wait "$p" || fail=1; done
grep -hE "Tests.swift:[0-9]+: error:" "$logs"/*.log | sed 's/^.*Tests\/*//' | sort -u
for n in layout keyboard rest; do echo "$n: $(grep Executed "$logs/$n.log" | tail -1 | xargs)"; done
echo "core: $(grep -cE '^\[[0-9]+/[0-9]+\] Testing' "$logs/core.log") tests"
[ $fail -eq 0 ] && echo "ALL PASSED" || { echo "FAILED, logs in $logs"; exit 1; }
