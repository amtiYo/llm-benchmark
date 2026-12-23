#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${UE_ROOT:=/Users/Shared/Epic Games/UE_5.9}"
export UE_ROOT
mkdir -p .local/tmp Saved/Logs
export TMPDIR="$PWD/.local/tmp/"
GAME="$UE_ROOT/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
if [[ ! -x "$GAME" ]]; then
    echo "Breakwater needs UE 5.9. Set UE_ROOT to your UE_5.9 folder." >&2
    exit 1
fi
if [[ ! -f Binaries/Mac/libUnrealEditor-Breakwater.dylib ]] || [[ -n "$(find Source -type f -newer Binaries/Mac/libUnrealEditor-Breakwater.dylib -print -quit)" ]]; then
    ./Utilities/build.sh
fi
exec "$GAME" "$PWD/Breakwater.uproject" -game -NoZenAutoLaunch -ddc=Breakwater -nosplash -nopause -NoP4 -NoScreenMessages -NoLiveCoding -NoAutoReimport -NoAnalytics -windowed -ResX=1440 -ResY=810 "$@"
