# Original Breakwater scenery

The [catalog](catalog.md) gives intended placement and dimensions. [Dock collision notes](DockCollision.md) specify useful hulls for irregular industrial props. The generated [Kit](KitBounds.csv) and [Dock](DockBounds.csv) tables give measured near bounds and all three triangle counts per object.

Each object has a single material. The Kit and Dock collections each have their own 4096² sRGB sheet. The geometry, panel lettering, badges, tread patterns and weathering are authored here. The sheets use prepared [Poly Haven](https://polyhaven.com) CC0 surface textures in `Art/Surfaces/Ready`, specifically `worn_planks`, `concrete_layers_02`, `dry_ground_rocks` and `dirty_concrete`. Type is rasterized using installed macOS fonts.

## Offline build

From the project directory, with NumPy, SciPy, Pillow and Apple's command line tools available, run either collection's build. A named subset such as `Car Wreck` or `--dock Digger` is also supported. Omit `--atlas` for mesh-only changes.

```sh
export TMPDIR="$PWD/.local/tmp"
.local/py/bin/python Art/Props/build.py --atlas
.local/py/bin/python Art/Props/build.py --dock --atlas
.local/py/bin/python Art/Props/check.py Kit
.local/py/bin/python Art/Props/check.py Dock
Art/Props/render.sh --dock Skiff --yaw 42 --elev 21
```

The build shares the mesh and occlusion tools from `Art/People`. The top level of detail goes to `Content/Models`. Lower levels go to `Art/World/LOD` with suffixes `_1` and `_2`. Changes need a fresh project asset import. The validation script checks vertex data, indices, areas and texture dimensions. It flags large overhangs relative to the nominal footprint for review, including the crane's jib and the digger's arm. The inspection command uses headless Blender with three CPU threads.
