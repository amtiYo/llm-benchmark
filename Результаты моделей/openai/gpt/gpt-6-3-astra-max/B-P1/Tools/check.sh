#!/bin/bash
# Render the real game and feed input through the local player controller.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p Saved/Checks
surveys=("$@")
if (( ! $# )); then surveys=(Controls Voyage Full Replay Interface Series); fi
for survey in "${surveys[@]}"; do
    out="Saved/Checks/$survey.log"
    case "$survey" in
      Controls|Voyage|Interface) seed=(-Seed=45187) ;;
      Series) seed=(-Seed=21973) ;;
      Full) seed=(-Seed=37262) ;;
      Replay|Sim) seed=(-NoSplash) ;;
      *) echo "Unknown survey $survey" >&2; exit 2 ;;
    esac
    echo "Running $survey"
    ./run.sh -unattended -stdout -FullStdOutLogOutput -Survey="$survey" "${seed[@]}" >"$out" 2>&1 || { tail -30 "$out"; exit 1; }
    if grep -Ei 'BW .*FAIL|BW .*timed out|Fatal error|failed to compile material|Error: Assertion failed|Ensure condition failed|LogMetal: Error:' "$out"; then exit 1; fi
    grep 'BW median' "$out"
    case "$survey" in
        Controls) [[ $(grep -c 'BW control PASS' "$out") -ge 17 ]] ;;
        Voyage) [[ $(grep -c 'BW voyage PASS' "$out") -ge 4 ]] ;;
        Interface) [[ $(grep -c 'BW interface PASS' "$out") -ge 10 ]] ;;
        Full) grep -q 'BW flight PASS' "$out" ;;
        Replay) grep -q 'BW victory PASS' "$out"; grep -q 'BW restart PASS' "$out" ;;
        Series) [[ $(grep -c 'BW series .* PASS' "$out") -eq 5 ]] ;;
        Sim) grep -q 'BW final: .*alive 1' "$out" ;;
    esac
    echo "$survey passed"
done
