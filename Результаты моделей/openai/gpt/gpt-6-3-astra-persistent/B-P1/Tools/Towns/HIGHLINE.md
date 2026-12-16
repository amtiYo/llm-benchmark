# Highline airfield

All coordinates are in metres, relative to the designated model's centre in
plan, and all angles are in degrees. Place the control tower at (40, −22) and
the passenger terminal at (20, −22), both yaw −90 relative to the airfield.
Their front doors face the clear east–west strip from the south. The local
building axes point into the door (+X) and to the right as seen from outside
(+Y).

## Tower

The following path uses local floor heights. It ends on the open front
catwalk after arriving in the control room. A 20-step flight rises 4.2 m,
between x = −3.8 and x = +3.8. Each landing has a full-width turning space
centred on |x| = 5.04. Each tread has 0.38 m of run and a rise of 0.21 m.

```text
   x       y      z
-8.80    0.00   0.00
-5.04    0.00   0.17
-5.04   -1.28   0.17
 5.04   -1.28   4.37
 5.04    1.28   4.37
-5.04    1.28   8.57
-5.04   -1.28   8.57
 5.04   -1.28  12.77
 5.04    1.28  12.77
-5.04    1.28  16.97
-5.04   -1.28  16.97
 5.04   -1.28  21.17
 5.04    1.28  21.17
 0.00    1.28  21.17
-4.96    1.28  21.17
-4.96    0.00  21.17
-7.32    0.00  21.17
```

All stair flights and landings live in the first five parts. The seven wall
sections can drop independently without making the route impassable.

| Index | Name | Role | Immediate dependents | Supported caches by local z |
| --- | --- | --- | --- | --- |
| 0 | base | base | whole tower | z < 1 |
| 1 | lower | roof | 2, 5, 6, 7 | 1 ≤ z < 10 |
| 2 | upper | roof | 3, 8, 9 | 10 ≤ z < 19 |
| 3 | cab | roof | 4, 10, 11 | 19 ≤ z |
| 4 | cap | roof | beacon | |
| 5 | entry | wall | | |
| 6 | west | wall | | |
| 7 | east | wall | | |
| 8 | gallery | wall | | |
| 9 | spine | wall | | |
| 10 | glazing | wall | | |
| 11 | brow | wall | | |

## Independent accessories

| Name | Nominal size X × Y × Z | Placement |
| --- | --- | --- |
| tower | 18 × 16 × 30 | Control room at z = 21.17 |
| terminal | 14 × 18 × 8 | Single level |
| beacon | 2.4 × 1.2 × 1.1 | Mount at tower-local (0, 0, 26.28), spin round +Z |
| mast | 1.4 × 1.4 × 8 | Leave a clear 4 m overhead radius |
| sock | 7.6 × 1.4 × 1.5 | Mount at mast-local (0, 0, 7.36), tail extends downwind along +X |
| tug | 3.4 × 1.8 × 2 | Nose to +X |
| cart | 3.4 × 1.8 × 2 | Hitch faces +X, origin at tug-local (−3.4, 0, 0) |
| lights | 1.4 × 1.8 × 1.2 | Aim towards incoming traffic at −X |
| sedan | 4.8 × 2.1 × 1.7 | Parked with nose to +X |

Signs face −X. The default `turn`, `guide_air` and `guide_port` point to the
viewer's right (+Y). Append `_left` for the mirrored indication towards −Y.
The `give_way` triangle is independent of route direction.

| Sign | Full size | Post positions |
| --- | --- | --- |
| give_way | 0.5 × 1.5 × 2.9 | Centre |
| turn, turn_left | 0.5 × 1.6 × 3 | Centre |
| guide_air, guide_air_left | 0.5 × 3.8 × 3.35 | y = ±1.209 |
| guide_port, guide_port_left | 0.5 × 3.8 × 3.35 | y = ±1.209 |

Keep both poles of each large guide sign off the driving lanes. Its board sits
2.178 m above the verge, allowing a pedestrian to pass through the middle.

## Terminal

The standard destruction order is base, front, back, west, east and roof.
The first part carries five optional caches, all at z = 0.187. All entrances
and the interior have one continuous floor at z = 0.17.

The front and rear doors line up at y = 0. A through-walk from (−7.573, 0)
to (7.527, 0) passes both sets of signs. Turn into the side door from
(−0.736, 0) along +Y to (−0.736, 9.344) towards the control tower.
The roof is landable and has stepped collision along the wings. There is no
internal roof stair in the terminal.

An optional integration test follows both complete routes and the route
round the luggage carousel in `Tools/Towns/check.py`. The same test follows
the entire control tower climb, intermediate gallery and control cabin ring
with or without the seven wall sections.

## Vehicle props

All three wheeled models are static. Give the tug and its trailers matching
yaws on a level patch. Place trailer N at the tug-local offset (−3.4 N, 0, 0).
The front eye of a cart is at x = 1.699 m and the rear pin of both vehicles
is at x = −1.701 m. Allow an extra 0.1 m at the ends for the hardware.
The tractor and carts can be removed separately. Both an individual tractor
and a two-cart train can be previewed.

The old sedan leans onto its right front tyre. The missing side pane, the
creased rear door and the largest windshield crack are visible from local +Y.
The tyre, body and broken-window edges are fixed geometry. A reduced set of
solid boxes covers the body and roof.

## Regenerating the airfield

The first line below builds only the Highline files. The check command reads
the entire production library. Preview commands use the exported meshes.
The assembled preview groups details into a compact display of the kit. The
game chooses their final positions around the runway.

```sh
.venv/bin/python Tools/Towns/build.py tower terminal mast sock beacon lights tug cart sedan turn turn_left give_way guide_air guide_air_left guide_port guide_port_left
.venv/bin/python Tools/Towns/check.py
Tools/Towns/preview.sh tower --airfield --wide --yaw 26 --elevation 17 --sun 37 --res 1344 --suffix _campus
Tools/Towns/preview.sh tower --wide --eye 4.989 1.275 22.87 --target -.13 2.533 22.44 --fov 88 --suffix _control
Tools/Towns/preview.sh terminal --wide --eye -3.659 -.906 1.819 --target -.182 2.124 2.337 --fov 102 --sun -33 --suffix _hall
Tools/Towns/preview.sh tug --airfield --wide --yaw -111 --elevation 12 --sun -113 --suffix _train
Tools/Towns/preview.sh sedan --wide --yaw -132 --elevation 15 --sun -102 --suffix _coast
```

The stair and roof probes use solid collision. At each rendering distance
the validator also clips the actual archive triangles against headroom along
the paths, standing volumes around each cache and the main approaches. The
two pole-mounted direction boards preserve the passage between the posts.
The validator checks each arrow tip against its intended side and verifies
that neither moving accessory can create a stationary collision obstacle.
