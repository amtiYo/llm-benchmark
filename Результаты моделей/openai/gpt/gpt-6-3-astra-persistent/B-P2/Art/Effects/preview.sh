#!/bin/zsh
set -e
cd "$(dirname "$0")"
mkdir -p work
export TMPDIR="$PWD/work"
key="${1:-alpha}"
shift
clang++ -std=c++17 -O3 -ffast-math -mcpu=apple-m1 -Wall -Wextra pyro.cpp -o work/pyro
nice -n 8 work/pyro --folder "work/$key" "$@" > "work/$key.log"
../../.local/py/bin/python display.py "$key" 6
tail -1 "work/$key.log"
