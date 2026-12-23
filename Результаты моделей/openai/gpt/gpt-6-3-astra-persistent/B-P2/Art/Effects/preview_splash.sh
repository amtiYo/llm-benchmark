#!/bin/zsh
set -e
cd "$(dirname "$0")"
mkdir -p work
export TMPDIR="$PWD/work"
key="splash${1:-trial}"
clang++ -std=c++17 -O3 -ffast-math -mcpu=apple-m1 -Wall -Wextra splash.cpp -o work/splashSim
nice -n 10 work/splashSim "work/$key" 192 2 1 124 > "work/$key.log"
../../.local/py/bin/python display.py "$key" 8
tail -1 "work/$key.log"
