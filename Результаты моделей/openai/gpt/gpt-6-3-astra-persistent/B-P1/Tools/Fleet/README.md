# Kestrel Marine Works

Original bespoke models for Riptide. All transforms below are local meters, X forward, Y right, Z up. The generated RIP1 files in Content/Forge are the game source assets. No Blender, Python or third-party models are required at runtime.

The [cockpit and trim guide](INSTRUMENTS.md) covers JACKAL, MANTA and KITE. Separate guides cover [RAY 08](RAY.md), [HELIOS 62](HELIOS.md), [SKYLINE](SKYLINE.md), [HALCYON 82](HALCYON.md) and [vehicle wrecks](SCARS.md).

## KESTREL 03

The cargo aircraft carries the maritime registration OA-17. Use `fleet_cabin` for the first-person compartment, then `fleet_plane` for the external appearance. Both meshes share a deck origin at (0,0,0). The open ramp hinge is (−2.39,0,0), and its lip is (−5.60,0,−1.69).

The initial cargo camera uses (−1.05,0,1.63) at yaw 180°, pitch −8°, horizontal FOV 101°. Allowing 360° look is supported. Small swaying works well. The open portal sees 36° below the horizon at the lip. For a visible island, place the plane with visible terrain at least 1.4 times its altitude behind it. A brief camera move down the ramp can lead into the jump.

Suggested point lights

|Location|Color|Radius|
|---|---|---|
|(−1.10,0,3.15)|warm white|5.0|
|(−3.65,±2.05,2.4)|red-orange|2.4|
|(−5,0,2.00)|cool sky blue|5.5|
|(2.0,0,2.9)|cool white|4.5|

The light suggestions are for the interior only. Disable shadow casting on the moving local lights for mobile hardware.

The central crew passage opens at X 4.10. The full 2.20 m lane is clear above the low threshold through X 6.58. From the launch eye, the two recessed aisles hide runners until they emerge around the return at X 6.60. The closed pressure hatch, RIPTIDE graphics and PRESSURIZED readout are near X 8.95. All new surfaces, including cool overhead light and warm spill around the lower guides, are baked into the existing `fleet_cabin` mesh. The five original cabin lights and the exterior can stay as they are.

Use the same sign on Y throughout each route. Feet are at Z 0. Representative waypoints for the two pilots are (7.65, ±1.91) → (7.34, ±0.51) → (6.22, ±0.39) → (3.24, ±0.39) → (0.68, ±0.39) → (−1.788, ±0.39). The last two points are on the cargo deck. Route around the player before crossing the ramp hinge. `Tools/Fleet/ark_check.py` checks both turns, the portal, the deck and startup sightlines. Use `Tools/Fleet/look.sh cabin crew 1280 5` for the reverse view from the launch eye. The alternate views `throat`, `passage`, `hidden` and `door` inspect the corridor.

The exterior has a 40.45 m wingspan and extends from X −15.17 to +12.54 m. Suggested white wingtip streamers sit at (−4.96, ±20.17, 5.19). Turbofan vapor trails can start at (−1.78, ±7.115, 2.312) and (−2.96, ±12.471, 2.312). Regenerate all three exterior detail levels using `.venv/bin/python Tools/Fleet/airframe.py`.

## JACKAL 47

The shore racer body is `fleet_rover`. Use `fleet_rover_cabin` instead for the player cockpit. The wheel meshes are additional in both cases. These transforms use the vehicle coordinate frame with Z zero at the ground.

|Part|Position|Motion|
|---|---|---|
|`fleet_wheel`| (±1.52, ±0.95, 0.49) | Radius 0.49, axis Y. Face +Y normally. Rotate the left tires 180° around Z and negate local spin on that side. |
|`fleet_rover_yoke`| (0.334, 0, 1.169) | Cabin only. Rotate around X in response to steering. |
|Front flash sockets| (2.12, ±0.68, 1.196) | Alternate for the two front pulse banks. |
|Rear glow| (−2.341, ±0.562, 0.678) | Electric cooling vents. |
|Tail lights| (−2.347, ±0.765, 1.041) | Two short lens groups. |

