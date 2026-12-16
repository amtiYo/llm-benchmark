# RAY 08 rescue hovercraft

RAY 08 carries one driver. The bow carries a tow eye, running lamps and an emergency pack. The side decks hold a life ring, coiled line and accessible service hatches. A 56-section charcoal skirt sits below the enamel rail. Seven swept blades turn inside each red shroud behind a stainless guard. The outer vertical vanes steer and an inner pair pivots together at launch and touchdown.

All dimensions are in metres with +X forward, +Y right and +Z up. The neutral assembly spans (−2.624, −1.608, 0) to (2.611, 1.608, 2.462). The ground or water contact plane is Z = 0. Keep the vehicle body origin on this plane and move the whole frame for jumps.

## Assembly

`Source/Riptide/RayPoses.h` owns the stateless rig. Compose every emitted local pose with the raised mount. The driver, view point and lamps ride on that same frame. An example in the `Tide` namespace follows.

```cpp
RayPoses::FState State;
State.Steer = Unit.Steer;
State.Thrust = Unit.Thrust;
State.Spin = Unit.Spin;
State.Lift = Unit.Bound;
State.Speed = Unit.Speed;
State.Charge = Unit.Boost;
State.Cockpit = FirstPerson;
State.Boosting = Unit.Boosting;
const FTransform Craft = RayPoses::Mount(State, Body);
RayPoses::Draw(State, [&](const TCHAR* Name, const FTransform& Local)
{
    Show(Name, Local * Craft);
});
const FVector Eye = Craft.TransformPosition(RayPoses::Eye());
```

* `Steer` runs from −1 left to +1 right. `Thrust` runs from −1 reverse to +1 forward. Both feed the differential levers, power bars and control surfaces.
* `Spin` is the accumulated phase in degrees. The fans counter-rotate with a 16° offset on the left. When boosting, the cyan annuli turn at quarter speed. Their 12, 8 and 4 repeated segments preserve alignment across a 360° fan reset at every detail level.
* `Lift` runs from −1 on a hard landing through 0 at rest to +1 on hop release. It moves the mount by ±76 mm. The skirt stays on the contact plane and scales vertically around the rail at 0.55 m. The paired horizontal flaps pitch by 26° times lift plus 4° times thrust. The two vertical vanes yaw by −31° times steer.
* `Speed` in m/s drives a three-digit km/h readout and the pressure dial. `Charge` from 0 to 1 drives the right dial. `Boosting` adds the fan rings and lights the central status cell.
* `Cockpit` adds the detailed console to the exterior. It emits two instances of `fleet_needle` and 25 instances of the same four-triangle `fleet_ray_cell`. Unlit segments retract behind the screen so the instance count remains constant.

## Driver and effects

|Mount-local anchor|Position or transform|Use|
|---|---|---|
|`Eye()`|(−0.117, 0, 1.696)|98° reference horizontal FOV at −7° pitch. The hands preview looks down 9°.|
|`Hip()`|(−0.183, 0, 1.012)|Seated hip centre, +3° pitch|
|`Pedal(Right)`|(0.496, ±0.209, 0.583)|Sole contact, +11° pitch, ±4° yaw|
|`Grip(Right, State)`|Moving frame returned by the rig|Palm centre on each control|
|Lever pivot|(0.385, ±0.312, 1.040)|8° outward roll, differential pitch up to 20°|
|Fan hub|(−1.809, ±0.804, 1.595)|Spin about the local X axis|
|Boost annulus|(−2.136, ±0.804, 1.595)|Cyan spill, wind or trailing mist along −X|
|Stern lamps|(−2.365, ±0.669, 0.732)|Red|
|Bow projectors|(2.264, ±0.993, 0.839)|Cold white, outboard yaw ±27.5°|
|Running lights|(2.294, ±0.817, 0.849)|Warm white|
|Rescue beacon|(−1.192, 0, 2.040)|Amber|

For a drive glove, let `Side` equal +1 on the right and −1 on the left. Use `FTransform(FVector(-.080, .061 * Side, 0.)) * RayPoses::Grip(Right, State) * Craft`. The offline hands preview uses the existing drive gloves and simple forearm placement. The in-game driver can use the hip, pedal and grip transforms for full articulation.

Use the ground frame for low spray. Useful local points are (−2.43, ±0.72, 0.06) for the stern and (2.27, ±1.17, 0.06) for the bow. Project onto the current water surface when the craft rolls. A broad wash can trail the body at X = −2.8.

## Grounded wreck

