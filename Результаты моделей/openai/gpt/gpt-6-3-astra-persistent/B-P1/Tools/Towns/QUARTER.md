# The old quarter

These are independent replacements in the ordinary town plot selection. All
coordinates are local metres, before applying the plot's yaw. The main front
always faces −X. Keep the existing slab and grade origin. Every ground floor
is at **z = 0.17**. The first six destruction slots follow the normal order
of base 0, front 1, back 2, west 3, east 4 and roof 5. All supplies are on
part 0. Remove the whole assembly on collapse.

| Key | Host plot | Envelope X × Y × height | Ground / upper supplies | LOD0 / LOD1 / LOD2 triangles |
| --- | --- | --- | --- | --- |
| post | casita | 11 × 14 × 8.5 | 3 / 2 | 46,370 / 6,407 / 1,442 |
| fisher | cabana | 9 × 10 × 5.5 | 4 / 0 | 29,867 / 2,860 / 597 |
| bakery | villa | 11 × 14 × 7 | 5 / 0 | 40,084 / 4,391 / 834 |

The slab collision, supply array and supply ordering match each host
exactly. Positions include the original few millimetres of extra support
height over the floor. Retain the house selection's existing chest rules.

| House | Front −X, centre and width | Rear +X, centre and width | Flank, centre and width |
| --- | --- | --- | --- |
| post | (−3.324, 0), 2.340 | (4.756, 0), 2.131 | −Y (1.917, −6.041), 2.149 |
| fisher | (−2.534, 0), 2.167 | (3.647, 0), 2.826 | −Y (1.541, −4.202), 1.846 |
| bakery | (−3.214, 0), 2.318 | (4.584, 0), 2.059 | +Y (1.293, 5.961), 1.983 |

All ground front and rear openings share a clear line at y = 0. In particular
the fisher rear portal is wider to accommodate the case near (2.689, 0.478).
For routes that avoid the open or closed case completely, approach that rear
portal along y = −0.633. At the bakery, use the +Y side for the corner
facing a second street or a café terrace. Keep that opening clear of fencing.

## Correos and the apartment

Use the existing casita stair logic. The entire stair assembly, the return
from the landing through the east wall, and the upper floor and balcony are
in part 0. The east wall carries the sorting boxes and apartment seating. No
wall or roof part supplies the upper walking plane.

* Approach (−6.070, 5.777, 0). The stair rises along +X from −4.905 to
  1.355 over 18 equal steps with 0.195 m rise. The treads run between
  y = 4.968 and 6.651.
* The landing extends to x = 4.836 at z = 3.680. Turn at
  (3.062, 5.777, 3.680) and walk towards −Y. The apartment door faces
  +Y at (3.062, 4.757), width 2.176.
* Stay at z = 3.680. Reach the case at (3.077, 1.292) or steer around it
  via (3.062, 2.573), (1.673, 2.573), (1.673, 0).
* Cross the apartment to the balcony through the −X door at (−3.324, 0),
  width 2.261. Turn at (−4.170, 0) for the supply at (−4.170, −3.778).
  The balcony rail, planters and drying sheets leave this passage clear.

## Short-range interiors

Use these **only on the original hosts**. Give each kit its host's exact
world origin, yaw and scale. The table names the destruction slot that owns
both the fixtures and their supports. Retire a kit with that part or on
building collapse. These are one-draw visual details, with no collision
and no supply points. A suggested cut-off is 25–30 m. LOD1 and LOD2 reduce
each set to two triangles fully concealed inside its support wall.

| Kit | Host | Support | LOD0 triangles | Anchors |
| --- | --- | --- | ---: | --- |
| dress_clinic | clinic | east 4 | 2,428 | Desk at (0.724, 1.7775, 1.234) and cots below y = 7.0995 |
| dress_villa | villa | back 2 | 2,806 | Kitchen counter at (4.213, −3.644, 1.142), wall x = 4.594 |
| dress_cabana | cabana | west 3 | 2,123 | Chart table at (0.614, −3.5485, 1.1345), wall y = −4.0765 |

## Offline verification

Run the following at the project root to regenerate the additions in staging
and check those files without modifying the live inventory.

```sh
.venv/bin/python Tools/Towns/build.py --staging post fisher bakery dress_clinic dress_cabana dress_villa
.venv/bin/python Tools/Towns/check.py --staging post fisher bakery dress_clinic dress_cabana dress_villa
```

The standard checker verifies the full archive structure, winding, half
precision UVs, plot bounds, collision and supply clearance. The additional
tests in `quarter_test.py` require the original slab and ordered supply points,
two-way stair access after wall loss, overhead clearance, front/rear and
flank approaches and paths both ways with all possible cases present. Each
case is conservatively modelled as a 1.22 m square. Twelve probes verify the
actual contact planes of desk and bedside fixtures, the kettle, herb pot,
wall shelves and chart. Every lower-LOD backing must be inside one collision
box on the matching original wall.

Look-development views in `Saved/Tests/Towns` include `post_Correos.png`,
`post_Gallery.png`, `post_postal_g.png`, `fisher_Mare.png`, `fisher_tide_g.png`,
`bakery_Miga.png`, `bakery_pan_h.png`, `dress_clinic_WardC.png`,
`dress_villa_Kitchen.png` and `dress_cabana_Tides.png`. These are offline
previews of the exported geometry. The three exterior views include all
possible supply cases at once to check sightlines.
