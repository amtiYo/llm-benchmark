# Expedition uniforms

The field crew share one sealed pressure suit and one set of joint anchors. Eight helmet profiles and eight sets of personal flotation equipment give the first 64 pilot IDs distinct pairings. Their chest and pack digits are attached to the same pads at all times. A pilot keeps the same kit while seated, crossing the ramp, descending, swimming, running and riding.

| Helmet | Recognition cues |
| --- | --- |
| Rescue | Split orange crest, ceramic shell, twin signal lamps |
| Survey | Inset cyan shield, optical recorder, small brow shade |
| Pressure diver | Tall curved dome, bolted gasket, hose loop, central lamp |
| Glider | Swept ear guards, blue shield, narrow chin |
| Salvage | Ribbed brow, low aperture, paired sealing ports |
| Radio | Fabric-backed receiver, flexible aerial and microphone |
| Squall | Rain peak, green shield, high-visibility crown |
| Lookout | Offset lamp, double rails, rose-tinted shield |

Vest details include a strapped rescue coil, a dial, tie loops, a paper chart in a clear pocket, a medical patch, a radio, a beacon and a scanner. The back carries one of several different weatherproof stores or a folded hood. The arm colours repeat four broader shell families. Two sets of lower layers share the same soles.

## Runtime cost

The distances below use the effective distance from the presentation pass, which may be reduced by zoom. Counts are for body geometry. The first two ranges allow a separate device. The nearest range also draws four numeral instances.

| Distance | Mesh instances | Triangles |
| --- | ---: | ---: |
| 0–25 m | 12 | 27,541–30,142 |
| 25–105 m | 12 | 5,044–5,388 |
| 105–180 m, active ground movement | 3 | 834 |
| Horizon | 1 | 838 |

At medium distance the rig retains the original limb pivots and complete motion. In the 105–180 m band a fused torso, head, arms and generic device follow the upper body, with independent legs reaching the same ankle positions. Ground sampling stops at 76 m. Distant helmet colour and device shape are approximate. The old airborne silhouettes remain separate, with the longer 145 m range for the deployed canopy.

Standing and walking use a travel phase driven by covered distance. In each support window the boot travels back through the pilot’s frame at the measured speed. A cubic return lifts the trailing heel, carries the toe through and meets the next support window. Lateral steps reduce the excursion so the boots can pass. On slopes the ankle aligns to heel, toe and edge samples, then the pelvis settles only as far as the joint limits require. Sudden changes in travel direction and very slow starts blend through the stance and can still move a boot. This is a stateless presentation calculation.

## Regenerate and check

Run commands from the game root. The generator uses the existing local Python environment and procedural mesh toolkit. No model or image inputs are required.

```sh
.venv/bin/python -B Tools/Suits/field.py --samples 48
.venv/bin/python -B Tools/Suits/field_preview.py
```

This stages 59 mesh files and a helmet preview recipe in `Saved/Tests/Suits/check/Field/art`. Each mesh is validated for winding, normals, size and triangle budget before publication. The 16 helmet meshes and 16 vests include near and middle levels. The remaining files are shared arm and leg pieces and five distant silhouettes. Production ambient occlusion uses 48 samples per vertex, capped at 36 for the distant meshes.

```sh
stage="$PWD/Saved/Tests/Suits/check/Field/art"
export TMPDIR="$stage"
export BLENDER_USER_CONFIG="$stage/Blender"
export BLENDER_USER_SCRIPTS="$stage/Scripts"
blender=/Applications/Blender.app/Contents/MacOS/Blender
"$blender" -b -t 2 --factory-startup --python-exit-code 1 \
    -P Tools/Suits/field_audit.py -- "$stage"/suit_*.rip
"$blender" -b -t 2 --factory-startup --python-exit-code 1 \
    -P Tools/Suits/studio.py -- "$stage/helmets.json"
```

The triangle tree audit flags exterior trim separated by at least 1.6 mm from the main connected surface. Tiny registration marks and paint strokes intentionally sit just above the shell. Review the contact sheets for silhouette and colour, then promote the checked set and run pose tests.

```sh
.venv/bin/python -B Tools/Suits/field.py --samples 48 --publish
.venv/bin/python -B Tools/Suits/verify.py
bash Tools/Suits/test_field.sh
bash Tools/Suits/test_driver.sh
bash Tools/Suits/test_ray.sh
bash Tools/Suits/test_loop.sh
```

The field test covers 230,400 travel poses, checks both analytic and actual tread contact, verifies gear and wrist positions, then checks jumps, flinches, landing, slide, cabin and distance transitions. The instrument test sweeps 4,374 combinations of vehicle, throttle, steering, roll, pitch, speed and climb against the moving grip and pedal frames. It also checks clearance between wrists and knees and projects the gloves into the default 16∶10 driving view.

For stills, pass `study` to either test script. Field views may be selected by name. Camera recipes use the production C++ pose functions and game meshes. The offline studio approximates the lighting without the engine’s material detail maps.

```sh
bash Tools/Suits/test_field.sh study crew0 crew4 detail0 detail2 detail4 detail6
bash Tools/Suits/test_field.sh study hill carry jump land slide travel120
bash Tools/Suits/test_driver.sh study
```

Studio output goes to `Saved/Tests/Suits`. Instrument still names encode the vehicle and then the camera. Vehicles 0, 1 and 2 are JACKAL, MANTA and KITE. Cameras 0 and 1 are neutral and full lock, while 2 and 3 look down toward the lap.
