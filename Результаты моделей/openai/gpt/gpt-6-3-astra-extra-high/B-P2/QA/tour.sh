#!/bin/bash
cd "$(dirname "$0")/.."
./run.sh -nosound -tour -seed=87451 -stdout -FullStdOutLogOutput -abslog="$PWD/QA/unreal.log" "$@" > QA/start.log 2>&1
