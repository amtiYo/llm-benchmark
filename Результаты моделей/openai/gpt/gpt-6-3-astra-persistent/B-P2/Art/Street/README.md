# Six shops for the coast road

The [trade sheet](materials.jpg) holds the signage, dated shop marks, illustrated tiles, full-size notices, menus, paperbacks, newsprint, stock labels and surface grain for the whole set. One 4096² texture serves every level of all six shops. Texture fields, graphics and geometry are original work generated with project code and macOS fonts.

| Index | Business | Detail | Near | Mid | Far | Proxy |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 0 | [Forno Riva](FornoStreet0.png) | [Oven and peels](FornoSide0.png), [bread bench](FornoWindow0.png), oak trays, open baskets | 44,664 | 7,908 | 2,002 | 1,409 |
| 1 | [Alimentari La Cesta](CestaStreet0.png) | [Fruit crates](CestaCounter0.png), [scales and olive oil](CestaWindow0.png), citrus tiles, hand truck | 39,726 | 8,186 | 1,640 | 998 |
| 2 | [Pescheria Cala](CalaStreet0.png) | [Open fish window](CalaDisplay0.png), [ice bed](CalaSide0.png), pots and floats, refrigeration | 34,480 | 10,192 | 2,072 | 1,322 |
| 3 | [Ferramenta Berto](BertoStreet0.png) | [Pegboard tools](BertoWindow0.png), [pipe stock](BertoSide0.png), compressor, cable reels | 33,556 | 5,784 | 1,744 | 1,064 |
| 4 | [Libreria Levante](LevanteStreet0.png) | [Printed books](LevanteCounter0.png), [desk lamp](LevanteWindow0.png), newsstand, postcards, reading seat | 27,076 | 7,771 | 1,961 | 1,368 |
| 5 | [Gelateria Sole](SoleStreet0.png) | [Sorbet case](SoleCounter0.png), [bistro tables](SoleWindow0.png), wafer stacks and ceramic sundae | 43,028 | 10,786 | 2,615 | 1,332 |

## Integration

Use the `BWStreet::Shops` catalogue in `Street.inl` with `ShopCount` or the `ETrade` indices above. A shop replaces four 340 cm front ground-floor bays of a width-4 Casa, at either depth. Keep the existing floor, ceiling, side and rear walls, rear stair, front corner posts, drain pipes and first balcony. The local origin is the centre of the facade on the finished floor. +X looks outside. Place each part with that same transform. For the existing district builder this is `P.Child(D,0)` at ground-floor height. The basic wall is 26 × 1360 × 315 cm. `StreetEntrance` is at (0,−170,0), `StreetDoorYaw` is 0. Register this portal once.

- Replace the four original front wall calls, ground-floor furnishings, front supply and exterior awning at this frontage.
- Omit the shallow single-floor transverse divider if applying this conversion to a width-4 two-bay bungalow. Keep the depth-3 rear partition with doors at ±510. The deep rear supply remains available in the utility rooms.
- The pavement lies at −13 cm. Low curbside details reach less than 114 cm from the wall centre. The overhanging sunshades extend at most 189 cm, with hem heights over 200 cm. Leave the shop entrance clear.
- The interval from −585 to −18 cm along X accommodates the retail fit-out. The main transverse lane crosses at X ≈ −308. Rear routes and stair alignment are illustrated by the [shallow bakery plan](FornoPlan0.png) and [fish shop plan](CalaPlan0.png).

Each `FShop` exposes the sign name, key, equipment atlas, intact proxy, and the following arrays and counts.

| Field | Use |
| --- | --- |
| `Pieces`, `Count` | 22–24 independently breakable parts using `BWAero::FPiece`, with four load-bearing walls and separate glass panes |
| `Links`, `LinkCount` | Directed parent to child damage links for windows, equipment and attached signs |
| `Lights`, `LightCount` | 4–5 suggested light centres, radii, parent parts and warm or neutral temperature flags |
| `Power` | Name of the electrical meter assembly inside the entrance jamb |
| `Loot`, `LootCount` | Three reserve positions on the ground floor, each at Z = 1 cm |
| `Span` | Full mesh span including sunshades, displays and pavement furniture |

`Proxy` is one combined distant exterior for an intact shop. It contains the facade, curb furniture and awnings. It excludes the residential shell and interior contents. Hide only the shop pieces when using the proxy. Damaged shops retain the per-piece lower levels so a missing wall or window stays open. Glazing uses an exterior reflective face with visible inner decals. The glass panes are separate from the surviving jambs and mullions.

## Build and verification

Run from the project root using the local Python environment, the infantry AO baker and Blender. Preview mode writes to `Art/Street/proof` and `proof.png`. Use `--publish --atlas` to replace game assets and regenerate the C++ tables.

```sh
export TMPDIR="$PWD/.local/tmp"
.local/py/bin/python Art/Street/publish.py --atlas
.local/py/bin/python Art/Street/validate.py
Art/Street/render.sh Street Counter Window --keys Forno Cesta
.local/py/bin/python Art/Street/publish.py --publish --atlas
.local/py/bin/python Art/Street/validate.py --game
clang++ -std=c++20 -Wall -Wextra -Werror -O2 Art/Street/smoke.cpp -o Art/Street/smoke
Art/Street/smoke
Art/Street/render.sh Street Counter Window --game
Art/Street/render.sh Plan --game --depth 2
Art/Street/render.sh Street --game --proxy
```

[StreetBounds.csv](StreetBounds.csv) lists every runtime piece. The offline checks exercise all 420 geometry files, the 100 texture islands, box ordering across detail levels, support links, side sills, clear passage for a 36 cm radius, 182 cm tall body, and all 18 loot positions. A 6 cm flood-fill covers the shallow stair and deep partition cases. The review scenes use the original Casa wall, balcony and stair geometry with plain placeholder finishes on the residential shell. They are headless Blender proofs.
