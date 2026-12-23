#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${UE_ROOT:=/Users/Shared/Epic Games/UE_5.9}"
mkdir -p .local/tmp Saved/Logs/Stage Saved/Logs/Automation
export TMPDIR="$PWD/.local/tmp/"
export DOTNET_CLI_HOME="$PWD/.local/dotnet"
export DOTNET_CLI_TELEMETRY_OPTOUT=1
export uebp_EngineSavedFolder="$PWD/Saved/AutomationTool"
export uebp_LogFolder="$PWD/Saved/Logs/Stage"
export uebp_FinalLogFolder="$PWD/Saved/Logs/Automation"
exec "$UE_ROOT/Engine/Build/BatchFiles/RunUAT.sh" -nocompile -nocompileuat BuildCookRun \
    -project="$PWD/Breakwater.uproject" -nop4 -NoCompileEditor -platform=Mac -clientconfig=Development \
    -skipbuild -skipcook -stage -pak -skipzenstore -nodebuginfo -unattended -nosound -NoAnalytics "$@"
