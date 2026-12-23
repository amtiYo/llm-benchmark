#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${UE_ROOT:=/Users/Shared/Epic Games/UE_5.9}"
mkdir -p .local/tmp Saved/Logs
export TMPDIR="$PWD/.local/tmp/"
export DOTNET_CLI_HOME="$PWD/.local/dotnet"
export DOTNET_CLI_TELEMETRY_OPTOUT=1
export UE_SDKS_ROOT=""
exec "$UE_ROOT/Engine/Build/BatchFiles/Mac/Build.sh" Breakwater Mac Development -project="$PWD/Breakwater.uproject" -architecture=arm64 -NoHotReload -MaxParallelActions=2 -NoUBA -log="$PWD/Saved/Logs/PlayerBuild.log" "$@"
