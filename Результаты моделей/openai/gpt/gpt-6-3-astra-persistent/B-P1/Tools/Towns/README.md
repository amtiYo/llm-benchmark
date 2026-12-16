# Riptide coastal structures

The generators in this folder author the architecture, civic props, bridge and coastal rock arch in metres. They construct geometry, colours, decals and three levels of detail offline. Blender is a preview tool. The game uses Unreal assets imported from `Content/Forge/town_*.rip` and the matching `Content/Raw/town_layout.json`.

## Generation and inspection

From the project directory, the full production build and validation are

```sh
.venv/bin/python Tools/Towns/build.py
.venv/bin/python Tools/Towns/check.py
```

The Python scripts use NumPy and SciPy. The first build compiles a C++20 ambient occlusion baker with Clang. It builds one triangle acceleration structure per prefab so separate destruction pieces cast contact shadows on one another. The build reuses identical files and keeps their modification times. During a normal content rebuild, `Tools/forge.sh` copies the layout into `Content/Raw` and runs the Unreal importer. These offline commands are independent of the game launcher.

A quick iteration can stay entirely in `Saved/Tests/Towns`. Use the same prefab names for generation, checks and Blender renders.

```sh
.venv/bin/python Tools/Towns/build.py --staging --fast bridge span pylon chest arch
.venv/bin/python Tools/Towns/check.py --staging bridge span pylon chest arch
Tools/Towns/preview.sh span --staging --wide --yaw 33 --elevation 17
Tools/Towns/preview.sh arch --staging --wide --yaw 73 --sun 67 --elevation 9
Tools/Towns/preview.sh arch --staging --wide --eye -42 1 4.11 --target -29 0 4.27 --fov 86 --suffix _cave
Tools/Towns/preview.sh rubble --wide --aftermath --yaw 19 --elevation 19
Tools/Towns/preview.sh hotel --wide --resort --yaw 26 --elevation 19 --suffix _court
Tools/Towns/preview.sh hotel --wide --eye -8.441 7.589 1.821 --target 0 7.906 3.482 --fov 76 --suffix _stairs
Tools/Towns/preview.sh walk --wide --yaw -29 --elevation 55 --suffix _curbs
Tools/Towns/preview.sh walk --street --wide --eye -9.441 -8.191 1.77 --target 1.327 -5.651 1.611 --fov 92 --suffix _front
Tools/Towns/preview.sh tower --airfield --wide --yaw 32 --elevation 19 --suffix _highline
Tools/Towns/preview.sh guide_air --airfield --wide --yaw 8 --elevation 4 --suffix _signs
Tools/Towns/preview.sh tug --airfield --wide --yaw -111 --elevation 12 --sun -113 --suffix _train
Tools/Towns/preview.sh stack --wide --works --skylight --yaw 32 --elevation 24 --suffix _Solfatara
Tools/Towns/preview.sh apex --weather --wide --skylight --yaw 48 --elevation 28 --bearing 23 --lift 14 --suffix _APEX
Tools/Towns/preview.sh forecast --wide --skylight --eye 1.537 1.821 6.559 --target -4.311 -.267 6.09 --fov 86 --suffix _chart
Tools/Towns/preview.sh dynamo --wide --skylight --eye -8.441 -2.467 1.857 --target -.519 -6.217 2.925 --fov 77 --suffix _engine
```

`--fast` reduces occlusion samples. Use the full build to publish. The preview loads the exported binary geometry and the project's generated detail atlas when available. `--wide` shows adjacent road pieces, wire connections, or cache props for the arch. The neutral preview environment has its own lights and colour response.

## Placement

The game uses **X forward, Y right, Z up**. A building's main entrance faces local −X. Each section uses the same prefab origin. Rotate all pieces, collision and supplies together about Z. A normal entrance threshold is about 0.17 m above a level plot.

`Content/Forge/town_layout.json` is the authoritative placement table. Each key has a `size` in metres, a list of `parts`, and `loot` positions on support surfaces. The part fields are `mesh`, `role` and `boxes`. Each box contains the centre X, Y, Z followed by the **full** size X, Y, Z. An optional seventh value gives local yaw in degrees, positive from +X toward +Y. It defaults to zero. The runtime converts size to half extents. Size includes placement allowance and can exclude buried foundations and submerged piles. Thin details such as foliage and cables are visual.

