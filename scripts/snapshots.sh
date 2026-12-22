#!/bin/sh
# Saves pictures of every screen into a new folder. Uses temporary data, never real progress.
# Usage: scripts/snapshots.sh [WIDTHxHEIGHT]
cd "$(dirname "$0")/.." || exit 1
app=${PY150_APP:-build/check/Build/Products/Debug/Py150.app}/Contents/MacOS/Py150
out=$(mktemp -d "${TMPDIR:-/tmp}/py150-shots.XXXXXX")
pids=""
for part in pages lesson viz; do
  PY150_IN_MEMORY=1 PY150_SNAPSHOTS="$out" PY150_PART=$part PY150_SIZE="$1" PY150_VIZ=20,25,133,743,56,57,338,22,73 "$app" > "$out/$part.log" 2>&1 &
  pids="$pids $!"
done
( sleep 60; for p in $pids; do kill "$p" 2>/dev/null; done ) & guard=$!
code=0
for p in $pids; do wait "$p" || code=1; done
kill "$guard" 2>/dev/null
echo "$out ($(ls "$out"/*.png | wc -l | tr -d ' ') pictures, status $code)"
exit $code
