# SALIENT

A first-person battle royale set in a modern war. 64 soldiers jump from a transport plane over an island that is generated again for every match. One walks away.

```
./run.sh
```

That starts the newest playable build, full screen. Your settings and best results are kept between sessions.

## How a match goes

1. You start in the hold of a transport plane. The ramp opens, and you choose when to jump.
2. Steer in free fall, open the parachute, land where you want.
3. Loot buildings: weapons, optics, suppressors, grips, lasers, plates, grenades, medical kit, gas mask, night vision, radios.
4. Gas closes in on a new safe area again and again. Without a mask you do not last long in it; with one you last as long as the filter does.
5. Last survivor wins. If you are killed, you can watch the rest of the match or go straight to a new island.

## Controls

### On foot

| Key | Action |
| --- | --- |
| W A S D, mouse | Move, look |
| Shift | Sprint; hold breath while aiming through a scope |
| Space | Jump, vault, climb; leave the plane; open the parachute |
| C or Ctrl | Crouch; slide while sprinting |
| Z | Go prone |
| Q / E | Lean left / right |
| Left mouse / right mouse | Fire / aim |
| R | Reload |
| B | Fire mode |
| 1 / 2 / 3 | Choose weapon |
| Mouse wheel | Next weapon; zoom of a variable scope while aiming |
| F | Pick up, open, get in or out |
| G | Throw grenade |
| H | Next grenade type |
| V | Knife / rifle butt |
| 4 / 5 / 6 | Bandage / trauma kit / armour plate |
| X | Gas mask on or off |
| N | Night vision |
| L | Weapon light |
| T | Call in the radio strike you carry, where you are looking |

### Vehicles

| Key | Action |
| --- | --- |
| F | Get in or out |
| F1 – F4 | Change seat |
| W A S D | Drive |
| Space | Brake (ground); climb (helicopter) |
| Ctrl | Descend (helicopter) |
| Helicopter: W A S D, mouse | Tilt; the nose follows the mouse |
| Jet: W / S, A / D, mouse | Throttle, roll, steer |
| Left mouse / E | Main weapon / second weapon |
| 1 / 2 / 3, mouse wheel | Choose weapon or shell |
| R | Reload |
| Right mouse | Gun sight / zoom |
| X | Flares or smoke screen |
| V | Inside / outside camera |
| L | Lights |

### Everything else

| Key | Action |
| --- | --- |
| M | Map; click to set a marker |
| Tab | Inventory |
| P | Photo mode: W A S D, Q / E and the mouse fly the camera, Shift is faster, Enter saves the picture in the `Photos` folder |
| Esc | Pause |

## Options

The menu has match setup (number of opponents, skill, weather, time of day, island number) and options for graphics quality, view angle, mouse, sound and more. Typing an island number gives you the same island again.

If the picture ever feels slow, lower the graphics quality one step. The game scales its resolution by itself to hold 60 frames per second.

## Changing the game

The project is `Salient/Salient.uproject` (C++ in `Salient/Source/Salient`). `Tools/pack.sh Shipping` builds a new version, starts it once as a test, and only then replaces the one that `./run.sh` launches. `SALIENT_DEV=1 ./run.sh` runs the project from the Unreal Editor binaries instead.

## Credits

Weapons, vehicles, buildings, plants, uniforms, equipment, effects, the island and the game code were made for this game. The bodies under the uniforms and the basic soldier movement come from the template characters that ship with Unreal Engine. Textures and recorded sounds come from free libraries; every author and licence is listed in `CREDITS.md`.
