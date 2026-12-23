# Cape Lucia and Stella Maris

Both landmarks are original meshes in building-local centimeters. Their ground floor is Z 0 and entrance faces +X. Each piece uses the CoastTown sheet and the same building transform. [Coast.inl](Coast.inl) exposes the placement data in `BWCoast` with the same piece, blocker and ladder types as the aerodrome. [CoastBounds.csv](CoastBounds.csv) contains measured bounds and triangle counts for each destructible component.

| Landmark | X bounds | Y bounds | Top | Deck | Pieces |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lighthouse | −607..642 | −607..607 | 2801 | 2140 | 29 |
| Chapel | −881..922 | −698..425 | 1524 | 848 | 36 |

Each array has matching Count, Loot, Ladder and DeckZ constants. Use the rotated ladder Bottom and Exit to determine the approach direction. The chapel's tower has a separate entrance centered at Y −502. The nave's second opening faces +Y at X −361.75.

Rotate the lamp component about local Z at `LighthouseBeamYaw(seconds)` degrees. `LighthouseBeam(seconds)` gives the direction including a slight downward tilt. Both are local to the building. Attach any runtime light to `LighthouseBeacon` and disable it if the piece at `LighthouseLampIndex` has been destroyed. The bright face of the Fresnel optic points along local +X at zero rotation.

## Regeneration

The build uses the same local Python, C++ and Blender setup as [Props](../Props/README.md). Run from the project root. Add `--only Chapel` or `--only Lighthouse` to update one landmark. Omit `--atlas` for geometry-only changes.

```sh
export TMPDIR="$PWD/.local/tmp"
.local/py/bin/python Art/Coast/build.py --atlas
.local/py/bin/python Art/Coast/validate.py
clang++ -std=c++20 -Wall -Wextra -Werror Art/Coast/smoke.cpp -o Art/Coast/smoke
Art/Coast/smoke
Art/Coast/render.sh Tower Porch Lamp Bell Clock Altar
```

All pieces occlude one another during the offline bake. The validation script checks BWM integrity, placement bounds, loot clearance, both ladder paths and approaches for a 36 cm radius, 182 cm tall body. These are geometric checks on simplified blockers. They assume flat ground and do not model gameplay dynamics. The smoke test compiles the header in isolation. Blender inspection uses neutral studio lighting and supplementary bounce lights in the interiors.

The atlas has original paint damage, paving, lettering, clock faces, rose glazing and a maritime votive mosaic. It uses [Poly Haven](https://polyhaven.com) CC0 grains from the project's `Art/Surfaces/Ready` library. Source surfaces are `rustic_stone_wall_02`, `old_stone_wall_02`, `worn_plaster_wall`, `white_stucco_02`, `concrete_wall_007`, `concrete_floor_worn_02`, `dirty_concrete`, `clay_roof_tiles_03` and `worn_planks`. Installed macOS fonts provide the rasterized text.
