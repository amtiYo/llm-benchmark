# Breakwater first person art

All geometry is generated in centimeters by the scripts in this directory. The authored assets include the eight weapon families, hands and sleeves, a field watch, ammunition and equipment, and a hinged supply crate. The high detail meshes use modeled seams, hardware, cutouts, fabric folds and separately transformed mechanical parts. World variants share the same profiles at lower detail. Each mesh stores ambient occlusion and material properties per vertex. Arm.png contains original procedural fabric, paint, metal wear and markings. Label artwork uses rasterized text from the installed macOS fonts DIN Condensed Bold, Arial Black and Andale Mono.

## Runtime

The game reads the BWM files and the 4096 × 4096 sRGB UV atlas in Content/Models. See ../GUIDE.md for binary layout. The authoring tools run offline.

- ArmPose.inl maps the eight weapon indices to specifications, moving parts, animations and camera-local effect sockets. The origin lies on the bore above the grip. Each family's body, Mag, Bolt, L and R use its common coordinate system. Low is a merged world model without arms.
- ArmSpecial.inl times the Gannet and Peregrine mechanisms. Set Shot to elapsed game seconds from the shot. The M93 lifts the handle from 0.264 to 0.382 s and pulls from 0.361 to 0.505 s, ejecting at 0.47 s. It drives forward from 0.547 to 0.694 s, locks from 0.683 to 0.787 s and settles by 0.953 s. With bEmpty the action stays open until the reload. After the magazine seats the hand pushes forward from phase 0.721 to 0.773 and locks from 0.768 to 0.803. The Gannet ejects at 0.029 s. Its empty reload trips the bolt release from phase 0.814 to 0.841.
- GearPose.inl exposes the model and transform for each of the same five component slots. The normalized throw crosses its release point at 0.62. Med shows the dressing pack and then a compression wrap. Plate and Vault also take a linear 0 to 1 phase. Fall, Chute and Swim use smoothed Blend and movement inputs. Step advances by pi per swimming stroke.
- For an aimed frag or smoke throw, pause Phase from 0.301 up to 0.34. Accumulate seconds into FGearState::ThrowHold during that pause. Retain the accumulated duration as Phase advances after key release, then clear it before the next throw. The support hand frames the sightline and the wrist settles after 261 ms. Both throws share the presentation through 0.34 and release at 0.62. Set ShortThrow for the palm-up sweep. A zero hold and false ShortThrow keep the original timing. The left arm uses ArmThrowL. The camera-local visual launch point comes from Pose.Muzzle or BWSupport::FPose::Release.
- Radio uses Phase from 0 to 1 over 1.31 seconds. The right thumb taps the green confirm key at 0.247. The left thumb holds the transmit switch from 0.33 to 0.61, uncovering the amber light. Glasses takes linear Blend from 0 to 1 over 0.28 seconds. The focus ring turns beneath the left index finger. The right ocular reaches the camera axis at 0.83, with Sight.X at 4.77 cm. The game can hide those components behind the magnified view and reverse Blend on exit. Both modes use distinct detailed versions of the pickup models.
- ArmClimb.inl solves both elbows and fixes alternating grips to the ladder. Its five transforms use body space in cm, with the feet as origin and +X toward the rungs. Anchor to body yaw and use ordinary world FOV and depth. The camera may rotate independently. ClimbMesh(Left, State) picks a regular glove or a wider grip as the arm transfers to a vertical rail. ClimbUpperMesh(Left) and ClimbChestMesh() select the matching sleeves and vest. The simpler ClimbMesh(Left) always returns the regular grip.
- For FClimbState, set Height to the feet’s current rise from the bottom and Total to the full elevation gain to the deck. Reach is the local X of the rung centers. The top deck is the rung datum, except for the control tower’s upper tread 2 cm below its deck. Rung gives center spacing. Mount goes from 0 to 1 on entry and stays at 1. Dismount goes from 0 to 1 on stepping off at the top. Speed is signed vertical cm/s. The current five ladder families use their physical rail widths and heights, selected by Reach. The hand pose is rigid within each grip.
- ArmEject.inl maps weapon and projectile IDs to small props and returns an initial visual transform for ejected brass. Pass the camera-local Body transform for first person or the model transform for a world-space pose. Out is a unit vector in the same space. The simulated projectile and case meshes are centered and point down +X. The ArmRocket trail socket sits at X = −33.6 cm and the ArmShell trail socket at X = −15 cm. ArmRoundModel uses kind 4 or 10 for the rocket, 9 for the IFV shell, 12 for ArmFragLow and 13 for ArmTankShell. The tank shell tail is at X = −31.057 cm.
- ArmDial.inl optionally provides the center and basis of the chronograph in camera space. The face is printed in the atlas.
- ArmCrate has a centered floor origin. ArmCrateLid uses a local hinge at (0, 23.5, 29) and opens to about 104 degrees of positive roll. The crate floor inside is 20.7 cm high. The low detail pair uses the same transforms.
- Pickup origins are near the visual centers. Floor offsets in cm are 2.8 for Ammo9, 4.4 for Ammo556, 5.2 for Ammo762, 8.0 for AmmoAT, 4.60 for Ammo12, 4.28 for Ammo338, 4.3 for Frag, 3.1 for Med, 2.5 for Revive, 1.8 for Plate, 2.6 for Radio and 3.6 for Binoculars. Each model name starts with Arm.

