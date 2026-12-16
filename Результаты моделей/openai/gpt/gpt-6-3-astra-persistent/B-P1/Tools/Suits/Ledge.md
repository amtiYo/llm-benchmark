# Ledge pulls and vaults

`Source/Riptide/SuitLedge.h` shares a contact frame, two boot tracks, a torso and two wrist sockets between the player, other pilots and the player's shadow. A hand unfolds on approach, holds the lip while the wrist rolls under load, then peels away as the knee clears. The primary knee and the first palm are on the same side. The body shifts toward the opposite arm to leave room for that knee. A vault clears both feet and carries momentum through the far edge. A mantle takes one step onto the new surface before the second boot catches up.

## One frame for the whole motion

Use a level unscaled transform in metres. Place the origin at the top of the near face under the middle of the intended grip. X points across the edge, Y goes right and Z goes up. Hold the frame and the chosen side fixed throughout the action. The caller handles obstacle queries, clearances, interruption, sweeps and the short blend from a moving or crouched start.

| `SuitPoses::FLedge` field | Input |
|---|---|
| `Progress` | Elapsed seconds divided by `LedgeDuration(Edge)`, from 0 to 1. The supported geometry gives 0.725–1.698 seconds. |
| `Rise` | 0.60–2.10 m from entry floor to lip. |
| `Approach` | 0.343–0.92 m from the entry centre to the near face. |
| `Advance` | 0.44–1.05 m from the near face onto a deck or beyond the far face of a barrier. |
| `Depth` | 0 for a mantle. Supply the width of the obstacle for a vault, 0.14–1.10 m. |
| `Drop` | 0 for a mantle. Supply the distance from the vault top to the exit floor, 0–1.35 m. |
| `Left`, `Right` | Two points on the top surface. Defaults are (0.067, −0.312, 0) and (0.088, 0.316, 0). Tested X spans 0.050–0.101 m, with lateral offsets 0.259–0.348 m on each side. |
| `bRight` | True for the right knee leading. Choose once per action. |

`SuitPoses::LedgePath(Edge)` returns a `FLedgePath`. Move the capsule base along `Path.Feet`, from (−Approach, 0, −Rise) to (Depth+Advance, 0, −Drop). The centre stays at least 0.343 m from a vertical face while below the top. Check extra clearance if using a larger collision radius. While hanging, the pilot's hips and boots can be outside the upright capsule. Sweep the actual path and verify headroom along the route.

The separate `Path.Eye` starts and finishes 1.61 m above the base. Replace regular camera bob. Blend player pitch toward `Path.Pitch` by `Path.Focus`, then add `Path.Roll` in degrees. Keep some player yaw control. `Path.Stow` is the equipment lowering fraction. It reaches 1 by phase 0.096 and returns to 0 from 0.781–0.991.

## Pose emission

Suppress the usual arms and legs for the player, and the usual competitor call for rivals or the local shadow. Cancel other exclusive gestures before entry. Supply normal suit and gear values, including the wrist readouts. Apply the lip transform to each output exactly once. The eye passed to `LedgeView` is the final lip-local camera transform with unit scale. This camera includes the player's own look offsets.

```cpp
const auto Path = SuitPoses::LedgePath(Edge);
const double Pitch = FMath::Lerp(PlayerPitch, Path.Pitch, Path.Focus);
const FTransform Eye(FRotator(Pitch, LocalYaw, Path.Roll), Path.Eye);
auto Emit = [&](const TCHAR* Name, const FTransform& Local)
{
    EmitInWorldMetres(Name, Local * Lip);
};
const FVector LocalOrigin = SuitPoses::LedgeView(Edge, View, Eye, Emit);
// For a rival or a separate shadow pass
SuitPoses::LedgePilot(Edge, Runner, Emit);
```

`LocalOrigin` is a lip-local light anchor. It follows the regular instrument during stow and draw. During hand contact it sits in front of the camera, so disable equipment flashes and action commands until recovery. The third-person pass carries the device on the outside of the pack before drawing it into the regular hand targets. This pass uses the current variant, distance and gear, with simpler gloves and upper body at distance.

| Motion or optional audio cue | Mantle phase | Vault phase |
|---|---:|---:|
| First rubber pad touches | 0.170 | 0.170 |
| Second pad touches | 0.225 | 0.225 |
| Grip loaded and torso dips | 0.245 | 0.242 |
| Leading palm releases | 0.384 | 0.347 |
| Other palm releases | 0.473 | 0.414 |
| Main knee over lip | 0.54–0.61 | 0.50–0.59 |
| Main boot takes weight | 0.636–0.761 | 0.898 |
| Trailing boot lands | 0.868 | 0.962 |
| Device back in hand | 0.994 | 0.994 |

## Verification and stills

`Tools/Suits/ledge.py` sculpts the two padded close-up gloves from the shared suit palm. The separate crowd hands have 1,360 triangles each. The model's origin is the wrist pivot. The contact patch is about 0.110 m forward and 0.045 m below that pivot. The full hand compresses by up to 1.41 mm against a flat test surface. The pressure curve, elbow hinge, sole tracking, segmented leg bends and camera offset are all computed in the header.

Run from the project directory. The first command builds and tests the actual header against the exported meshes. The second regenerates the same checks, six contact sheets and eight Cycles camera setups. The last three commands illustrate a custom strip and optional renders. All generated work stays in `Saved/Tests/Suits/check/Ledge`.

```sh
Tools/Suits/test_ledge.sh
Tools/Suits/test_ledge.sh study
.venv/bin/python -B Tools/Suits/ledge_preview.py fp .14 .24 .36 .48 .59 .635 .727 .922 --rise 1.24
d="$PWD/Saved/Tests/Suits/check/Ledge"
export TMPDIR="$d" BLENDER_USER_CONFIG="$d/Blender" BLENDER_USER_SCRIPTS="$d/Scripts"
/Applications/Blender.app/Contents/MacOS/Blender -b -t 2 --factory-startup \
  --python-exit-code 1 -P Tools/Suits/studio.py -- "$d/study.json"
```

The offline suite checks eye and capsule clearance against level rectangular ledges, plant drift, glove visibility, boot and device clearance, joint continuity and near-plane triangle cuts. It covers both lead sides, all five instruments, 16∶10, 16∶9, 21∶9 and varied off-axis views. World sweeps and the transition between normal play and traversal require the running game. Use `.venv/bin/python -B Tools/Suits/build.py ledge` to rebuild only the four published glove models.
