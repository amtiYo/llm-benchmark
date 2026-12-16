"""HELIOS 62 deck layout. Local metres. +X bow, +Y starboard, MSL zero.

The model, game manifest and clearance tests share these dimensions. The
manifest can be rebuilt separately while the sculpted surfaces are baking.
"""

from dataclasses import dataclass
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "Content" / "Forge"
STAGE = ROOT / "Saved" / "Tests" / "Fleet"

# The central deck joins two axe-bow hulls, with a clear channel under it.
DECK = 5.60
UPPER = 11.36
ROOF = 15.78
KEEL = -3.23
INNER = 7.16
EDGE = 15.60
HULL = 11.38
UNDERSIDE = 4.82
TRANSOM = -48.
FORE = 38.5
MAX_BOUNDS = ((-52., -19.2, -3.3), (53., 19.2, 27.1))
PORT, STARBOARD = -1, 1
SIDES = (PORT, STARBOARD)

# Deck stations and safe lanes.
FLIGHT = (-31., -5.25, DECK, 180.)
LAUNCH = (-31., 7.82, DECK, 180.)
BAY = (-10., 17.60, 9.38)
CROSS = 2.60
SKYDECK = (-10.26, 17.86, 9.90)
BRIDGE = (4.45, 15.42, 7.16)
DOOR = 7.30
GANGWAY = 17.25
STAIR = 11.12
LIP = -0.64
RUN = 0.60
RISE = 0.24
BOARD_WIDTH = 2.74
UPPER_WIDTH = 2.40

# Moving beacons and radars. Poses are evaluated relative to these sockets.
MAIN_RADAR = (10.91, 0., 23.88)
AFT_RADAR = (-5.85, 0., 17.56)
SONAR = (9.36, -3.71, UPPER + 1.073)
MAST_LIGHTS = ((10.23, -3.56, 26.48), (10.23, 3.56, 26.48), (-6.83, 6.05, 16.89))
GUIDE = (-46.55, FLIGHT[1], DECK+0.042)
BEAM = 2.02
SPACING = 1.54
LAMPS = (
    (-6.68, -3.02, 10.02), (-6.68, 3.02, 10.02),
    (2.60, -3.02, 10.02), (2.60, 3.02, 10.02),
    (12.52, -3.02, 10.02), (12.52, 3.02, 10.02),
    (8.52, -2.63, 14.43), (8.52, 2.63, 14.43),
    (12.54, 0., 14.43),
)
SPRAY = tuple((x, s*y, z) for x, y, z in ((50.17, 12.62, 0.17), (41.35, 14.82, 0.13)) for s in SIDES)
WAKE = tuple((-48.79, 12.64*s, 0.087) for s in SIDES)


@dataclass(frozen=True)
class Flight:
    """One straight stair. start and head are the two nosing stations."""
    role: str
    x: float
    y: float
    z: float
    direction: int
    count: int
    width: float

    @property
    def head(self):
        return self.x + self.direction * self.count * RUN

    @property
    def top(self):
        return self.z+self.count*RISE

    def treads(self):
        for j in range(self.count):
            yield self.x+self.direction*(j+0.5)*RUN, self.y, self.z+(j+1)*RISE


STAIRS = (
    Flight("boarding_port", -46., -GANGWAY, LIP, 1, 26, BOARD_WIDTH),
    Flight("boarding_starboard", -46., GANGWAY, LIP, 1, 26, BOARD_WIDTH),
    Flight("bridge_port", -18., -STAIR, DECK, 1, 24, UPPER_WIDTH),
    Flight("bridge_starboard", 23.20, STAIR, DECK, -1, 24, UPPER_WIDTH),
)

ACCESS = tuple((
    (-49.12, GANGWAY*s, LIP), (-28.45, GANGWAY*s, DECK), (-28.45, 12.75*s, DECK)
) for s in SIDES)

# Low and high waypoints are on horizontal landings. The step tests travel
# along each complete segment without using an intermediate teleport.
ROUTES = {
    "port": (
        ACCESS[0][-1], (-20.08, -12.75, DECK), (-19.48, -STAIR, DECK), (-2.10, -STAIR, UPPER),
        (-2.10, 0., UPPER), (11.72, 0., UPPER),
    ),
    "starboard": (
        ACCESS[1][-1], (-23.92, 13.47, DECK), (24.82, 13.47, DECK), (24.82, STAIR, DECK),
        (DOOR, STAIR, UPPER), (DOOR, 0., UPPER), (11.72, 0., UPPER),
    ),
    "center": ((-18.60, 0., DECK), (36.53, 0., DECK)),
    "cross": ((CROSS, -14.05, DECK), (CROSS, 14.05, DECK)),
    "wheelhouse": ((-8.47, 0., UPPER), (12.68, 0., UPPER)),
    "ray": (LAUNCH[:3], (-47.99, LAUNCH[1], DECK), (-57.50, LAUNCH[1], 0.)),
    "channel": ((-58., 0., 0.), (61., 0., 0.)),
}

