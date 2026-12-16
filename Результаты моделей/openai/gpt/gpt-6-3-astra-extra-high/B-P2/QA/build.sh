#!/bin/bash
cd "$(dirname "$0")/.."
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Build/BatchFiles/Mac/Build.sh" BreakerEditor Mac Development "$PWD/Breaker.uproject" -NoHotReloadFromIDE -MaxParallelActions=5 "$@" > QA/build.log 2>&1
