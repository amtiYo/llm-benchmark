#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export TMPDIR="$PWD/Saved/Tests/Towns"
export BLENDER_USER_CONFIG="$TMPDIR/blender-settings"
export BLENDER_USER_DATAFILES="$TMPDIR/blender-files"
mkdir -p "$BLENDER_USER_CONFIG" "$BLENDER_USER_DATAFILES"
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --threads 3 --python-exit-code 1 --python Tools/Towns/preview.py -- "$@"
