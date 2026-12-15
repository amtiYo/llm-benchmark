#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
UE="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}/Engine"
"$UE/Binaries/Mac/UnrealEditor-Cmd" "$PWD/Breakwater.uproject" -run=pythonscript -script="$PWD/Tools/materials.py" -NullRHI -NoSound -nosplash -nop4 -NoLiveCoding -unattended -stdout -NoLogTimes -FullStdOutLogOutput -NoZenAutoLaunch -ddc=Breakwater -LocalDataCachePath="$PWD/DerivedDataCache" -NoTrace -NoAnalytics
