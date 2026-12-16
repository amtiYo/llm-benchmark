# APEX weather observatory

The APEX set replaces the three old buildings at the type 3 site. Keep the
site elevation, axis and the through road. All lengths are metres. Relative
yaw is in degrees. Place the static buildings first with supplies off if
building a custom distribution. The axis of each local stair path is its
**building** heading.

## Building placement in the site frame

| Key | Site X | Site Y | Relative yaw | Size X × Y | Road approach in site frame |
| --- | ---: | ---: | ---: | --- | --- |
| `apex` | −8.5 | 20.5 | +90 | 24 × 24 | (−8.5, 8.15) |
| `forecast` | 5.5 | −19.25 | −90 | 21 × 31 | (5.5, −8.35) |
| `sonde` | −22.5 | −18.75 | −90 | 15 × 15 | (−22.5, −10.94) |
| `gauge` | 19.5 | 18.5 | +90 | 17 × 18 | (19.5, 9.56) |

The longest corner radius is under 40 m on the 43 m pad. Keep |site Y| < 8 m
clear of tall structures. This leaves the rover at (14, 3.85), the VTOL at
(26, 0), both road approaches and the overflight lane free. Omit street
wires and market stalls. Avoid obstructing a 3.6 m wide walkway from each
road approach to the nearest curb. All four entrances face local −X and
meet the centreline at local y = 0. Ground floors are at local z = 0.17.

## Independent moving pieces

These are single visual meshes without collision or supply points. Transform
the attachment point once by its parent building's yaw and world position.
Apply any spin about the attachment's local +Z axis. Remove the attachment
when its supporting part becomes inactive.

| Model | Host | Host slot | Local pivot X, Y, Z | Motion |
| --- | --- | ---: | --- | --- |
| `town_radar` | apex | 5 | (0, 0, 24.86) | Scan in yaw. Face local −X at angle zero. |
| `town_cups` | gauge | 1 | (2.823, 3.713, 15.08) | Spin in yaw with wind speed. |
| `town_aerostat` | sonde | 0 | (0, 3.744, 1.553) | Bottom of the radiosonde. Lift vertically through the open bay. |

For the radar a revolution in 14–22 s reads well from the road. The
instrument at the bottom of the balloon remains directly below its envelope.
Use small yaw changes while captive, at most 0.10 m of lateral drift under
the roof, and clear the bay before drifting with the wind. Once its origin
is above local z = 13 m the entire balloon is free. It may be retired in
the clouds when the forecast event has finished.

## APEX spiral stair

Use bounds X = 12 and Y = 12. The tower staircase is a square spiral.
Three intermediate landings each have a shelf for supplies to the outside
of the turn. Each flight has 21 risers of 0.22 and 21 treads of 0.44.
Along its travel direction it starts at −4.62 and ends at +4.62.
Walk through all corner waypoints. The supports are local part indices.

| Slot | X | Y | Z |
| ---: | ---: | ---: | ---: |
| 0 | −12.35 | 0 | 0 |
| 0 | −6.18 | 0 | 0.17 |
| 0 | −6.18 | −6.18 | 0.17 |
| 1 | 6.18 | −6.18 | 4.79 |
| 2 | 6.18 | 6.18 | 9.41 |
| 3 | −6.18 | 6.18 | 14.03 |
| 4 | −6.18 | −6.18 | 18.65 |
| 4 | −3.948 | −6.18 | 18.65 |
| 4 | −3.948 | −9.941 | 18.65 |

On the upper deck continue inside at x = −3.948 between the two side
doors, or use the open panoramic gallery outside the glazing. Keep the
intermediate upper landing at (−6.18, −6.18) as a waypoint in both routes.

| Slot | Role | Immediate dependents | Supply support |
| ---: | --- | --- | --- |
| 0 | Base | Whole assembly on collapse | Ground |
| 1 | Lower core and first flight | 2 | First landing |
| 2 | Central core and second flight | 3 | Second landing |
| 3 | Upper core and third flight | 4 | Third landing |
| 4 | Gallery, lookout and fourth flight | 5, 10, 11, 12 | Upper floor and lookout |
| 5 | Cap and turntable | Radar | |
| 6–9 | Ground walls | | |
| 10–12 | Weather room walls | | |

For supply height z, the approximate cut points for slots 0 through 4 are
2, 7, 11 and 16 m. A slot carries each complete flight and its top landing.

## Forecast operations hall

Use bounds X = 10.5 and Y = 15.5. Register one path per sign s in {−1, +1}.
Choose slot 2 for the west stair at s = −1, slot 3 for the east stair at
s = +1. The flights have the same rise and run as the tower.

| Slot | X | Y | Z |
| ---: | ---: | ---: | ---: |
| 0 | −10.9 | 0 | 0 |
| 0 | −6.18 | 0 | 0.17 |
| 0 | −6.18 | 11.74s | 0.17 |
| 2 or 3 | 6.18 | 11.74s | 4.79 |
| 1 | 6.18 | 0 | 4.79 |
| 1 | 3.18 | 0 | 4.79 |

