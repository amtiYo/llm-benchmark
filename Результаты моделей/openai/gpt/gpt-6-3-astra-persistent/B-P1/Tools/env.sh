#!/bin/bash
[ -n "${BASH_VERSION:-}" ] || { echo "Use bash to run this script." >&2; return 2; }
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UE="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}/Engine"
EDITOR="$UE/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
export ROOT UE EDITOR
export DOTNET_CLI_TELEMETRY_OPTOUT=1
export DOTNET_CLI_HOME="$ROOT/Intermediate/DotNet"
export TMPDIR="$ROOT/Saved/Temp/"
mkdir -p "$DOTNET_CLI_HOME" "$TMPDIR" "$ROOT/Saved/Tests"
cd "$ROOT"
