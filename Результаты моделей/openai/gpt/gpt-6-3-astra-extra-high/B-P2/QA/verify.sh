#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
./run.sh -nosound -verifybreaker -seed=45217 -stdout -FullStdOutLogOutput -abslog="$PWD/QA/verify.log" "$@" > QA/test.log 2>&1
grep 'BREAKCHECK' QA/verify.log
grep -q 'BREAKCHECK PASS' QA/verify.log
