#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export TMPDIR="$PWD/Saved/Tests/Fleet"
export BLENDER_USER_CONFIG="$TMPDIR/blender"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR"
tag=${1:-vtol}
script=Tools/Fleet/trim_view.py
if [[ "$tag" == forge ]]; then
    script=Tools/Fleet/trim.py
    shift
elif [[ "$tag" == clearance ]]; then
    script=Tools/Fleet/trim_clearance.py
    shift
fi
log="$TMPDIR/trim-$tag.log"
if ! "/Applications/Blender.app/Contents/MacOS/Blender" --background --factory-startup --threads "${FLEET_THREADS:-1}" --python-exit-code 1 --python "$script" -- "$@" > "$log" 2>&1; then
    tail -40 "$log"
    exit 1
fi
if [[ "$tag" == forge ]]; then
    grep -E "tris|triangle|warning" "$log"
else
    tail -6 "$log"
fi
