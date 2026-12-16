# Riptide suits

See [first-person instruments and suit checks](First.md) for the live displays, timed device responses, contact cues and camera tests.
The [ledge and vault guide](Ledge.md) covers the shared contact frame, camera, hand and boot timing, and how to preview traversal.

Include "SuitPoses.h" and use SuitPoses::FirstPerson and SuitPoses::Competitor every rendered frame. Each calls the supplied callback with (const TCHAR* meshName, const FTransform& localMeters). Compose the local transform with the parent pose in meters before converting the resulting translation to centimeters. The callbacks may change count when pose, gear or distance changes. FirstPerson returns the flash origin in camera space in meters. Third-person orientation uses a yaw-only parent transform placed at the feet. Standing height is approximately 1.80 m, with slight variation in the helmet crown. The game places the eyes at 1.67 m.

All states are normalized 0..1 unless specified otherwise. Time is simulation time in seconds. Gear is -1 unarmed, 0 SURGE, 1 BREAKER, 2 PRISM, 3 VORTEX or 4 LOOP. Movement is speed fraction, Run is sprint blend, Aim is zoom blend, Kick should peak at discharge then decay over ~0.18 s. Recharge is complete-cycle fraction, 0 when idle. Swap is how far the held equipment is lowered. SwayYaw and SwayPitch are lag offsets in degrees, Fov horizontal degrees, Aspect viewport W/H, Charge remaining fraction of cell. Air is 1 in freefall and parachuting, Canopy additionally 1 under chute. For competitors set Stride to phase in radians, AimPitch in degrees, Distance in meters, Variant to a stable integer competitor ID, Eliminated optionally from 0 to 1 after leaving play.

SuitPoses::GearMesh(Gear) returns a single world mesh suitable for loot at rest. Axis +X forward, origin at the rear hand and centerline for gear 0–3. Allow 0.18 m below that origin. LOOP is centered on the orrery and needs 0.20 m below the origin. FP meshes and competitor parts are selected automatically through callbacks.

## LOOP

Set `Gear=4` in the same `FView` and `FRunner` calls. The camera rig has a right palm cuff, two hinged crescent arms, two independently animated rings and three instances of the same luminous petal. The screen and its charge bars change together in a single mesh. Keep repeated part names when collecting instances.

| Input | Presentation |
| --- | --- |
| `Charge` | Remaining units divided by 9. Two or fewer changes the readout to pink. At zero the disc disappears. |
| `RechargeTarget` | Total units after the transfer divided by 9. The left palm receives the disc and the display fills between recharge phases 0.323 and 0.679. Update `Charge` before clearing `Recharge`. |
| `Aim` | Use the standard 27° field of view reduction. The rings align and the three petals spread to clear the center. |
| `ReturnAge` | Seconds since the latest return, default −1. A catch lasts 0.24 s. The caller owns any change in charge. |
| `Inspect` | Use the usual 2.45 s duration. A fingertip taps the screen near phase 0.25, turns the bead from 0.43 to 0.565 and releases both rims. `InspectWeight` handles interrupted inspections. |

`suit_loop_world` serves both the world pickup and the competitor wrist. `suit_loop_disc_world` is centered on the moving disc with +X along travel, local XY in its plane and +Z for spin. The outer radius is 0.219 m and half thickness is 0.0235 m. Both world meshes include two lower levels of detail.

### Regeneration and checks

Run commands from the game folder. The first stages all 25 parts in `Saved/Tests/Suits/check/Loop`. The second regenerates the group in `Content/Forge` with baked ambient occlusion.

```sh
.venv/bin/python -B Tools/Suits/loop.py --samples 72
.venv/bin/python -B Tools/Suits/build.py loop_device --samples 72
```

