#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
./run.sh -nosound -roundcheck -stdout -FullStdOutLogOutput -abslog="$PWD/QA/round.log" "$@" > QA/session.log 2>&1
grep 'ROUNDTEST' QA/round.log
grep -q 'ROUNDTEST PASS' QA/round.log
