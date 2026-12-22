#!/bin/zsh
# gt.sh <script.txt> [extra args]: run a rendered (muted) test script; prints game log
R=${0:A:h:h}; S=$1; shift; L=$R/Logs/gt_$(basename $S .txt).log; rm -f $R/Salient/Saved/Shots/$(basename $S .txt)_*.png
"/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" $R/Salient/Salient.uproject -game -windowed -nosound -unattended -stdout -FullStdOutLogOutput -ResX=${RX:-1600} -ResY=${RY:-900} -saltest=$R/Tools/tests/$(basename $S) "$@" > $L 2>&1
grep -E "LogSalient|Fatal|Assert|Ensure|Callstack|libUnrealEditor-Salient|LogMetal: Error|LogRHI: Error|ERROR" $L | grep -v "prop mesh missing\|missing meta" | sed -E 's/^\[[^]]*\]\[ *([0-9]+)\]/\1 /' | cut -c1-${W:-300} | tail -${N:-70}
