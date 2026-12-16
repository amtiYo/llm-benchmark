#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
label="$1"
shift
RIPTIDE_EDITOR="${RIPTIDE_EDITOR:-1}" ./run.sh -stdout -FullStdOutLogOutput -RenderOffScreen -NoSound -NoVSync -TideSeed="${RIPTIDE_SEED:-7119}" -abslog="$ROOT/Saved/Tests/$label.log" "$@" >"Saved/Tests/$label.console" 2>&1
# A Metal fallback can render a whole run with a grey default surface.
# Treat renderer, asset and gameplay diagnostics as failed runs, too.
if grep -E 'LogShaderCompilers: Warning: Failed to compile|LogMaterial: Warning: Failed|Log(Metal|Temp): Error:|CHECK FAILED|Fatal error:' "Saved/Tests/$label.console"; then
    exit 1
fi