The geometry verifier checks file contents, normals, mesh references, decreasing LOD counts, disc dimensions and pickup heights. The standalone C++ test exercises the published header with reference transform math. It checks display values, upgrades, wrist contacts, the palm transfer, hinged pivots, screen bounds, clipping and aim clearance at 16∶10, 16∶9, 21∶9 and 2.4∶1.

```sh
.venv/bin/python -B Tools/Suits/verify.py
bash Tools/Suits/test_loop.sh
```

## First-person gestures

These optional `SuitPoses::FView` fields affect presentation only. The original `FirstPerson` callback, local outlet and mesh names remain unchanged. Durations use game time. Leave the phase fields at zero between gestures.

| Fields | Input | Motion |
| --- | --- | --- |
| `Interact` | 0 to 1 in 0.54 s | Trigger on a successful cache open or pickup. The left hand touches the target at phase 0.40 and then recoils. |
| `ReachYaw`, `ReachPitch` | Signed angles to the target in camera space, in degrees | Aim the fingertips at a projected point. Values clamp to a comfortable reach. |
| `ReachDistance` | Target distance in metres, or 0 | Controls extension. A distant item stays at its real location while the foreground hand follows its direction. |
| `Slide` | Time remaining, 0.78 to 0 s | Drop into the sprint slide, brace the left hand and tuck the right arm. |
| `ViewPitch` | Signed camera pitch in degrees | Adjust the slide brace and ladder alignment when looking down. |
| `Climb` | Current ladder traversal, 0 to 1 in 0.98 s | Alternate three rung holds and transfer to the two rails. Set to 0 when free of the ladder. |
| `LadderYaw` | Yaw from the camera to the ladder face in degrees | Positive points toward camera right. |
| `LadderTop` | Deck Z minus eye Z in metres | Keeps moving contacts fixed to the pier. The default −100 selects a nominal climb trajectory. |
| `LadderForward`, `LadderSide` | Camera-to-rung-plane offset along the ladder's forward and right axes, in metres | Add 0.562 m to the forward distance from the eye to the ladder's water point. Side distance defaults to 0. |
| `Inspect` | 0 to 1 in 2.45 s | Raise and roll the held instrument, cycle its visible components and return. |
| `InspectWeight` | Blend, default 1 | On interruption ease to 0 over about 0.14 s, then reset the phase. |

The ladder pass uses the current pier's 0.32 m rung spacing, 0.698 m width and foreground eye scale of 0.352. Its transform compensates for that eye scale so the hand grips are at world depth. Reach and inspection use the usual foreground scale. Inspection preserves the charge indication. Aiming, patching, charging, pulse gestures and airborne poses take priority.

## Crew choreography

These controls extend `SuitPoses::FRunner`. `Competitor`, `RunnerOutlet` and `RunnerLine` keep their previous signatures. Leave `Cabin` at zero outside the opening sequence. Keep `Variant` stable per pilot to preserve suit markings and the timing of individual checks.

| Phase | Caller inputs | Presentation |
| --- | --- | --- |
| Waiting | `Cabin=1`, `Gear=-1`, `Seat=1`, `Movement=0`, `RampSide=-S` | Breathing, glances across the bay and toward the ramp. Each pilot checks a wrist screen, harness, visor or headset. |
| Rising | Reduce `Seat` linearly from 1 to 0 in 0.75 s | The pilot braces on the knees, gathers the feet, rises and releases the hands. Add `SeatTravel(Seat)` metres along the original seat forward axis. Keep the yaw fixed until upright. |
| Aisle | `Seat=0`, `Movement` from speed divided by 4.7 m/s, `Stride` from path distance times 3.48 radians/m | Start from the end of the seat travel and turn toward the ramp. A `Crouch` between 0.25 and 0.65 lowers the hips and leans the torso forward. |
| Exit | `Cabin=1`, `Seat=0`, `Air=1`, `Movement=1`, `ExitAge` in seconds from the drop | Follow the normal flight root. Advance `Stride` by about 17.4 radians/s. The feet follow the slope during the last strides. The pilot compresses, pushes off, spreads both arms and settles into standard freefall by 0.62 s. Clear `Cabin` and restore `ExitAge=-1`. |