The central driver camera sits at (−0.165, 0, 1.603), horizontal FOV 94°. The instrument view supports a downward pitch of 8° to 13°. Steering animation around X of ±35° keeps the numerical readouts clear. A soft cool-white local fill at (−0.09,0,1.685) improves dial visibility if the sky is dark. The roof light bar is at (0.51,0,1.88). The exterior body is 4.77 × 2.22 × 1.94 m, plus mirrors, aerial and tow loops.

```sh
.venv/bin/python Tools/Fleet/jackal.py
Tools/Fleet/look.sh rover front 1180 4
Tools/Fleet/instruments.sh rover seat 1180 4
```

## MANTA 09

The offshore boat uses `fleet_boat` for the exterior and `fleet_boat_cabin` for the pilot. The local origin rides at sea level. The hull length is 7.51 m, beam 2.71 m and freeboard 0.81 m amidships. The roof is 2.15 m above the waterline.

|Part|Position|Motion|
|---|---|---|
|`fleet_boat_yoke`| (−0.326, 0, 1.266) | Cabin only. Turn ±60° around X. |
|Front flash sockets| (2.01, ±0.831, 1.072) | Alternate between the two bow shoulders. |
|Waterjet wake| (−3.73, ±0.639, 0.072) | Two main waterjet wake trails. |
|Bow foam| (2.10, ±1.08, 0.04) | Spray moving outward and aft. |
|Tail lights| (−3.076, ±0.944, 0.833) | Stern running lamps. |

Pilot position is (−0.864, 0, 1.751), horizontal FOV 99°, pitch −8° to −13°. Optional cool-white fill at (−0.614,0,1.997) complements skylight.

```sh
.venv/bin/python Tools/Fleet/manta.py
Tools/Fleet/look.sh boat rear 1180 4
Tools/Fleet/instruments.sh boat seat 1180 4
```

## KITE 11

The airborne racer uses `fleet_vtol` or `fleet_vtol_cabin` with two additional `fleet_rotor` meshes. Both visible fans turn on local Z around the centers below. A seven-blade sweep is visible within each ring. The full span across the shrouds is 9.53 m. The core is 7.83 m long and 3.09 m tall.

|Part|Position|Motion|
|---|---|---|
|`fleet_rotor`| (0, ±3.05, 1.89) | Radius 1.38 m. Counter-rotate left/right about Z. |
|Dust or spray| (0, ±3.05, 1.49) | Project onto the surface under each fan. |
|Front flash sockets| (2.91, ±1.317, 1.093) | Two pulse banks. |
|Aft boost glow| (−3.63, ±0.247, 1.597) | Twin rectangular vents. |
|Wingtip lamps| (0, ±4.767, 1.798) | Port red and starboard green. |

Pilot position is (2.234, 0, 2.021), horizontal FOV 101°, pitch −13°. Optional cool-white fill at (2.23,0,2.3) complements skylight. The central ±9° yaw cone stays clear through 25.5° of downward pitch. For steeper dives, a chase camera or bank angle keeps ground action legible.

```sh
.venv/bin/python Tools/Fleet/kite.py
Tools/Fleet/look.sh vtol rear 1180 4
Tools/Fleet/instruments.sh vtol seat 1180 4
```

## Animated instruments and effects

`InstrumentPoses::Draw` assembles the pilot view, including the control grips, live speed and status readouts and windshield glints. `InstrumentPoses::Trim` adds JACKAL’s active foil, MANTA’s differential trim tabs and KITE’s four thrust vanes to nearby exteriors. See [INSTRUMENTS.md](INSTRUMENTS.md) for the emitter contract, state mapping and separate cockpit and trim generation commands.

A shared `fleet_needle` turns about X at each analogue pivot. Its local roll is −124° at zero and +124° at full scale. The surface vehicles show speed on the left and boost on the right. KITE shows left and right fan load. In the table, the upper sign is the right instrument.

|Vehicle|Pivots|Yaw|Scale|
|---|---|---|---|
|Jackal|(.4133, ±.179, 1.25)|0°|.8|
|Manta|(−.2177, ±.248, 1.357)|0°|1.025|
|Kite|(2.892945, ±.337901, 1.581)|±21.6°|1.1125|

`fleet_vfx_rover`, `fleet_vfx_boat` and `fleet_vfx_vtol` add shallow reflections along the windshield edges. Parent them to the player cabin at the origin. `fleet_vfx_wash` creates the wake at (−3.68, 0, .072) in the boat frame, following the water height. `fleet_vfx_plume` follows the Jackal vents at (−2.349, ±.562, .678) during boost and the Kite vents at (−3.64, ±.247, 1.597) under power. All five meshes use the additive M_Arc material with shadows disabled.