`Content/Forge/fleet_ray.json` has the single key `fleet_ray_scar`. It follows the format in [SCARS.md](SCARS.md). Preserve the intact body's horizontal origin and heading. The wreck already includes the collapsed skirt, listing fan mounts, torn paint, bent vanes and split deck. Every level rests at Z = 0 on level ground. The closest bounds measure 5.348 × 3.498 × 1.577 m.

* Each of the eight rows in `boxes` contains centre XYZ, full lengths XYZ and yaw in degrees. Apply the wreck's heading and centre to each local box.
* `heat` at (−1.524, 0.677, 0.847) is on the burned right shroud.
* For a floating wreck, lower the origin by the 0.396 m `waterline` before any additional sinking. The low skirt and part of the damaged deck go under while the fan frames stay visible.
* Fragment origins are release positions on the intact craft. Their meshes pivot about surface-area centroids. `radius` bounds all rotations and levels. `rest` is the ground offset of the unrotated highest-detail fragment.

|Fragment|Release position|Radius|Rest|
|---|---|---:|---:|
|`fleet_ray_impeller`|(−1.77211, 0.82349, 1.53805)|0.63549|0.53521|
|`fleet_ray_fin`|(−2.42707, 0.84737, 1.74549)|0.57757|0.53506|

## Geometry cost

The 43 new RIP1 meshes total 7,875,828 bytes. Exterior totals at neutral are 37,531 / 6,752 / 2,574 / 946 triangles. The full-detail first-person console and moving instruments add 8,599 triangles. With both boost rings active, the complete first-person assembly reaches 46,418 triangles before the driver. These figures measure geometry. Runtime frame timing depends on the scene, hardware and renderer.

|Mesh stem|Copies|Near|LOD 1|LOD 2|LOD 3|
|---|---:|---:|---:|---:|---:|
|`fleet_ray`|1|26,623|4,302|1,712|674|
|`fleet_ray_skirt`|1|5,624|1,374|324|112|
|`fleet_ray_fan_l`, `fleet_ray_fan_r`|1 each|990|250|154|44|
|`fleet_ray_rudder`|2|324|148|24|12|
|`fleet_ray_lift`|1|504|104|96|24|
|`fleet_ray_lever`|2|1,076|88|43|12|
|`fleet_ray_gain`|2 during boost|144|48|24|reuse|
|`fleet_ray_cabin`|1 inside|8,439| | | |
|`fleet_ray_cell`|25 inside|4| | | |
|`fleet_needle` shared|2 inside|30| | | |
|`fleet_ray_scar`|1 destroyed|18,284|2,638|1,364|550|
|`fleet_ray_impeller`|1 detached|1,194|374|210|reuse|
|`fleet_ray_fin`|1 detached|444|228|108|reuse|

## Rebuild and verification

Run from the project root. Blender 5.2 supplies the offline geometry and ray probes. The project Python environment supplies NumPy. The pose parity check uses Clang and the project test types in `Tools/Suits/tests/PoseMath.hpp`. The game loads the published data without these tools.

```sh
Tools/Fleet/ray.sh forge 72 all
Tools/Fleet/ray.sh clearance --preview
.venv/bin/python -B Tools/Fleet/ray_check.py --preview --duplicates
.venv/bin/python -B Tools/Fleet/ray_check.py --preview --duplicates --publish
```

The forge command stages the meshes and manifest under `Saved/Tests/Fleet/`. It samples 72 directions for contact shading, with a shorter weighting near crevices. The two emissive inserts skip occlusion. Publication checks every expected file and refuses to replace a different asset. To test the published files directly, omit `--preview` and `--publish`.

```sh
Tools/Fleet/ray.sh bow 1400 6
Tools/Fleet/ray.sh hands 1400 6
Tools/Fleet/ray.sh turn 1280 5
Tools/Fleet/ray.sh aerial 930 3 2
Tools/Fleet/ray.sh scar 1280 5
Tools/Fleet/ray.sh flood 1280 5
```

The viewer accepts a shot, width, samples and optional detail level, steering and throttle values. It reads staged files first. The images use Blender lighting and a local material preview. They show model scale, pose and visibility independently of the in-game lighting and effects.

The release checks compare 2,232 C++ and Python matrices across 72 states, run a full-radius fan test at every detail level, sample both glove and stick sweeps at 81 positions each, test the vanes and trace driver sightlines. Both impellers retain at least 9 mm of radial clearance. The downward view stays clear for at least 13° in the tested forward cone. The 22-view silhouette test measures a maximum 4.27% change in projected area between adjacent levels of the assembled craft and 6.74% for the wreck. All dry collision tops are reachable on a 39 mm grid with a 0.39 m step. These checks cover model geometry and rig placement. They do not simulate vehicle physics.
