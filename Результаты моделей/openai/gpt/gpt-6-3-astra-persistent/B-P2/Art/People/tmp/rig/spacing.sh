#!/bin/bash
set -euo pipefail
export TMPDIR="$PWD/../../.local/tmp"
for src in hold holdframes pose; do
 clang++ -std=c++20 -Wall -Wextra -Werror -O3 -I. "tmp/rig/$src.cpp" -o "tmp/rig/$src"
done
tmp/rig/hold || echo "Cabin continuity check failed"
../../.local/py/bin/python cabin.py --stage bench
../../.local/py/bin/python - <<'PY'
from cabin import *
check.HERE=HERE/'tmp'/'rig'
inspect()
PY