# Placed geometry. Widths include the housing and feet, excluding cable
# ties and trim. A role maps to a single reusable, original construction.
# Entries give (role, centre X, centre Y, length, breadth, height, yaw).
STERN_GEAR = (
    ("tow", -44.86, -11.81, 3.31, 2.45, 1.33, 0.),
    ("tow", -44.86, 1.03, 3.31, 2.45, 1.33, 180.),
    ("pump", -43.2, 13.04, 4.5, 2.28, 1.79, 0.),
    ("raft", -19.97, -7.78, 3.57, 2.22, 1.62, -6.),
    ("raft", -19.97, 8.44, 3.57, 2.22, 1.62, 8.),
    ("medical", -13.84, 5.94, 2.82, 1.85, 1.49, -10.),
    ("cells", -13.69, -6.96, 2.13, 2.62, 2.29, 0.),
    ("bundles", -35.95, 13.60, 2.64, 1.62, 1.13, 0.),
)
BAY_GEAR = (
    ("cells", -6.65, 6.89, 2.32, 2.58, 2.78, 0.),
    ("capsule", -5.06, -6.60, 5.37, 2.66, 2.19, 0.),
    ("medical", -2.82, 5.68, 2.48, 1.63, 1.21, -4.),
    ("testbench", 10.29, 7.89, 6.04, 1.98, 1.74, 0.),
    ("bundles", 14.46, 5.78, 1.96, 2.34, 1.14, 8.),
    ("auv", 11.76, -6.64, 5.70, 2.62, 2.68, 0.),
    ("cells", 7.04, -7.54, 1.26, 2.29, 2.44, 0.),
    ("outside", -5.35, 10.36, 5.06, 1.77, 1.65, 0.),
    ("outside", 12.50, -10.36, 5.06, 1.77, 1.65, 180.),
)
BOW_GEAR = (
    ("drum", 24.79, -7.14, 3.12, 3.10, 2.13, 0.),
    ("drum", 24.79, 7.14, 3.12, 3.10, 2.13, 180.),
    ("medical", 20.92, -4.96, 2.46, 1.68, 1.47, -11.),
    ("bundles", 21.64, 4.84, 2.30, 1.59, 1.26, 0.),
    ("tow", 35.30, -12.24, 3.18, 2.61, 1.44, 0.),
    ("tow", 35.30, 12.24, 3.18, 2.61, 1.44, 0.),
    ("raft", 29.77, 12.55, 3.58, 2.26, 1.57, 0.),
    ("cells", 29.54, -11.46, 2.16, 2.62, 2.53, -8.),
)
TOP_GEAR = (
    ("intake", -6.83, -6.05, 4.53, 2.77, 4.06, 0.),
    ("intake", -6.83, 6.05, 4.53, 2.77, 4.06, 0.),
    ("locker", -6.82, -3.58, 2.75, 1.33, 1.38, 0.),
    ("locker", -6.82, 3.58, 2.75, 1.33, 1.38, 0.),
    ("vent", 1.78, -4.73, 2.18, 2.59, 1.41, 0.),
    ("vent", 1.78, 4.73, 2.18, 2.59, 1.41, 0.),
)
FIELD_GEAR = ((STERN_GEAR, DECK), (BAY_GEAR, DECK), (BOW_GEAR, DECK), (TOP_GEAR, UPPER))

# Ordered so a small set can populate the primary deck, hangar and bridge.
LOOT = (
    (-25.14, -11.91, DECK), (-25.14, 11.74, DECK),
    (-3.81, -3.49, DECK), (9.72, 2.05, UPPER),
    (28.06, -7.21, DECK), (10.19, 5.01, DECK),
    (-8.91, -1.72, UPPER), (-46.12, 3.12, DECK),
    (-14.14, -4.37, DECK), (14.63, -3.69, DECK),
    (17.03, 13.42, DECK), (24.74, 9.82, DECK),
    (34.00, 3.94, DECK), (41.68, -HULL, DECK),
    (-1.84, 6.68, UPPER), (1.84, -7.83, UPPER),
    (12.17, -5.63, UPPER), (16.71, 2.84, UPPER),
)


