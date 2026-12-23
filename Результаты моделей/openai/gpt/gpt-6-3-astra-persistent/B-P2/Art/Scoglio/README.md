# Scoglio Alto

A faceted coastal battery sits above the sea approach. Its original gun faces the channel beneath the 17th battery’s sea-eagle crest. The old observation hut now houses a maritime plotting table, a receiver and a radar display. The roof carries a binocular rangefinder, a tapered lattice aerial and a rotating-beam antenna in a fixed pose. A second watch stands beneath stretched canvas above the gate. Ribs of terracotta brick span the lower vaults, with a generator room, shelves, navigation lights and a postern opening onto the sea.

[Whole site](Site0.png) · [Seaward view](Rear0.png) · [Gate](Gate0.png) · [Court steps](Stairs0.png) · [Casemate](Casemate0.png) · [Chart room](Command0.png) · [Gun](Emplacement0.png) · [Rangefinder](Sight0.png) · [Distant silhouette](RearProxy.png)

The previews use Blender lighting against a neutral surface. The terrain, water, cypresses, optional Kit props and loot are placed separately in the district.

## Placement

Use one transform at the finished paving level, with the road arriving from −X and the sea in +X. Local distances are centimetres. The skirt reaches Z −78, allowing the landscape under the grade to sit slightly below the paving. Mesh extents are X −2765.61 to 2874, Y −3020.48 to 3022.60 and Z −78 to 2356.

| Approach | Local centre | Outward yaw |
| --- | --- | ---: |
| Main passage | (−2660, 0, 0) | 180° |
| North arch | (−340, 2950, 0) | 90° |
| Seaward postern | (2800, 0, 0) | 0° |

The main portal and its inner arch clear a 480 cm wide, 420 cm high drive from X −2920 to X 650. Both walks along the façades connect to the vaulted galleries. Five stone flights with continuous sloped collision link four walkable tiers.

| Flight | Bottom | Top | Width |
| --- | --- | --- | ---: |
| Court south | (−1220, −930, 0) | (−1220, −1820, 540) | 212 |
| Court north | (−1220, 930, 0) | (−1220, 1820, 540) | 212 |
| Battery south | (440, −2028, 540) | (1140, −2028, 942) | 188 |
| Battery north | (440, 2028, 540) | (1140, 2028, 942) | 188 |
| Observation roof | (1695, −8, 942) | (1695, −648, 1326) | 184 |

## Runtime data

Include [Scoglio.inl](Scoglio.inl) and use namespace `BWScoglio`. Mesh coordinates already include all local placement. Each piece uses the `Scoglio` equipment material and its own collision and section. Use [ScoglioBounds.csv](ScoglioBounds.csv) to inspect individual parts.

| Data | Meaning |
| --- | --- |
| `Scoglio`, `ScoglioCount` | 134 destructible BWAero pieces, 548 oriented boxes |
| `ScoglioSpan` | Centred horizontal clearance and overall height, (5800, 6100, 2440) |
| `ScoglioDeckZ`, `ScoglioRoofZ`, `ScoglioTowerZ` | Upper levels at 540, 942 and 1326 |
| `ScoglioDoors`, `ScoglioStairs` | Three door centres with yaw and five flights with both ends and widths |
| `ScoglioLinks` | 82 directed support links using exact parent and child names |
| `ScoglioLoot` | Twenty floor positions. Index 2 is the roof of the observation hut |
| `ScoglioLights` | Sixteen light sockets with part name, centre, radius and warmth. `ScoglioPower` is the generator |
| `ScoglioTrees` | Four cypress centres at grade, in the round raised beds at (−774, ±1120) and (363, ±1375) |
| `ScoglioProps` | Fifteen optional ground-level Kit placements using a mesh name, local centre and yaw |

The curtain, roof, wall, parapet and equipment pieces are separable. The roofs support the aerial, gun and rangefinder through the link table. Cables and lamp cages belong to the part holding each fixture. The command display, beacon and lamps use emissive vertex channels. The navigation equipment, fabric and disused gun are fixed scenery.

| Geometry | Triangles |
| --- | ---: |
| Near | 142,701 |
| Mid | 34,400 |
| Far | 6,826 |
| Intact proxy `ScoglioLow` | 6,422 |

The distant proxy is one batch and preserves open windows and archways. A damaged site uses its surviving components.

## Authoring and verification

All geometry, the battery emblem, chart, signs and instrument faces are original. [The 2048 × 2048 atlas](materials.jpg) uses prepared CC0 Poly Haven surface grain from `Art/Surfaces/Ready`, generated pigments and installed macOS fonts. The authoring code shares project geometry utilities from People, Props, Coast and Fort. The atlas and near meshes live in `Content/Models`. Mid and far components use `Art/World/LOD`.

Run from the project root using the local Python environment and the project’s offline ambient occlusion baker.

```sh
export TMPDIR="$PWD/.local/tmp"
.local/py/bin/python Art/Scoglio/build.py --atlas
.local/py/bin/python Art/Scoglio/validate.py
clang++ -std=c++20 -Wall -Wextra -Werror -o Art/Scoglio/smoke Art/Scoglio/smoke.cpp
Art/Scoglio/smoke
Art/Scoglio/render.sh Site Rear Gate Stairs Arcade Command Emplacement
Art/Scoglio/render.sh Site Rear Water --proxy
```

Validation checks all 403 meshes, the atlas, normals, texture coordinates, triangle validity, LOD ordering and the support graph. A 36 cm radius, 182 cm tall body checks every stair on three parallel tracks. A 15 cm grid checks connectivity to doors, stair landings and all twenty loot sites with optional props and trees in place. The drive is tested against both gameplay blockers and every exported triangle, allowing 2.1 cm for paving inlays. The standalone smoke test includes the generated header and validates the data layout.
