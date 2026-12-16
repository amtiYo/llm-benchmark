"""SKYLINE boarding piers, platform equipment and traversal manifest.

The local +X end opens onto the cable span. A mirror of this complete station
rotated 180 degrees goes at the other end. The lane voids are clear through
both ends, so the two cabins can use either berth on either side of the island.
"""

from drydock import NY, P, X, Y, Z, graph, iron, mix, move, scale, steel
from skyline_detail import (
    CableWorks,
    ash,
    brushed,
    coal,
    diagonal,
    earth,
    frame,
    gray,
    ivory,
    orange,
    pearl,
    petrol,
    plate,
    red,
    walk,
    warm,
    weather_chips,
    yellow,
)
from skyline_stage import (
    CONTACT,
    DECK_END,
    DECK_START,
    DRIVE,
    EYE,
    OUTSIDE,
    STEPS,
    TRACK,
    D,
    side,
)

# Permanent dimensions in metres. Centre and outside platforms are symmetric
# about the station centreline, so passengers may board from either side.
PIERS = ((0.0, 2.8), (-OUTSIDE, 2.22), (OUTSIDE, 2.22))
DECK_X = (DECK_START + DECK_END) * 0.5
LENGTH = DECK_END - DECK_START
RISERS = 10
RUN = (DECK_START - STEPS) / RISERS
RISE = D / RISERS
concrete = P("a0a08d", 0.86, 0.02, tex=1, freq=1.25)
silt = P("645d51", 0.82, 0.05, tex=1)
tarmac = P("525e5b", 0.76, 0.14, tex=7, freq=1.427)
nonslip = P("727a73", 0.79, 0.15, tex=7, freq=1.62)
fibre = P("355057", 0.79, 0.11, tex=3, freq=1.81)
teak = P("b47648", 0.66, 0.08, tex=2, freq=1.33)
mould = P("695d47", 0.79, 0.21, tex=2, freq=1.55)
lightgray = P("d2cbb8", 0.73, 0.14, tex=1)
faded = P("d78c31", 0.56, 0.23, tex=4, freq=1.54)


def arrow(d, p, u, v, w, mat):
    shape = [(-0.5, -0.166), (-0.5, 0.063), (0.0, 0.364), (0.5, 0.063), (0.5, -0.166), (0.0, 0.105)]
    d.plate(p, u, v, [(x * w, y * w) for x, y in shape], mat, True)


def rail(d, a, b, spans, coat=yellow, kicker=True):
    """Rail posts sit just inside the edges. a and b are at walking height."""
    slope = abs(a[2] - b[2]) > 0.01
    for i in range(spans + 1):
        if d.lod == 3 and i % 2 and i < spans:
            continue
        p = mix(a, b, i / spans)
        d.bar(move(p, Z, -0.097), move(p, Z, 1.034), 0.062, 0.062, frame, up=X)
        if not d.near:
            continue
        d.box(move(p, Z, 0.064), (0.139, 0.134, 0.119), brushed)
        if d.hero:
            d.rod(move(p, Z, 0.871), move(p, Z, 1.034), 0.06, cast, 7)
            d.box(move(p, Z, 0.608), (0.093, 0.101, 0.091), steel)
    if d.near:
        d.rod(move(a, Z, 1.045), move(b, Z, 1.045), 0.052, coat, 8 if d.hero else 5)
    else:
        d.bar(move(a, Z, 1.047), move(b, Z, 1.047), 0.093, 0.091, coat)
    if d.lod < 3:
        d.bar(move(a, Z, 0.612), move(b, Z, 0.612), 0.042, 0.059, ash)
        if kicker:
            d.bar(move(a, Z, 0.133), move(b, Z, 0.133), 0.053, 0.212, red if slope else frame)
    if d.hero:
        d.rod(move(a, Z, 0.366), move(b, Z, 0.366), 0.019, brushed, 6, caps=False)
        if slope:
            d.rod(move(a, Z, -0.16), move(b, Z, -0.16), 0.081, frame, 6)


cast = P("5b6766", 0.521, 0.57, tex=4)


