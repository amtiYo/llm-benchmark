# HALCYON 82

The ocean rescue carrier has two wing planes, four independent tilt pods and a cargo well cut through the keel. Its name and number appear on the flanks, wings and canted tail. Large high-contrast markings help identify it through the approach, including from directly below. The amber standby lamps, moving lens assembly and luminous cargo rails indicate where the supply will leave the aircraft.

## Flight interface

`Source/Riptide/HalcyonPoses.h` owns the local animation. Its caller supplies the path, the world-space destination, the clock and the release time. Coordinates use meters along forward X, right Y and up Z. The origin tracks the center of the hull at flight altitude.

```cpp
Tide::HalcyonPoses::FState Run;
Run.Time = Time;
Run.Relative = Time - ReleaseTime;
Run.Bank = Carrier.Rotator().Roll;
Run.Target = Carrier.InverseTransformPosition(Destination);
Tide::HalcyonPoses::Draw(Run, [&](const TCHAR* Name, const FTransform& Local)
{
    Show(Name, Local * Carrier);
});
const FTransform Beam = Tide::HalcyonPoses::Lamp(Run) * Carrier;
const FVector Transfer = Carrier.TransformPosition(Tide::HalcyonPoses::Release());
```

The beam follows the lamp's positive X axis. The mesh rotates around (13.05, 0, −2.61) and the beam starts .81 m ahead of that pivot. The lowest permitted depression is 18°. The port and starboard wingtip condensation points come from `Tip(false)` and `Tip(true)`. The amber lenses sit at (3.75, ±4.012, −2.95). For a matching exterior flare, `Detail::Beacon(Time)` gives the right-hand pulse and the left-hand pulse has a .84 s advance. Each lens has a 1.68 s cycle.

The hull spans X −17.755 to +18.16. The swept rotor diameter is 13.494 m and maximum span is 46.474 m. A conservative clearance envelope for the entire animated assembly including the attached chest is X ±18.2, Y ±23.4 and Z −6.25 to +11.8. Apply aircraft orientation to that envelope before any world-space test.

|Attachment|Location and movement|
|---|---|
|Front pod pivots|(7.94, ±11.92, 2.14), pitch from 20.5° in cruise to 64.5° at release in level flight.|
|Rear pod pivots|(−8.92, ±16.49, 3.36), two degrees above the forward pods. Bank adds a differential of up to 3.5° per side.|
|Rotors|3.841 m forward in each pod's local frame. Opposite pairs use mirrored blades and counter-rotate.|
|Flaps|(−11.68, ±8.48, 2.94). The level-flight range is 2° to 23°, with up to 16° differential during a bank.|
|Wingtip trails|(−10.59, ±14.89, 3.23).|
|Door hinges|(0, ±2.19, −3.18). Each opens through 147° to show the cradle below the lip.|
|Four paired hoist cables|The upper anchor is at height .89. The bottom block follows the lifting frame.|
|Supply transfer|(0, 0, −4.96), representing the pickup position. The chest mesh origin sits .32 m lower.|

## Delivery

The lifting frame carries the game's `town_chest` at scale 1.44. The rig submits it while the bay is open and relative time is negative. At zero, the pickup renderer takes over at the transfer position, retaining the craft's heading. The aircraft should be level at the instant of release. Keep the chute folded until there is clearance below the aircraft. During cruise the closed doors conceal the carriage, cables and chest, so their mesh submissions are skipped.

|Seconds relative to release|Action|
|---|---|
|−8 to −1|The pods tilt into the lift setting and the flaps lower.|
|−3.2 to −1.85|Both doors swing clear.|
|−1.59 to −.12|Four cable pairs lower the cradle by 3.27 m.|
|0|The pickup leaves the cradle.|
|+.17 to +1.62|The empty hoist returns to the well.|
|+1.73 to +3.19|The doors close.|
|+.3 to +5.9|The pods tilt forward and the flaps rise.|

## Budgets

The Forge import prefix is `fleet_halcyon`. The 31 files have ten base mesh names. The following counts are triangles per instance, except for the assembled row. The importer chooses a detail level for each part independently. Counts at coarser levels repeat the smallest available mesh.

|Base mesh|Copies|Full|LOD1|LOD2|LOD3|
|---|---:|---:|---:|---:|---:|
|`fleet_halcyon`|1|28,318|9,834|2,522|1,064|
|`fleet_halcyon_pod`|4|3,494|978|280|84|
|`fleet_halcyon_left`|2|1,436|521|215|92|
|`fleet_halcyon_right`|2|1,436|521|215|92|
|`fleet_halcyon_flap`|2|374|68|16|16|
|`fleet_halcyon_door`|2|1,372|200|62|12|
|`fleet_halcyon_hoist`|1|720|344|48|48|
|`fleet_halcyon_cables`|1|72|72|72|72|
|`fleet_halcyon_lamp`|1|1,048|488|76|76|
|`fleet_halcyon_beacon`|2|68|68|68|68|
|Open rig excluding pickup|18|53,506|17,406|4,990|2,156|

## Authoring

Use the Python environment described in [the fleet rebuild instructions](README.md#rebuilding-and-previewing). The generator uses custom formers, lofted airfoils, conforming stencil geometry and baked occlusion. Its default 56-sample build publishes the mesh set. To stage a replacement, append `56 preview` to the build command and pass `--preview` to the checker. Staged meshes live in `Saved/Tests/Fleet`. The preview renderer prefers these files where available.

```sh
.venv/bin/python -B Tools/Fleet/halcyon.py
.venv/bin/python -B Tools/Fleet/halcyon_check.py --duplicates
Tools/Fleet/halcyon.sh drop 1330 5
Tools/Fleet/halcyon.sh cruise 1330 5
Tools/Fleet/halcyon.sh sling 1330 5
Tools/Fleet/halcyon.sh bank 1330 5 0 4.82 .157 31.7
Tools/Fleet/halcyon.sh ground 1440 4 4
```

After the view name, the arguments are width, samples, detail preset, seconds relative to release, absolute clock and bank angle. Detail presets 0 through 3 apply the corresponding level to the entire rig. Preset 4 pairs hull LOD1 with moving parts at LOD2 to study the view near a pass. Preset 5 pairs hull LOD2 with moving parts at LOD3 for long shots. The optional Blender renderer uses a simple test sky and local fill lights. Final lighting, materials and flight path come from the game.

The checker evaluates the exported mesh format, normals, winding, duplicate triangles, assembled triangle budgets, four sweep volumes padded to 6.9 m radius over 16–71°, motion of the rear flaps, beam alignment and obstruction, beacon timing and release clearance over 273 times at each detail level. It also compares 30 projected views at each of three detail transitions in cruise and during delivery.
