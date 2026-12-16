# JACKAL, MANTA and KITE

The three enclosed cockpits have working controls, luminous readouts, analogue gauges and reflections confined to the edges of the glass. Their exterior models carry separate moving control surfaces. [README.md](README.md) lists wheel, lift rotor, light and wake locations. [RAY.md](RAY.md) covers the open hovercraft.

## Integration

`Source/Riptide/InstrumentPoses.h` provides the stateless vehicle rig. `Source/Riptide/SuitCockpit.h` attaches the moving driver to it. All poses use vehicle-local metres, +X forward, +Y right and +Z up. Supply the same body transform to both. The following excerpt assumes the original three vehicles have already been selected in `Tide`.

```cpp
InstrumentPoses::FState State;
State.Kind = int32(Unit.Kind);
State.Steer = Unit.Steer;
State.Speed = Unit.Speed;
State.Pitch = Unit.Pitch;
State.Climb = Unit.Vel.Z;
auto Emit = [&](const TCHAR* Name, const FTransform& Local)
{
    Show(Name, Local * Body);
};
if (Cockpit)
{
    State.Thrust = Unit.Thrust;
    State.Charge = Unit.Boost;
    State.Hull = Unit.Hull / MaxHull(Unit.Kind);
    State.Roll = Unit.Roll;
    State.Heading = Unit.Yaw;
    State.Altitude = Unit.P.Z;
    State.Boosting = Unit.Boosting;
    InstrumentPoses::Draw(State, Emit);
    SuitPoses::Cockpit(State, Emit);
}
else
{
    InstrumentPoses::Trim(State, Emit, FVector::DistSquared(Unit.P, Look.P));
}
```

* `Draw` emits the pilot cabin, the additive edge reflections, the steering assembly, all hands-on controls and every moving instrument. Use the existing exterior body in third person. The caller supplies wheels and lift rotors in both views.
* `Trim` adds two exterior mesh types per class. Call it for intact parked and occupied vehicles. Pass the camera distance squared in m². It retains full travel to 86 m, smoothly retracts the profiles against the body and stops emitting at 110 m. Omit the range for a full-detail rig inspection.
* `Eye(Kind)` gives the local reference eye point. `Grip(Right, State)` and `Pedal(Right, State)` give the palm centre and sole contact transforms. The driver rig follows the moving steering or flight controls and adjusts the knees under the lower wrist.
* Retain existing handling, wake, exhaust, boarding, impact and wreck logic. No animated part changes the handling bounds.

|State|Input|Use|
|---|---|---|
|`Kind`|0 JACKAL, 1 MANTA, 2 KITE|Chooses the control layout|
|`Steer`|−1 left to +1 right|Steering, bank command, fan load balance, exterior trim|
|`Thrust`|−1 reverse to +1 forward|KITE collective and twin MANTA levers|
|`Speed`|Signed m/s|km/h, speed dials, aerofoil lift, tab load, signed thrust vector|
|`Hull`, `Charge`|Fractions 0 to 1|Side percentages, progress bars and charge gauge|
|`Boosting`|Boolean|Right annunciator|
|`Pitch`, `Roll`|Degrees|Flight controls, mechanical horizon, bank bug, exterior trim|
|`Heading`|Degrees clockwise from +X|Compass drums, with north under the index at 0°|
|`Altitude`|Metres above sea level|KITE MSL reading|
|`Climb`|World vertical velocity in m/s|KITE climb tape, fan dials and deflector balance|

## Driver view

The left cyan screen shows remaining hull and the right amber screen shows available boost. A small amber lamp appears at 25% hull or below. The amber boost annunciator follows the active boost state. Each numerical group uses three seven-segment positions and suppresses leading zeroes. Unused segments move behind the dark fascia to preserve instance counts and order through value changes. The luminous geometry uses the four-triangle `fleet_ray_cell` and `fleet_panel_amber` meshes.

JACKAL and MANTA have a central speed card in km/h and a live steering index. Their left and right analogue gauges show speed and boost. MANTA has a mechanical compass to starboard and moving port and starboard trim levers. KITE carries a second compass and a mechanical attitude indicator between the speed and altitude readouts. Its painted sphere follows pitch and counter-rolls against the aircraft index. A separate pointer follows the bank scale. The climb tape saturates at ±18 m/s. The two fan-load needles respond independently to speed, climb and steering.

|Vehicle|Eye XYZ|Reference horizontal FOV|Clear down angle within ±9° yaw|
|---|---|---:|---:|
|JACKAL|(−0.165, 0, 1.603)|94°|13.25°|
|MANTA|(−0.864, 0, 1.751)|99°|13.75°|
|KITE|(2.234, 0, 2.021)|101°|25.5°|

The measured clear angles use quarter-degree pitch samples and one-degree yaw steps. All numerical centres remain on screen at −8° and −13° in 16∶9 and 16∶10 landscape with the reference lenses. Looking down, steering and zooming can change framing.

|Moving part|Mount in the vehicle frame|Travel|
|---|---|---|
|JACKAL yoke|(0.334, 0, 1.169)|±35° roll|
|MANTA helm|(−0.326, 0, 1.266)|±60° roll|
|MANTA levers|(−0.311, ±0.590, 1.213)|7.5° neutral pitch, up to 12° from thrust and 2.5° differential|
|KITE left stick|(2.672, −0.387, 1.267)|±5° pitch from thrust, ±1.5° roll|
|KITE right stick|(2.672, 0.387, 1.267)|±4.5° pitch, ±6° roll|
|Pedals|Eye plus (0.525, ±0.174, −1.112)|18° pitch and ±5° yaw|

