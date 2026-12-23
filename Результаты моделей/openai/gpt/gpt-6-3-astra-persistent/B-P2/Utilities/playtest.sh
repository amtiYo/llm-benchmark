#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
scene=${1:-Hold}
[ "$#" -eq 0 ] || shift
mkdir -p .local/tmp Saved/Logs QA
export TMPDIR="$PWD/.local/tmp/"
GAME="${BW_PLAYER:-$PWD/Saved/StagedBuilds/Mac/Breakwater.app/Contents/MacOS/Breakwater}"
exec "$GAME" -nosound -nosplash -nopause -NoAnalytics -NoP4 -NoScreenMessages -unattended -NoCrashDialog -NoCrashReports \
    -windowed -ResX=1440 -ResY=810 -RenderOffScreen -NoVSync -BWTest="$scene" -BWSeed="${BW_SEED:-5627}" \
    -BWQA="$PWD/QA" -UserDir="$PWD/Saved/Player" -abslog="$PWD/Saved/Logs/Playtest.log" -stdout -FullStdOutLogOutput "$@"