The poses use rigid mesh transforms and dedicated grips. Most fingers stay in the authored pose until a grip change. The radio thumb and binocular focus finger move as separate components. The offline camera previews show the physical sights. The game adds the reticles and magnified views.

|Index|Key|Weapon|Capacity|Reload|Aim FOV|
|---|---|---|---|---|---|
|0|Carbine|Kestrel R4|30|2.15 s|64°|
|1|DMR|Marlin D82|12|2.90 s|26°|
|2|SMG|Vela-9|36|1.98 s|67°|
|3|Pistol|P-45|14|1.65 s|70°|
|4|Tube|Sable AT|1|3.40 s|50°|
|5|LMG|Atlas L6|75|3.55 s|62°|
|6|Shotgun|Gannet 12|8|2.64 s|66°|
|7|Bolt|Peregrine M93|5|3.14 s|14°|

## Tern N-2 night optics

ArmNight.inl uses one linear Blend parameter. Zero is stowed. Move to one over 0.76 s and reverse to lift. Trigger GNVDown on lowering and GNVUp on lifting. Skip the HUD watch while the support glove is in view.

- BWNight::Pickup() selects ArmNV, centered on its padded case. The prop spans 20.39 × 16.55 × 15.05 cm. Place its origin 7.53 cm above the floor.
- BWNight::Helmet(Blend,Low) gives two components in the ManHead local frame. Slot 0 mounts on the existing shroud, slot 1 tilts about the hinge at (16.534, 0, 21.15). The standard and distant variants use the same sockets. Swap scouts or signal operators to ManHead before fitting.
- BWNight::Pose(Blend) returns camera-local transforms for the optics in slot 1, the independently curling thumb in slot 2 and the glove in slot 3. Use P.Fov for the first-person field of view during the transition. It draws both oculars into view, then centers the right one. Sight and Radius describe the eye-facing lens. Lens rises smoothly from zero to one over Blend 0.633 to 0.806.
- Cover the final hand-off briefly with a dip to black. Hide the headgear viewmodel by Blend 0.806 on lowering. Restore it behind the dip on lifting. Use FxNV.png at full opacity over the intensified view with regular straight-alpha blending. The 2048 × 1152 sRGB mask carries the optical roll-off, reflected rings, dust and soft overlap of the two barrels. The center is clear. The central hue and the moving grain come from the game.
- work/nvg.jpg, work/nighthelmets.jpg and work/nightgear.jpg compare the poses and assemblies. work/nightmask.jpg shows a generated test pattern through the HUD texture. night_trial.py samples the camera, helmet and LOD transforms. It checks pad compression at the thumb and fingertips, the optical axis, the case floor and visible camera depth.

## Stance and movement

ArmMotion.inl adds a single motion layer after ArmPose. BWMotion::Animate(S,P,M) takes BWMotion::FState as its last argument. All action components retain their authored poses relative to the weapon, including the magazine, trigger hand, moving parts and sockets.

