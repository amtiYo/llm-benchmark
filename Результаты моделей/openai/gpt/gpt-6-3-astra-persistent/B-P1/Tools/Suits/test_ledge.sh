#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d="$PWD/Saved/Tests/Suits/check/Ledge"
mkdir -p "$d"
export TMPDIR="$d" CLANG_MODULE_CACHE_PATH="$d/Modules" PYTHONDONTWRITEBYTECODE=1
cp Tools/Suits/tests/PoseMath.hpp "$d/CoreMinimal.h"
clang++ -O3 -std=c++20 -Wall -Wextra -Werror -Wshadow \
    -I Source/Riptide -I "$d" Tools/Suits/tests/ledge.cpp -o "$d/ledge"
"$d/ledge" | tee "$d/published.log"
if [[ "${1:-}" = study ]]; then
    PYTHONPATH="$PWD/Tools/Suits" .venv/bin/python -B -c "from ledge_preview import study; study()"
fi
