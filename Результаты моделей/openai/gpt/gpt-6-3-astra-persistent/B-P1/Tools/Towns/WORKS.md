# The Works • Solfatara 07

This is the type 7 inland generating station. The island's two cargo ports
retain their existing layout. All horizontal coordinates in the placement
table are relative to the generating site. Angles are degrees relative to
the site's X axis. Put the fixed meshes on the existing level grade.

| Key | Site X | Site Y | Yaw | Nominal size in metres |
| --- | ---: | ---: | ---: | --- |
| stack | −15 | 25 | +90 | 30 × 30 × 54 |
| vent | −15 | 25 | +90 | 8 × 8 × 0.34 |
| conduit | 2.5 | 25 | 0 | 6.4 × 6.6 × 12.5 |
| dynamo | 19.5 | 25 | +90 | 22 × 29 × 19 |
| wellhead | −22 | −24 | −90 | 21 × 24 × 17 |

The paired container stacks at X = 4 and 14, Y = −16, −21 and −26 fit south
of the road. Keep the centre strip |Y| < 8 clear. The buildings also leave
the aircraft at (4, 0) unobstructed. Avoid the entrance lines when placing
barriers, fences and parked vehicles. The road approaches for the stack
and hall are respectively (−15, 8.9) and (19.5, 12.6). On the south side,
approach the wellhead at (−22, −12.2).

## The central spring

The independent `vent` sits inside the `stack` annulus. It can remain
active after the shell falls. For a single vertical launch, detect the
pilot standing within radius 2.9 m of site (−15, 25), on the vent at
z = 0.17. Emit the principal golden steam plume at vent-local (0, 0, 0.19).
Keep the launch path near the centre until above 54 m. The entire shaft
has a 6.5 m clear radius overhead. All four ground-level axial approaches
to the centre are open. Walk along stack-local Y = 0 from (−16.1, 0, 0)
to (−11.83, 0, 0.17) and then to (0, 0, 0.17). Keep collapse rubble away
from this centre if the spring remains active.

The `flywheel` is a separate single mesh at dynamo-local
(−3.2, −6.2, 2.65). Rotate around the hall's **local X axis**. Use the
hall's yaw, with roll changing over time. Remove the wheel with the engine
part of the hall. Its fixed collision envelope belongs to that same engine
part. In site coordinates the wheel centre is (25.7, 21.8, 2.65).

## Two flights to the upper transfer deck

Coordinates are in the named model's local frame. Both sets of 20 stairs
rise 4.2 m between X = ±5.84. Each tread has 0.584 m run and 0.21 m rise.
The bridge and gallery meet the hall at z = 8.57. The two approach points
at the foot of the flights depend on the flight ahead for routing. The
surface under each foot belongs to the previous level.

| Model | X | Y | Z | Support part |
| --- | ---: | ---: | ---: | ---: |
| dynamo | −12.4 | 0 | 0 | 0 |
| dynamo | −7.42 | 0 | 0.17 | 0 |
| dynamo | −7.42 | 6.54 | 0.17 | 1 |
| dynamo | 7.42 | 6.54 | 4.37 | 1 |
| dynamo | 7.42 | 9.58 | 4.37 | 2 |
| dynamo | −7.42 | 9.58 | 8.57 | 2 |
| dynamo | −7.42 | 12.37 | 8.57 | 2 |
| dynamo | 0 | 12.37 | 8.57 | 2 |
| dynamo | 0 | 14.01 | 8.57 | 2 |
| conduit | 2.426 | 0 | 8.57 | 0 |
| conduit | −2.608 | 0 | 8.57 | 0 |
| stack | 0 | −13.18 | 8.57 | 1 |

A full circle on the gallery has centre (0, 0) and radius 13.18 m in the
stack's local frame. For AI waypoints, sample (13.18 sin a, −13.18 cos a)
at 15° intervals. The first point at a = 0 is the bridge landing.
The transfer deck has a separate destruction part belonging to `conduit`.
Tie its removal to either `dynamo` part 2 or `stack` part 1.
The deck has 3.6 m between its side rails and 7 m of ground clearance
under its trusses. The small servicing ladders on the outside of the
tower and the separator tanks are decorative.

## Structural supports

Indices start at zero. The first part of each building is its foundation.
On whole-building collapse retire every part of that particular building.
The models share no foundations across the campus.

