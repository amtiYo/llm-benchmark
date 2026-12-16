#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
export TMPDIR="$PWD/Saved/Tests/Fleet"
mkdir -p "$TMPDIR"
export BLENDER_USER_CONFIG="$TMPDIR/blender"
export PYTHONDONTWRITEBYTECODE=1
"/Applications/Blender.app/Contents/MacOS/Blender" --background --factory-startup --threads "${FLEET_THREADS:-3}" --python-exit-code 1 --python Tools/Fleet/preview.py -- "$@" > "$TMPDIR/preview-${1}-${2}.log" 2>&1
tail -6 "$TMPDIR/preview-${1}-${2}.log"
