# Atlantic public buildings

Each of the three additions replaces one existing plot at the original grade,
origin, yaw and scale. The façade faces local −X. All numbers are in metres.
The first floor is at **z = 0.17**. Keep the host's ordered five supply anchors
and the existing selection rules. Apply the standalone `dress_clinic` kit only
to the original clinic. The new buildings each include their own furnishings.

| Key | Host | Size X × Y × height | Boxes | Near / middle / far triangles |
| --- | --- | --- | ---: | --- |
| `library` | clinic | 12 × 16 × 6.5 | 80 | 26,609 / 3,509 / 860 |
| `ferry` | clinic | 12 × 16 × 6.5 | 74 | 23,963 / 2,795 / 860 |
| `citrus` | depot | 13 × 17 × 8 | 95 | 30,966 / 3,182 / 784 |

Destruction parts keep their ordering and roles. Slot 0 supports all
supplies. The front, back, west and east walls occupy slots 1–4. Slot 5
owns the roof and the shaped landing surfaces. Fixtures, including the
static clock, ticket windows, bookshelves and sorting belt, belong to the
adjacent structure. No moving parts, stairs or attachment actors are required.

## Doorways

The location in the table is the aperture centre at the exterior surface.
Soffit is the absolute z of the bottom of the lintel.

| Plot | Door | Centre X, Y | Width | Soffit |
| --- | --- | --- | ---: | ---: |
| library, ferry | Front | −4.758, −1.419 | 2.633 | 3.167 |
| library, ferry | Rear | 5.382, −1.419 | 2.244 | 2.915 |
| library, ferry | Side | 0.281, −7.3535 | 2.104 | 2.960 |
| citrus | Front loading | −5.903, −1.767 | 4.946 | 4.501 |
| citrus | Rear loading | 5.903, −1.767 | 4.946 | 4.501 |
| citrus | Front personnel | −5.903, 4.516 | 2.088 | 2.911 |
| citrus | Side personnel | 0, 7.902 | 2.217 | 3.119 |

## Circulation

* **Library and ferry station.** Stay on y = −1.419 for direct travel
  between the front and back. From the side door continue to (0.281, −5.248),
  turn to (1.318, −5.248) and continue to (1.318, −1.419). This dogleg
  remains clear even when all five anchors hold full-size cases.
* **Library.** The shaded reading arcade is on +Y. Reach it through two
  openings at (−2.182, 4.2695) and (2.761, 4.2695). A continuous loop past
  the desk runs along x = −1.577 to y = 5.351, across to x = 2.064 and
  back down to the main aisle. The copper roof forms two slopes leading
  to a valley over the entrance. The lower trellis has its own support.
* **Ferry station.** Place near a harbour or waterfront. The harbour clock
  faces −X, the departures board faces the main entrance, and the passenger
  counter faces −Y. A player landing on the vault can cross to the flat roof
  along x = −0.617 without meeting the vent or clock housing.
* **Packing shed.** The original loading centreline is y = −1.767.
  The mesh and collision leave 4.886 m of clear width through the shed
  from z = 0.231 to 4.471. A pedestrian can pass five full-size cases
  at y = −3.016. From the personnel entrance continue to (0, 4.516),
  then along x = 0 to the side exit. To reach the loading lane, turn at
  (0, 0.124), then (−1.211, 0.124), then (−1.211, −3.016).
  The fruit line runs down the −Y side. The three broad pitches are each
  walkable. Their steep glazed faces are real drops.

## Offline verification

```sh
.venv/bin/python Tools/Towns/build.py --staging library ferry citrus
.venv/bin/python Tools/Towns/check.py --staging library ferry citrus
```

The standard checker verifies the RIP1 archives, winding, half-precision
UVs and supplies. `civic_test.py` compares the original slabs, layouts,
ordered anchors, roles and lintels. It tests all three LODs for intrusions
into the apertures, main lanes, cache volume and standing headroom. It walks
the loaded routes in both directions, repeats them with only the slab
remaining and checks eleven two-way landing routes. The loaded test and
Blender views conservatively use a full case at every anchor.

Representative Blender renders in `Saved/Tests/Towns` include
`library_Folio.png`, `library_Stacks.png`, `library_Court.png`,
`ferry_Marina.png`, `ferry_Sala.png`, `citrus_Valle.png`,
`citrus_Harvest.png`, `citrus_Scale.png` and `citrus_Packing.png`.