def stairs(d, y, w):
    for i in range(RISERS):
        x = STEPS + RUN * (i + 0.5)
        z = RISE * (i + 1)
        bottom = -0.42
        d.collision((x, y, (z + bottom) * 0.5), (RUN, w, z - bottom))
        if d.lod == 3:
            continue
        d.box((x, y, (z + bottom) * 0.5), (RUN, w, z - bottom), concrete, omit=(1, -3) if i < 9 else (-3,))
        if d.lod >= 2:
            continue
        d.mark((x, y, z + 0.004), Y, X, w - 0.111, 0.557, nonslip, 0.023)
        d.mark((x - 0.228, y, z + 0.009), Y, X, w - 0.16, 0.091, yellow)
        d.mark((x - 0.306, y, z - 0.076), Y, Z, w - 0.151, 0.082, iron)
        if d.hero:
            d.mark((x - 0.311, y, z - 0.077), Y, Z, w - 0.19, 0.041, red if i % 2 else faded)
            for s in (-1, 1):
                d.mark((x - 0.311, y + s * (w * 0.5 - 0.24), z - 0.077), Y, Z, 0.158, 0.021, pearl)
                d.mark((x, y + s * (w * 0.5 - 0.091), z + 0.013), Y, X, 0.041, 0.403, plate)
                d.mark((x, y + s * (w * 0.5 + 0.005), z - 0.173), scale(X, s), Z, 0.469, 0.053, cast)
            d.mark((x + 0.134, y, z + 0.016), Y, X, w - 0.21, 0.013, cast)
        if i in (0, 1, 7, 8):
            arrow(d, (x, y, z + 0.021), Y, X, 0.441, ivory)
    if d.lod == 3:
        a, b = STEPS, DECK_START
        d.prism((0.0, y, 0.0), X, Z, [(a, -0.27), (b, -0.27), (b, 2.41), (a, 0.16)], w, concrete)
    for s in (-1, 1):
        yedge = y + s * (w * 0.5 - 0.068)
        p0 = (STEPS + 0.071, yedge, 0.12)
        p1 = (DECK_START - 0.008, yedge, D - 0.01)
        rail(d, p0, p1, 5)
        for i in range(5):
            p = mix(p0, p1, (i + 0.5) / 5.0)
            d.collision(move(p, Z, 0.571), (1.2, 0.106, 1.121))
        if d.near:
            d.bar(
                (STEPS + 0.071, yedge, 0.005),
                (DECK_START - 0.008, yedge, 2.272),
                0.113,
                0.282,
                frame,
                0.022 if d.hero else 0.0,
                edge=gray,
            )
            if d.hero:
                d.mark((-5.921, y + s * (w * 0.5 + 0.009), 0.667), scale(X, s), Z, 2.554, 0.524, earth, 0.046)
                d.mark((-5.976, y + s * (w * 0.5 + 0.014), 0.676), scale(X, s), Z, 2.216, 0.358, gray, 0.011)
                d.stamp(
                    (-5.98, y + s * (w * 0.5 + 0.019), 0.672),
                    scale(Y, s),
                    "RIPTIDE",
                    0.236,
                    ash,
                    width=0.674,
                    slant=0.11,
                )
    d.manifest["access"].append([[round(STEPS + 0.30, 4), y, RISE], [DECK_START + 0.23, y, D], [0.0, y, D]])


def deck_supports(d, y, w):
    center = y == 0.0
    # The underside is high enough for a player in the channels at grade.
    for j, x in enumerate((-3.731, 0.013, 3.668)):
        support = y if center else y + (0.512 if y > 0.0 else -0.512)
        h = 0.584 if center else 0.374
        wy = 1.443 if center else 0.714
        d.solid((x, support, 0.462), (h, wy, 3.324), concrete, 0.049, lightgray)
        if not d.near:
            continue
        d.box((x, support, 0.117), (h + 0.193, wy + 0.183, 0.406), silt, 0.046 if d.hero else 0.0, earth)
        d.box((x, support, 1.952), (h + 0.091, wy + 0.152, 0.273), cast)
        d.box((x, support, 0.371), (h + 0.056, wy + 0.066, 0.102), faded)
        for s in (-1, 1):
            t = s * (0.5 * wy + 0.005)
            d.mark((x, support + t, 1.643), scale(X, s), Z, h - 0.041, 0.188, red, 0.027)
            if d.hero:
                d.mark((x, support + t + s * 0.004, 1.644), scale(X, s), Z, h - 0.085, 0.087, ivory)
                d.screw((x + 0.119, support + t + s * 0.072, 1.934), scale(Y, s), 0.053, steel)
                d.screw((x - 0.119, support + t + s * 0.072, 1.934), scale(Y, s), 0.053, steel)
                weather_chips(d, (x, support + t, 0.911), scale(X, s), Z, h - 0.043, 0.963, 12, silt, 0.081)
        if d.hero:
            d.mark((x + h * 0.5 + 0.005, support, 0.975), NY, Z, 0.357, 0.431, frame, 0.035)
            d.stamp((x + h * 0.5 + 0.008, support, 0.977), X, f"0{j + 1}", 0.184, ivory, width=0.661)
        d.box((x, y, 1.982), (0.288, w - 0.052, 0.259), frame)
    if d.near:
        for s in (-1, 1):
            y1 = y + s * (w * 0.5 - 0.191)
            d.box((DECK_X, y1, 1.998), (LENGTH, 0.108, 0.174), iron)
            if d.hero:
                for x in (-1.669, 1.695):
                    d.box((x, y1, 1.897), (1.339, 0.119, 0.047), graph)
                    d.mark((x, y1, 1.867), NY, X, 0.061, 1.117, pearl)


