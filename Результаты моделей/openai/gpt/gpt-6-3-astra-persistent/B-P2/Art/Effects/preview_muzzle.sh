#!/bin/zsh
set -e
cd "$(dirname "$0")"
mkdir -p work
export TMPDIR="$PWD/work"
key="${1:-trial}"
clang++ -std=c++17 -O3 -ffast-math -mcpu=apple-m1 -Wall -Wextra muzzle.cpp -o work/muzzleSim
for event in muzzle jet; do
    dest="${event}${key}"
    nice -n 10 work/muzzleSim "$event" "work/$dest" 176 1 1 > "work/$dest.log"
    nice -n 10 ../../.local/py/bin/python display.py "$dest" 4
    tail -1 "work/$dest.log"
done
