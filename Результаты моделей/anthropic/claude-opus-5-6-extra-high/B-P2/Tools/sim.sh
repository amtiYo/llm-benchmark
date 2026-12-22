#!/bin/zsh
# sim.sh <script> [extra args] : run a test script without rendering
R=${0:A:h:h}; S=$1; shift; L=$R/Logs/sim_$(basename $S .txt).log
"/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" $R/Salient/Salient.uproject -game -nullrhi -nosound -unattended -stdout -FullStdOutLogOutput -saltest=$R/Tools/tests/$(basename $S) "$@" > $L 2>&1
grep -E "LogSalient|Fatal|Assert|Ensure|LogScript: (Error|Warning)|Callstack|libUnrealEditor-Salient|ERROR" $L | grep -v "missing asset\|prop mesh missing\|missing meta" | cut -c1-${W:-330} | tail -${N:-80}
