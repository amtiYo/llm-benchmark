#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
UE="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}/Engine"
./build.sh
mkdir -p Saved/Build Saved/Automation
export DOTNET_CLI_HOME="$PWD/Saved/Build" DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
export uebp_LogFolder="$PWD/Saved/Automation"
export uebp_EngineSavedFolder="$PWD/Saved/AutomationTemp"
"$UE/Build/BatchFiles/RunUAT.sh" -NoCompile -NoCompileUAT BuildCookRun \
    -project="$PWD/Breakwater.uproject" -nop4 -NoCompileEditor -skipbuildeditor \
    -target=Breakwater -platform=Mac -clientconfig=Development -architecture=arm64 \
    -build -cook -map=/Engine/Maps/Entry -stage -pak -package -NoCodeSign \
    -NoZenStore -unattended -utf8output -CookCultures=en \
    -AdditionalCookerOptions="-NoZenAutoLaunch -ddc=Breakwater -LocalDataCachePath=$PWD/DerivedDataCache -NoTrace -NoAnalytics -NoLiveCoding" \
    -UbtArgs="-MaxParallelActions=5 -NoXcode" "$@"
./Tools/promote.sh