# Underwater keel and shoulder volumes. The tops of the forward shoes form
# accessible, tapering forecastles beyond the square main deck.
# Each row gives X0, X1, demi-hull half-beam, Z0, Z1.
SHELL = (
    (-47.25, 34.6, 3.14, KEEL, -1.30),
    (-47.93, 34.6, 3.82, -1.30, 2.40),
    (-48.00, 34.6, 4.16, 2.40, UNDERSIDE),
    (34.6, 38.5, 3.77, -3.08, UNDERSIDE),
    (38.5, 41.5, 3.39, -2.96, DECK),
    (41.5, 44.5, 2.88, -2.66, DECK),
    (44.5, 47.0, 2.16, -2.27, DECK),
    (47.0, 49.2, 1.49, -1.86, DECK),
    (49.2, 50.7, 0.851, -1.47, DECK),
    (50.7, 52.43, 0.459, -1.10, 2.34),
)

# Z values are at the upper face.
LANDINGS = tuple(
    (x, y*s, z, w, b, t) for s in SIDES for x, y, z, w, b, t in (
        (-49.0, GANGWAY, LIP, 6., 3.17, 0.33),
        (-28.40, 17.14, DECK, 4., 3.08, 0.34),
    )
) + ((-2.10, -11.205, UPPER, 3., 2.61, 0.35), (DOOR, 11.205, UPPER, 3., 2.61, 0.35))

# Raised doors open under the hangar brow. Each side window has an
# accessible sill and a separate lintel. The forward bridge is glazed
# at the corners with unobstructed lookouts between the mullions.
BAY_WINDOWS = ((-8.73, -1.37), (6.56, 16.30))
CUTTER = ((-5.31, 1), (12.50, -1))
CONSOLE = (
    (13.84, 0., 1.20, 4.12, 1.19, 0.),
    (13.32, 3.79, 1.28, 2.86, 1.25, -13.),
    (13.32, -3.79, 1.28, 2.86, 1.25, 13.),
)
RADIO = tuple((11.48, s*3.66) for s in SIDES)
MAPPING = (9.36, 3.83)
HOIST = (42.54, 0., 8.19)
CRANE = (32.06, 6.66)


