# Grounded rides

Each wreck is one opaque mesh. The 40 RIP1 files include four detail levels of each body and three of each detached part. The eight fragments are individual rigid pieces. LOD suffixes are empty, `_lod1`, `_lod2`, and for bodies `_lod3`. All parts use the existing fleet material channels. Running lights and damaged displays have no emission.

|Ride|Body stem|Dimensions in metres|Triangles, near to far|Detached stems|
|---|---|---|---|---|
|DART 26|`fleet_scar_dart`|2.21 × 1.04 × 0.44|15,097 / 3,686 / 1,822 / 672|`fleet_scar_fork`, `fleet_scar_pack`|
|JACKAL 47|`fleet_scar_rover`|4.86 × 2.55 × 1.55|17,031 / 3,249 / 1,562 / 460|`fleet_scar_tire`, `fleet_scar_door`|
|KITE 11|`fleet_scar_vtol`|7.65 × 8.67 × 1.67|17,234 / 4,796 / 1,814 / 768|`fleet_scar_ring`, `fleet_scar_blade`|
|MANTA 09|`fleet_scar_boat`|7.46 × 2.94 × 1.79|15,744 / 5,006 / 1,672 / 460|`fleet_scar_hatch`, `fleet_scar_foil`|

## Placement

`Content/Forge/fleet_scar.json` is keyed by body stem. All quantities are local metres, +X forward, +Y right and +Z up. Preserve the intact vehicle's X/Y origin and heading. The body already includes its final twist, pitch, roll, asymmetrical contact patch and crushed suspension. Each detail level rests at Z = 0.

* `bounds` gives the minimum and maximum XYZ vectors at the closest detail. `size` is their difference.
* Each row of `boxes` is [centre X, centre Y, centre Z, full X, full Y, full Z, yaw in degrees]. These static envelopes deliberately bridge small gaps in the broken frames and fan wells. DART can be stepped over. JACKAL has low steps at the missing front wheel, KITE along the fan rings and MANTA at its broken transom. Apply the same world pose to the boxes and mesh.
* `heat` locates the strongest scorch on the **grounded wreck**. It is suitable as the base of a short-lived smoke wisp.
* On water, place MANTA's body origin at local sea level minus `waterline` (0.789 m). The stern is already low and the hull lists to port. An additional 0.313 m of submersion leaves the torn cabin and bow visible. Remove dry-land collision when it sinks.
* Each `debris` row carries its own `mesh` stem. Its `origin` is the release pivot on the **intact ride**, before swapping to the settled body. Fragments are centred on surface-area-weighted centroids. `radius` bounds all rotations and levels. `rest` places the top-detail part on a flat surface in its unrotated pose. A rotated fragment will need a different vertical offset.

## Rebuild and verification

The masters construct damaged metal from sections, bent splines and torn skins. Selected original wheel, chassis and sail cross-sections are shared with the intact fleet. The warp functions transform normals by the local inverse transpose. The export bakes occlusion, soot and heat staining into the vertices. All tooling is offline.

With the authoring dependencies in the fleet README, run from the project root.

```sh
.venv/bin/python -B Tools/Fleet/scar.py 56 preview
.venv/bin/python -B Tools/Fleet/scar_check.py --preview --duplicates --fragments
Tools/Fleet/scar.sh vtol port 1280 5
Tools/Fleet/scar.sh boat sea 1280 5
```

Preview output stays under `Saved/Tests/Fleet/`. Omit `preview` and `--preview` to rebuild and verify the published files. The check covers RIP1 layout, split normals, winding, duplicate triangles, unlit lenses, grounding, bounds, release pivots and radii. It also compares 22 supersampled silhouettes across each transition. Body transitions model 171, 59 and 20 pixels in diameter. Fragment transitions model 47 and 15 pixels.

The collision survey projects both artwork and boxes into a heightfield at 39 mm intervals, or 19 mm for DART. A flood from level ground verifies connected steps up to 0.39 m. The fit report counts samples differing by more than 0.183 m from all nearby support in a 0.239 m search radius, or 0.173 m on DART. This checks level-ground asset geometry. Character clearance, sloping terrain and sinking behaviour depend on runtime placement.