def paint_deck(d, y, w):
    if d.lod == 3:
        return
    top = D + 0.003
    # Tactile yellow edge strip, inset through-bolts and two boxed line marks.
    for s in (-1, 1):
        y1 = y + s * (w * 0.5 - 0.115)
        d.mark((DECK_X, y1, top + 0.00473), Y, X, 0.169, LENGTH - 0.041, yellow)
        d.mark((DECK_X, y1 + s * 0.12, D - 0.101), scale(X, s), Z, LENGTH - 0.081, 0.127, red)
        if not d.near:
            continue
        d.mark((DECK_X, y1 - s * 0.121, top + 0.00215), Y, X, 0.034, LENGTH - 0.058, ivory)
        d.mark((0.0, y1, top + 0.00645), Y, X, 0.101, 1.439, petrol, 0.027)
        d.mark((0.0, y1, top + 0.00817), Y, X, 0.047, 1.293, walk, 0.019)
        for end in (-1, 1):
            x = end * 2.557
            d.mark((x, y1, top + 0.00602), Y, X, 0.137, 2.788, frame)
            diagonal(d, (x, y1, top + 0.00688), X, NY, 2.769, 0.123, 14, yellow)
            if d.hero:
                d.mark((x, y1 + s * 0.122, D - 0.087), scale(X, s), Z, 1.926, 0.047, ivory)
    if not d.near:
        return
    for j in range(8):
        x = DECK_START + (j + 0.5) * LENGTH / 8.0
        d.mark((x, y, top), Y, X, w - 0.274, LENGTH / 8.0 - 0.019, tarmac if j % 2 else nonslip)
        if d.hero:
            for s in (-1, 1):
                d.mark((x + 0.38, y + s * (w * 0.5 - 0.265), top + 0.00430), Y, X, 0.071, 0.173, brushed, 0.021)
                for k in (-1, 1):
                    d.screw((x + 0.38 + k * 0.045, y + s * (w * 0.5 - 0.265), top + 0.00473), Z, 0.013, plate)
    for i in range(3):
        arrow(d, (-3.717 + i * 0.374, y, top + 0.01161), Y, X, 0.538, ivory if i == 2 else yellow)
    center = y == 0.0
    for s in (-1, 1):
        if not center and y * s > 0:
            continue
        yy = y + s * (w * 0.5 - 0.574)
        arrow(d, (0.0, yy, top + 0.01075), scale(X, -s), scale(Y, s), 0.81, ivory)
        for k in (-1, 1):
            d.mark((k * 0.848, yy, top + 0.00602), Y, X, 0.501, 0.082, yellow)
            d.mark((k * 0.768, yy - s * 0.189, top + 0.00774), Y, X, 0.103, 0.188, yellow)
    if d.hero:
        d.mark((-1.79, y, top + 0.00516), Y, X, 0.992, 0.609, petrol, 0.065)
        d.mark((-1.79, y, top + 0.00731), Y, X, 0.94, 0.561, orange, 0.045)
        d.stamp((-1.781, y, top + 0.00903), Z, "BOARD", 0.188, ivory, up=X, width=0.722, slant=0.079)
        d.mark((0.0, y, top + 0.00946), Y, X, 0.612, 0.612, petrol, 0.142)
        d.stamp((0.0, y, top + 0.01247), Z, "E", 0.292, ivory, up=X, width=0.789)
        weather_chips(d, (DECK_X, y, top + 0.00989), Y, X, w - 0.154, LENGTH - 0.193, 71, earth, 0.072)


def platform(d, y, w):
    deck_supports(d, y, w)
    d.solid((DECK_X, y, 2.247), (LENGTH, w, 0.306), frame, 0.033, ash)
    paint_deck(d, y, w)
    stairs(d, y, w)
    center = y == 0.0
    # Fixed rails leave 2.4 m around the cabin doors and the free forward exit.
    for s in (-1, 1):
        outside = not center and s * y > 0.0
        y1 = y + s * (w * 0.5 - 0.065)
        for a, b in [(DECK_START, DECK_END - 0.064)] if outside else [(DECK_START, -1.206), (1.206, DECK_END - 0.064)]:
            rail(d, (a, y1, D), (b, y1, D), 4 if outside else 2, yellow if outside else brushed)
            d.collision(((a + b) * 0.5, y1, D + 0.544), (b - a, 0.104, 1.088))
            if d.near:
                for x in (a + 0.238, b - 0.238):
                    d.bar(
                        (x - 0.169, y1, 3.463),
                        (x + 0.169, y1, 3.463),
                        0.112,
                        0.112,
                        yellow if not outside else frame,
                        0.017 if d.hero else 0.0,
                    )
    # Small amber studs mark the corners at the span exit.
    if d.near:
        for s in (-1, 1):
            p = (DECK_END - 0.072, y + s * (w * 0.5 - 0.064), D + 1.073)
            d.rod(p, move(p, Z, 0.073), 0.071, coal, 8)
            d.rod(move(p, Z, 0.066), move(p, Z, 0.127), 0.053, warm, 8)


def base(d):
    for y, w in PIERS:
        platform(d, y, w)
    d.manifest.update(
        cable=[list(side(CONTACT, s)) for s in (-1, 1)],
        boarding=[[0.0, y, D] for y, w in PIERS],
        floor=[[0.0, TRACK * s, D] for s in (-1, 1)],
        drive=[list(side(DRIVE, s)) for s in (-1, 1)],
        eye=list(EYE),
    )


def terminal(lod):
    from skyline_platform import equipment
    from skyline_works import works

    d = CableWorks(lod, 17629)
    base(d)
    works(d)
    equipment(d)
    return d
