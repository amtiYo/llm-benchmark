#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export TMPDIR="$PWD/../../.local/tmp"
../../.local/py/bin/python extras.py heads --study
if [[ "${1:-}" = "paint" ]]; then ../../.local/py/bin/python fabric.py --study; fi
for yaw in 0 34; do
    ./render.sh --mesh ManHeadMare --palette 0 --target 3.2 0 14.4 --span 33.6 --yaw $yaw --elev 5 --width 646 --height 624 --samples 6 --out "tmp/face$yaw.png" --study > "tmp/face$yaw.log" 2>&1
done
./render.sh --mesh ManHeadRidge --palette 1 --target 2.71 0 12.6 --span 34 --yaw 26 --elev 1 --width 751 --height 782 --samples 9 --out tmp/ridge.png --study > tmp/study.log 2>&1
