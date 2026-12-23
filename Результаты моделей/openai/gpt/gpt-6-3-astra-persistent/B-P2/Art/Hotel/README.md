# Hotel Miralba

An abandoned 1968 holiday resort stands on the high ground. Terracotta fins wrap the twin stair towers, with long ribbons of ceramic tile beneath the bowed balconies. The covered drop-off has an oval opening in its roof. A bronze service bell, numbered brass keys, guest lists and a dolphin mosaic remain behind the reception desk. The hotel band left its piano and speakers on the stage beside the dry swimming pool. Cases, a folded breakfast buffet and improvised evacuation notices mark the route to the extraction pad.

[Front](Site0.png) · [Rear garden](Garden0.png) · [Drive](Drive0.png) · [Lobby](Lobby0.png) · [Reception](Mural0.png) · [Restaurant](Restaurant0.png) · [Guest room](Room0.png) · [Corridor](Hall0.png) · [Lido](Pool0.png) · [Bandstand](Stage0.png) · [Rooftop](Crown0.png) · [Distant silhouette](SiteProxy.png)

These offline Blender previews show the authored meshes on a plain surface. Terrain, vegetation, daylight, nearby props and loot are placed by the island simulation.

## Placement

Use a single transform centred at the lobby floor, +X towards the drop-off lane and −X towards the garden. All measurements are in centimetres. The rendered footprint is X −3680.5…3528, Y −2722.60…2722.60, Z −68…2350. The skirt below the paving accommodates terrain slightly below grade. Keep X 2020…3000 clear of external props through Y ±1410. Vehicles have 390 cm overhead clearance under the canopy.

| Entrance | Position | Outward yaw |
| --- | --- | ---: |
| Main | (1560, 0, 0) | 0° |
| Lido | (−1250, 0, 0) | 180° |
| North stair | (594, 2678, 0) | 90° |
| South stair | (−594, −2678, 0) | −90° |

Both stair towers reach all five occupied floors at 0, 456, 816, 1176 and 1536, then the open roof at 1896. Each 242 cm wide run climbs between X −380 and 380 at Y ±2470, heading towards positive X on the north stair and negative X on the south. The private terraces face the driveway and pool. The upper floor has a setback with pergolas, benches and a view over the canopy. A closed plant room contains the lift machinery. The helipad centre is (−326, 0, 1896).

The 126 cm high pool terrace keeps the open basin floor at landscape grade. The main and north stair lead up to the terrace. Two other broad flights allow players to leave the empty pool. Five cypress sockets sit beyond the paving. Of the optional Kit placements, four stand on the raised deck and the remainder sit at grade.

## Runtime data

Include [Hotel.inl](Hotel.inl) and use namespace `BWHotel`. Every component has its placement baked in. Use the Hotel equipment sheet for all geometry, including the intact single-mesh `HotelLow`. [The catalogue](HotelBounds.csv) lists every part, triangle counts, bounds, material and collision type.

| Data | Description |
| --- | --- |
| `Hotel`, `HotelCount` | 214 breakable modules with 1,118 oriented collision boxes. 23 groups of glass panes |
| `HotelSpan` | Clearance for the local site, (7480, 5520, 2510) |
| `HotelDeckZ`, `HotelPoolZ`, `HotelRoofZ` | First bedroom floor 456, pool terrace 126, roof 1896 |
| `HotelFloorZ`, `HotelHelipad` | Six elevations including the roof, and extraction pad centre |
| `HotelDoors`, `HotelStairs` | Four approaches, ten internal flights and four lido flights |
| `HotelLinks` | 168 directed support links using exact parent and child names |
| `HotelLoot` | 29 floor positions. Index 2 is on the roof near the cooling plant |
| `HotelLights` | 17 suggested sockets with part name, centre, radius and warmth. `HotelPower` is the generator |
| `HotelTrees`, `HotelProps` | Five optional tree centres and 16 optional Kit mesh names with local position and yaw |

Near geometry has 179,728 triangles. Per-piece middle and distant levels have 35,964 and 13,730. The intact skyline proxy uses 6,088 triangles. It keeps open doorways, bowed terraces, the twin drums and the rooftop markings. Use the individual remaining pieces when the building is damaged. Ground slabs use section Deck with their first box centre below grade. Thin sloping boxes preserve headroom under stacked stairs.

## Authoring and verification

All geometry, signs, illustration, upholstery and numbers are original. [The 4096² atlas](materials.jpg) uses the project’s prepared CC0 Poly Haven surface grain, generated pigments and installed macOS fonts. Geometry helpers are shared with People, Props, Coast and Terminal. The equipment atlas and near meshes live in `Content/Models`. Lower detail pieces use `Art/World/LOD`.

Rebuild from the project root using the local Python environment and the project’s offline occlusion baker.

```sh
export TMPDIR="$PWD/.local/tmp"
.local/py/bin/python Art/Hotel/build.py --atlas
.local/py/bin/python Art/Hotel/validate.py
clang++ -std=c++20 -Wall -Wextra -Werror -o Art/Hotel/smoke Art/Hotel/smoke.cpp
Art/Hotel/smoke
Art/Hotel/render.sh Site Garden Mural Room Lobby Restaurant Stage
Art/Hotel/render.sh Site Rear Garden --proxy
```

Validation checks 643 model files, normals, texture coordinates, triangle areas, detail budgets, the atlas and the dependency graph. A 36 cm radius, 182 cm tall capsule probes three tracks per stair, all portals and the paths through each of the 35 bedrooms to its balcony. A 15 cm grid tests floor connectivity with the optional trees and props included. The vehicle passage is checked against the collision boxes and every exported triangle, with a 2.1 cm allowance for pavement markings. The standalone smoke test includes the generated header and verifies its array layout.
