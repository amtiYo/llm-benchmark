#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
exec ./Utilities/session.sh -run=IslandImport -nullrhi -NoShaderCompile -NoAssetRegistryCache -DisablePlugins=AllToolsets,ModelContextProtocol,PythonScriptPlugin -NoAnalytics -NoAssetRegistryWrite -NoAssetRegistryRead "$@"