def boxes():
    """Collision and support records as (role, centre XYZ, lengths XYZ, yaw)."""
    out = []

    def box(tag, c, size, angle=0.):
        assert min(size) > 0 and angle == angle
        out.append((tag, [round(q, 5) for q in (*c, *size, angle)]))

    def region(tag, x0, x1, y0, y1, z0, z1):
        box(tag, ((x0+x1)*0.5, (y0+y1)*0.5, (z0+z1)*0.5), (x1-x0, y1-y0, z1-z0))

    def footprint(tag, x, y, z, length, width, height, angle=0.):
        box(tag, (x, y, z+height*0.5), (length, width, height), angle)

    # Hull, main slab and access.
    region("deck", TRANSOM, FORE, -EDGE, EDGE, 4.24, DECK)
    for s in SIDES:
        for i, (x0, x1, b, z0, z1) in enumerate(SHELL):
            region("hull" if i < 4 else "bow", x0, x1, s*HULL-b, s*HULL+b, z0, z1)
        # Forecastle wash deflectors guard each tip.
        footprint("breakwater", 47.62, s*HULL, DECK, 0.62, 2.72, 0.99)
    for x, y, z, w, b, t in LANDINGS:
        footprint("swim" if z < 0 else "landing", x, y, z-t, w, b, t)
    for run in STAIRS:
        for x, y, z in run.treads():
            footprint(run.role, x, y, z-RISE, RUN, run.width, RISE)

    # Hangar side windows and posts. Every opening uses the same dimensions
    # as the model, with the thinnest rubber and light details left decorative.
    lo, hi, beam = BAY
    h = UPPER-0.46
    a, b = CROSS-2.22, CROSS+2.22
    (u, v), (l, r) = BAY_WINDOWS
    for s in SIDES:
        def wall(tag, start, end, lower, upper):
            region(tag, start, end, s*beam-0.215, s*beam+0.215, lower, upper)
        for start, end in ((lo, u), (v, a), (b, l), (r, hi)):
            wall("wall", start, end, DECK, h)
        for start, end in BAY_WINDOWS:
            wall("sill", start, end, DECK, DECK+1.12)
            wall("lintel", start, end, DECK+2.94, h)
            for x in ((start+end)*0.5,):
                wall("post", x-0.101, x+0.101, DECK+1.12, DECK+2.94)
        wall("lintel", a, b, DECK+3.46, h)
        for x in (lo, hi):
            footprint("bay", x, 7.30*s, DECK, 0.54, 3.77, h-DECK)
    for x in (lo, hi):
        footprint("shutter", x, 0., DECK+4.41, 0.58, 10.83, h-DECK-4.41)
    lo, hi, beam = SKYDECK
    region("skydeck", lo, hi, -beam, beam, h, UPPER)

    # Upper observation bridge.
    rear, front, span = BRIDGE
    roof = ROOF-0.47
    low, high = UPPER+1.04, UPPER+3.15
    a, b = DOOR-1.42, DOOR+1.42
    for s in SIDES:
        def side(key, x0, x1, z0, z1):
            region(key, x0, x1, s*span-0.176, s*span+0.176, z0, z1)
        side("bridge", rear, a, UPPER, roof)
        side("lintel", a, b, UPPER+2.7, roof)
        side("sill", b, front-1.31, UPPER, low)
        side("lintel", b, front-1.31, high, roof)
        side("post", 11.33, 11.53, low, high)
        # Aft doors, corner windows and angled forward windscreen.
        footprint("bridge", rear, 4.38*s, UPPER, 0.356, 5.56, roof-UPPER)
        footprint("glazed", front-0.655, s*(span-0.655), UPPER, 1.94, 0.402, roof-UPPER, -45.*s)
        footprint("post", front+0.08, s*2.15, low, 0.38, 0.205, high-low)
    footprint("lintel", rear, 0., UPPER+2.72, 0.356, 3.2, roof-UPPER-2.72)
    footprint("sill", front, 0., UPPER, 0.36, 11.70, low-UPPER)
    footprint("lintel", front+0.25, 0., high, 0.56, 11.70, roof-high)
    region("roof", 3.99, 16.25, -7.71, 7.71, roof, ROOF)
    for x, y, w, d, h, yaw in CONSOLE:
        footprint("helm", x, y, UPPER, w, d, h, yaw)
    for x, y in RADIO:
        footprint("seat", x, y, UPPER, 0.81, 0.84, 1.55)
    footprint("radar", *SONAR[:2], UPPER, 1.68, 1.68, 1.10)
    footprint("chart", *MAPPING, UPPER, 1.94, 2.49, 1.14)

    # Ducts, antenna platforms and roof structure.
    for s in SIDES:
        footprint("mast", 10.47, 2.77*s, ROOF, 2.19, 1.47, 5.63)
        footprint("dome", 6.40, 5.17*s, ROOF, 2.58, 2.58, 2.84)
        footprint("solar", 12.62, 5.46*s, ROOF, 4.54, 2.46, 0.63)
    footprint("bridgehead", 10.91, 0., 21.41, 2.44, 7.81, 0.69)
    footprint("pedestal", 10.91, 0., 22.10, 1.29, 1.29, 1.78)
    footprint("radar arch", -5.85, 0., 14.72, 0.82, 11.84, 0.71)
    footprint("pedestal", -5.85, 0., 15.43, 0.97, 0.97, 2.13)

    # Deck equipment, fixtures and the two suspended rescue boats.
    for group, z in FIELD_GEAR:
        for tag, x, y, w, d, h, yaw in group:
            footprint(tag, x, y, z, w, d, h, yaw)
    for x, s in CUTTER:
        footprint("cutter", x, s*16.58, DECK+0.82, 7.86, 2.63, 2.36)
        for i in SIDES:
            footprint("davit", x+i*2.83, s*14.99, DECK, 0.613, 0.786, 4.78)

    # Portal hoist lifts a research probe into the water between the bows.
    for s in SIDES:
        footprint("hoist", CRANE[0], s*CRANE[1], DECK, 4.45, 1.81, 2.07)
        for i in range(4):
            q = (i+0.5)*0.25
            x = 33.02+q*8.98
            footprint("jib", x, s*(6.66-1.40*q), 7.67+i*1.67, 3.15, 1.16, 1.67)
    footprint("beam", 42.39, 0., 14.01, 1.531, 12.11, 1.17)
    box("probe", HOIST, (5.82, 4.21, 3.48))
    return out


def manifest(bounds=MAX_BOUNDS):
    records = boxes()
    lo, hi = bounds
    return {"fleet_helios": {
        "size": [round(float(b-a), 4) for a, b in zip(lo, hi)],
        "bounds": [[round(float(q), 4) for q in corner] for corner in bounds],
        "boxes": [b for role, b in records],
        "labels": [role for role, b in records],
        "loot": LOOT, "access": ACCESS, "routes": ROUTES,
        "berths": {"kite": FLIGHT, "ray": LAUNCH},
        "lights": LAMPS, "spray": SPRAY, "wake": WAKE,
    }}


def stage(bounds=MAX_BOUNDS):
    STAGE.mkdir(parents=True, exist_ok=True)
    file = STAGE / "fleet_helios.json"
    temp = file.with_suffix(".partial")
    data = manifest(bounds)
    temp.write_text(json.dumps(data, separators=(",", ":"), sort_keys=True)+"\n")
    temp.replace(file)
    record = data["fleet_helios"]
    print(f"HELIOS staged {len(record['boxes'])} boxes and {len(LOOT)} pickup sites.")


if __name__ == "__main__":
    stage()