|Exterior mesh|Full detail|LOD1|LOD2|LOD3|
|---|---:|---:|---:|---:|
|Jackal chassis|19,073|2,921|1,418|326|
|Jackal wheel × 4, each|4,263|984|253|92|
|Manta|19,410|5,068|2,450|286|
|Kite fuselage|23,878|7,161|3,158|578|
|Kite rotor × 2, each|1,525|535|134|48|

```sh
Tools/Fleet/look.sh boat_cabin dusk 1090 4 -.864 1.751 -7 99 .03 .99
Tools/Fleet/look.sh vtol boost 1180 4
```

## MV CALDERA

The 125 m freighter has two halves. Both pivots are in the rupture at mean sea level. The hull extends along positive X on the bow and negative X on the stern. Models have four detail levels each.

|Mesh|Suggested local placement|Local bounds including rigging|Triangles by level|
|---|---|---|---|
|`fleet_wreck_bow`|(5, 0, 0), yaw +9°|(−1.55, −26.75, −3.30) to (64.10, 13.19, 24.50)|61,819 / 9,948 / 1,834 / 912|
|`fleet_wreck_stern`|(−5, 0, 0), yaw −7°|(−61.10, −13.19, −3.30) to (1.55, 14.71, 26.62)|65,708 / 12,494 / 2,284 / 1,416|

Rotate and translate both placements together to put the wreck on a particular volcanic shelf. Keep the deck horizontal, with the pivots at water height. The derrick extends over the port side of the bow.

`Content/Forge/fleet_wreck.json` is keyed by the two mesh names. Coordinates in that file are local to the individual section **before placement**. Transform each center and add the section heading to the local yaw.

|Field|Encoding|
|---|---|
|`size`|Full lengths of the visible local bounding box, including protrusions. Its center is offset from the pivot.|
|`boxes`|Each row gives center X, Y, Z, full lengths X, Y, Z, and yaw in degrees. Divide lengths by two for the Unreal half extents.|
|`loot`|Local X, Y, Z on the supporting surface. Add the normal pickup height. There are 13 on the bow and 18 on the stern.|
|`access`|Two routes per section. Each has three XYZ triples for the submerged entry platform, stair head and deck exit.|

Each of the four boarding stairs climbs from −0.68 to 5.20 m in 24 treads with a 0.245 m rise and 0.60 m run. The two gangways sit along Y ±11.72. The main deck has four open containers with collision on the sides and ceiling, plus a two-ended passage through the engineering space aft. From the stern deck a starboard stair at (−34, 8.51, 5.2) leads to the gallery at height 9.28 and helipad at 13.36. The pad center is (−49.5, 0.43, 13.36). The bow stack stair starts at (26.22, 0, 5.2).

The walkable shell, cargo, passage walls, bridge, major supports, crane and salvage use 157 bow and 150 stern boxes. Fine lifelines, trim, cable runs, loose torn sheet metal and small fixtures remain decorative. Collision is stepped along the curved sides, angled boom and tilted containers.

```sh
.venv/bin/python Tools/Fleet/wreck.py
.venv/bin/python Tools/Fleet/check.py --duplicates
Tools/Fleet/look.sh wreck air 1440 5
Tools/Fleet/look.sh wreck port 1440 5
Tools/Fleet/look.sh wreck pad 1280 4
```

## EYEWALL 07

The weather station has one local origin at mean sea level. The main deck is 7.65 m above that plane. The roof, upper walkways and flight deck share height 11.97. The lowest pile ends are at −19. The helipad lies to the west in station space, along −X. Keep the site level and apply its heading to all local positions.

|Mesh|Local origin|Mesh-local bounds|Triangles by level|
|---|---|---|---|
|`fleet_station`|(0, 0, 0)|(−37.747, −18.716, −19) to (30.50, 26.264, 28.886)|93,955 / 20,624 / 4,560 / 1,894|
|`fleet_dish`|(23.5, 0, 21.6)|(−4.457, −9.329, 0) to (6.890, 9.329, 16.342)|13,838 / 2,750 / 956 / 528|

