# RAY pilot

`SuitPoses::RayDriver(State, Pilot, Emit)` in `Source/Riptide/SuitRay.h` shares the craft's sprung frame and takes `Tide::RayPoses::FState` and `SuitPoses::FRider`. Pass the same emitter to the vehicle and its pilot. Each local pose in metres composes with the result of `RayPoses::Mount(State, Body)` exactly once.

Supply time in seconds, a stable pilot index in Variant, distance in metres, brake pressure from 0 to 1, look yaw relative to the chassis and look pitch in degrees. The helmet follows the gaze while the shoulders react to differential lever travel. Positive lift unloads the hips and negative lift compresses them. Speed, thrust and braking shift the torso. Hands and soles follow the moving controls independently of the suspension response.

Cockpit mode uses the first-person belt, legs, boots, sleeves and pressure gloves. The shoulder joints sit at the rear seam of the draped belt. The close cockpit leaves the helmet and bib out of view. For an invisible shadow caster, render a second pass with Cockpit false and Distance 32 through the game's shadow emitter.

The default cockpit target is a pitch of −12 degrees with horizontal FOV in radians given by `2 * atan(max(1.15, .68 * aspect))`. The external pilot switches to intermediate detail at 25 m, drops the enclosed legs and individual fingers at 96 m and retains just the torso and helmet beyond 156 m.

## Offline verification

Run from the root of the project. The first command checks pose and geometry independently of Unreal. The others render selected views of the exported meshes with Blender.

```sh
bash Tools/Suits/test_ray.sh
bash Tools/Suits/test_ray.sh study view pilot lap arm visor above side bank hop impact landing compress mid far
bash Tools/Suits/test_ray.sh wide view turn impact brace
```

The C++ checks run the production headers against double-precision reference math. They cover 99,000 combinations of pose, range, steering, thrust, suspension, look direction and speed. A further 270 tests transform actual RIP1 vertices to check tread contact, armrest and knee clearance, eye position, central dashboard clearance and both gloves' projected coverage at 16∶10, 16∶9, 21∶9 and 2.4∶1. The dashboard and armrest tests use local clearance envelopes. The offline images under `Saved/Tests/Suits/ray_*.png` show the assembled craft with studio lighting.
