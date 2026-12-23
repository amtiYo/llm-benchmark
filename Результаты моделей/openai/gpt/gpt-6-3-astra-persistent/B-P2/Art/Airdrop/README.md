# Field delivery A 03

The large orange stripe continues up both ends of a weathered tarpaulin. A matching pair of orange sectors identifies the cargo in the air. Steel corner plates, brass rings, load straps, numbered seals, inventory paperwork, two chests and an open timber skid distinguish this bundle from an ordinary case. All geometry and stencils are original. The shared 2048 × 2048 sRGB equipment atlas contains procedural ripstop, printed tags, painted metal, woven tapes and weathering. Timber and grime use the existing CC0 Poly Haven materials `worn_planks` and `dirty_concrete` under `Art/Surfaces/Ready`. System typefaces are rasterized into the atlas.

## Placement

Include `Relief.inl` after the engine math types. All distances are centimetres. The skid rests at local Z 0 with +X forward. Keep about five metres of level ground behind the pallet for the discarded harness and folded silk. The unloaded drape occupies X −490 to −122 and Y −140 to +167. Position the three released cases beyond the other edges using `BWAirdrop::Loot` and project them to nearby ground. `Smoke` marks the small spent marker.

| Socket | Local XYZ | Yaw |
| --- | --- | --- |
| Case 1 | 150, 0, 0 | −90° |
| Case 2 | 0, 145, 0 | 0° |
| Case 3 | 0, −145, 0 | 180° |
| Marker | 73, −93, 5 | — |

Use `ClosedCenter` and `ClosedExtent` for packed collision. Their values are (0, 0, 62.5) and (80, 70, 62.5). The empty state's `OpenCenter` and `OpenExtent` are (0, 0, 11.5) and (80, 70, 11.5). Loose lines and fabric are visual details.

## Animation

```cpp
auto Rig = BWAirdrop::Pose(Age, Landed, Open, Low, Seed);
for (int I = 0; I < Rig.Num; ++I)
{
    const auto& Piece = Rig.Part[I];
    Place(Piece.Name, Piece.Pose * Root);
}
```

Advance `Age` in seconds from release. Keep the same seed across frames. Gameplay moves the root and supplies heading. Set `Landed` to −1 in the air, then keep the root at impact and advance `Landed` in seconds from contact. `Open` selects a stripped pallet on the ground, with cut straps and paperwork left behind. `Low` switches all parts to the matching distant set. Preload `BWAirdrop::Mesh(I, Low)` over [0, `Models`) for each detail level. All 14 mesh files and `Relief.png` reside in `Content/Models`. See [catalog.md](catalog.md) for measured sizes.

The drogue extracts the main canopy at 0.275 s. Four animated corner slings meet the grouped lines, which fan out to 32 scalloped gores. The 10.73 m canopy fills and settles by 2.53 s. Age 3 or higher starts a delivery under a full canopy. At touchdown the pallet rocks briefly, the harness releases and the skirt drifts aft. A buckled version of the wing takes over at 1.09 s. The drape gathers into the ground mesh over 1.54–1.78 s. At 2.06 s only two static parts remain. These changes use authored poses with approximate cloth compression. The drape assumes a local ground plane.

## Offline review

From the repository root with the project Python environment and `Art/People/bake` already available, run

```sh
export TMPDIR="$PWD/.local/tmp"
clang++ -std=c++20 -Wall -Wextra -Werror -O2 Art/Airdrop/inspect.cpp -o Art/Airdrop/inspect
Art/Airdrop/inspect
.local/py/bin/python Art/Airdrop/build.py --atlas
.local/py/bin/python Art/Airdrop/build.py --check
Art/Airdrop/render.sh Flight Under Tension Cargo Manifest Open Down --scale 80 --samples 5
Art/Airdrop/render.sh Flight Down Cargo Open --low --scale 70 --samples 5
```

The inspector drives 113,520 pose samples across seeds and both detail levels. It checks finite transforms, unit quaternions, motion continuity, ground clearance and sling contact. Blender uses the same inspector to render the exported meshes. The renders in this folder are art reviews with studio lighting.