The dish rotates on local Z. A steady 12° per second takes 30 seconds for a full turn. Start with about 45° added to the site yaw. All levels remain inside a 10 m sweep radius. The assembled station including the dish fits inside X ±38, Y ±27, Z −19 to 38.1. The sampling winch and its suspended probe extend toward +Y.

`Content/Forge/fleet_station.json` contains a single `fleet_station` record with the same four fields as the freighter. All 269 boxes, 24 loot triples and two boarding paths share the static mesh origin. The first two loot triples are deck entries near the stairs, suitable for site navigation. Most architectural surfaces, equipment, the fixed antenna base, cargo, columns and individual stair treads have collision. Thin safety rails, rigging, most angled braces and the rotating dish are decorative.

|Destination|Travel in local coordinates|
|---|---|
|Two Mantas|(−12.16, ±21.34, 0), yaw 0°. Both have clear lanes along +X.|
|Kite|(−28, 0, 11.97), yaw 180°. Side exit points are at Y ±5.26.|
|Boat channel|Through the station along Y = 0. A 3.2 m wide test volume is clear up to Z 3.2.|
|Swim-up platforms|(−12.16, ±17.1, −.68). Head along +X on 34 treads with .245 rise and .60 run, then turn inward.|
|Operations room|Crossing at (−1.2, 0, 7.65). Doors on all four sides.|
|Upper stair, +Y side|(9.6, 7.61, 7.65), ascending along −X.|
|Upper stair, −Y side|(−13.4, −7.61, 7.65), ascending along +X.|
|Radar service stair|(16.75, 5.997, 7.65), ascending along +X.|

All upper stairs use 18 treads with .24 rise and .60 run. The two main stair landings turn in toward the roof and the straight walk from the pad to the dish. A perimeter route on the main deck crosses X ±15.72 and Y ±11.78. To preview the room with local fill, use warm lights at X −7.052, −3.381, .981 and 4.652, Y ±2.821 and Z 11.031. The real-time scene can rely on built-in emissive strips and open windows.

```sh
.venv/bin/python Tools/Fleet/station.py
Tools/Fleet/look.sh station air 1440 5
Tools/Fleet/look.sh station chart 1280 4
Tools/Fleet/look.sh station swim 1280 4
Tools/Fleet/look.sh station tower 1280 4
```

## DART 26

The electric trail bike uses a ground origin midway between the two tire patches. The straight, unladen bike spans X −1.114 to +1.172 and Y ±.503. Its tallest point is the instrument hood at Z 1.409. Wheelbase is 1.556 m. The seven moving and fixed parts total 39,871 / 8,750 / 3,000 / 938 triangles across four detail levels. A small folding stand is visible when parked.

`Source/Riptide/DartPoses.h` supplies the steering, suspension, stance, rider contacts, light and cockpit animation. Give `Mount` a body transform with terrain pitch and heading and the desired lean around local X. The corrected transform pitches and raises the sprung assembly to keep both tire edges on the ground. Apply that same transform to all bike parts and to the seated rider.

```cpp
const FTransform Bike = Tide::DartPoses::Mount(State, Body);
Tide::DartPoses::Draw(State, [&](const TCHAR* Name, const FTransform& Pose)
{
    Show(Name, Pose * Bike);
});
const FTransform Light = Tide::DartPoses::Lamp(State.Steer) * Bike;
```

|State field|Input|
|---|---|
|`Steer`|−1 to +1, positive right. Maps to ±28° around the 27° raked steering stem. Reduce at high speed.|
|`Spin`|Accumulated wheel degrees, decreasing by about 165.1° per meter of forward travel.|
|`Front`, `Rear`|Suspension in meters, −.06 to +.105. Positive means compression. The fork moves along its axis, the rear wheel along the swingarm arc.|
|`Speed`, `Charge`|Speed in m/s and remaining boost from zero to one. The LCD shows whole km/h and ten charge bars. The analog speedometer reads to 180 km/h.|
|`Cockpit`|Enables the needle and 31 instanced luminous segments. Hidden segments move behind the fascia, keeping slot counts stable.|
|`Boosting`|Shows twin trailing glows in exterior views.|
|`Parked`|Shows the stand. Use with zero lean and neutral suspension.|