For the current cabin, use slot pairs `(S, index)` of `(-1,0)`, `(1,0)`, `(1,1)`, `(-1,2)`, `(1,3)` and `(-1,3)`. The other two cushions are folded up. Seat origins are `(-1.932 + .717*index, S*1.864, .01)` in metres with yaw `-S*90` degrees. `SeatTravel` is 0.408 m at the end of the stand. Plan for 0.42 m to each side of a runner, and for arm span increasing to 1.74 m outside the aircraft. Keep the centre of the first-person view clear at its local position of approximately `(-1.05, 0, 1.63)`.

The exit pose follows the current 0.34 s flight trajectory, including the apron from X −2.39 m to −5.60 m and its 1.69 m drop. The model faces aft until the lip and can rotate into the real dive heading during the remaining transition. Canopy control takes priority. No crew meshes are added.

## Ground movement

| Field | Value |
| --- | --- |
| `Speed` | Horizontal speed in m/s. A nonnegative value activates travel-aware movement. The default −1 retains the original stride. |
| `Stride` | Phase in radians. Integrate with each horizontal displacement using the formula below. |
| `TravelYaw` | Movement bearing relative to facing, in degrees. Positive means right. |
| `Rise` | Signed vertical velocity in m/s. The knees fold near the apex and open for landing. |
| `Ready` | Smoothed pose weight. Zero carries the device, one raises it. |
| `Slide` | Seconds remaining from 0.78 to 0. The left arm braces while the leading boot comes forward. |
| `Flinch` | Seconds since the latest hit. A short torso impulse leads the head and resolves by 0.315 s. Default −1. |
| `AirTime` | Seconds in an ordinary jump or fall. Clear on contact. Leave the existing `Air` field for the flight sequence. |
| `Land` | Seconds since contacting the ground. The pilot absorbs the impact and rebounds over 0.49 s. Default −1. |
| `LandForce` | Weight from 0 to 1. For a fall use the clamped impact speed divided by 14 m/s. Default 1. |

Ground gestures yield to seating, freefall, parachuting, swimming and the existing elimination animation. Use the same state and height callback on the player shadow. The optional ground callback receives one point in metres relative to the pilot’s yaw-only feet transform and returns a signed support height above that origin. The solver samples up to six points through 25 m, two points up to 76 m and none farther away. On moving platforms use the deck as zero.

```cpp
SuitStride += Walked * UE_DOUBLE_PI / FMath::Clamp(.50 + .196 * Speed, .53, 1.81);
Body.Stride = SuitStride;
auto Ground = [&](const FVector& Point)
{
    return Floor(Feet.TransformPosition(Point), Feet.GetTranslation().Z + .43, .036)
         - Feet.GetTranslation().Z;
};
SuitPoses::Competitor(Body, Ground, Emit);
```

`RunnerOutlet(Body, Ground)` follows the same adjustment over uneven ground. Both calls also have flat-ground overloads. The 105–180 m moving silhouette uses three transforms and a common stride. Beyond 180 m the silhouette takes one instance. See [field uniforms](Field.md) for the full distance policy and validation.

## Instrumented vehicles

For JACKAL, MANTA and KITE, include `SuitCockpit.h` and pass the same `Tide::InstrumentPoses::FState` to `Tide::InstrumentPoses::Draw(State, Emit)` and `SuitPoses::Cockpit(State, Emit)`. Both return vehicle-local poses in metres. Steering and thrust range from −1 to 1. Speed and climb use m/s, pitch and roll use degrees. The cockpit pose follows both grips and pedals, bringing the inside knee inward to leave room for the wrist at full lock. The older three-argument cockpit overload is retained for compatibility. DART uses `SuitRider.h` and RAY uses [`SuitRay.h`](Ray.md).
