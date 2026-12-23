#!/bin/bash
set -euo pipefail
export TMPDIR="$PWD/../../.local/tmp"
for src in hold verify review pose; do
 clang++ -std=c++20 -Wall -Wextra -Werror -O3 -I. "tmp/rig/$src.cpp" -o "tmp/rig/$src"
done
tmp/rig/hold || echo "Cabin continuity check failed"
tmp/rig/verify || echo "Regression check failed"
