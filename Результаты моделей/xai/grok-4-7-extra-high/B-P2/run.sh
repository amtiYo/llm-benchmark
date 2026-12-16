#!/bin/zsh
# Launch the latest playable Ashen Coast build.
# Usage: ./run.sh            play with sound
#        ./run.sh --mute     play with the audio device disabled
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
PROJECT="$ROOT/AshenCoast/AshenCoast.uproject"
ENGINE="/Users/Shared/Epic Games/UE_5.9"
BUILD="$ENGINE/Engine/Build/BatchFiles/Mac/Build.sh"
EDITOR="$ENGINE/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
DYLIB="$ROOT/AshenCoast/Binaries/Mac/UnrealEditor-AshenCoast.dylib"

if [[ ! -x "$BUILD" || ! -x "$EDITOR" ]]; then
	echo "Unreal Engine 5.9 was not found at: $ENGINE" >&2
	exit 1
fi

NEED_BUILD=0
if [[ ! -f "$DYLIB" ]]; then
	NEED_BUILD=1
else
	NEWER="$(find "$ROOT/AshenCoast/Source" \( -name '*.cpp' -o -name '*.h' -o -name '*.cs' \) -newer "$DYLIB" -print -quit || true)"
	if [[ -n "${NEWER}" ]]; then
		NEED_BUILD=1
	fi
fi

if [[ "$NEED_BUILD" -eq 1 ]]; then
	echo "Building Ashen Coast..."
	"$BUILD" AshenCoastEditor Mac Development \
		-project="$PROJECT" \
		-waitmutex \
		-MaxParallelActions=4
fi

MUTE_ARGS=()
EXTRA=()
if [[ "${ASHEN_MUTE:-}" == "1" ]]; then
	MUTE_ARGS=(-nosound)
fi
for arg in "$@"; do
	if [[ "$arg" == "--mute" ]]; then
		MUTE_ARGS=(-nosound)
	else
		EXTRA+=("$arg")
	fi
done

# 1440x900 with the project renderer settings stays inside an M1 Pro 16 GB budget.
exec "$EDITOR" "$PROJECT" \
	-game \
	-windowed \
	-ResX=1440 \
	-ResY=900 \
	-NoSplash \
	-log \
	"${MUTE_ARGS[@]}" \
	"${EXTRA[@]}"
