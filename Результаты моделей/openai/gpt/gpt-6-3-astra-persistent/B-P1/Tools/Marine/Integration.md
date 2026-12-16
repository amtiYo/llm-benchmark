# Riptide marine life

## Authoring

Run these commands from the game directory. Generation uses NumPy, SciPy and the local mesh writer and ambient occlusion baker in `Tools/Suits`. All surface geometry, pigmentation, fin profiles, branch networks and motion curves are original.

```sh
.venv/bin/python -B Tools/Marine/build.py
.venv/bin/python -B Tools/Marine/build.py --check
```

Append any combination of `whale`, `fish` and `reef` to select families. The default destination is `Content/Forge`. Use `--stage` for diagnostic outputs in `Saved/Tests/Marine`. The checker reads the native mesh names and validates winding, unit normals, material ranges, indices and strictly decreasing triangle counts. The 80 generated files occupy 20.99 MiB before Unreal import.

## Passage

Include `MarinePoses.h` and call `Tide::MarinePoses` in metres with X forward, Y right and Z up. Translation conversion to centimetres belongs in the scene renderer. The callback receives a mesh name and local transform. Apply the same course transform to each returned event point.

```cpp
auto Swim = MarinePoses::Passage(Seconds, Calf, Side, Distance);
auto Points = MarinePoses::Whale(Swim, [&](const TCHAR* Name, const FTransform& Local)
{
    Show(Name, Local * Course);
});
FVector Vent = Course.TransformPosition(Points.Blowhole);
```

A passage lasts 28 seconds. Place the course origin at the water surface near the breach. A positive `Side` rolls the adult's belly toward negative Y. Use the same time and sign for the calf, with its course offset 9–13 m laterally. The calf uses a distinct head and stockier torso, a 0.54 scale, a delayed leap and an independent stroke cycle. Each animal emits six pieces. The three posterior hinges use overlapping circular profiles with matched shading normals.

| Event in seconds | Adult | Calf |
| --- | ---: | ---: |
| Nose clears calm water | 6.74 | 9.50 |
| Highest point of the leap | 7.92 | 10.18 |
| Body hits the surface | 8.61 | 10.77 |
| Blowhole pulse | 18.47–19.82 | 16.63–17.66 |
| Flukes crest during dive | about 23 | — |

The `Exhale` value follows the blowhole pulse. `FPoints` also carries nose, back, tail, both flipper tips and both fluke tips for wake effects. A 20 ms sweep of all full-resolution vertices across both roll directions gave the following local extents. Allow 15 m depth along the adult track and 8 m along the calf track.

| Subject | X in m | Y in m | Z in m | Triangles at levels 0 / 1 / 2 / 3 |
| --- | --- | --- | --- | --- |
| Adult | −48.86 to 66.80 | −4.63 to 4.62 | −13.57 to 7.59 | 98,694 / 33,476 / 8,482 / 2,738 |
| Calf | −44.75 to 64.96 | −3.28 to 3.30 | −6.15 to 2.86 | 88,826 / 33,476 / 8,482 / 2,738 |

## Reef fish

Call `Fish(Species, PhaseRadians, EyeDistanceMetres, Emit)` with a continuous phase. Cruising rates of 9–14 radians per second and an individual phase offset give varied beats. Compose its output with the fish's school transform. The body and hinged tail merge into a single lower-detail silhouette beyond 11 m.

| ID | Fish | Length in m | Triangles at levels 0 / 1 / 2 / distant |
| ---: | --- | ---: | --- |
| 0 | Moorish idol | 0.32 | 13,632 / 3,518 / 1,140 / 450 |
| 1 | Blue tang | 0.30 | 12,754 / 3,130 / 1,040 / 262 |
| 2 | Flame angelfish | 0.18 | 12,608 / 3,696 / 1,160 / 262 |
| 3 | Yellowtail fusilier | 0.35 | 10,340 / 2,976 / 1,040 / 262 |

## Seafloor clusters

`Reef(Variant)` selects a mesh. Align local Z with the seabed normal and place the origin at ground level. Irregular stone footings extend below the origin. The fan faces negative Y. The taller fronds bend toward positive X and Y. These are decorative, static assets without gameplay collision.

| ID | Cluster | Width × depth in m | Z in m | Triangles at levels 0 / 1 / 2 / 3 |
| ---: | --- | --- | --- | --- |
| 0 | Branching staghorn | 1.31 × 1.37 | −0.20 to 1.24 | 23,218 / 5,988 / 1,656 / 350 |
| 1 | Plate coral and purple tubes | 1.37 × 1.30 | −0.19 to 0.67 | 24,057 / 5,278 / 1,524 / 418 |
| 2 | Crimson sea fan | 1.69 × 0.91 | −0.26 to 1.35 | 24,070 / 6,174 / 1,680 / 406 |
| 3 | Maze coral and violet sponges | 1.26 × 0.98 | −0.26 to 0.61 | 21,176 / 4,416 / 1,070 / 344 |
| 4 | Golden kelp | 1.36 × 1.11 | −0.20 to 1.83 | 22,885 / 6,594 / 1,566 / 404 |
| 5 | Seagrass meadow | 1.47 × 1.58 | −0.18 to 0.78 | 20,335 / 5,934 / 1,230 / 248 |

## Anatomy references

Head nodules and flipper proportions draw on [NOAA's humpback description](https://www.pmel.noaa.gov/acoustics/whales/whale-biology-hump.html). [Field observations of breaching](https://elifesciences.org/articles/51760/figures) informed the original motion curves.

The fish markings draw on [Waikīkī Aquarium's Moorish idol](https://www.waikikiaquarium.org/experience/animal-guide/fishes/moorish-idol/moorish-idol/), [Australian Museum's blue tang](https://australian.museum/learn/animals/fishes/blue-tang-paracanthurus-hepatus/), [Fishes of Australia's flame angelfish](https://fishesofaustralia.net.au/Home/species/641) and [Australian Museum's yellowtail fusilier](https://australian.museum/learn/animals/fishes/yellowtail-fusilier-caesio-cuning-bloch-1791/).

The fictional coast combines forms inspired by [NOAA's staghorn coral](https://www.fisheries.noaa.gov/species/staghorn-coral) and [Monterey Bay Aquarium's giant kelp](https://www.montereybayaquarium.org/animals-the-ocean/animals-a-to-z/giant-kelp).
