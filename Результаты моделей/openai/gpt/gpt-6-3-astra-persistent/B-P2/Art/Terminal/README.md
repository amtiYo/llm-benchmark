# Stazione Marittima di Porto Alba

Three thin concrete arches carry the glazed ticket hall and the sea-facing mezzanine. A fourth, lower arch shades the car lane. The station lettering wraps a suspended marquee between the flared piers. Inside, a hand-set ceramic seascape runs behind the ticket counters. A brass-trimmed terrazzo path splits at the departure board and leads to two open boarding gates. Caffè Levante overlooks the ferry berth from the upper timber deck.

The [materials sheet](materials.jpg) carries the Porto Alba sail, an original [Adriatic mural](mural.jpg), San Vero and Capo Lucia posters, Italian and English wayfinding, the café menu, printed tickets and a departure board listing *Vela Bianca*. The clock, schedule, gate readers and ticket machine screens are fixed artwork. The ceiling lights, indicator lamps and displays use the equipment shader's vertex emission channel.

## Coordinates

Centre the building on a level quay, with +X facing the water and Z = 0 slightly above grade. All positions are in local centimetres. Use one shared transform for all parts. The outer envelope spans X from −2189 to 2175, Y from −1980 to 1963.5 and Z from −66 to 1197. Allow 45 × 41 m in plan. The raised deck is at Z = 414. The ticket hall runs from X −1460 to 890 and Y −890 to 1550.

| Route | Local coordinates | Direction |
| --- | --- | ---: |
| Main entry | (−1460, 330, 0) | 180° |
| Boarding gate 1 | (890, −400, 0) | 0° |
| Boarding gate 2 | (890, 940, 0) | 0° |
| Arcade | (−700, 1550, 0) | 90° |
| Car lane | (−175, −890, 0) | −90° |
| Interior stair | (−1060, 418, 0) to (−1060, 1200, 414) | 90° |
| Outside stair | (144, 1742, 0) to (926, 1742, 414) | 0° |

Keep the drive-through open along +X, centred at Y = −1480. A 680 cm wide, 455 cm high envelope clears the structural collision from one end to the other. The striped limit bar carries a posted clearance of 4.50 m. Colour, finish and markings extend over the built-in asphalt strip.

## Runtime parts

Include `Terminal.inl` for `BWTerminal`. All 111 meshes use one equipment sheet named `Terminal`. The construction table uses the same `BWAero::FPiece` and `FBlock` data as the fort and aerodrome. There are 364 oriented or sloped blockers and 22 base walls. Each flight uses one ramp for movement, rails on two sides and 23 modelled risers. Small accessories such as tickets and cups follow their furniture.

| Name | Contents |
| --- | --- |
| `Terminal` and `TerminalCount` | Piece names, material, section and collision |
| `TerminalSpan` | Horizontal clearance and nominal height above grade |
| `TerminalRoofZ` and `TerminalDeckZ` | Highest fitting and main café floor |
| `TerminalDoors` | Five portal centres and outward yaw |
| `TerminalStairs` | Both stair endpoints with full widths |
| `TerminalLinks` | 70 directed dependencies from support to attached piece |
| `TerminalLights` | 13 optional pools of light, each with a parent mesh, local centre, suggested radius and warm or neutral colour |
| `TerminalLoot` | Fourteen tested sockets, with the upper lounge at index 2 |

The electrical service cabinet under the outside stair is `TerminalPower`. The 17 `TerminalPane*` groups are separate Glass parts linked to their supports. They use opaque, reflective outer faces with open views from the inside. The inner safety bands are visible until breakage. Use the single `TerminalLow` proxy while intact at long range. The [mesh catalogue](TerminalBounds.csv) lists every part with dimensions and collision count.

| Geometry | Triangles |
| --- | ---: |
| Near | 134,292 |
| Mid | 33,752 |
| Far | 9,269 |
| Intact proxy | 6,014 |

## Offline review

Blender proofs include [the site](Site0.png), [marquee](Land0.png), [passenger hall](Hall0.png), [mural](Tickets0.png), [boarding gate](Gate0.png), [car lane](Lane0.png), [quay](Clock0.png), [mezzanine](Bridge0.png), [café](Coffee0.png), [outside tables](Boardwalk0.png) and [broken frontage](PlazaBreach.png). The review scene uses fill lighting and a plain stand-in quay.

All geometry and texture fields are generated in this project. The terminal atlas is created with analytic grain, noise, drawn graphics and installed macOS fonts. The geometry tools share project code from `Art/People`, `Art/Coast` and `Art/Props`. The offline baker jointly shades the parts before writing separate meshes. Close geometry and the atlas go to `Content/Models`. Lower levels go to `Art/World/LOD`. Reimport changed assets through the project asset build.

Run from the project root using the local Python environment, the project's offline AO baker and Blender. Omit `--atlas` for geometry-only changes.

```sh
export TMPDIR="$PWD/.local/tmp"
.local/py/bin/python Art/Terminal/build.py --atlas
.local/py/bin/python Art/Terminal/validate.py
clang++ -std=c++20 -Wall -Wextra -Werror -o Art/Terminal/smoke Art/Terminal/smoke.cpp
Art/Terminal/smoke
Art/Terminal/render.sh Site Land Port Hall Coffee
Art/Terminal/render.sh Site --proxy
Art/Terminal/render.sh Plaza --breach
```

Validation covers all 334 BWM files, the texture tiles, unit normals, active UVs, material ranges, nonzero triangles, matching part names, LOD ordering and the dependency graph. A 36 cm radius, 182 cm tall body traverses the hall, gates, both staircases, outside arcade and mezzanine. The vehicle envelope is sampled across its full width. A separate 15 cm grid checks connectivity to both stair landings and all loot sites. The standalone smoke test includes the generated header and verifies its C++ arrays.
