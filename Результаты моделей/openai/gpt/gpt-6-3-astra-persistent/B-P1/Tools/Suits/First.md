# First-person instrument and suit checks

`SuitPoses::FirstPerson` reads a frame of game state. Its output is a list of mesh names and transforms in camera-local metres. Preserve repeated names. The current presentation draws each transform under a uniform 0.352 scale anchored at the eye. The return value locates the light source in that same frame.

## Live displays

| FView field | Value |
| --- | --- |
| `Gear` | −1 for empty hands. SURGE, BREAKER, PRISM, VORTEX and LOOP use 0 through 4. |
| `Level` | 0, 1 or 2. Level 2 shortens the readiness cycle to 94%. |
| `Charge` | Remaining energy divided by device capacity. Capacities are 30, 8, 6, 4 and 9. |
| `Reserve` | Integer amount available from the pack. A negative value hides the second display. |
| `RechargeTarget` | Total charge fraction after transferring the available energy. For a partial transfer use the fraction that can actually be reached. |
| `Recharge` | Progress from 0 to 1. Update Charge and Reserve as a pair before resetting Recharge to zero. |
| `ShotAge` | Seconds since discharge, negative for no event. Keep supplying Kick for camera and fallback animation. |
| `ReturnAge` | Seconds since a LOOP catch. The catch gesture lasts 0.24 s. |
| `Health`, `Shield` | Fractions from 0 to 1. The left wrist shows shield above health. Health turns orange at 25%. A patch takes over this display while active. |

The large digits and the bar show the charge, and the smaller digits show reserve. During induction the display transfers the same integer amounts between the two registers. The station on the device reports its full value once the pod seats. LOOP counts the transfer while its disc rides in the other hand. PRISM repeats its charge inside the magnified view. The strip below the open sights shows time to readiness. The models share ten reusable digit meshes. These displays require neither a render target nor a material parameter update.

## Synchronization

Cue times use simulation seconds from the start of the corresponding action. Inspection lasts 2.45 s. The moving index follows the illuminated mark through contact.

| Device | Secondary discharge beats | Inspection touch |
| --- | --- | --- |
| SURGE | Spring at 0.036 | Rim from 0.843 to 1.103 |
| BREAKER | Wings at 0.067, rebound at 0.249 | Hub at 0.693 and 1.054 |
| PRISM | Shutter at 0.093 and 0.164 | Rim from 0.933 to 1.186 |
| VORTEX | Pull at 0.110, settle at 0.380 | Hub from 1.036 to 1.281 |
| LOOP | Spin at 0.120 | Screen near 0.613, orbit from 1.058 to 1.384 |

The 0.37 s draw includes a shift at 0.072, a stop at 0.156 and grip pressure at 0.227. The 2.12 s patch gesture presses the switch at 0.731, with two visual confirmations at 0.835 and 1.310. The pulse effect starts immediately and the palm sweeps out over 0.11 s.

For the variable-length recharge cue, multiply these fractions by its actual duration.

| Phase | Event |
| --- | --- |
| 0.097 | Pod opens |
| 0.176 | Hand catches |
| 0.279 to 0.601 | Induction |
| 0.617 to 0.773 | Loaded and reserve displays transfer |
| 0.668 | Pod seats |
| 0.773 | Retainer closes |
| 0.935 | Hand returns to support |
| 0.323 to 0.679 | LOOP transfer |

## Rebuild and verify

Run from the game directory. The first command rebuilds the published meshes. The second verifies geometry and bindings. The native tests use the shared pose code with offline transform math.

```sh
.venv/bin/python -B Tools/Suits/build.py equipment operator loop_device --samples 64
.venv/bin/python -B Tools/Suits/verify.py
bash Tools/Suits/test_first.sh gallery
bash Tools/Suits/test_loop.sh
```

`test_first.sh` exercises the charge and reserve registers, wrist states, the fingertip hinges, exact contact during inspection and the wrist switch. It checks the visible near-plane section of each transformed mesh and aim clearance at horizontal fields of view of 78°, 95° and 111° on 16∶10, 16∶9 and 21∶9 displays. The optional gallery step writes a Cycles recipe in `Saved/Tests/Suits/check/First`. The Cycles lighting approximates the game materials. Use the actual game to evaluate bloom and temporal filtering.

```sh
d="$PWD/Saved/Tests/Suits/check/First"
export TMPDIR="$d" BLENDER_USER_CONFIG="$d/Blender" BLENDER_USER_SCRIPTS="$d/Scripts"
/Applications/Blender.app/Contents/MacOS/Blender -b -t 2 --factory-startup \
  --python-exit-code 1 -P Tools/Suits/studio.py -- "$d/studio.json"
.venv/bin/python -B Tools/Suits/first_preview.py breaker inspect .22 .283 .36 .43 .53 .62
.venv/bin/python -B Tools/Suits/first_preview.py prism zoom 0 .11 .22 .33 .44 .55
.venv/bin/python -B Tools/Suits/first_preview.py surge recharge .12 .23 .36 .59 .67 .73 --reserve 7
```

The preview helper also accepts `--level`, `--count`, `--reserve`, `--aspect` and `--width`. Choose `recharge` to set the reserve manually. The `short` preset assigns one third of the cell capacity.