- Bash runs linearly from 0 to 1 in 0.568 s. Set Lower to zero, play GShove0 or GShove1 at the start and apply a confirmed hit at 0.34. Set bContact on a hit for an early rebound. A miss carries the swing farther across the body.
- Wall takes smoothed proximity from 0 to 1. The first stage shortens the visible reach, the second tucks the barrel across the chest. The posture softens during reloads, inspections, the bolt cycle and other actions.
- Slide runs from 0 to 1 over 0.78 s. Fade Sprint down as the slide starts. Aiming transfers the pivot to the sight and preserves the existing recoil.
- Prone and Crawl are eased stance and speed respectively. Stride is a distance-driven angle in radians with one revolution per alternating elbow pair. Lean is signed, positive to the right.
- The inactive Bash and Slide phases are zero. work/bash.jpg, work/brace.jpg, work/slides.jpg and work/ground.jpg show the camera tests. motion_trial.py checks grip and socket alignment, sight positions, transition endpoints and the impact frame. Its stress pass also checks sleeve ends and vertices near the camera.

## Fittings

Each collectible kit has a pickup mesh with a centered origin, a first-person rig and a glove pose. Kit values double as inventory mask bits. Use BWFit::Compatible to filter for the current model.

|Bit|Name|Weapons|Fit time|Floor offset|
|---|---|---|---|---|
|1|Cove 07|All except Sable AT|1.72 s|2.84 cm|
|2|AER MX/3|Kestrel R4 and Vela-9|1.44 s|3.37 cm|
|4|Beam L-4|All except Sable AT|1.26 s|2.32 cm|

Fittings.inl supplies the attachment transforms, mesh keys and socket adjustments. Keep the active kit bit in the mask throughout the installation. Use a linear Phase from zero to one and leave Aim, Inspect, Sprint and Reload inactive for the action. The glove automatically changes at the two off-screen transitions. The completed installation uses Fitting equal to zero.

```cpp
FArmPose P=ArmPose(S);
BWMotion::Animate(S,P,Motion);
const auto F=BWFit::Pose(S.Weapon,Mask,Flip,Illuminated,Fitting,Phase);
BWFit::Animate(S,P,F);
```

- Use F.Hand as a temporary left glove key on P.Left when present. Suppress the HUD watch while the substitute is active. The glove itself carries a painted field watch.
- F.Mesh and F.Local contain the muzzle device, fixed shoe, movable optic, lamp and lit lens. Apply F.Local[i] * P.Body for each active key. Hide any unused slots. The optional world model uses BWFit::LowCan(Weapon) and the same slot 0 transform.
- P.Muzzle follows the shell. The bare DMR and SMG keep their original sockets. P.Body.TransformPosition(F.Light) is the light origin in camera space. The lens already includes an emissive center, subdued edge and telltale.
- Flip runs linearly in either direction over 0.32 s, from zero at the side to one in line. F.Fov gives the aimed view angle for the entire movement. It ends at 24° on the Kestrel and 26° on the Vela. The clear companion optics preserve a single view through the front reflex. Use the existing reflex reticle when fully seated. The near assembly blends toward 17° first-person FOV as the optic moves from 0.41 to 0.886. Animate compensates the eye distance by up to 8 cm. Fade the dot while the rim crosses screen center from 0.54 to 0.63.
- work/kits.jpg, work/fittings.jpg, work/fitflip.jpg and work/fitmotion.jpg show the pickups, fitted weapons, flip and installation sequences.

## Lark S-4 and Carrick P-2

[FireSupport.inl](FireSupport.inl) keeps these fictional video game props separate from ordinary gear. Pass an EAction plus FGearState into BWSupport::Pose. Advance Phase linearly from zero to one over Duration. Set Blend to one for the full action. Time, LookX, LookY, Forward and Side provide mild motion before contact. Trigger returns the normalized event.

|EAction|Duration|Trigger|Time|Event|
|---|---|---|---|---|
|Smoke|0.906 s|0.62|0.56172 s|Release the canister|
|Plant|1.14 s|0.63|0.71820 s|Case contacts the surface|
|Toss|0.87 s|0.57|0.49590 s|The right glove releases the case|
|Remote|0.69 s|0.46|0.31740 s|Key depresses and the amber light appears|

