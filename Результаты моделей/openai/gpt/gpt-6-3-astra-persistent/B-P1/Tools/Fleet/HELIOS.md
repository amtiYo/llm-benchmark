# HELIOS 62

HELIOS is a mobile twin-hull ocean survey and rescue ship. The gold rising sun and twin wakes mark the ship, its survey gear and its control room. The stern is a flight and launch apron. Open drive lanes cross inside the hangar, between the pressure habitat, workbench, rescue stores and suspended survey glider. The bridge holds an illuminated chart, a sweeping radar table and three helm consoles. The crane between the bows carries the SELENE 03 research submersible.

## Ship coordinates

All coordinates are local metres, with positive X toward the bow, positive Y toward starboard and Z zero at mean sea level. Use a single root transform for movement, boarding, gear, loot, lights and spray. The five large mesh sections have a common origin. The conservative animated envelope is X −52 to +53, Y ±19.20 and Z −3.30 to +27.10. The central tunnel passes a MANTA beneath the whole ship.

`Content/Forge/fleet_helios.json` contains one top-level object named `fleet_helios`.

|Field|Use|
|---|---|
|`size`, `bounds`|Full lengths and the local low and high corners.|
|`boxes`, `labels`|244 boxes in [center X, Y, Z, full X, Y, Z, yaw degrees] order, with parallel role names. A role can occur many times.|
|`access`|The port and starboard boarding paths, in that order. Each ends on the main deck.|
|`routes`|Named polylines `port`, `starboard`, `center`, `cross`, `wheelhouse`, `channel` and `ray`.|
|`loot`|18 supported pickup centers at **floor height**. The first six cover the stern, hangar, bridge and foredeck.|
|`berths`|The `kite` and `ray` records each give X, Y, floor Z and yaw in degrees.|
|`lights`, `spray`, `wake`|Nine light, four bow spray and two jet wake anchors, all plain XYZ triples.|

The boxes are upright and use local yaw. Keep the physics floor and scene root together during heave. Each step is its own horizontal contact surface. Railings, light covers, handles, side-window trim and small controls are decorative. The sculpted sides of the hull and the inclined crane arms use stepped collision volumes.

## Travel and pickups

|Route|Waypoints and clearance|
|---|---|
|Swim and board|Enter under a green BOARD marker or from the side at (−49.12, ±17.25, −.64). Go forward through 26 steps from X −46.00 to −30.40. Turn inward at (−28.45, ±17.25, 5.60) to Y ±12.75.|
|Port staircase|Follow the port aisle toward X −19.48, Y −11.12. Go forward up 24 steps from X −18.00 to −3.60, turn inward at X −2.10 and follow Y 0 through the aft bridge door.|
|Starboard staircase|Continue forward at Y +13.47 to X 24.82. Turn inward to Y +11.12. Go aft up 24 steps from X 23.20 to 8.80. Turn inward at X 7.30 and enter the side door.|
|Wheelhouse|The upper floor is at +11.36. Side door centers are (7.30, ±7.16). The aft entry is at (4.45, 0). All three doorways join a center aisle facing the helm.|
|Hangar|The clear lane from X −18.60 to +36.53 is 6.60 m wide and 3.66 m high above the apron. The crossing runs along Y at X 2.60.|
|KITE|Park at (−31, −5.25, 5.60), yaw 180°. The clear vertical takeoff rectangle has half-length 4.28 and half-width 5.06.|
|RAY or JACKAL|Park at (−31, +7.82, 5.60), yaw 180°. Launch straight aft through a 4.42 m lane. The stern edge is at X −48.|
|MANTA|The centerline Y 0 has a verified 4.70 m wide channel from X −60 to +65, water depth 1.25 m and clear height 3.40 m. Amber lamps give way to cyan toward the bow.|

Every flight rises .24 m per .60 m of run. The two boarding stairs are 2.74 m wide and the two upper stairs are 2.40 m wide. The route checks include 1.72 m wide paths in both directions. The main and upper decks have approximately 2,277 and 424 square metres of connected walkable floor with a KITE and RAY parked.

## Rendering

Use `Source/Riptide/HeliosPoses.h`. Give the rig elapsed seconds and squared camera distance in square metres. This follows the Fleet transform convention used in Flight.cpp and Skyline.cpp.