| Prefab keys | Placement and features |
| --- | --- |
| `cabana`, `villa`, `cantina`, `casita` | Houses and waterfront businesses. The casita has stairs along +Y from (−6.07, 5.78) to the landing at (3.06, 5.78, 3.68). Turn toward −Y for the upper suite. |
| `clinic`, `depot`, `hangar`, `relay` | Clinic, workshop, broad aircraft shelter and tall communications outpost. |
| `lighthouse`, `crane`, `observatory` | Harbour and peak landmarks. The observatory occupies a 26 m square plot. The crane loads sit on the quay. |
| `hotel`, `pool`, `pavilion` | Miraluz Hotel, detached reflecting pool and a shaded beach pavilion. |
| `tower`, `terminal` | Highline's control tower and passenger hall. See [Highline](HIGHLINE.md) for placement, tower flights, supply supports and destruction order. |
| `stack`, `vent`, `conduit`, `dynamo`, `flywheel`, `wellhead` | Solfatara 07 geothermal station. See [The Works](WORKS.md) for assembly, spring clearance, steam outlets, the moving rotor, elevated routes and support indices. |
| `apex`, `radar`, `forecast`, `sonde`, `aerostat`, `gauge`, `cups` | The [APEX weather observatory](APEX.md) includes a 360° gallery, storm operations room, launch hangar, instrument yard and three moving pieces. |
| `beacon`, `mast`, `sock`, `lights` | Rotating roof beacon, fixed wind mast, moving cloth and low runway edge lights. |
| `tug`, `cart`, `sedan` | Static airside tractor, baggage trailer and old residential car. Noses along +X. |
| `give_way`, `turn`, `guide_air`, `guide_port` | Signs facing −X. Append `_left` to any sign except `give_way` for the left-pointing alternative. |
| `turbine` | Centre the separate **town_rotor** at (−5.25, 0, 64) in the turbine frame. Roll it around local X. Allow 29 m for blade sweep. The buried monopile reaches −18 m. |
| `container`, `container_red`, `barrier`, `crate`, `chest`, `rubble` | Closed and open-ended shipping containers, cover, supply cases and broken masonry. The red container is passable along X. |
| `ruin_wall`, `ruin_door`, `ruin_truss`, `ruin_slab` | Fractured 4 × 6 m sections for the aftermath of a collapse. |
| `pole`, `lamp`, `garden`, `seawall`, `bollard` | Roadside and quay furniture. The lamp overhangs −X. The separate **town_wires** span 12 m along +X from (0, 0, 8.35) on a pole. The three lines sit at Y = −1.117, 0 and 1.117. |
| `shade`, `stall`, `kiosk` | Canopy, fruit stall and harbour vendor with individual supply positions. |
| `walk`, `walk_drain`, `walk_drop`, `walk_brick`, `apron` | Pavement modules and lower forecourt paths. |
| `thicket`, `vines`, `litter`, `fronds` | Noncolliding verge and ground detail. |
| `fence`, `cafe`, `bikes`, `shelter`, `pennants` | Low garden boundary, juice terrace, parked cycles, transit stop and festival flags. |
| `pier` | Anchored at its shore end. The deck runs from X = 0 to 32 at Z = 0. Piles extend to Z = −12. The swim ladder is at (25.1, 2.98) and the top landing at (25.1, 2.05, 0). |
| `skiff` | Fishing launch, +X bow. Place at water level. |
| `bridge`, `span`, `pylon` | Road modules described below. |
| `arch` | Coastal caldera rim described below. |

The separately transformed meshes `town_rotor` and `town_wires` have all three LODs and no independent layout entry. The rotating `town_sock` and `town_beacon` each have a layout entry with no collision. Other mesh names are in the part records. A mesh named `town_villa_front` has companions `town_villa_front_lod1` and `town_villa_front_lod2`.

### Streets and verges

The pavement uses a 5 m pitch along local Y. The road is on the −X side. All four variants have a 15 cm walking surface, a buried skirt and expansion joints at Y = ±2.5. Place them in a continuous run along the straight, level portion of the main street. With a road along site X, use centres (5k, 6.05s) and yaw 90s degrees relative to the site, where s is the side, +1 or −1. This keeps 9.7 m between curb lines. Reserve intersections, driveways, approaches to piers and off-road parking. The sidewalk has low collision. When testing for free lots, place it after furniture or exclude pavement from those tests.

