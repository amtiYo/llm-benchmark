#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
exec "$EDITOR" "$ROOT/Riptide.uproject" -NoSplash -Unattended -NoP4 -NoLiveCoding -stdout -FullStdOutLogOutput "$@"
