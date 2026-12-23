# Vega Field

The maintenance hangar and air traffic control tower were built here from original geometry. The figures, text, instruments and surfaces share the Aero texture atlas. The generators also use markings and fittings drawn for the motor pool.

## Placement

Use the equipment material with `Aero.png` on all `Aero*.bwm` meshes. Include `Airbase.inl` after Unreal's CoreMinimal header to get the placement data in `BWAero`. Distances are in centimetres. The forward entrance faces +X, and Z 0 is the finished floor. Each foundation extends 60 cm below the floor.

Each entry in `Hangar` and `Tower` gives the mesh name, material class, section, number of collision boxes and the boxes themselves. Meshes, collision centres, ladder coordinates and recommended loot locations all share the building origin. Give each piece the same world transform. A block's `Yaw` is in degrees. Its upper and lower surfaces change height by `Rise` per centimetre along the rotated +X axis.

| Structure | Close pieces | Close triangles | Distant mesh | Distant triangles |
| --- | ---: | ---: | --- | ---: |
| Hangar | 20 | 58,749 | AeroHangarLow | 3,494 |
| Control tower | 28 | 42,766 | AeroTowerLow | 5,248 |

Use the merged distant meshes for intact buildings. For damaged buildings, draw only the surviving close pieces. Contact shading is baked with the whole structure present, so some shadows remain after damage. Collision boxes approximate the main barriers and leave small trim and hardware passable.

## Hangars 03, 04 and 05

The base names in `Airbase.inl` correspond to hangar 04. Append `03` or `05` to `AeroHFrontA`, `AeroHFrontC`, `AeroHNorthB`, `AeroHSouthB`, `AeroHRearB` and `AeroHangarLow` for the other two buildings. The only difference is the UV coordinates of the identification plates. These versions share the same atlas and collision. The hangar generator writes all three versions. Run `versions.py` by itself to refresh only the numbered meshes and inspect their signs.

The walls enclose a 28 × 36 m bay. The sliding door is open to a nominal width of 25.2 m and height of 8.8 m. The bridge crane and hoist reduce headroom under the middle roof section. The rear personnel doorway is 176 cm wide and 230 cm high. The six `HangarLoot` coordinates lie on the slab.

Both sides, the rear wall, the front portal and the roof each have three sections. `AeroHCrane` hangs from `AeroHRoofB`. Remove the crane with that section. The covered freight, workshop and power unit each have their own collision and mesh.

## Tower 17

The entry opens into a single tall service shaft. A caged ladder on the rear wall leads to the control room 960 cm above the floor. The glazed room opens onto a continuous balcony through the −X door at Y 239. The slab measures 8.44 × 8.82 m and the balcony measures 11.8 × 13.6 m. The roof surface is at Z 1312 and the highest aerial reaches Z 1758.

Climb along `TowerLadder.Bottom` to `TowerLadder.Top` facing −X, then move toward +X to `TowerLadder.Exit` once the feet clear the hatch. The five `TowerLoot` locations include the lobby, the cab and the balcony. The terminal displays are static illustrations.

The one-sided exterior glazing allows clear views from inside. Four separate `AeroTPane*` meshes permit glass breakage by side. Remove the corresponding pane whenever an `AeroTCab*` wall falls. The balcony and cab share `AeroTDeck`. It supports the rail, workstations, cab walls, glazing and roof. The rooftop installations in `AeroTCrown` depend on `AeroTRoof`.

## Regeneration and checks

Run these commands from Art/Airbase. The Python environment needs NumPy, Pillow and SciPy. The generators reuse Art/Motor and its existing texture atlases. Run `aero_sheet.py` when changing the texture sources. Pass `save` to the geometry generators to skip previews, or `look` to regenerate only the inspection views. Their temporary files go in the local .cache directory.

```sh
mkdir -p .cache
../../.local/py/bin/python aero_sheet.py
../../.local/py/bin/python hangar.py
../../.local/py/bin/python tower.py
../../.local/py/bin/python verify.py
TMPDIR="$PWD/.cache" clang++ -O2 -Wall -Wextra -Werror -std=c++17 check.cpp -o .cache/check
.cache/check ../../Content/Models
```

`verify.py` checks the binary buffers, vertex attributes, indices, normals, winding, triangle areas and overall bounds. The standalone C++ test checks mesh references, box dimensions, loot sites and clearances for a 175 cm tall character with a 34 cm radius. Its route passes through both buildings, the ladder hatch and the full balcony circuit.
