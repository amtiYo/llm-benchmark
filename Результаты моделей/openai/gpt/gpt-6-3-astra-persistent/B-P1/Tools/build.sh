#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
"$UE/Build/BatchFiles/Mac/Build.sh" RiptideEditor Mac Development -Project="$ROOT/Riptide.uproject" -architecture=arm64 -NoHotReloadFromIDE -MaxParallelActions=5 "$@"
