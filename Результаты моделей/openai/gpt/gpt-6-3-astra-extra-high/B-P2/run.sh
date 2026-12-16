#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
E="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}/Engine"
P="$PWD/Breaker.uproject"
DLL=Binaries/Mac/libUnrealEditor-Breaker.dylib
if [[ ! -f "$DLL" || -n "$(find Source Breaker.uproject -type f -newer "$DLL" -print -quit)" ]]; then
 "$E/Build/BatchFiles/Mac/Build.sh" BreakerEditor Mac Development "$P" -NoHotReloadFromIDE -MaxParallelActions=5
fi
echo "Launching BREAKER. Unreal may take longer on the first run while shaders compile."
exec "$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$P" -game -NoSplash -NoStartupMovies -unattended -windowed -ResX=1440 -ResY=900 "$@"
