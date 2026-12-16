#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
export TMPDIR="$PWD/Saved/Tests/Fleet"
mkdir -p "$TMPDIR"
export BLENDER_USER_CONFIG="$TMPDIR/blender"
log="$TMPDIR/scar-${1:-dart}-${2:-front}.log"
if ! "/Applications/Blender.app/Contents/MacOS/Blender" --background --factory-startup --threads 3 --python-exit-code 1 --python Tools/Fleet/scar_view.py -- "$@" > "$log" 2>&1
then
    tail -30 "$log" >&2
    exit 1
fi
tail -4 "$log"
