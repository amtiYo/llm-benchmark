#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
label="${1:-systems}"
rounds="${2:-4}"
./Tools/sim.sh "$label" -TideRounds="$rounds" -TideCheck=systems
if grep -q 'CHECK FAILED' "Saved/Tests/$label.console"; then
    grep 'CHECK FAILED' "Saved/Tests/$label.console" | sed 's/^.*FAILED [0-9]* \(.*\) \/ pilot.*/\1/' | sort | uniq -c
    exit 1
fi
grep -q 'REPORT systems .* / 0 failed' "Saved/Tests/$label.console"
