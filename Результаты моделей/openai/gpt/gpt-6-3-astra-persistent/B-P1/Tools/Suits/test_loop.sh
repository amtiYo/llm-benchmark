#!/bin/bash
# Exercise the published rig and its exported vertices without an editor.
set -euo pipefail
cd "$(dirname "$0")/../.."
d="$PWD/Saved/Tests/Suits/check/Bindings"
mkdir -p "$d"
export TMPDIR="$d"
cp Tools/Suits/tests/PoseMath.hpp "$d/CoreMinimal.h"
clang++ -O3 -Wall -Wextra -Wshadow -Werror -std=c++20 \
    -I "$d" -I Source/Riptide Tools/Suits/tests/loop.cpp -o "$d/loop"
"$d/loop"
