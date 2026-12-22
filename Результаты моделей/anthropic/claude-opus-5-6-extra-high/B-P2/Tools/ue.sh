#!/bin/zsh
# helper: ue.sh py script.py [args] | build [Editor|Game] | game args...
H=${0:A:h}; H=${H:A}; P=$H/../Salient; P=${P:A}; U="/Users/Shared/Epic Games/UE_5.9/Engine"
E="$U/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
c=$1; shift
mkdir -p $H/../Logs/locks; true
case $c in
 py) s=$1; shift; "$E" "${H:h}/ArtProj/Salient.uproject" -run=pythonscript -AllowCommandletRendering -script="${s:A} $*" -unattended -nopause -nosplash -nosound -stdout -FullStdOutLogOutput ${=UEX};;
 build) t=${1:-Editor}; [[ $t == Game ]] && t=""; "$U/Build/BatchFiles/Mac/Build.sh" Salient$t Mac Development -Project="$P/Salient.uproject" -WaitMutex -NoUBA 2>&1 | grep -E "error|warning: unused|Error|Result|Total time|\[[0-9]+/[0-9]+\]|fatal|undefined|Undefined|referenced from" | grep -vE "^Trace";;
 game) "$E" "$P/Salient.uproject" -game -windowed -nosound -unattended -stdout -FullStdOutLogOutput "$@";;
esac
