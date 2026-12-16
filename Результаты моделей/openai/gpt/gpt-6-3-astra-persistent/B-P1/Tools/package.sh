#!/bin/bash
# Build the arm64 player, shader libraries, maps and non-asset data together.
set -euo pipefail
source "$(dirname "$0")/env.sh"
mkdir -p "$ROOT/Saved/Tests" "$ROOT/Build"
"$UE/Build/BatchFiles/RunUAT.sh" BuildCookRun -project="$ROOT/Riptide.uproject" \
    -noP4 -platform=Mac -clientconfig=Development -target=Riptide -architecture=arm64 \
    -unattended -nocompileeditor -skipbuildeditor -nocompile -build -cook -map=/Engine/Maps/Entry \
    -stage -pak -iostore -compressed -package -stagingdirectory="$ROOT/Build/Player" \
    -nodebuginfo -utf8output -ubtargs="-MaxParallelActions=4 -architecture=arm64" "$@"
