#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export TMPDIR="$PWD/Saved/Tests/Fleet"
export BLENDER_USER_CONFIG="$TMPDIR/blender"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR"
tag=${1:-air}
script=Tools/Fleet/helios_view.py
if [[ "$tag" == forge ]]; then
    script=Tools/Fleet/helios.py
    shift
elif [[ "$tag" == clearance ]]; then
    shift
    exec .venv/bin/python -B Tools/Fleet/helios_clearance.py "$@"
elif [[ "$tag" == contacts ]]; then
    script=Tools/Fleet/helios_contacts.py
    shift
fi
log="$TMPDIR/helios-$tag.log"
if ! "/Applications/Blender.app/Contents/MacOS/Blender" --background --factory-startup --threads "${FLEET_THREADS:-1}" --python-exit-code 1 --python "$script" -- "$@" > "$log" 2>&1; then
    tail -40 "$log"
    exit 1
fi
if [[ "$tag" == contacts ]]; then
    grep -E "m²|HELIOS" "$log"
elif [[ "$tag" == forge ]]; then
    grep -E "tris|triangle|warning|HELIOS" "$log"
else
    tail -6 "$log"
fi
