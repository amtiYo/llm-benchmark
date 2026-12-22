#!/bin/zsh
# SALIENT launcher: starts the newest playable build.
cd "${0:A:h}"
APP="Build/Mac/Salient.app"
BIN=("$APP/Contents/MacOS/"*(N.x))
if [[ -n "$BIN" && -z "$SALIENT_DEV" ]]; then
  exec "$BIN[1]" -photodir="$PWD/Photos" "$@"
fi
UE="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
if [[ ! -x "$UE" ]]; then echo "No packaged build found and Unreal Engine 5.9 is not at $UE"; exit 1; fi
if [[ ! -f Salient/Binaries/Mac/libUnrealEditor-Salient.dylib ]]; then Tools/ue.sh build Editor || exit 1; fi
exec "$UE" "$PWD/Salient/Salient.uproject" -game -nosplash -photodir="$PWD/Photos" "$@"