|Assembly|Triangles|Unique mesh names|Instances|
|---|---:|---:|---:|
|JACKAL cockpit|28,364|6|73|
|MANTA cockpit|34,364|8|76|
|KITE cockpit|43,429|10|98|

Counts include the complete cabin and moving display geometry before wheels, rotors or the seated driver. The five updated pilot meshes and seven new instrument meshes occupy 10,115,292 bytes across 12 RIP1 files. Geometry counts describe submitted assets. Frame time depends on the renderer and the rest of the scene.


## Exterior control surfaces

JACKAL’s two curved arms lift the carbon foil as speed rises from 3.8 to 34.2 m/s. The lower bearing sits at (−2.064, 0, 1.381). The upper spindle follows local X 0.239 m along the link as the arms pitch from 24° to 80°. The foil angle also responds to steering and a downward body pitch. The pressure slots, end plates and short tail lamp follow the foil.

MANTA’s stainless hinges meet the stern at (−3.148, ±1.186, 0.232). Its paired trim tabs enter the water under load. The two sides deflect independently through a total range of −1° to 34° according to speed, body pitch and helm.

KITE’s eight bearing mounts fit the lower lip of the lift rings. Four vanes pivot about Y at (±0.756, ±3.05, 1.310). Signed speed reverses the thrust direction, steering splits the two rings, and pitch and vertical speed balance the forward and aft deflectors.

|Exterior stems|Instances|Full|LOD 1|LOD 2|
|---|---:|---:|---:|---:|
|`fleet_trim_link`, `fleet_trim_wing`|2|2,133|226|66|
|`fleet_trim_hinge`, `fleet_trim_tab`|3|2,400|392|124|
|`fleet_trim_duct`, `fleet_trim_vane`|5|2,864|408|200|

The 18 exterior files add 595,312 bytes. These surfaces stay within the bounds of the intact vehicles throughout the working range. The closest sampled vertical separation is 320.7 mm above JACKAL’s tire envelope and 129.0 mm below KITE’s rotor envelope. A 900p silhouette test at 110 m measured 0.03% mean change for KITE after retraction. The test uses orthographic projections of the published triangles, with 22 angles and two operating states.

## Offline authoring and checks

All models are original geometry. `instrument_art.py` builds gauges, compass drums, globe, controls, displays, wiring and footwells alongside `jackal.py`, `manta.py` and `kite.py`. `trim.py` builds the exterior parts. The two shell wrappers use the local Blender executable to bake contact occlusion and stage meshes in `Saved/Tests/Fleet`. Set `FLEET_THREADS` to adjust the preview thread count. Each wrapper defaults to one CPU thread.

To validate the published assets from the project root, run the following.

```sh
.venv/bin/python -B Tools/Fleet/instrument_check.py --duplicates
Tools/Fleet/instruments.sh clearance
.venv/bin/python -B Tools/Fleet/trim_check.py --duplicates
Tools/Fleet/trim.sh clearance
```

The Python checks read the game files, inspect dimensions, winding, normals, materials and duplicate faces, then compile the C++ rig against the offline math harness in `Tools/Suits/tests`. The current run compares 12,576 cockpit matrices and 810 exterior matrices. A separate world-space check compares the KITE globe and bank pointer with the horizon at 325 flight attitudes. The Blender clearance pass tests the moving controls and glove geometry against 429 representative poses, including the complete steering sweep, and checks visibility of the numerical segments. The exterior pass combines all three trim detail levels with all four body detail levels across 2,820 motion and mounting cases.

Use these commands to regenerate a staged set and compare it with the game files.

```sh
Tools/Fleet/instruments.sh forge 72
.venv/bin/python -B Tools/Fleet/instrument_check.py --preview --duplicates
Tools/Fleet/instruments.sh clearance --preview
Tools/Fleet/trim.sh forge 72
.venv/bin/python -B Tools/Fleet/trim_check.py --preview --duplicates
Tools/Fleet/trim.sh clearance --preview
```

To publish after checking the previews, add `--publish` to the corresponding Python check with `--preview --duplicates`. It includes the Blender clearance pass, checks each destination against the verified files or five known previous cockpit hashes, and publishes only the selected set. The originals of existing external chassis, wheels, lift fans and additive effects remain unchanged.

```sh
Tools/Fleet/instruments.sh rover rise 1100 4
Tools/Fleet/instruments.sh boat seat 1100 4
Tools/Fleet/instruments.sh vtol bank 1100 4
Tools/Fleet/trim.sh rover rear 1100 4
Tools/Fleet/trim.sh boat idle 1100 4
Tools/Fleet/trim.sh vtol below 1100 4
```

The `rise` and `seat` views look down 8° and 13°. Other cockpit views include `turn`, `bank`, `low`, `lap`, `gauges`, `detail`, `mac` and `dusk`. The offline studio uses the original gloves and simple forearm placement. The in-game driver uses the full articulated rig. Exterior views include `idle`, `rear`, `below`, `chase`, `dusk`, `lod1` and `lod2`. Studio renders use plain water and ground to isolate the vehicle profiles.
