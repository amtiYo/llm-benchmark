# Dock placement and collision

All values are local to the model in centimeters. +X points forward, +Y right and +Z up. Position the origin on finished ground. Dimensions are full lengths. Angles below are in radians from +X toward +Y. These shapes approximate solid masses for movement. [DockBounds.csv](DockBounds.csv) gives precise visual limits including details like antennas and mirrors.

## Port and fuel terminal

* **DockCrane** has two shoes centered at X ±618 spanning Y ±642. Each measures 185 × 1284 × 220. Leave the space between them open. Four sloping legs run from (±597, ±466, 220) to (±304, ±286, 1186) with section 167 × 144. The first solid central platform measures 914 × 857 and spans Z 1236–1274. The upper rotating deck spans X −792..476 and Y ±428, top Z 1544. Jib pivot (227, 0, 1736), tip (3342, 0, 3526), hanging hook bottom Z 1540. Beacon near (−281, 151, 3890).
* **DockTank** has a shell of radius 687, roof rim Z 1092 and center Z 1128. An exterior stair curves from angle −1.49 to +0.914 at radii 701–814, rising from Z 17.64 to 1089.26 in 59 rises of 18.16. Top landing angles +0.914..1.224, radii 646–814.
* **DockTower** sits on a 848 × 758 slab 35 high. Main column radius 156 at the center, four posts at (±244, ±236), secondary process tube radius 70 at (−322, −7). Service deck heights 478, 938, 1397, 1856, 2316 and 2737.
* **DockFlare** has a square 580 × 580 slab 31 high and struts at (±234, ±234). Central flue radius 94 narrowing to 48 near Z 4300.
* **DockPipes** occupies X ±300 and Y ±118. Base layer spans the width, top near Z 163. Pipe axes run along X.
* **DockReel** is a drum on edge, length 149 along X, radius 91 in the YZ plane, centered at (0, 0, 91).

## Signals

* **DockRadar** sphere center (0, 0, 1129), radius 587, truncated at Z 737. Pedestal radius 375, deck radius 565 at Z 688.
* **DockMast** has a 581 × 581 base. Height 13400. Solid weather hut of size 218 × 271 × 251 at (−54, 28, 149) and corner posts at (±232, ±232).
* **DockDish** plinth radius 223, reflector width 730, total extents X −229..250 and Z 0..933.

## Vehicles

* **DockDigger** track footprint X ±226 and Y ±155 to Z 96. Body up to Z 220. Operator cab centered at (64, −85, 222), size 160 × 110 × 176. The arm is centered at Y 13 with pivots (77, 163), (250, 352), (473, 433), (617, 136) in XZ. Bucket sits at X 503..721, Y −60..85 and Z 0..127.
* **DockHaul** measures 963 × 533 × 521 including ribs. Approximate hull X −478..463, Y ±242. Lower deck at Z 222, upper canopy near Z 500.
* **DockVan** body 514 × 201 × 253, mirrors at Y ±120.
* **DockRescue** main body 1143 × 306 × 387, mirrors at Y ±177.
* **DockSkiff** hull on blocks X −252..263, Y ±113. Transom Z 91, gunwales near Z 83 amidships, tapering bow reaches Z 137.
