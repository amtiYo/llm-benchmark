# Yellow-legged gulls

These coastal birds have white heads, silver mantles, black primary ends with two bright mirrors, amber eyes, red lower-bill markings and webbed feet. The wing spread is about 1.45 m. All geometry and surfaces are generated here. `Content/Models/Gull.png` is a single 1024 × 1024 sRGB sheet of original down, coverts, long vanes, bill, eyes and shanks.

## Runtime

Include `Gull.inl` after the engine math types. Preload `BWGull::Mesh(i)` for `0 <= i < BWGull::Models`. All 19 BWM files use the same equipment material. +X is the initial flight direction. Ground level is Z 0. The sample below uses a perch transform pointed toward clear air.

```cpp
auto Rig = BWGull::Pose(Time, LaunchAge, Seed, Low);
auto Root = BWGull::Flock(Time, LaunchAge, Seed) * PerchRoot;
for (int I = 0; I < Rig.Num; ++I)
    Place(Rig.Part[I].Name, Rig.Part[I].Pose * Root);
```

Time and age are seconds. Use a constant numeric seed for each bird. A negative launch age gives an alert resting pose with head scanning, nods and breathing. At zero the bird crouches, unfolds and pushes off. The path leaves the perch at 0.166 s, climbs, fans out and orbits with changing wind. It assumes unobstructed space and does no collision detection. Stagger the start time across birds in a flock. Gameplay chooses when to trigger a launch.

For a custom trajectory omit `Flock`, use the fifth `Pose` parameter for bank in degrees if needed, and keep the launch age advancing during flight. A bird starting in the air should have launch age at least 3. The airborne body center is about 20 cm above the returned root. Banking is already included in `Flock`.

The nearby rig uses four parts while perched and seven while airborne, with separately animated shoulder and wrist panels. The two states cost 3,468 and 5,052 triangles. The distant version costs one piece and 264 or 324 triangles. It switches among authored silhouettes, including eight sampled wingbeat poses. Keep the articulated rig near the camera.

## Offline checks

From the repository root with the project Python environment and `Art/People/bake` already available, run

```sh
export TMPDIR="$PWD/.local/tmp"
clang++ -std=c++20 -Wall -Wextra -Werror -O3 Art/Gulls/inspect.cpp -o Art/Gulls/inspect
Art/Gulls/inspect
.local/py/bin/python Art/Gulls/build.py --atlas
.local/py/bin/python Art/Gulls/build.py --check
Art/Gulls/render.sh Perch Profile Launch Wing Belly --scale 80 --samples 7
Art/Gulls/render.sh Rest Glide Wing Launch --low --scale 52 --samples 4
```

The inspector drives 406,560 pose and path samples across seeds and both detail levels. It checks transform validity, shoulder, wrist and hip contact, turn continuity, flight speed and ground clearance. The offline Blender views in this directory use the exported meshes and the C++ driver.