```cpp
Tide::HeliosPoses::Draw(Time, RangeSq, [&](const TCHAR* Name, const FTransform& Local)
{
    Show(Name, Local * Ship);
});
```

|Mesh|Role|
|---|---|
|`fleet_helios`|Hull, forecastles, main deck, underpass, twin waterjets and deck fittings.|
|`fleet_helios_aft`|Landing disc, launch apron, stern stores, boarding stairs and landing lights.|
|`fleet_helios_bay`|Drive-through shelter, two davit boats, survey lab, rescue equipment and upper stairs.|
|`fleet_helios_bow`|Foredeck, winches, survey crane, hoist and SELENE 03.|
|`fleet_helios_bridge`|Wheelhouse, consoles, intake towers, antenna crown, radomes and beacon mounts.|
|`fleet_helios_radar`|Counter-rotating bars on the bridge mast and aft intake arch. The aft unit has .747 scale.|
|`fleet_helios_guide`|Five paired amber thresholds chasing forward from the stern.|
|`fleet_helios_flash`|Three red navigation beacons, with the after beacon half a cycle out of phase.|
|`fleet_helios_echo`|Phosphor return on the sonar table at (9.36, −3.71, 12.433).|

The rig emits up to sixteen instances across nine mesh names. The chart sweep retracts over 80–100 m, landing guidance over 260–330 m, mast lights over 625–750 m and radar assemblies over 750–920 m. Each of the five fixed sections and the common radar has four independent levels of detail. The three luminous inserts have one level with distance culling.

|Uniform level|Motion sample distance|Triangles|
|---|---:|---:|
|0|0 m|139,672|
|1|151 m|35,977|
|2|341 m|11,359|
|3|672 m|3,280|

These costs include all repeated moving parts at the stated distance. Unreal selects detail per mesh. A 90° 16∶10 projection estimate before occlusion gives approximately 55,400 triangles at 300 m, 17,500 at 600 m and 14,200 at 1,000 m. Camera angle and engine scalability can change these values.

## Local effects

Use the first six light anchors in the hangar with warm-white spill and the last three in the wheelhouse with a cooler tint. The lamp cages and nearby surfaces include baked color. Local lights can be short range and unshadowed.

* The main scanner pivot is (10.91, 0, 23.88). The aft pivot is (−5.85, 0, 17.56).
* The mast flashes sit at (10.23, ±3.56, 26.48) and (−6.83, 6.05, 16.89).
* The bow spray anchors are (50.17, ±12.62, .17) and (41.35, ±14.82, .13).
* The wake anchors are (−48.79, ±12.64, .087) just behind the two jet rims.

## Rebuild and verification

Run these commands from the game directory. All source geometry is authored here. Blender supplies an offline BVH for contact shading, validation and inspection renders. The production files require no modelling software at runtime.

```sh
Tools/Fleet/helios.sh forge 64
.venv/bin/python -B Tools/Fleet/helios_check.py --preview --duplicates
Tools/Fleet/helios.sh contacts --preview
Tools/Fleet/helios.sh air 1280 5 0 loaded
Tools/Fleet/helios.sh flight 1280 5 0 loaded
Tools/Fleet/helios.sh bridge 1280 5
Tools/Fleet/helios.sh tunnel 1280 5
.venv/bin/python -B Tools/Fleet/helios_check.py --preview --duplicates --publish
```

The check compares 3,024 C++ poses with the inspected local matrices at 252 combinations of time and distance. It exercises the manifest across 21,330 route samples and tests 10,948 distinct clearance witnesses plus 326 floor contacts against each rendered level. It also checks the parked vehicles, stern drop, tunnel, radar sweeps, light cages and 22 projected silhouettes at each transition. The final BVH audit joins touching triangles and closely offset paint or trim, then checks that the fixed assembly has a single connected group at each level.

The staging directory is `Saved/Tests/Fleet`. The checked publication command writes 27 RIP1 files and one JSON manifest. To verify the shipped assets directly, run `.venv/bin/python -B Tools/Fleet/helios_check.py --duplicates` and `Tools/Fleet/helios.sh contacts`.
