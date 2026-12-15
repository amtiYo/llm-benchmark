#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
mkdir -p Saved/Logs
app="$PWD/Breakwater.app/Contents/MacOS/Breakwater"
flags=(-Windowed -ResX=1440 -ResY=810 -ForceRes -NoScreenMessages -NoSplash -NoTrace -NoAnalytics -NoP4 -NoZenAutoLaunch "-UserDir=$PWD/" "-abslog=$PWD/Saved/Logs/Breakwater.log")

# Use the cooked game when it matches the local sources. The editor's standalone
# mode makes changed C++ and content immediately playable on development Macs.
if [[ "${BW_EDITOR:-0}" != 1 && -x "$app" && -f Build/Mac/packaged.stamp &&
    ! Breakwater.uproject -nt Build/Mac/packaged.stamp &&
    -z "$(find Source Config Content -type f -newer Build/Mac/packaged.stamp -print -quit)" ]]; then
    exec "$app" "${flags[@]}" "$@"
fi

UE="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}/Engine"
editor="$UE/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
if [[ ! -x "$editor" ]]; then
    echo "Set UE_ROOT to the directory containing your Unreal Engine 5.9 installation." >&2
    exit 1
fi
lib="Binaries/Mac/libUnrealEditor-Breakwater.dylib"
if [[ ! -f "$lib" || ! -f Binaries/Mac/UnrealEditor.modules || -n "$(find Source -type f -newer "$lib" -print -quit)" || Breakwater.uproject -nt "$lib" ]]; then
    ./build.sh
fi
echo "Preparing Breakwater in Unreal Engine 5.9. The first launch can take a while."
exec "$editor" "$PWD/Breakwater.uproject" -game -ddc=Breakwater -LocalDataCachePath="$PWD/DerivedDataCache" -NoLiveCoding "${flags[@]}" "$@"
