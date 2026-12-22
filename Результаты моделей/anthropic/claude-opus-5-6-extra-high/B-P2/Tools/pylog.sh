#!/bin/zsh
# run an editor python script and print only its own output + errors
H=${0:A:h}; L=$H/../Logs/py_$(basename $1 .py).log; "$H/ue.sh" py "$@" > $L 2>&1
grep -E "LogPython: |Error:|Fatal|Shader.*error|Failed to compile" $L | grep -vE "unloading|start-up script|Registered test|registering <|LogInit: Display: LogPython|enabled via IPython|startup permissions|externally referenced|Content Module|LogAutomation|UnifiedError|: (tex|mesh|mat) " | sed -E 's/^\[[^]]*\]\[[^]]*\]//' | cut -c1-${W:-300} | tail -${N:-60}
