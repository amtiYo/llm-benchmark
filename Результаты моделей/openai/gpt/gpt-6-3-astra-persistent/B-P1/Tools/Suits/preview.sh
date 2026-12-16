#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/../.."
d="$PWD/Saved/Tests/Suits"
export TMPDIR="$d"
export BLENDER_USER_CONFIG="$d/Blender"
export BLENDER_USER_SCRIPTS="$d/Scripts"
/Applications/Blender.app/Contents/MacOS/Blender -t 3 -b --factory-startup --python-exit-code 1 -P Tools/Suits/studio.py -- "$d/$1.json" > "$d/$1.log" 2>&1 || { tail -60 "$d/$1.log"; exit 1; }
tail -8 "$d/$1.log"
