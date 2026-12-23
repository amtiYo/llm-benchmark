#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
exec ./Utilities/session.sh -run=cook -targetplatform=Mac -map=/Engine/Maps/Entry -SkipZenStore -NoAnalytics -DisablePlugins=AllToolsets,ModelContextProtocol,PythonScriptPlugin -unversioned -fileopenlog "$@"