|Part|Position or function|
|---|---|
|`fleet_dart`|Body frame, saddle and rollbag.|
|`fleet_dart_fork`, `fleet_dart_axle`|Steered upper assembly and telescoping lower assembly. Steering pivot (.414, 0, 1.049).|
|`fleet_dart_front`, `fleet_dart_rear`|Axle centers (.792, 0, .364) and (−.764, 0, .347). Local axis Y.|
|`fleet_dart_arm`|Pivots about (−.097, 0, .437).|
|`fleet_dart_shock`|From the lower swingarm eye (−.342, 0, .509) to frame eye (−.211, 0, .816). The mesh has .34 m nominal length on Z.|
|`fleet_dart_stand`|Frame-mounted center stand.|
|`fleet_dart_segment`, `fleet_needle`|Display at (.511, 0, 1.302), pitch −31°, follows the bars.|
|`fleet_vfx_dart`|Exterior headlamp glow. `Lamp(Steer)` points local +X along the beam, with a neutral 7° downward pitch.|
|`Grip(Right, Steer)`|Neutral (.187, ±.404, 1.189), +Y points to the rider's right.|
|`Peg(Right)`|Sole contact (−.121, ±.216, .382), +X toward toes.|
|`Hip()`|Hip center (−.319, 0, 1.036).|
|`Eye()`|Camera (−.276, 0, 1.659), pitch −12°, horizontal FOV 102°.|

The offline pose model in `dart_stage.py` reproduces the header for rendering and clearance tests. The test samples 560 lean, steering and travel combinations against the two rounded contact patches. It also checks the swept tire envelopes, spring length, handlebar sightlines and instrument geometry.

```sh
.venv/bin/python Tools/Fleet/dart.py
Tools/Fleet/look.sh dart hero 1360 5
Tools/Fleet/look.sh dart turn 1280 4
Tools/Fleet/look.sh dart rider 1280 4 -.276 1.659 -12 102 .38 .04 -.02 -14 0
```

## RAY 08

The amphibious hovercraft uses articulated lift vanes, steering rudders, a flexible skirt, two impellers and a moving driver console. See [RAY.md](RAY.md) for the assembly, driver anchors, wreck placement and geometry costs.

## Destroyed rides

The first four burned hulls, eight detached parts, cover boxes and MANTA waterline are described in [SCARS.md](SCARS.md). [RAY.md](RAY.md) adds the hovercraft wreck and two more fragments. All five hulls retain their original X/Y pivot and rest on the ground at Z 0.

## Rebuilding and previewing

Use a Python 3.12 environment with NumPy, Pillow and embreex 4.4.0.post1. To isolate Embree, install its arm64 wheel under `Saved/Tests/Fleet/package`. The assets include deterministic, distance-weighted ambient occlusion baked into their sRGB vertex colors.

The `jackal.py`, `manta.py` and `kite.py` entry points below build the exterior chassis, wheels and lift rotors. Rebuild their pilot views and moving trim separately with [INSTRUMENTS.md](INSTRUMENTS.md). Those two generators use Blender’s local BVH for contact shading.

```sh
.venv/bin/python -m pip install --no-deps --no-cache-dir --target Saved/Tests/Fleet/package embreex==4.4.0.post1
for source in ark airframe jackal manta kite wreck console optics station dart
do
    .venv/bin/python "Tools/Fleet/$source.py"
done
.venv/bin/python Tools/Fleet/check.py --duplicates
.venv/bin/python Tools/Fleet/ark_check.py --duplicates
.venv/bin/python Tools/Fleet/silhouettes.py
Tools/Fleet/look.sh cabin rear 1440 5 -1.05 -8 101
```

The optional headless Blender tool checks composition, normals, lighting and silhouettes with simple proxy terrain in `Saved/Tests/Fleet`. The Unreal material provides final surface textures and microdetail.

The check uses NumPy to validate the game mesh format, winding after quantization, material channels, both rotor clearances, front and rear wheel travel at full steering lock, first-person views, instrument pivots, supported loot, climbable paths and vehicle clearances. The silhouette check uses Pillow to compare the projected area of each vehicle, the station and the dish over 22 view directions at every detail transition. Add `--preview` to test overrides under `Saved/Tests/Fleet`. To stage an asset without publishing, run its generator with an explicit AO sample count followed by `preview`. For example, `.venv/bin/python Tools/Fleet/wreck.py 14 preview`. Blender also uses staged files in preference to the published asset.