| Model | Index | Section | Direct dependents |
| --- | ---: | --- | --- |
| stack | 0 | base | Whole stack |
| stack | 1 | apron | 2, 4, 5, 6, 7 and conduit |
| stack | 2 | waist | 3 |
| stack | 3 | rim | |
| stack | 4–7 | intake panels | |
| dynamo | 0 | base | Whole turbine hall |
| dynamo | 1 | lower | 2 |
| dynamo | 2 | upper | 3 and conduit |
| dynamo | 3 | roof | |
| dynamo | 4–7 | front, rear, west, east | |
| dynamo | 8 | engine | flywheel |
| wellhead | 0 | base | Whole yard |
| wellhead | 1–3 | north, south, pipes | |
| conduit | 0 | transfer deck | |
| vent | 0 | spring | Main steam effect |

The stack's ring and the deck between the buildings can be lost separately.
The vent's geometry, trigger and effects are independent of the stack.

## Supply anchors

The manifest arrays use the following order. Positions and heights here are
local to each building.

| Model | Indices | Support | Coordinates |
| --- | --- | ---: | --- |
| stack | 0–3 | 0 | (−7.316, −4.907, .187), (7.642, 4.388, .187), (−1.415, 9.341, .187), (−9.784, 2.52, .187) |
| stack | 4–6 | 1 | (−12, 0, 8.587), (0, 12, 8.587), (12, 0, 8.587) |
| dynamo | 0–3 | 0 | (−4.716, 3.407, .187), (6.335, 3.294, .187), (−7.521, −9.648, .187), (7.771, −8.446, .187) |
| dynamo | 4 | 1 | (8.599, 7.953, 4.387) |
| dynamo | 5–6 | 2 | (−8.753, 3.963, 8.587), (5.617, 12.41, 8.587) |
| wellhead | 0–2 | 0 | (−6.348, 3.86, .187), (−1.712, −6.36, .187), (6.758, 2.646, .187) |

## Steam anchors

All points face up, in local building coordinates. The central jet comes
from below a slotted deck. Scale the others for pale intermittent wisps.

| Model | Part | Point | Location |
| --- | ---: | --- | --- |
| vent | 0 | (0, 0, .19) | Launch plume |
| stack | 0 | (8.491, −5.474, 1.746) | Small leaking pipe |
| dynamo | 3 | (3.916, −7.921, 17.42) | Hall rooftop flue |
| wellhead | 1 | (3.83, 5.26, 15.48) | Separator crown |
| wellhead | 2 | (−4.938, −7.26, 13.58) | Smaller separator crown |

## Rebuild and review

The independent station kit contains 24 meshes at three levels of
detail. The full campus has 149,636 triangles at the closest distance,
20,195 in the middle and 6,567 at long range. The 72 RIP1 files total
16.36 MiB. The 17 supply positions are available in the layout.

Run the following from the project directory for a full-quality staging build.

```sh
.venv/bin/python Tools/Towns/build.py --staging stack vent conduit dynamo flywheel wellhead
.venv/bin/python Tools/Towns/check.py --staging stack vent conduit dynamo flywheel wellhead
Tools/Towns/preview.sh stack --staging --works --wide --skylight --yaw 32 --elevation 24 --suffix _Solfatara
Tools/Towns/preview.sh dynamo --staging --wide --skylight --eye -1.789 -.344 1.969 --target .616 -3.221 1.736 --fov 90 --suffix _dispatch
```

In the Blender preview, `stack` includes the grille and `dynamo` includes
the wheel. Use `--works` with `stack` for the whole station in stack-local
coordinates. Use `--skylight` for an approximation of the diffuse sky
illumination in the game. Steam, motion and launch behaviour belong to
the runtime.

The offline checks inspect the actual LOD triangles and collision boxes.
They follow both axial passages across the grille, walk both flights
in either direction, cross the transfer deck onto the gallery and complete
the 24-segment circuit. When the case prefab is available the checks also
repeat the crossing with the five closed cases in their in-game positions.
The individual flight and gallery tests run again with only their structural
supports present. They verify the 6.5 m clear
shaft radius, clip stationary geometry against the turning wheel envelope,
check the four smaller outlets and measure the 53 m site radius and
the clear 16 m road corridor.
