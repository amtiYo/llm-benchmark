# Breakwater infantry

The soldier is an original 15-piece rig. The helmet, face covering, comms headset, carrier, webbing, boots, gloves, uniforms and ram-air wing are built in centimeters by the scripts in this directory. Three procedural cloth atlases use one layout for olive, sand and slate equipment. Mesh detail and vertex occlusion are baked offline. Runtime use needs the imported meshes, atlases and pose code.

## Posing

Include `ManPose.inl` after Unreal's core headers. All output is relative to the character's horizontal heading and floor position. In Swim mode use the water surface for root Z. The local X axis is forward. `ManStyle(state)` chooses a standard assault vest and helmet, a scout hat and compact hydration carrier, or a manpack radio with raised optical devices. It also picks the appropriate glove shape. `ManMesh(i, low, style)` yields the near or reduced mesh name for each segment. Use the same seed across poses.

* `ManPose(state)` places all 15 parts. Its `Rifle` transform matches the standalone `Arm*Low` model when armed on the ground, with `Weapon` matching the eight ArmSpec indices. `Eye` and `Muzzle` give the associated marker positions. `Head`, `Chest` and `Hips` give local centers for collision tests.
* `Time` is in seconds. Use a constant passenger index for `Seed`. Seated soldiers fit benches 44 cm high, with floor origin centered below their hips. Set `Armed=false` for seated passengers, crew and unarmed runners. Animate `Rise` from zero to one during the transition from Seated to Ground. `Signal` raises the crew's arms as the light goes green.
* Integrate `Phase` in radians. A step pair spans about 150 cm when walking and 222 cm at a run. Local velocity is in cm/s. Aim varies from low ready to shouldered. Pitch is positive up. Reload, Vault and Death are progress values. Fire is a decaying recoil impulse. Lean uses a signed fraction. Hit decays over 0.38 seconds and HitYaw points back toward the source, in local degrees.
* Airborne modes hide the rifle. Increase Push from zero to one while leaving the ramp, then Exit over the first 0.84 seconds of Freefall. Forward from 0 to 2400 controls dive angle. During Canopy, increase Deploy over 0.68 seconds and pair `ManChute` or `ManChuteLow` with the returned `Chute` transform including nonuniform scale.
* In Ladder mode, `Climb` is height above the bottom in cm. `Reach` is distance to the rung plane. `Rung` is vertical spacing. `ClimbTop` is the ladder's total rise. Above the highest rung the hands shift to the side rails. `Dismount` takes the climber back onto the deck over the course of the step.
* Downed places one hand and both knees on the ground. Fallen uses six seeded tumble families with a released weapon, damped impact, and still final pose. It assumes a local flat ground plane. Articulated parts are rigid, so intersections can occur on steep slopes and at extreme angles. Backpack and helmet compression on landing are approximated with some overlap at the ground.
* `ManFarKey(state)` selects one of 61 single-mesh snapshots for actors beyond the articulated range. `ManFarMesh(key)` supplies the name and `ManFarTargets(key)` supplies the same three collision centers. The distant meshes use a simplified helmet and weapon. The shotgun and bolt rifle each get seventeen distinct snapshots covering ready, crouched, aimed movement and running. Aimed movement and running have four phases, crouched movement, swimming and ladder use have two each. Air modes cover jump, freefall, dive, opening and gliding.

## Ground contact and night optics

`ManPose.inl` includes the shared grounded action solver in `ManGround.inl`. Keep the same state for the third-person model, full silhouette shadow and visible lower body. The latter uses ManPelvis, both thighs, calves and boots. When the optical origin stays inside the standing movement capsule, place the rig slightly behind it as the camera looks downward. Fade that setback out with `1 - Prone`.

* `Prone` is an eased blend from the current standing or crouched posture. Keep the weight when transitioning directly to Fallen to let the shoulders, head and arms settle in place. The stationary aiming eye sits around (58, 4, 47) cm, the crown around 65 cm and the pack around 60 cm. Some headgear protrudes above this. The combined body center is near Z33.
* `Crawl` is normalized speed, with signed local velocity in Forward and Right. Use the same radians as `BWMotion::FState::Stride` in Phase, roughly 92 cm per elbow pair. Each hand slides only within its own grip clearance. Knee lift changes with lateral or reverse travel.
* `Slide` runs linearly from zero to one in 0.78 s. The eye is about 86 cm above ground during the drift. `Wall` is the smoothed proximity to an obstruction. The rifle withdraws, then turns across the chest. `Bash` runs linearly over 0.568 s with contact at phase 0.34. Set bContact on a hit to shorten the follow-through.
* `Night` defaults to −1 when absent. From zero to one, ManStyle selects the standard helmet socket while retaining the vest and hands. Attach `BWNight::Helmet(Night, low)` to ManHead. The muzzle stays parallel to the firing direction while the weapon moves below the night optics. At steep downward angles the world weapon can tilt clear of the local floor.
* ManFarKey selects the matching prone aim, two crawl phases and slide. Their twelve additional meshes have 1,263 to 1,327 triangles each. No additional uniform texture or material is needed.

