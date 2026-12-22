#!/bin/zsh
# pt.sh <script.txt> [app]: run a muted test script in the packaged game
R=${0:A:h:h}; S=$1; A=${2:-$R/Build/Mac/Salient.app}; B=("$A"/Contents/MacOS/*(N.x)); mkdir -p $R/Logs/pt; rm -f $R/Logs/pt/*.png
"$B[1]" -windowed -ResX=${RX:-1600} -ResY=${RY:-900} -nosound -unattended -saltest=$R/Tools/tests/$(basename $S) -salout=$R/Logs/pt > $R/Logs/pt/log.txt 2>&1
echo "exit $?"; ls $R/Logs/pt | head -40