| Key | Full footprint in metres | Placement |
| --- | --- | --- |
| `walk` | 2.4 × 5 | Cracked slabs and contrasting utility patch. |
| `walk_drain` | 2.4 × 5 | Cast drain and service cover. Alternate with plain sections. |
| `walk_drop` | 2.4 × 5 | Reduced curb with a 4.1 cm central lip and two ochre warning inserts. Align its centre with the shop's path. |
| `walk_brick` | 2.4 × 5 | Staggered clay pavers. Use neighbouring runs at markets and landings. |
| `apron` | 4.8 × 3.6 | A lower path toward the porch. Start 2.32 m behind the pavement's inner edge and repeat at 4.8 m intervals along local X. The surface at Z = 0.078 m tucks under a porch or sidewalk. |
| `shelter` | 2.5 × 5.8 | Costa transit stop on grade about 8.5 m from road centre. The damaged windscreen and timetable face the street. One supply point next to the bench. |
| `cafe` | 4.3 × 5.8 | Place the striped Lima terrace in a clear area at least 9.5 m from road centre. One supply point between tables. |
| `bikes` | 2.2 × 3.3 | Place on grade 8.6–9.1 m from the centre or on a paved plaza. The basket cycle and spare wheel are fixed props. |
| `fence` | 1.4 × 5 | A low, 5 m garden wall. The long axis is Y. Set back 0.6–1.6 m from the paving, keeping openings clear. |
| `vines` | 1.2 × 3.9 | Place at grade 0.22–0.43 m in front of a corner, porch post or blank wall. +X points into the support. Attach removal to that wall. |
| `thicket` | 1.7 × 3.7 | Cluster at the backs of curbs, fences and buildings. ±Y follows the verge. |
| `litter`, `fronds` | 1.3 × 3.1, 1.5 × 3.2 | Use sparingly on flat surfaces with small rotations. Add the surface Z for raised paths. Keep foliage, paper and gravel out of the street centre. |
| `pennants` | 19 × 0.84 | Put the origin at the midpoint between two adjacent utility poles, 6.91 m above ground. Local X runs along the line. The ties sit at X = ±9.5, Z = 0. The flags drop 1.53 m at most. Remove with either pole. |

All fourteen street modules are single meshes with authored near, mid and far LODs. `vines`, `thicket`, `fronds`, `litter` and `pennants` are visual details with no collision. The `--street` preview places the original villa, cabana and shops around a sample block. It uses existing production architecture as context during staging and leaves the road untextured for lighting comparisons.

### After a collapse

Each `ruin_*` section has a buried skirt, a cracked foundation at approximately Z = 0.157 m and a clear course along local X for a runner between Y = −0.8 and +0.8. Place the origin on terrain. The `ruin_wall` broken window and `ruin_door` jamb face −X near X = −0.9. The `ruin_truss` has a torn roof sheet on one side and a buckled steel web on the other. The `ruin_slab` is a low smashed terrace with a fallen handrail. The largest remnants have simple collision. Loose splinters and chips are drawn without individual shapes.

On a typical 11 × 14 m lot, try one or two of the taller sections near the old frontage around (−3.15, ±3.0). Rotate a lower slab toward the rear, with one or two `rubble` heaps between them. The `--aftermath` example above previews this composition. Keep an individual heap or solid wall clear of the main walking line where possible.

### Road crossings

Run the road along +X or −X, Z = 0 at the pavement. Each module spans [−8, 8] m. Repeat `bridge` with a 16 m centre pitch and substitute `span` for the steel truss. Put `pylon` at joints halfway between adjacent centres, same heading and Z. Its bearings meet the girder at Z = −1.08 and its shafts end at −30. The open roadway is 7.8 m wide and 5.6 m high, including the truss knees. Each module and each support is a separate destruction unit.

### Miraluz Beach Hotel

The hotel is 26 × 42 × 21 m, with the −X façade facing the beach. The detached 14 × 24 m pool court fits at local (−23, 0), with an 8 × 9 m pavilion at (−23, ±17.4). A level plot X = −32 to +14, |Y| < 23 leaves room for the campus.

The ground, terrace, sky gallery and roof deck are at Z = 0.17, 4.57, 8.97 and 13.37 m. The main entry and rear passage follow Y = 0. The west and east stairs mirror one another. Multiply the Y values below by −1 for the west stair. Walk through each landing before turning. Each 11 m flight has twenty 22 cm risers.

| X | Y | Z | Destination |
| ---: | ---: | ---: | --- |
| −7.36 | 0 | 0.17 | Inside portico |
| −7.36 | 7.9 | 0.17 | First flight |
| 7.46 | 7.9 | 4.57 | Terrace |
| 7.46 | 11.1 | 4.57 | Second flight |
| −7.36 | 11.1 | 8.97 | Sky gallery |
| −7.36 | 7.9 | 8.97 | Third flight |
| 7.46 | 7.9 | 13.37 | Roof garden |
| 7.46 | 0 | 13.37 | Upper promenade |
| 0 | 0 | 13.37 | Beacon court |

Part indices are stable and zero-based. The frame carries the landing it reaches and the stairs below it. Removing one wing leaves the opposite stair usable.

| Index | Mesh suffix | Dependent part indices |
| ---: | --- | --- |
| 0 | base | Whole building on collapse |
| 1 | arcade | 2, 7, 8 |
| 2 | sky | 9 |
| 3 | west | 4, 10 |
| 4 | west_upper | 11 |
| 5 | east | 6, 12 |
| 6 | east_upper | 13 |
| 7 through 13 | entry, rear, crown, west_lobby, west_bay, east_lobby, east_bay | Façades |

