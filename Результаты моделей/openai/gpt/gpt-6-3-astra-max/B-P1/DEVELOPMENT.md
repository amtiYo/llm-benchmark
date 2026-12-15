# Working on Breakwater

The source project targets Unreal Engine 5.9 on Apple silicon. The default engine directory is `/Users/Shared/Epic Games/UE_5.9`. Set `UE_ROOT` to change it. Native builds use the Mac toolchain selected for Unreal and require Xcode with the Metal tools installed.

## Run from source

```sh
./build.sh
BW_EDITOR=1 ./run.sh
```

The development launcher uses the editor binary in standalone game mode. It rebuilds the project module if it is missing or older than the source. It uses a project-local derived data cache. On a fresh machine, allow time for shader compilation. The match timer waits for the materials.

Use `./Tools/package.sh` to create the local Mac app. The script builds the editor module, builds the arm64 game, cooks the terrain and prop materials along with the entry map and fonts, and stages the application. This step can take substantially longer than a development build. The local app is ad hoc signed for this machine. Distribution and notarization are separate from this project.

## Test

```sh
./Tools/check.sh
./Tools/check.sh Controls Voyage
```

Each test opens a real game window. Let it run in the foreground without interacting. The script writes logs to `Saved/Checks/` and Unreal writes captures under `Saved/`. You can also use `./run.sh -Survey=Sim -Seed=45187` to inspect one particular seed. Normal launches do not run any test fixtures.

| Survey | What it exercises |
| --- | --- |
| Controls | Feeds simulated keys to the local player controller. Positions the player at fixtures for a cache, a building and the three vehicle types. Verifies movement, shooting, reloading, damage and terrain changes. |
| Voyage | Sets a waypoint on the freighter, flies to it, tests the ladder and boat from the water, and advances to an airdrop. |
| Interface | Checks the map, pause and resume, resolution cycling, aim toggle, crouch and healing through simulated input. |
| Full | Runs the flight, descent, tactical map, automatic canopy, landing and an explosion in real time. |
| Replay | Creates a two-survivor encounter, holds fire through the input system, checks for victory, then presses Enter and verifies a fresh island. |
| Series | Simulates five matches at 24 simulation steps per game second, with twelve steps per rendered frame. The unattended local player follows alternating marked and unmarked descents. The other competitors play autonomously. |
| Sim | Runs one accelerated match to completion. |

The frame-time log measures game ticks after the initial 55 gameplay frames. It includes the cost of the scripted sequence and occasional captures. Treat it as a regression check. It does not measure display latency or guarantee a minimum frame rate.

## Rendering on the M1 Pro

The packaged build targets Metal SM5. Shader code stays with the cooked assets because the shared native library in this UE 5.9 installation tries to create specialized Metal functions without the required constants. Global shader preloading is off to avoid instantiating kernels that request more threadgroup memory than the device exposes. Materials used by the game compile during cooking.

## Assets

All necessary assets are included in `Content/Coast/`. The licensed source photographs and environment maps are in `Tools/Art/`. Playing, compiling C++ and repackaging the game require no asset downloads.

The material authoring script runs through Unreal's Python commandlet. It loads existing textures and imports missing ones. Use `ONLY=Foliage ./Tools/assets.sh` to regenerate one graph or `./Tools/assets.sh` to regenerate all of them. Reimport changed source textures in Unreal before rebuilding their materials. The C++ art utilities run from the project root.

```sh
mkdir -p Saved/Breakwater.iconset
clang++ -O3 -std=c++17 Tools/Canopy.cpp -o Saved/Canopy
./Saved/Canopy
clang++ -std=c++17 -framework CoreGraphics -framework ImageIO -framework CoreFoundation Tools/Insignia.cpp -o Saved/Insignia
./Saved/Insignia
iconutil -c icns Saved/Breakwater.iconset -o Build/Mac/Application.icns
```

## Source map

| Area | Files in `Source/Breakwater/` |
| --- | --- |
| Match, controls, camera, settings | `Breakwater.cpp`, `Match.h`, `Display.cpp` |
| Terrain, sea, vegetation and settlements | `Island.cpp`, `Groves.cpp`, `Settlements.cpp`, `Freighter.cpp` |
| Mesh construction and structures | `Geo.cpp`, `WorldObjects.cpp`, `HarborArt.cpp` |
| Characters, parachutes, vehicles and caches | `CastArt.cpp` and the `Cast*.inl` files |
| Aircraft, arms, animated equipment | `ViewArt.cpp` and the `ViewArt*.inl` files |
| Traversal, AI and visibility | `Movement.cpp`, `Pilots.cpp`, `Contact.cpp` |
| Combat, destruction and supply flights | `Combat.cpp`, `Effects.cpp`, `Airlift.cpp` |
| Sound and music | `Score.cpp` |
| Rendered test sequences | `Survey.cpp` |
