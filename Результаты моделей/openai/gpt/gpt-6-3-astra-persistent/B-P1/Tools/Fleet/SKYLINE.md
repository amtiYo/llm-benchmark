# SKYLINE

The four-seat cars carry the Pacific Research Transit mountain-and-sun mark. The number 04 denotes capacity. A center island and two outside piers allow passengers to board or leave on either side. Each carrier has a glazed floor, open side gates, foldaway flotation packs under both benches and route displays above the end windows. All dimensions below are in metres with Unreal axes X forward, Y right, Z up.

## Placement

Use two instances of `fleet_skyline_terminal`. Each local +X axis points down the span toward the opposite station. The second instance turns 180° around Z, so the first station's +Y berth meets the second station's −Y berth. The origin is at grade, directly below the center of the boarding island.

* Fit a level pad about 13.5 m in radius. The station occupies X −10.24 to +5.49, Y ±6.94, Z −1.20 to +12.71. The three piers start at X −4.22 and end at X +4.36. The center pier spans Y ±1.40. The outside piers occupy |Y| 4.28 to 6.50.
* Cable attachments are at (0, ±2.84, 9.60). The fixed mesh contains the return path from the tensioners around the drums to these points. Continue each cable toward +X from X = 0 with a radius of .046. Keep the first and last 10 m of the run straight and level. Remove cabin sway before entering this stretch.
* Three stairways run from X −10.22 along +X to the boarding piers. Each of the ten treads has .60 m of run and .24 m of rise. Stair and pier centerlines are at Y 0 and ±5.39. The open grade-level lanes under the cars remain traversable when docked.
* At rest, the car floor lies 7.20 below the cable and 2.40 above the terrain. The cabin body extends X ±1.855 and Y ±1.391 with a maximum depth below the floor of .341. The beacon on top of the carriage reaches .953 above a level cable. Allow for the moving envelope when checking terrain and obstacle clearance on the span.

## Game interface

`Source/Riptide/SkylinePoses.h` emits local transforms for the parts. Supply one transform per car whose origin is the moving cable contact, with yaw only. Keep the car's positive X orientation consistent throughout a return trip. A car moving in reverse has negative `Speed` and decreasing `Travel`. Use the same signed displacement for the station drums at both ends because the far terminal reverses both axes.

```cpp
namespace Sky = Tide::SkylinePoses;
Sky::FState Run;
Run.Slope = CablePitch;
Run.Travel = SignedDistance;
Run.Speed = MetresPerSecond;
Run.Open = DoorFraction;
Run.Pitch = ForeAftSwing;
Run.Roll = Crosswind;
Run.Progress = JourneyFraction;
Run.Passenger = OccupiedByPlayer;
Run.Glass = UseTransparentPanes;

Sky::Draw(Run, [&](const TCHAR* Name, const FTransform& Part)
{
    Show(Name, Part * Contact);
});

const FTransform Floor = Sky::Cabin(Run) * Contact;
const FVector PassengerEye = Floor.TransformPosition(Sky::Eye());

Show(TEXT("fleet_skyline_terminal"), TerminalFrame);
Sky::Terminal(RightCarTravel, [&](const TCHAR* Name, const FTransform& Part)
{
    Show(Name, Part * TerminalFrame);
});
```

|Control|Meaning|
|---|---|
|`Slope`|Tangent pitch in degrees along positive car X. The truck pitches about its cable origin.|
|`Travel`|Signed distance in metres. Car wheels use a .355 m rolling radius and the station drums use 1.404 m.|
|`Speed`|Signed m/s, converted to a three-digit km/h readout. A 36 m/s cruise displays 130.|
|`Open`|0 closes the four half-gates, 1 opens a clear passage about 1.37 m wide. A .42 s eased transition works well.|
|`Pitch`, `Roll`|Swings in degrees. The hard stops are ±9° fore and aft and ±6° sideways. Both inputs taper to zero as the gates open.|
|`Progress`|Trip fraction from 0 to 1. The dots above both end windows advance together.|
|`Passenger`|Enables two passenger-only readouts. Each panel keeps 21 stable instances for the luminous segments and one for the amber route cursor.|
|`Glass`|Turns on `fleet_skyline_glass`. Use a translucent, low-opacity material for this separate mesh. Default is off. Its surfaces face the passenger.|

