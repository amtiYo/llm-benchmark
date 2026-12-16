# Plants of the tidal strip

The island has two red mangroves, two screw pines, three stands of sea oats and beach morning glory, and two fallen trees. Each model starts at the soil surface in local metres. Positive X points downwind on live plants. It points along a windfall from the hollow end towards the tangled roots.

## Geometry

The table gives the triangle counts at each level, then the width along X, spread along Y and elevation above soil for the closest level. The trees have buried extensions for mild slopes. The windfalls and runners lie close to the sand.

| Mesh | LOD0 | LOD1 | LOD2 | LOD3 | Width × spread × height in m | Lowest Z |
|---|---:|---:|---:|---:|---|---:|
| leaf_coastmangrove0 | 17872 | 3132 | 438 | 132 | 7.31 × 6.88 × 6.00 | −0.63 |
| leaf_coastmangrove1 | 17552 | 3132 | 438 | 132 | 7.27 × 6.98 × 5.07 | −0.68 |
| leaf_coastpandanus0 | 14957 | 2284 | 601 | 152 | 5.77 × 5.10 × 5.71 | −0.64 |
| leaf_coastpandanus1 | 14833 | 2264 | 598 | 152 | 6.06 × 5.34 × 4.78 | −0.59 |
| leaf_coastdune0 | 1706 | 272 | 54 | | 1.65 × 1.14 × 0.77 | −0.06 |
| leaf_coastdune1 | 1675 | 304 | 75 | | 1.50 × 1.01 × 0.27 | −0.02 |
| leaf_coastdune2 | 1534 | 248 | 53 | | 1.80 × 1.11 × 0.78 | −0.06 |
| wild_coastwood0 | 4991 | 707 | 189 | | 4.35 × 2.12 × 1.03 | −0.10 |
| wild_coastwood1 | 5291 | 752 | 189 | | 3.18 × 2.43 × 1.21 | −0.17 |

The 31 RIP1 files total 5.64 MiB. The two tree species at 318 and 386 instances respectively contribute 100,648 triangles if all are visible at the farthest level. Keep the dune patches in the small foliage group with a 49–74 m cull range and the windfalls at 91–145 m. These are geometry estimates. Frame time depends on view, placement, shadows and the masked leaves.

## Distribution and grounding

* Place 160–318 mangroves between −0.32 and +0.54 m relative to sea level on calm, gently graded mudflats. Cluster them with breaks between thickets for shallow passages. Keep the trunks upright. The primary roots and exposed knees occupy a radius of roughly 2.8 m. The second form has a lower crown leaning over the water. Salt lines, reddish bark, oyster shells and hanging green propagules are strongest at close range.
* Place 240–386 screw pines on the dry shelf above the mangroves up to about 4.1 m. Let wind yaw vary by roughly 37 degrees. Leave room for branches to overhang the beach. The lower branches carry a pendant segmented fruit, dry old leaves and short projecting marginal spines. The brace roots reach at most 1.2 m from the base.
* Scatter 1,000–1,700 dune patches in loose threes and fives. Let the grass stand on land 0.45–3.41 m above water, with 0.84–1.27 m between patches and occasional open sand. Align Z to the surface normal. Sink the origin 0.01–0.026 m to accommodate rolling terrain. Variant 1 is the low runner with forked leaves and pink flowers, 0 is green sea oats and 2 is a drier, leeward stand.
* Use 100–171 windfalls between the waterline and 1.61 m on flatter sand. Follow the high tide line with about 32 degrees of yaw variation. Check the sand heights 1.34 m on either side along local X. Favour differences below 0.31 m. Sink wood0 by 0.03 m and wood1 by 0.025 m. Check the broken rims, slivers, dark hollow core and patches of still-attached bark from both ends.
* Uniform scale near 0.7–1.3 works across the set. Rotate and scale the offsets below with each placement.

## Local blockers and ground shadows

The trunk and brace boxes cover sturdy wood. Narrow outer loops, individual fingers of driftwood and flowers can remain passable. All values below are metres.

