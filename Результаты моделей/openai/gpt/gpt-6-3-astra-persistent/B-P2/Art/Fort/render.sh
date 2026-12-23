#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export TMPDIR="$PWD/../../.local/tmp"
export PYTHONDONTWRITEBYTECODE=1
/Applications/Blender.app/Contents/MacOS/Blender --factory-startup --background --threads 3 --python-exit-code 1 --python "$PWD/review.py" -- "$@"
