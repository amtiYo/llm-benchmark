#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export TMPDIR="$PWD/../../.local/tmp"
for src in pose review verify tracks trajectory hold holdframes bake; do
    if [[ "$src" == bake && -x "$src" && "$src" -nt "$src.cpp" ]]; then continue; fi
    clang++ -std=c++20 -Wall -Wextra -Werror -O3 "$src.cpp" -o "$src"
done
