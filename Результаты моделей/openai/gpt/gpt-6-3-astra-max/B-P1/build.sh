#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
UE="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}/Engine"
mkdir -p Saved/Build
export DOTNET_CLI_HOME="$PWD/Saved/Build" DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
"$UE/Build/BatchFiles/Mac/Build.sh" BreakwaterEditor Mac Development -Project="$PWD/Breakwater.uproject" -NoHotReloadFromIDE -MaxParallelActions=5 -NoXcode -Log="$PWD/Saved/Build/UBT.log" "$@"
