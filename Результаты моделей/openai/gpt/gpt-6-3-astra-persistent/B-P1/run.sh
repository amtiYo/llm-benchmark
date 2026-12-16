#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source Tools/env.sh
mkdir -p "$ROOT/Saved/Local"
player="$ROOT/Binaries/Mac/Riptide.app/Contents/MacOS/Riptide"
appdata="$ROOT/Binaries/Mac/Riptide.app/Contents/UE/Riptide/Content/Paks"
args=(-NoSplash -NoP4 -windowed -ResX=1440 -ResY=900 -NoVsync -NoHighDPI -unattended -TideRoot="$ROOT" -USERDIR="$ROOT/Saved/Local")
if [[ "${RIPTIDE_EDITOR:-0}" == 0 && -x "$player" && -s "$appdata/Riptide-Mac.ucas" ]]; then
    exec "$player" "${args[@]}" "$@"
fi
if [[ ! -x "$EDITOR" ]]; then
    echo "Unreal Engine 5.9 is required to build from source. Set UE_ROOT to its installation directory." >&2
    exit 1
fi
lib="Binaries/Mac/libUnrealEditor-Riptide.dylib"
if [[ ! -f "$lib" ]] || [[ -n "$(find Source/Riptide Config -type f -newer "$lib" -print -quit)" ]]; then
    ./Tools/build.sh
fi
exec "$EDITOR" "$ROOT/Riptide.uproject" -game -NoLiveCoding "${args[@]}" "$@"
