#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${UE_ROOT:=/Users/Shared/Epic Games/UE_5.9}"
mkdir -p .local/tmp Saved/Logs
export TMPDIR="$PWD/.local/tmp/"
export DOTNET_CLI_HOME="$PWD/.local/dotnet"
export DOTNET_CLI_TELEMETRY_OPTOUT=1
export PYTHONDONTWRITEBYTECODE=1
exec "$UE_ROOT/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/Breakwater.uproject" -nosound -nosplash -unattended -NoP4 -NoScreenMessages -NoLiveCoding -NoCrashDialog -NoCrashReports -NoAutoReimport -nopause -ExitTimeout=900 -HangTimeout=240 -NoProgressTimeout=450 -ResultFile="$PWD/QA/run.result.json" -abslog="$PWD/Saved/Logs/Breakwater.log" -stdout -FullStdOutLogOutput -NoZenAutoLaunch -ddc=Breakwater "$@"
