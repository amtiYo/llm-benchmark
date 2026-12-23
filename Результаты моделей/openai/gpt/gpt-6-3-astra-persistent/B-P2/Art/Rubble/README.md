# Dynamic destruction debris

The [catalog](catalog.md) gives measured dimensions for eight modular piles and fourteen smaller loose fragments. Include [Rubble.inl](Rubble.inl) after the game's `EStuff` declaration. Use `BWRubble::Piles` for static deposits, rotated around local Z, and `BWRubble::Chunks` for tumbling fragments. The atlas is `Rubble.png`, using the standard equipment shader. Each close model has one companion in `Art/World/LOD` with the suffix `_1`.

Pile pivots are centered in X and Y at ground level. The loose pieces rotate around their volume centroid. The pile radius covers the horizontal footprint. Fragment radii are full 3D bounding spheres. The thin rubble bed assumes locally flat ground. Orient it to the surface or sink the base slightly over rough terrain.

The debris is procedurally authored. A support map settles the cracked slabs, exposed reinforcing bars, hollow masonry, timber splinters, pantiles and folded metal in layers. Grain sources come from the project's CC0 texture library in `Art/Surfaces/Ready`. The scripts generate new aggregate faces, wear, cracks, stripes, rust, gravel and fibers, packing everything onto one 2048² page. Mesh occlusion is baked offline.

## Regeneration

These commands run in the project root using the local Python, clang++ and Blender setup documented in [Props](../Props/README.md).

```sh
export TMPDIR="$PWD/.local/tmp"
.local/py/bin/python Art/Rubble/build.py --atlas
.local/py/bin/python Art/Rubble/build.py --check
clang++ -std=c++20 -Wall -Wextra -Werror Art/Rubble/smoke.cpp -o Art/Rubble/smoke
Art/Rubble/smoke
Art/Rubble/render.sh Slab Beam Brick Stone Tile Wood Sheet Spar
```

Omit `--atlas` to rebuild only the meshes. For individual updates, pass short names such as `Slab` or `HalfBrick`. The validation step checks both levels of every asset, counts, bounds, pivots, UVs and index buffers, then updates the C++ and Markdown tables.
