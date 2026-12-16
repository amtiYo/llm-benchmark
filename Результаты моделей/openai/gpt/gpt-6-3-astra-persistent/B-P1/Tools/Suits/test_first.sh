#!/bin/bash
# Test the native pose header and read geometry without an editor.
set -euo pipefail
cd "$(dirname "$0")/../.."
d="$PWD/Saved/Tests/Suits/check/First"
mkdir -p "$d"
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/Modules" PYTHONDONTWRITEBYTECODE=1
cp Tools/Suits/tests/PoseMath.hpp "$d/CoreMinimal.h"
clang++ -O3 -std=c++20 -Wall -Wextra -Werror -Wshadow \
    -I Source/Riptide -I "$d" Tools/Suits/tests/first.cpp -o "$d/first"
"$d/first" | tee "$d/published.log"
if [[ "${1:-}" = gallery ]]; then
    PYTHONPATH="$PWD/Tools/Suits" .venv/bin/python -B -c "from first_preview import gallery; gallery()"
fi