Ground slot 0 supports all ground supplies. Main deck slot 1 supports all
upper supplies and has immediate dependents 4, 9, 10 and 11. Slot 4 is the
roof. Ground walls occupy slots 5–8, upper walls occupy 9–11. The two
stairs remain independent so players can continue via either wing.

## Launch shed and sensor yard

The `sonde` hangar uses the normal six slots in order of base, front,
back, west, east and roof. The `gauge` yard uses its own base, mast and
independent instrument groups. Neither requires a stair path. Ground
supplies are supported by slot 0 in both.

## Local entrances and paths

The default plot offsets leave an open strip at least 8.5 m deep on each
side of site Y = 0. Keep the two gaps of at least 5 m between the buildings on
each side of the road clear. The widest part of a moving assembly is the
radar. Its full rotation fits inside the 24 m square tower footprint.

| Building | Gate or connected route | Floor |
| --- | --- | ---: |
| apex | X through at y = 0, centred on x = ±9.02 | 0.17 |
| apex | Y through at x = 2.191, centred on y = ±9.02 | 0.17 |
| apex | Y through at x = −3.948, centred on y = ±8.517 | 18.65 |
| apex | Rear gallery opening at (8.517, 0) | 18.65 |
| forecast | X through at y = 0, centred on x = ±8.791 | 0.17 |
| forecast | Y through at each of x = −6.18 and x = 1.513 | 0.17 |
| forecast | Y through at x = 1.513, centred on y = ±6.641 | 4.79 |
| forecast | Main chart room at (3.174, 0) | 4.79 |
| sonde | X through at y = 0, centred on x = ±7.119 | 0.17 |
| sonde | West from (−4.191, −7.81) to (−4.191, 1.958) | 0.17 |
| sonde | East from (4.247, 7.81) to (4.247, 0) | 0.17 |
| gauge | Cross the gates at x = 0 or y = 0 | 0.17 |

On the APEX upper floor the octagonal console covers the origin. Approach
the rear window door through (3.957, 0). Reach that waypoint from the
central lane x = −3.948 via y = ±3.271. A full outdoor lap follows the
rounded rectangle |x|, |y| ≤ 10.555 with 3.99 m corner radii. Its patrol
line clears the outermost cache. The Forecast upper terrace can be crossed
through the rear doors by continuing the last path above to (1.513, 0).
A perimeter route goes through (6.18, ±8.879) and (−8.391, ±8.879).

## Supply supports

Each triplet of X, Y, Z in the manifest is in its building frame. The
following XY values are in exact manifest order. The Z value includes
the 17 mm placement allowance above the collision floor.

| Key | Slot | Z | Positions in order |
| --- | ---: | ---: | --- |
| apex | 0 | 0.187 | (−3.611, 5.864), (5.486, 3.023), (−2.038, −2.133), (5.926, −5.375) |
| apex | 1 | 4.807 | (8.248, −6.27) |
| apex | 2 | 9.427 | (6.27, 8.248) |
| apex | 3 | 14.047 | (−8.248, 6.27) |
| apex | 4 | 18.667 | (5.741, −3.757), (−1.986, 5.198), (9.428, 4.153) |
| forecast | 0 | 0.187 | (−3.354, −5.587), (5.266, −3.718), (−3.836, 2.638), (4.979, 4.352), (−2.671, −9.673), (−2.671, 9.673) |
| forecast | 1 | 4.807 | (2.845, −7.737), (2.974, 7.823), (−2.706, 4.251), (−3.648, −3.785) |
| sonde | 0 | 0.187 | (−2.972, −3.271), (3.737, −2.882), (5.663, 3.331), (−4.724, 4.621) |
| gauge | 0 | 0.187 | (−3.872, 4.867), (3.19, −3.267), (−3.778, −3.828) |

## Geometry checks

The site uses 39 mesh sets in seven prefabs, 117 RIP1 archives in all.
The 36 static sections carry the collision. All three moving instruments
are separate, with no collision. The combined cost across all seven is
168,893, 22,221 and 6,518 triangles at LOD 0, LOD 1 and LOD 2 respectively.
This includes all visible surfaces, dials, screens, labels and lights.

Run the following checks after revising a placement, hatch or flight.

```sh
.venv/bin/python Tools/Towns/build.py --staging apex radar forecast sonde aerostat gauge cups
.venv/bin/python Tools/Towns/check.py --staging apex radar forecast sonde aerostat gauge cups
```

The checks read the exported triangles at all distances. They test the gate
corridors, upper routes, case clearances and walking headroom. The ascent
tests include travel in reverse, parallel tracks 0.607 m either side of
each flight centre, loaded cases, loss of intervening walls, truncation of
the tower above a landing and loss of either return stair. The balloon bay
reserves x in [−2.553, 2.553], y in [1.191, 6.297], z ≥ 1.524. The moving
balloon, bridle and sensor fit inside a 2.444 m horizontal sweep radius.
