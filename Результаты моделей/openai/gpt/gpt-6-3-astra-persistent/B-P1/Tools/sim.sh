#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
label="$1"
shift
RIPTIDE_EDITOR="${RIPTIDE_EDITOR:-1}" ./run.sh -stdout -FullStdOutLogOutput -nullrhi -NoSound -ModelContextProtocolPort=$((20000 + $$ % 30000)) -TideSim -TideSeed="${RIPTIDE_SEED:-7119}" -abslog="$ROOT/Saved/Tests/$label.log" "$@" >"Saved/Tests/$label.console" 2>&1
grep 'REPORT' "Saved/Tests/$label.console"
