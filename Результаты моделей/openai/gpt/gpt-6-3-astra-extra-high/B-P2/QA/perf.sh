#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
./run.sh -nosound -roundcheck -profilebreaker -seed=30315 -stdout -FullStdOutLogOutput -abslog="$PWD/QA/timing.log" "$@" > QA/perf.log 2>&1
grep 'REALTIME\|SLOWFRAME' QA/timing.log
