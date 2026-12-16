#!/bin/bash
# Foot placement, joint continuity, directional movement and load transitions.
set -euo pipefail
cd "$(dirname "$0")/../.."
s="$PWD/Saved/Tests/Suits"
d="$s/check/FieldRig"
mkdir -p "$d"
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/Modules" PYTHONDONTWRITEBYTECODE=1
cp Tools/Suits/tests/PoseMath.hpp "$d/CoreMinimal.h"
clang++ -O3 -Wall -Wextra -Wshadow -Werror -std=c++20 \
    -I "$d" -I Source/Riptide Tools/Suits/tests/field.cpp -o "$d/verify"
"$d/verify" | tee "$d/field-tests.log"
if [[ $# -eq 0 ]]; then exit 0; fi
if [[ $1 != study ]]; then
    echo "Usage: bash Tools/Suits/test_field.sh [study [pose ...]]" >&2
    exit 2
fi
python_bin="${PYTHON:-$PWD/.venv/bin/python}"
if [[ ! -x "$python_bin" ]]; then python_bin=python3; fi
"$python_bin" -B Tools/Suits/field_preview.py --grid "$s"
recipe="$s/field_study.json"
"$d/verify" "$@" > "$recipe"
export BLENDER_USER_CONFIG="$d/Blender" BLENDER_USER_SCRIPTS="$d/Scripts"
/Applications/Blender.app/Contents/MacOS/Blender -b -t "${THREADS:-3}" --factory-startup \
    --python-exit-code 1 -P Tools/Suits/studio.py -- "$recipe"