`Cable(Right)` returns a station-local attachment. `Board(Right, Outside)` gives the matching station-local player position. With `Outside=false`, both berths use (0, 0, 2.4). Outside boarding points are (0, ±5.39, 2.4). The stairs and readers show **E** to board. The interior instruction is **SPACE** to jump.

The player looks from (0, 0, 1.57) relative to the moving floor. Either end can be forward. A pitch around −7° at 102° horizontal FOV, or −3° at 90°, keeps the speed indicator and horizon in frame on a 16:9 screen. The suggested look controls should allow the player to look straight down through the 1.77 × 1.58 viewing panel. The pull straps and suspended handles leave this view clear. For optional local lighting, the warm linear fixtures span X ±.987 at Y ±.699 and Z 2.249 in car space. The warm lights under the station winding beam sit at (−4.779, ±2.84, 5.77).

## Collision and pickup manifest

`Content/Forge/fleet_skyline.json` contains a single `fleet_skyline_terminal` record. All fields are relative to the station frame except `eye`.

|Field|Content|
|---|---|
|`size`, `bounds`|Overall dimensions and a pair of lower and upper XYZ limits.|
|`boxes`|One row per fixed collider with center XYZ, full dimensions XYZ and yaw in degrees. These include the staircase, main structure and machinery.|
|`loot`|Six supported pickup positions. Two are on the canopy crest, two on the center island and two on the outside baggage cases.|
|`access`|Three stairs, each given as an ordered route from the first tread via the head of the stairway to a boarding position.|
|`boarding`|Center, left outside and right outside passenger locations.|
|`cable`, `floor`, `drive`|Cable contacts, docked cabin floors and drum shafts in negative Y then positive Y order.|
|`eye`|Camera position in cabin floor space.|

Moving car collision stays separate from the terminal manifest. A useful floor box in car space has center (0,0,−.144) and dimensions (3.638,2.708,.288). The clear aisle crosses both doors at X = 0. Keep the centerline clear from the player position to either doorway.

## Draw cost

The Forge prefix is `fleet_skyline`. Nine base names use 27 mesh files. The counts below are triangles per instance, except for the assembled rows, which include all moving components at the same detail level.

|Part|Instances|Full|LOD1|LOD2|LOD3|
|---|---:|---:|---:|---:|---:|
|`fleet_skyline_terminal`|1|47,336|11,885|3,662|1,728|
|`fleet_skyline_drive`|2|4,268|1,068|224|32|
|Complete station|1|55,872|14,021|4,110|1,792|
|`fleet_skyline_car`|1|21,419|4,322|1,338|654|
|`fleet_skyline_trolley`|1|3,552|1,180|312|120|
|`fleet_skyline_wheel`|2|928|260|104|24|
|`fleet_skyline_gate`|4|531|98|62|12|
|Complete opaque car|1|28,951|6,414|2,106|870|

The optional `fleet_skyline_glass` adds 46 triangles per car. Both passenger displays together add 196 triangles from 42 instances of `fleet_skyline_segment` and two of `fleet_skyline_cursor`. These three parts each have one detail level.

## Reproduction

The original procedural geometry uses the same RIP1 material and AO pipeline as the rest of the fleet. Launch these commands from the game root with NumPy, Pillow and the fleet AO dependency in the local Python environment.

```sh
.venv/bin/python -B Tools/Fleet/skyline.py 56 preview
.venv/bin/python -B Tools/Fleet/skyline_check.py --preview --duplicates
Tools/Fleet/skyline.sh terminal 1512 6
Tools/Fleet/skyline.sh ride 1512 6 0 glass
```

Staging goes into `Saved/Tests/Fleet`. Omit `preview` on the generator only when publishing the replacement set. The renderer reads staged assets first and otherwise uses published ones. Optional renderer arguments after the sample count are detail level, gate opening, cable pitch, cabin pitch and roll. Additional views include `entry`, `ramp`, `drive`, `queue`, `doors`, `board`, `lift`, `grip`, `seat`, `indicator`, `side`, `below` and `twilight`.

The checks cover the binary mesh format, winding, duplicate triangles, wheel and cable clearances, hanging pivot at full swing, swept berth openings, all three stair routes, two-way cabin access, headroom under the cars, loot support, sightlines through the windows and floor, segment visibility and projected silhouettes. The Blender scene uses a simplified landscape solely to inspect cabin framing and reflections. The game supplies its own route, landscape, lighting and glass material.
