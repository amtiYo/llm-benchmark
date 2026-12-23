#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
scene=${1:-Hold}
[ "$#" -eq 0 ] || shift
exec ./Utilities/session.sh -game -NoAnalytics -DisablePlugins=AllToolsets,ModelContextProtocol,PythonScriptPlugin -windowed -ResX=1440 -ResY=810 -RenderOffScreen -NoVSync -BWTest="$scene" -BWSeed="${BW_SEED:-5627}" "$@"
