#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
mkdir -p Content/Raw
if [[ -f Content/Forge/town_layout.json ]]; then cp Content/Forge/town_layout.json Content/Raw/town_layout.json; fi
if [[ -f Content/Forge/fleet_wreck.json ]]; then cp Content/Forge/fleet_wreck.json Content/Raw/fleet_wreck.json; fi
if [[ -f Content/Forge/fleet_station.json ]]; then cp Content/Forge/fleet_station.json Content/Raw/fleet_station.json; fi
if [[ -f Content/Forge/fleet_skyline.json ]]; then cp Content/Forge/fleet_skyline.json Content/Raw/fleet_skyline.json; fi
if [[ -f Content/Forge/fleet_helios.json ]]; then cp Content/Forge/fleet_helios.json Content/Raw/fleet_helios.json; fi
if [[ -f Content/Forge/fleet_ray.json ]]; then cp Content/Forge/fleet_ray.json Content/Raw/fleet_ray.json; fi
if [[ -f Content/Forge/fleet_scar.json ]]; then cp Content/Forge/fleet_scar.json Content/Raw/fleet_scar.json; fi
./Tools/editor.sh -run=Forge -nullrhi -NoSound -NoAssetRegistryCache -NoShaderCompile -NoAutoLoadPackages "$@"
# Keep the dynamic first-person and destruction assets ready before play.
find Content/Forms -type f -name '*.uasset' | sed -e 's/.*\///' -e 's/\.uasset$//' | LC_ALL=C sort > Content/Raw/forms.txt
