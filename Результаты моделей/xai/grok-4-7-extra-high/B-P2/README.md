# Ashen Coast

A first-person battle royale on a coast that is built again for every match. You drop from a transport, loot, and fight until one soldier is left. Northreach and Halcyon are already at war with each other. You are Reed Vale, an independent contractor. They will shoot you. They will also shoot each other.

## Play

```bash
./run.sh
```

The script builds the game if the source is newer than the last binary, then launches the latest playable version. Add `--mute` to start with the audio device disabled. A fixed island can be requested with:

```bash
./run.sh -Seed=18421
```

The same seed rebuilds the same coast, including after a restart from the end screen.

## Controls

| Action | Key |
| --- | --- |
| Move | W A S D |
| Look | Mouse |
| Jump, vault, climb out of water, deploy chute, helicopter up | Space |
| Start the drop, and play again after the match | Enter or Space |
| Sprint, and hold breath while aiming | Left Shift |
| Crouch, slide if you are already sprinting | Left Ctrl |
| Fire | Left mouse |
| Aim | Right mouse |
| Reload | R |
| Pick up, swap, enter or leave a vehicle, revive | F |
| Grenade | G or 4 |
| Heal or revive yourself | H |
| Fire mode | X |
| Cut the parachute | C |
| Lean | Q and E |
| Flashlight | T |
| Ping | Middle mouse |
| Weapon slots | 1 2 3 |
| Inventory | Tab |
| Map | M |
| Pause | Esc |

On the ground and in a boat, W and S are the throttle, A and D steer, and Space is the brake. In the helicopter, the mouse pitches and yaws, W and S change collective, and A and D roll. The transport does not wait. Walk off the ramp or press Space.

A sidearm is already on you. Everything else is on the ground, in buildings, or under a supply crate. Armor stops a body shot until it is gone. A helmet stops one headshot. Outside the ring you bleed. Downed soldiers can be revived by a squadmate, or by a bandage if that soldier is you.

## Notes

Buildings come apart. Shells and rockets leave craters. The ring closes in six steps, and the coast changes with the seed: hour, weather, roads, and who landed where. Twenty-four soldiers drop with you, in squads of three.

Textures of terrain, walls, cloth, and metal are photographs from Poly Haven, used under CC0. https://polyhaven.com