| Mesh | Box centre | Half extents |
|---|---|---|
| Both mangrove trunks | (0.06, 0, 0.98) | (0.36, 0.32, 1.10) |
| Both mangrove roots | (0.06, 0, 0.49) | (0.71, 0.68, 0.59) |
| Both pandanus trunks | (0.10, 0, 0.78) | (0.31, 0.23, 0.90) |
| Both pandanus braces | (0.10, 0, 0.39) | (0.52, 0.51, 0.48) |
| Pandanus 1 bent stem | (0.99, 0.10, 1.87) | (0.56, 0.23, 0.32) |
| Wood 0 body | (−0.08, 0, 0.24) | (1.48, 0.21, 0.23) |
| Wood 0 root ball | (1.32, −0.04, 0.34) | (0.32, 0.38, 0.35) |
| Wood 1 body | (−0.08, 0.03, 0.24) | (0.84, 0.25, 0.24) |
| Wood 1 root ball | (0.48, 0.03, 0.41) | (0.28, 0.40, 0.37) |

Project mangrove canopy shadows from local (0.70, 0, 3.15) with radius 3.75 m. For the screw pine use (1.38, 0, 3.22) with radius 2.59 m. The second pine leans farther along X. Allow 2.7 m and 2.3 m respectively for soft contact beneath the roots. A 1.7 m patch beneath a windfall and 1.48 m beneath a dune stand work with the terrain occlusion pass.

## Rendering

Live plants use M_Canopy. UV2.x carries wind influence. UV2.y selects bark at −1, T_Leaves tiles 2, 3, 4 and 7 for masked leaves and tile 8 for solid, folded blades, fruit and flowers. Hard wood uses M_Shell, with T_Bark on layer 8 and exposed grain on T_Detail layer 2. UV2.x is zero on all hard surfaces. The weathering is calculated in plant space and local occlusion is baked into the wood. Flat masked surfaces are excluded from that bake.

## Rebuild and check

Run these commands from the game root using its Python environment. The generator relies on NumPy, the shared ripmesh writer, geometry helpers in banyan.py, T_Leaves.bin and the local C++ occlusion tool. Blender is used only for the optional previews.

```sh
mkdir -p Saved/Tests/Coastal
export TMPDIR="$PWD/Saved/Tests/Coastal"
.venv/bin/python -B Tools/Nature/coastal.py --stats
.venv/bin/python -B Tools/Nature/coastal.py --staged
.venv/bin/python -B Tools/Nature/coastal_preview.py grove strand
.venv/bin/python -B Tools/Nature/coastal.py --publish
.venv/bin/python -B Tools/Nature/coastal.py --verify
```

The default generator writes to Saved/Tests/Coastal with 56 local occlusion samples. A family argument such as `dune` limits the work. Publishing generates fresh meshes, verifies the full selected set, and replaces changed files in Content/Forge atomically. Verification reads the installed assets. The game import and cook run separately.

Tests decode the packed float32 data and inspect face winding, normal lengths, index coverage, degeneracy, shader keys, UV bounds, wind, material controls and grounding. A small orthographic rasterizer evaluates five views per specimen, clips below the soil and samples T_Leaves alpha. It compares adjoining silhouettes at 120, 60 and 20 pixels. The shipped set measured 0.82–1.16 times the previous projected area with up to 3.1% centre displacement. This comparison checks geometric continuity before engine import.

The headless Blender views use the game's texture data with an approximate linear-light material and a sunlit sand plane. Use `mud0 mud1 knee breaker treetop`, `hala0 hala1 fruit trunk rosette`, `sand0 sand1 sand2 funnel` and `wood0 wood1 split0 split1 tangle twigs` for studies. The short names `m0` through `m3`, `p0` through `p3`, and `w0`, `d0`, `g0` through their respective second levels keep a common camera across each transition. THREADS, RES and SAMPLES control CPU threads, resolution percentage and Cycles samples. Output stays under Saved/Tests/Coastal.
