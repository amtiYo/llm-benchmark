# Ponte Alto

Original artwork and placement data for the Scoglio Alto crossing. Include `Airbase.inl` before `Crossing.inl`. All 95 models share the `Cross` atlas. The engine can use one material for the entire crossing. Piece materials and categories in the header identify the damage response.

## Placement

The origin is on the asphalt at the start of the module. Dimensions use centimetres. X advances along the road, positive Y goes right. The two lanes run from Y −350 to 350. Concrete barriers sit at Y ±364. The open-grating walks are centered on Y ±431 with walking surface Z 5. The trusses occupy the outside shoulders near Y ±502. Lamp positions, gull perches and suggested loot points are available as `BWCrossing::Lights`, `Perches` and `WalkLoot`.

| Function | Length or placement | Pieces | Boxes | Near triangles | Distant triangles |
| --- | --- | ---: | ---: | ---: | ---: |
| `Fixed(0)` | 2400 | 36 | 86 | 44,372 | 2,332 |
| `Fixed(1)` | 2400 with street lamps | 38 | 90 | 46,974 | 2,668 |
| `Ramp()` | 1200, straight | 14 | 20 | 13,552 | 632 |
| `Pier()` | X 0 at deck joint | 6 | 6 | 8,204 | 844 |
| `Foot()` | 600 downward | 1 | 2 | 240 | 56 |
| `Pivot()` | X 0 at hinge | 11 | 11 | 10,332 | 1,326 |
| `Switch()` | Standalone control station | 1 | 1 | 1,804 | 224 |

Each `FModule` exposes its piece array, count, combined distant mesh, center and half size. Its individual piece meshes and collision boxes share a single local frame. Both incline and scale can be applied to the entire ramp. Support modules are separate. Place one pier at each shared seam and add foot extensions starting at Z −1160, stepping down 600 each time. The short maintenance ladders stop beneath the headstock. Their rungs and landings are visual details.

## Damage

Every fixed bay spans 600 cm. Its nine pieces are the left lane, barrier, walk and truss, the matching right-side components, and a transverse frame. The ramp omits the trusses for seven pieces per bay. `BayIndex(pieceIndex, isRamp)` gives the bay or −1 for an attachment. The lighted variant appends two fittings above the central joint. Drop these with their truss supports. A damaged span needs the separate surviving pieces to show holes correctly.

For a missing adjacent slab, use `FracturePose(bay, side, edge, low)` on its surviving neighbor. The side is −1 for left and +1 for right. Edge indices 0, 1, 2 and 3 face +X, −X, +Y and −Y. This call returns an `FMoving` in the same frame as the deck. It adds chipped concrete, bitumen, severed conduit and reinforcing rods. Remove the decoration if its parent slab detaches. These visual edges need no added collision.

## Navigation opening

Replace one fixed span and its two supports with a double-leaf opening and two `Pivot()` modules. Use `PivotPose(0)` and `PivotPose(1)` relative to the opening. The second transform already includes the 180° turn. Set the control cabinet at `SwitchMount()` relative to either pivot. Its interaction point `SwitchContact()` is relative to the cabinet.

`Pose(opening, gateOpen, low)` returns ten span-relative parts in pairs. Slots 0–1 are leaves, 2–3 are striped gate arms, 4–5 are cylinder housings, 6–7 are rods and 8–9 are signal heads. Apply each part's transform directly to the bridge root. Normalized opening runs from level to 65°. Gate travel runs from horizontal to 89.92°. Lower the arms before raising the leaves. On closing, return the leaves to level before raising the arms. The signal meshes switch between stop, caution and go. The optional `ClosedLow` and `OpenLow` meshes combine all ten moving pieces at the two endpoint configurations. Each costs 4,828 triangles. Keep the two static pivots in place.

The leaf collision box extends from X 0 to 1200, Y ±486 and Z −84 to 0 in leaf space. Its top follows the road. Rails and the lower hydraulic fittings extend beyond this simplified deck collision. The other moving part bounds are local to each model. Each hydraulic assembly contains two linked cylinders, one on either side of the channel. The combined bounds are useful for culling. For precise contact use two narrower volumes centered at local Y ±277.

## Regeneration and checks

The mesh generators reuse the project's original geometry and inspection utilities from `Art/Motor`. From this folder, run the following with the project's Python environment.

```sh
set -e
for script in metadata.py cross_sheet.py fixed.py gatehouse.py supports.py lift.py fractures.py
do
    ../../.local/py/bin/python "$script"
done
../../.local/py/bin/python mechanics.py
../../.local/py/bin/python review.py
```

The first loop writes the generated header, atlas and models. The standalone checks compile a small geometry harness in `.cache` using Clang. They verify the BWM geometry, 64 fracture placements, 8,004 paired motions, 42,187 road and channel contact samples, and 522 complete near and distant mesh poses. The navigation check sweeps the game's Lucerna at water Z −980 with lateral drift and swell. `review.py` writes offline previews to `.cache` and accepts the groups `fixed`, `supports`, `lift`, `channel` and `broken`.