## Passengers, daylight heads and throws

The two daytime portraits, [Mare](mare.png) and [Ridge](ridge.png), add exposed faces to the masked helmet, boonie hat and radio variants. The portrait uses the same component, UV sheet and material as a masked head. The ears, mouth and lids are rigid. Gaze follows head movement. Night optics always use the mounted helmet.

The passengers share the aircraft clock through `Time`. The first ten seed values select seated motions and 10 and 11 select the two crew positions. `ManCabin.inl` handles lookout turns, shifting weight, checking a wristwatch, reaching for an earpiece, settling straps and tapping a boot. Keep the original seed and clock as the passenger rises. At low ready on the ground the shoulders and barrel follow the breathing and weight transfer. These secondary motions ease away during intentional actions.

`ManCast.inl` cradles the weapon on the left forearm through an [overhand](castReady.png) or [underhand](castLow.png) throw. Keep `Armed` true when a rifle is shown. Set `Throw` to the normalized handling phase, zero at rest. `ShortThrow` can change through the initial hold at 0.22. The two paths diverge after 0.34 and both release at 0.62. When `bGrenade` is true use `Grenade` as the root-relative transform of the low-detail smoke or fragmentation item. The socket remains valid on the exact release frame. The item appears at 0.104 and is hidden at release. The right glove switches from trigger grip to a curled grasp and then opens during follow-through.

## Regeneration and checks

Run these commands from the project root using Python 3.12 with numpy, scipy and Pillow. The atlas generator rasterizes local DIN Condensed and Arial Black type. No font files are copied.

```sh
.local/py/bin/python Art/People/fabric.py
.local/py/bin/python Art/People/build.py
Art/People/verify
Art/People/tracks
Art/People/trajectory
Art/People/hold
.local/py/bin/python Art/People/cabin.py bench line
.local/py/bin/python Art/People/casts.py proximity plot
.local/py/bin/python Art/People/mounts.py
.local/py/bin/python Art/People/low.py
.local/py/bin/python Art/People/grounded.py legs far slide bash wall
.local/py/bin/python Art/People/studies.py prone crawl marksman skid charge visor readyNV lowNV
.local/py/bin/python Art/People/check.py walk
.local/py/bin/python Art/People/motion.py
Art/People/render.sh --target 17 0 90 --span 202 --yaw -28 --elev 5
```

`build.py` invokes the local C++ compiler, regenerates the targets in `ManFar.inl`, builds the BWM geometry in `Content/Models`, and bakes short-range occlusion. Its `--only` switch accepts mesh names without extensions. Reimport changed BWM files with the project's Unreal asset build. When changing a pose used by a snapshot, regenerate the corresponding mesh and its markers together.

`verify.cpp` stress-tests all nine rig modes over 425,000 input combinations. It checks transform validity, limb lengths, all eight weapon contacts and transition continuity. `check.py` also accepts variety, combat, air, fall, cabin, arms, drop, ladder, rest, injured, direct and deck. `render.sh` uses background Blender for art review.


`tracks` checks the new motions frame by frame and compares 160,000 random temporal pairs for sudden joint reversals. `mounts.py` compares the melee frames to the first-person rig, checks sight and muzzle alignment, and evaluates clearance against the cylindrical housings of the deployed goggles. `low.py` verifies the twelve distant meshes byte for byte. Use `--publish` to replace them after editing a matching pose and its header. `grounded.py` also supports contacts, belly, burrow, release and settle. `studies.py` renders selected full-detail scenes onto a neutral ground plane.


`trajectory` compares 400,000 pairs of throw frames including prone transitions, all eight grip types, shoulder turns, recoil reactions and release markers. `hold` tests 2,800 interruptions of seated movement plus signalling at both crew stations. `cabin.py bench` measures the closest elbow and forearm approaches in adjacent seat pairs. The offline checks assess joints and selected mesh contacts, with some unavoidable cloth compression where arms rest on the knees or carrier.

`extras.py heads hands` regenerates only the additional portraits and right gloves. `facial.sh paint` stages their geometry, textures and review renders under `tmp` without modifying the published equipment. Both scripts require the existing `bake` helper.
