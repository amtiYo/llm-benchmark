#!/bin/bash
cd "$(dirname "$0")/.."
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor-Cmd" "$PWD/Breaker.uproject" -run=pythonscript -script="$PWD/Art/bake.py" -nosound -nullrhi -unattended -stdout -NoSplash -NoLogTimes -FullStdOutLogOutput > QA/bake.log 2>&1
