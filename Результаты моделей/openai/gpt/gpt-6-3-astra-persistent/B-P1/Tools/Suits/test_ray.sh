#!/bin/bash
# Project-local smoke and contact checks. Optional arguments render named
# poses at 16:10 (study) or 21:9 (wide) using the installed Blender.
set -euo pipefail
cd "$(dirname "$0")/../.."
s="$PWD/Saved/Tests/Suits"
d="$s/check/RayRig"
mkdir -p "$d"
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/Modules" PYTHONDONTWRITEBYTECODE=1
cp Tools/Suits/tests/PoseMath.hpp "$d/CoreMinimal.h"
clang++ -O3 -Wall -Wextra -Wshadow -Werror -std=c++20 \
    -I "$d" -I Source/Riptide Tools/Suits/tests/ray.cpp -o "$d/verify"
"$d/verify" | tee "$d/ray-tests.log"
if [[ $# -eq 0 ]]; then exit 0; fi
if [[ $1 != study && $1 != wide ]]; then
    echo "Usage: bash Tools/Suits/test_ray.sh [study|wide [pose ...]]" >&2
    exit 2
fi
recipe="$s/ray_$1.json"
"$d/verify" "$@" > "$recipe"
export BLENDER_USER_CONFIG="$d/Blender" BLENDER_USER_SCRIPTS="$d/Scripts"
/Applications/Blender.app/Contents/MacOS/Blender -b -t "${THREADS:-3}" --factory-startup \
    --python-exit-code 1 -P Tools/Suits/studio.py -- "$recipe"