The 16 hotel supply points are distributed across the four levels. Attach ground caches to part 0. The central gallery uses parts 1 and 2, west uses 3 and 4, east uses 5 and 6. The lower part in each pair carries terrace caches. The upper one carries sky gallery and roof caches. The wing boundaries are at Y = ±6.3.

The pool and both pavilions share the hotel's heading. Each detaches and collapses independently. The basin is a shallow reflecting pool with a standing surface at Z ≈ 0.214 m. Its surface has a static wave pattern and normals derived from the slope of each wave. Both centre lines have at least 1.4 m of clear passage across the court. There are two supply points on the dry deck at (−5.611, −7.823) and (5.611, 7.823), plus one per pavilion on the interior mat at (0.272, 0). All four use Z = 0.187 m in their own frames.

The curved balustrades, outer window walls and skylight rails use a chain of oriented boxes. The offset of a chord is half the radial difference between its centre and its ends. This keeps the collision line close to the visible surface while reducing the number of segments.

### Coastal arch

The origin is the centre of the passage at water level. Point **+X offshore** and leave both ±Y approaches open parallel to the beach. The model fits within 84 × 34 m and 40 m above the sea, with rock beneath the water down to −28 m. The near foot is at X ≈ −29 m and the far stack at X ≈ 29 m. A level bank at Z = 2.30 m over X = −48 to −25 and |Y| < 18 m meets the two approaches. Blend the ground down toward the sea offshore, keeping it below the cave floor.

Keep **|X| ≤ 15 m, Z = 0 to 20 m** and the approaches clear of other geometry, terrain, collision and scatter. This leaves 30 m of width along both possible ±Y flight directions. The island VTOL body spans about 9.54 m, so a level pass along X = 0, Z ≈ 8 m leaves roughly 10 m of lateral clearance per side. The geometry tests cover this entire corridor without depending on the aircraft collision approximation.

* `town_arch_base` contains both stacks, the cavern, stair landings and all 102 steps. `town_arch_crown` contains the central rock link, its hanging vegetation and dirt trail. Removing the latter opens the gap above the water.
* The beach cave runs from X = −41.35 to −16.94 near Y = 0 on a shelf at Z = 2.49. Place one chest per layout loot point with the arch's ordinary loose supply generation disabled. The three slots are (−34.61, −2.245, 2.52), (−29.141, 2.388, 2.52), and (−23.324, −1.982, 2.52). Warm lamp spill is baked into the cave material.
* The stairs start at (−39.148, 13.21, 2.49). Climb +X to (−19.218, 13.21, 10.718), turn toward −Y to Y = 10.173, climb −X to (−39.148, 10.173, 18.946), turn toward −Y to Y = 7.136, then climb +X to (−19.218, 7.136, 27.174). Follow the upper landing toward Y = 0.
* The trail follows Y ≈ 0 toward +X across the saddle at (0, 0, 30.112), ending at X = 31.668 on the seaward stack at Z = 27.174. Avoid scattering trees or structures over this route.
* `basalt.py` extracts connected surface nets from layered implicit rock volumes. The cave, bank, stair shelves, waterline erosion and crown clearance are carved into this field. `arch_flora.py` queries each rock mesh to attach plants at the actual surface. `arch.py` adds the traversable surfaces and simplified collision.

## What the checks cover

`check.py` reopens the RIP1 archives. It checks lengths, indices, finite attributes, normals, winding, duplicate triangles, half-precision texture coordinates, part bounds and LOD progression. It checks main entrances for a 1.4 m approach, supply locations for support, case clearance and access, and the casita, hotel and arch routes in both directions. The walking checks follow projected collision disks and the game's step-height limits. The street checks exercise walking along the curb and into shops and test the joints, lowered lip, pennant ties and clearance. The hotel checks repeat the climb on each side with the opposite wing removed and test upper supplies for a floor-connected path to a landing. The arch checks clip actual triangles against the channel and cache and headroom probes at all three LODs. The bridge checks clip triangles against the traffic corridor and measure module seams and bearing heights.

The [Highline checks](HIGHLINE.md) exercise the switchback flights with and without wall panels, walk both sides of the control terrace, cross the terminal floor and roof and check the moving accessories and sign directions at each LOD.

The [Solfatara checks](WORKS.md) follow the stair and bridge route across three separate buildings. They also test the open launch shaft, rotor sweep, steam outlets and clearance around the centre of the site.

These are offline geometric checks. In-engine visibility, destruction, loose item behaviour, procedural terrain transitions and flight handling need gameplay coverage in the generated world.