FPose has five nullable Mesh entries, each paired with a camera-local Local transform. Release locates the center of the held prop or the animated key before first-person projection. Press measures the compression at contact and the thumb movement on the remote. Smoke reuses the ordinary throw. The Carrick has independent finger groups and asymmetric release timing. The controller has separate hand, thumb, key and light components. Both devices are modeled as sealed shells.

Pickup returns ArmSmokeCase or ArmCarrickCase. Add Floor to the ground height for a centered pickup. World returns ArmSmokeLow, ArmCarrickLow or null for the controller. The smoke origin matches the throwing grip with the lower rim at −7.733 cm. On the case, local +X points into the supporting surface with the pad ending at BWSupport::Seat. The game places the world model when Mesh[0] disappears.

work/support.jpg compares the four poses. The longer sheets work/supportplant.jpg, work/supporttoss.jpg, work/supportremote.jpg and work/supportsmoke.jpg cover the timing. The Plant sheet displays an unprojected world-model stand-in after contact. [Equipment audio](../Audio/Kits/README.md) lists the synchronized handling sounds.

## Rebuilding the art

Run from the project root on macOS with clang++ and the repository's Python environment. The Python dependencies are NumPy, SciPy and Pillow. The generated BWM files and the atlas are already present.

```sh
mkdir -p Art/Arms/work
export TMPDIR="$PWD/Art/Arms/work"
.local/py/bin/python Art/Arms/markings.py
.local/py/bin/python Art/Arms/build.py --ao 96
.local/py/bin/python Art/Arms/fittings.py --ao 88
.local/py/bin/python Art/Arms/night.py --ao 88
.local/py/bin/python Art/Arms/support.py --ao 88
.local/py/bin/python Art/Arms/night_mask.py --preview
.local/py/bin/python Art/Arms/gear.py --ao 64
.local/py/bin/python Art/Arms/action_hands.py --ao 72
.local/py/bin/python Art/Arms/instruments.py --ao 72
.local/py/bin/python Art/Arms/climb.py --ao 72
.local/py/bin/python Art/Arms/stores.py
.local/py/bin/python Art/Arms/projectiles.py
.local/py/bin/python Art/Arms/check.py
```

build.py accepts any subset of Carbine, DMR, SMG, Pistol, Tube, LMG, Shotgun and Bolt after the options. Delete the generated work/base.png when changing the procedural fabric or surface patterns. Changes to atlas packing require regenerating all meshes.

## Offline inspection

```sh
.local/py/bin/python Art/Arms/gallery.py
.local/py/bin/python Art/Arms/fit_trial.py --validate --gallery
.local/py/bin/python Art/Arms/night_trial.py
.local/py/bin/python Art/Arms/support_trial.py
.local/py/bin/python Art/Arms/motion_trial.py --stress --gallery
.local/py/bin/python Art/Arms/gear_anim.py
.local/py/bin/python Art/Arms/pose.py Carbine DMR
.local/py/bin/python Art/Arms/cycle.py
.local/py/bin/python Art/Arms/climb_test.py check hero normal views top grips
```

work/field.jpg compares the neutral, inspection and sight views. work/gear.jpg and work/airdrop.jpg show the pickups. work/boltcycle.jpg and work/boltopen.jpg compare both M93 actions. work/radiophase.jpg and work/glassesblend.jpg sample the handheld equipment. The offline C++ harness samples the same pose headers as the game. check.py verifies binary data and transform orthogonality across the action cycles. ray.cpp implements a small CPU ray tracer for look development and ambient occlusion.


## First-person inspection

Run `presentation_trial.py` from this folder to verify carried magazine contact, arm coverage throughout inspection and reload, centered ADS and the clear radius through both front and rear optics. The CPU check projects authored geometry at 1440 × 810. It samples recoil in the first 83 milliseconds and tests the sleeve boundary through a wider vertical field on a 4∶3 display.

The supporting wrist follows a different arc on the return. The P-45 and Vela share the original release and seating times, with the supporting palm centered on the magazine base and the receiver raised in frame. The Sable, D82 and M93 use curved outer lenses and an inner coating with colored glints. Reflections follow their curved normals. The reticle and world projection remain game-side.

Use `throw_trial.py` for the underhand and overhand camera checks and the held gesture contact sheet. It compares smoke and frag release transforms and verifies the visible sleeve margins, clear sightline, near depth and continuity at the release.
