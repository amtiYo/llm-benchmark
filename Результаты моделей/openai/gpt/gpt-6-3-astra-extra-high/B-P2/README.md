# BREAKER

A solo, first-person survival match on a new Mediterranean island each round. You share the flight with 35 computer-controlled opponents. Only one survivor can win.

## Launch

From this folder on the Mac, run

```sh
./run.sh
```

The launcher uses Unreal Engine 5.9 at `/Users/Shared/Epic Games/UE_5.9`. It builds the native module with the installed Xcode toolchain whenever the source changes, then opens the game in a 1440 × 900 window. The first launch can take a while as Unreal builds its shader cache. Allow it to finish. There is no separate install, asset download or editor setup.

Use `./run.sh -nosound` for silence. To play a particular island again, pass its five-digit number, e.g. `./run.sh -seed=87451`. Omit the seed for a fresh island each match. If Unreal is installed elsewhere, set `UE_ROOT` to the directory containing `Engine`.

## First flight

Look out of the open ramp. **Tab** brings up the island chart. Pick a district with **A** or **D** and close the map. **Space** exits the aircraft. You have about 30 seconds before automatic exit. Steer with the mouse and **WASD**. **Space** opens your canopy early and it opens automatically near the ground.

Cases are marked with diamonds when close. **E** takes the contents. A case replaces the current primary, tops up ammunition, adds armor, and supplies a medical kit and a throwable. The sidearm stays with you. Gold diamonds mark higher-armor caches.

The storm starts closing after 42 seconds. Check the circle on the chart. The top right shows survivors, eliminations, elapsed time and the current radius. The blue strip over your health is armor. A transport makes a resupply pass during the match.

## Controls

| Input | Action |
| --- | --- |
| Mouse | Look |
| W A S D | Move, steer in the air or swim |
| Space | Leave the plane, open the canopy or jump |
| Left Shift | Sprint forward or descend faster |
| C or Left Control | Crouch |
| E | Collect a case |
| Left mouse | Fire |
| Hold right mouse | Aim through the sight or switch to the forward vehicle camera |
| R | Reload |
| 1 / 2 | Sidearm / primary |
| Q or scroll wheel | Swap weapons |
| G | Throw an explosive |
| H | Use a medkit. Damage interrupts treatment |
| F | Board the nearest empty vehicle or leave it |
| W / S in a vehicle | Accelerate / reverse |
| A / D in a vehicle | Turn |
| Space / Left Control in the helicopter | Climb / descend |
| Tab or B | Toggle the map |
| N | Toggle the local map. Diamonds show cases and cyan squares show parked vehicles |
| A / D or arrow keys on the map | Select a district. Enter closes the chart |
| F1 | Field guide |
| F2 | Toggle the HUD |
| F3 | Frame-rate display |
| M | Mute / unmute |
| Escape or P | Pause. Use left and right arrows here to adjust mouse sensitivity |
| Space after elimination | Watch the survivors or return to results. Switch subjects with left and right arrows |
| Enter while paused or at results | New match |
| X while paused or at results | Quit |

The truck, patrol boat and helicopter are controllable. Offshore ships and transport planes are scenery. Abandoning a helicopter at altitude deploys a parachute. Water allows surface swimming. Vehicle fire, explosives and impacts can break cover. Buildings have distinct destructible wall and roof sections. Craters change the actual ground height.

## Screenshots

These captures come from the game at 1440 × 900. The automated camera tour displays the frame rate and moves the player between locations to check each view.

| [Transport](Preview/Transport.png) | [Descent](Preview/Descent.png) | [Station](Preview/Station.png) |
| --- | --- | --- |
| ![Open ramp](Preview/Transport.png) | ![Free fall](Preview/Descent.png) | ![Supply case at Station 06](Preview/Station.png) |
| [Helicopter](Preview/Flight.png) | [Coast](Preview/Coast.png) | [Destruction](Preview/Destruction.png) |
| ![Helicopter cockpit](Preview/Flight.png) | ![Boat cockpit](Preview/Coast.png) | ![Building collapse](Preview/Destruction.png) |

## Project notes

This is a local single-player C++ game launched with Unreal's `-game` mode. It uses Unreal's empty Entry level. All soldiers, vehicles, equipment, architecture, docks, vegetation and landforms are created by code in `Source/Breaker`. Body motion and first-person movement are procedural. The game uses simplified hit volumes, vehicle dynamics, and structural damage. It has no network matchmaking or persistent inventory.

The [test notes](QA/README.md) describe the automated playthroughs and measurements.

The stereo music, ambience, engines and effects were synthesized for this project. The playable bank and materials are included. Optional authoring sources are in `Art`. Regenerating the bank needs Python with NumPy. The branch atlas also needs Pillow. The Unreal Python commandlet script bakes materials from the included textures.

### Photographic sources

The following textures come from [Poly Haven](https://polyhaven.com/license) under CC0.

- [Sunflowers (Pure Sky)](https://polyhaven.com/a/sunflowers_puresky) by Sergej Majboroda and Jarod Guest
- [Aerial Grass Rock](https://polyhaven.com/a/aerial_grass_rock) and [Coast Sand Rocks 02](https://polyhaven.com/a/coast_sand_rocks_02) by Rob Tuytel
- [Rocky Terrain](https://polyhaven.com/a/rocky_terrain) by Amal Kumar
- [Cracked Concrete](https://polyhaven.com/a/cracked_concrete) by Dimitrios Savva

The HUD uses fonts included with Unreal. No external 3D models, map assets or gameplay kits are used.
