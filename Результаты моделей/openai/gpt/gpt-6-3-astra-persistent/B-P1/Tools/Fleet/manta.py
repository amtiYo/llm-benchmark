"""MANTA 09 — twin-cowl wave runner. Water plane at local Z=0."""

import itertools
import sys
from math import cos, sin, tau

import console as avionics
import numpy as np
from drydock import (
    NX,
    NY,
    NZ,
    ORIGIN,
    Dock,
    P,
    X,
    Y,
    Z,
    alloy,
    centroid,
    corner_rect,
    cross,
    glass,
    go,
    graph,
    ink,
    iron,
    led,
    light,
    mix,
    move,
    orange,
    rot_x,
    rot_y,
    rubber,
    scale,
    seal,
    shadow,
    steel,
    stop,
    sub,
    unit,
)

aqua = P("2f8888", 0.36, 0.27)
turq = P("26a29e", 0.38, 0.19)
frost = P("c9dad2", 0.39, 0.22)
pearl = P("ede7d6", 0.4, 0.15)
dark = P("183840", 0.46, 0.39)
midnight = P("192831", 0.52, 0.49)
belly = P("344448", 0.56, 0.52, tex=4)
rib = P("555f61", 0.49, 0.62, tex=4)
tread = P("484e4d", 0.79, 0.06, tex=7)
metal = P("828c8d", 0.41, 0.7)
electrum = P("c2cbc7", 0.23, 0.84)
coral = P("e95026", 0.4, 0.21)
shiny = P("f57437", 0.4, 0.13)
hide = P("dbd7c3", 0.63, 0.07, tex=3)
cloth = P("7b867d", 0.67, 0.08, tex=3)
aerial = P("535457", 0.52, 0.42)
jade = light("42f4ed", 5.38)
violet = light("509afa", 5.1)
warm = light("ff9536", 4.7)
taillight = light("ff3111", 6.6)
glazing = P("173442", 0.14, 0.49, tex=5)
tint = P("204250", 0.19, 0.47, tex=5)


def mirror(s):
    return (X, scale(Y, s), Z)


# X, chine width, freeboard and keel. The parallel mid-body is deliberately
# straight so that the printed racing stripe follows one unbroken panel.
hull_sections = [
    (-3.137, 1.08, 0.697, -0.441),
    (-2.817, 1.217, 0.739, -0.513),
    (-2.224, 1.293, 0.788, -0.542),
    (-1.665, 1.31, 0.815, -0.581),
    (-0.531, 1.31, 0.815, -0.632),
    (0.747, 1.31, 0.815, -0.59),
    (1.355, 1.244, 0.831, -0.538),
    (1.991, 1.112, 0.866, -0.444),
    (2.557, 0.924, 0.931, -0.295),
    (3.026, 0.689, 0.997, -0.132),
    (3.396, 0.435, 1.052, 0.106),
    (3.656, 0.162, 1.091, 0.414),
    (3.771, 0.054, 1.119, 0.727),
]


def rails(x):
    for a, b in itertools.pairwise(hull_sections):
        if x <= b[0]:
            t = (x - a[0]) / (b[0] - a[0])
            return tuple(p + (q - p) * t for p, q in zip(a, b))
    return hull_sections[-1]


def hull(d, cockpit=False):
    lod = d.lod
    stations = hull_sections if lod != 2 else [hull_sections[i] for i in (0, 2, 5, 7, 9, 10, 12)]

    def cut(x, w, h, keel):
        deck = h
        bottom = max(keel + 0.127, 0.004)
        z = lambda u: bottom + (deck - bottom) * u
        prof = [
            (0, keel),
            (0.414 * w, keel + (bottom - keel) * 0.467),
            (0.79 * w, bottom - 0.048),
            (0.835 * w, bottom + 0.013),
            (0.884 * w, z(0.115)),
            (0.909 * w, z(0.187)),
            (0.915 * w, z(0.246)),
            (0.969 * w, z(0.668)),
            (0.989 * w, z(0.767)),
            (0.991 * w, z(0.824)),
            (1.002 * w, z(0.897)),
            (0.991 * w, z(0.963)),
            (0.95 * w, deck),
            (0.803 * w, deck + 0.019),
            (0.516 * w, deck + 0.043),
            (0, deck + 0.066),
        ]
        return [(x, y, z) for y, z in prof + [(-y, z) for y, z in prof[-2:0:-1]]]

    profiles = [cut(*a) for a in stations]
    if cockpit:
        # The bridge floor drops below the weather deck between the rails.
        for ring in profiles[3:6]:
            for i in range(14, 17):
                x, y, z = ring[i]
                ring[i] = (x, y, min(z, 0.545))

    def mat(i, j):
        j = min(j, 29 - j)
        rear = stations[i][0] < -2.27
        if j <= 2:
            return belly if i % 2 else midnight
        if j == 3:
            return iron
        if j == 4:
            return dark
        if j == 5:
            return coral
        if j == 6:
            return dark if rear else aqua
        if j == 7:
            return pearl if i > 0 else frost
        if j in (8, 9):
            return shadow if j == 8 else seal
        if j == 10:
            return coral if i > len(stations) - 5 else frost
        if j in (11, 12):
            return pearl
        if j == 13:
            return aqua if stations[i][0] > 1.111 else frost
        return frost if stations[i][0] > 1.1 else tread

    d.loft(profiles, pearl, mat, caps=(dark, pearl), concave=True)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            # Gunwale rub strip catches wave spray, sectioned just like the hull.
            pts = [(x, w * 1.003, h * 0.86 + 0.013) for x, w, h, k in stations[:-1]] + [(3.729, 0.052, 1.057)]
            d.hose(pts, 0.046 if lod < 2 else 0.057, seal, 8 if lod == 0 else 5)
            if lod == 2:
                continue
            for i, (a, b) in enumerate(itertools.pairwise(stations)):
                x, w, h, _k = a
                xx, ww, hh, _kk = b
                if x < 2.901:
                    d.bar(
                        (x, w * 0.857, 0.034),
                        (xx, ww * 0.857, 0.034),
                        0.062,
                        0.051,
                        graph,
                        0.005 if lod == 0 else 0,
                        edge=alloy,
                    )
                if x < 2.571:
                    d.bar((x, w * 0.979, h * 0.742), (xx, ww * 0.979, hh * 0.742), 0.021, 0.031, metal)
                    d.bar((x, w * 0.946, h + 0.009), (xx, ww * 0.945, hh + 0.01), 0.025, 0.024, metal)
                if lod == 0:
                    d.bar((x, w * 1.033, h * 0.861 + 0.014), (xx, ww * 1.033, hh * 0.861 + 0.014), 0.018, 0.021, rib)
                    if i % 2 == 0 and 1 <= i <= 9:
                        p = (x, w * 1.017, h * 0.862 + 0.016)
                        d.box(p, (0.076, 0.103, 0.119), metal, 0.009, electrum)
                        d.buckle(move(p, Y, 0.054), Y, 0.017, graph)

            # Bold hull typography; the face has exact deadrise and offset.
            def labelpos(x, z):
                return (x, 1.316 * 0.915 + (z - 0.203) * 0.206, z)

            u = NX if s == -1 else X
            v = unit((0, 0.206, 1))
            d.label(labelpos(-0.448, 0.387), u, v, "MANTA", 0.23, pearl, width=0.664, spacing=0.146, slant=0.161)
            d.logo(labelpos(0.467, 0.386), u, v, 0.201, coral)
            d.label(labelpos(-1.408, 0.392), u, v, "09", 0.207, ink, width=0.626, slant=0.113)
            # Raised boarding cleats fore and aft
            for x in (-2.46, -1.37, 1.21, 2.218):
                _, w, h, _ = rails(x)
                p = (x, w * 0.869, h + 0.061)
                d.box(p, (0.206, 0.068, 0.04), dark, 0.008 if lod == 0 else 0)
                if lod == 0:
                    d.rod(
                        (x - 0.126, w * 0.868, h + 0.121), (x + 0.126, w * 0.868, h + 0.121), 0.022, electrum, 8, 0.004
                    )
                    for dx in (-0.053, 0.053):
                        d.rod((x + dx, w * 0.87, h + 0.076), (x + dx, w * 0.87, h + 0.119), 0.024, metal, 8)
    # Thin keel chine and index marking
    if lod == 0:
        pts = [(x, 0, k - 0.013) for x, w, h, k in hull_sections[1:-1]]
        d.hose(pts, 0.021, metal, 6)
    d.box((-3.128, 0, 0.316), (0.107, 1.963, 0.653), dark, 0.023 if lod == 0 else 0, alloy)
    d.mark((-3.189, 0, 0.447), Y, Z, 1.583, 0.219, midnight, 0.054)
    if lod < 2:
        d.label((-3.196, 0, 0.471), Y, Z, "MANTA", 0.113, ink, width=0.635, slant=0.151)
        d.mark((-3.198, 0, 0.38), Y, Z, 0.731, 0.022, warm)


def bow(d, cockpit=False):
    lod = d.lod
    k = 0.013 if lod == 0 else 0
    # Raised bow cassette and anti-skid access hatch sit on the sloping deck.
    stations = [
        (0.611, 0.823, 0.866, 1.191),
        (1.207, 0.829, 0.869, 1.168),
        (1.694, 0.781, 0.875, 1.107),
        (2.236, 0.637, 0.911, 1.072),
        (2.835, 0.455, 0.98, 1.101),
        (3.351, 0.233, 1.08, 1.161),
    ]

    def profile(x, w, lo, hi):
        r = min(0.051, (hi - lo) * 0.31)
        return [
            (x, y, z)
            for y, z in (
                (-w * 0.96, lo),
                (w * 0.96, lo),
                (w, lo + r),
                (w * 0.863, hi - r),
                (w * 0.677, hi),
                (-w * 0.677, hi),
                (-w * 0.863, hi - r),
                (-w, lo + r),
            )
        ]

    d.loft(
        [profile(*a) for a in stations],
        aqua,
        lambda i, j: turq if j in (2, 6) else pearl if j in (3, 5) else aqua,
        caps=(aqua, frost),
    )
    with d.at((1.779, 0, 1.117), rot_y(5.16)):
        d.prism(ORIGIN, X, Y, corner_rect(0.536, 0.484, 0.148), 0.072, frost, k, pearl)
        d.mark((0, 0, 0.04), Y, X, 0.854, 0.903, dark, 0.097)
        d.mark((0, 0, 0.044), Y, X, 0.793, 0.843, tread, 0.086)
        if lod < 2:
            d.label((-0.047, 0, 0.048), NY, NX, "09", 0.483, ink, width=0.625, slant=0.174)
            d.mark((0.337, 0, 0.049), Y, X, 0.517, 0.059, coral)
            if lod == 0:
                for s in (-1, 1):
                    for z in (-0.286, 0.286):
                        d.buckle((z, s * 0.408, 0.047), Z, 0.018, steel)
                        d.box((z, s * 0.448, 0.042), (0.143, 0.056, 0.031), rib, 0.006, steel)
                        d.rod((z - 0.071, s * 0.447, 0.051), (z + 0.071, s * 0.447, 0.051), 0.017, steel, 8)
    # Flared bow tip, bright marker strip and a central safety hook.
    with d.at((3.235, 0, 1.107), rot_y(-7.1)):
        d.prism(
            ORIGIN,
            X,
            Y,
            [(-0.33, -0.348), (0.164, -0.194), (0.471, -0.052), (0.471, 0.052), (0.164, 0.194), (-0.33, 0.348)],
            0.091,
            coral,
            k,
            shiny,
        )
        d.logo((-0.006, 0, 0.051), Y, X, 0.213, pearl)
        if lod == 0:
            d.box((-0.197, 0, 0.063), (0.088, 0.521, 0.063), metal, 0.01, electrum)
            d.mark((-0.195, 0, 0.103), Y, X, 0.431, 0.039, midnight)
            d.rod((0.202, -0.117, 0.06), (0.202, 0.117, 0.06), 0.027, steel, 9)
            loop = [
                (0.184, -0.083, 0.062),
                (0.252, -0.098, 0.091),
                (0.321, -0.074, 0.136),
                (0.342, 0, 0.146),
                (0.321, 0.074, 0.136),
                (0.252, 0.098, 0.091),
                (0.184, 0.083, 0.062),
            ]
            if cockpit:
                loop = [(x, y, 0.062 + (z - 0.062) * 0.105) for x, y, z in loop]
            d.hose(loop, 0.021, metal, 8)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            # Raised gunwale guard rail. A pendant strobe lives in the outer tip.
            if lod < 2:
                pts = []
                for x in (1.157, 1.623, 2.267, 2.848, 3.271, 3.459):
                    _, w, h, _ = rails(x)
                    rise = 0.218 - (max(x - 2.27, 0) * 0.103 if cockpit else 0)
                    pts.append((x, w * 0.927, h + rise))
                d.hose(pts, 0.022, electrum, 8 if lod == 0 else 5)
                for j, p in enumerate(pts):
                    if lod == 1 and j % 2:
                        continue
                    rise = 0.218 - (max(p[0] - 2.27, 0) * 0.103 if cockpit else 0)
                    d.rod(move(p, NZ, rise - 0.006), p, 0.026, metal, 8 if lod == 0 else 5)
                    if lod == 0:
                        d.rod(move(p, NZ, rise + 0.002), move(p, NZ, rise - 0.046), 0.044, rib, 9, 0.006, electrum)
                        d.rod(move(p, NZ, 0.021), move(p, Z, 0.019), 0.032, electrum, 8)
            else:
                # The thin rail and its matching dark line define the prow
                # in silhouette after the articulated handrail disappears.
                a, b, c = (1.174, 1.176, 1.059), (2.819, 0.759, 1.186), (3.449, 0.301, 1.282)
                d.bar(a, b, 0.054, 0.054, electrum)
                d.bar(b, c, 0.054, 0.054, electrum)
                for p in (a, c):
                    d.bar(p, move(p, NZ, 0.223), 0.048, 0.048, metal)
            d.box((2.113, 0.825, 1.004), (0.232, 0.173, 0.187), midnight, k, metal)
            d.mark((2.235, 0.82, 1.013), NY, Z, 0.111, 0.081, go if s > 0 else stop, 0.019)
            # Two fictional drive-bank lenses at the bow shoulders.
            d.prism((1.387, 0.831, 1.054), Y, Z, corner_rect(0.155, 0.149, 0.063), 1.105, midnight, k, rib)
            d.prism((1.354, 0.831, 1.13), Y, Z, corner_rect(0.166, 0.093, 0.049), 0.909, aqua, k, turq)
            d.prism((1.875, 0.831, 1.069), Y, Z, corner_rect(0.163, 0.151, 0.059), 0.205, coral, k, shiny)
            d.mark((1.984, 0.831, 1.072), NY, Z, 0.253, 0.227, shadow, 0.054)
            d.mark((1.991, 0.831, 1.072), NY, Z, 0.183, 0.137, jade, 0.034)
            if lod == 0:
                d.mark((1.997, 0.831, 1.072), NY, Z, 0.124, 0.053, lens, 0.015)
                for j in range(5):
                    x = 1.078 + j * 0.133
                    d.box((x, 0.831, 1.227), (0.059, 0.193, 0.025), metal, 0.005, electrum)
                    d.mark((x, 1.002, 1.124), X, Z, 0.045, 0.112, dark, 0.013)
                d.rod((0.939, 0.758, 1.253), (1.626, 0.758, 1.253), 0.013, steel, 7)
                d.rod((0.939, 0.914, 1.253), (1.626, 0.914, 1.253), 0.013, steel, 7)
                for x in (0.977, 1.517):
                    d.box((x, 0.826, 1.241), (0.078, 0.209, 0.057), graph, 0.009, steel)
                # Recessed navigation lamp, two-tone molded running mark
                d.box((2.548, 0.746, 1.01), (0.261, 0.113, 0.083), iron, 0.009, steel)
                d.mark((2.546, 0.803, 1.012), X, Z, 0.211, 0.039, go if s > 0 else stop, 0.009)


lens = light("d7ffff", 5)


def propulsion(d):
    lod = d.lod
    k = 0.017 if lod == 0 else 0
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            y = 0.639
            # Catamaran-like cheek panels sweep into the outboard cowls.
            a = [
                (-3.655, 0.295, 0.176, 0.539),
                (-3.482, 0.359, 0.116, 0.717),
                (-3.117, 0.323, 0.127, 0.834),
                (-2.868, 0.319, 0.313, 0.901),
            ]
            rings = [
                [(x, y + w, (lo + hi) * 0.5 + z) for w, z in corner_rect(hw, (hi - lo) * 0.5, 0.091)]
                for x, hw, lo, hi in a
            ]
            d.loft(rings, midnight, lambda i, j: rib if i == 0 else matte if j != 4 else coral, caps=(graph, midnight))
            d.prism((-3.292, y, 0.786), X, Y, corner_rect(0.31, 0.329, 0.105), 0.158, coral, k, shiny)
            d.mark((-3.288, y, 0.87), Y, X, 0.507, 0.439, dark, 0.071)
            d.logo((-3.288, y, 0.878), Y, X, 0.208, pearl)
            d.prism((-3.641, y, 0.457), Y, Z, corner_rect(0.27, 0.191, 0.089), 0.132, metal, k, steel)
            d.mark((-3.713, y, 0.452), Y, Z, 0.45, 0.283, shadow, 0.078)
            d.mark((-3.721, y, 0.459), Y, Z, 0.357, 0.191, jade, 0.061)
            d.mark((-3.727, y, 0.459), Y, Z, 0.247, 0.111, tint, 0.036)
            d.box((-3.405, y, 0.021), (0.558, 0.407, 0.323), belly, k, alloy)
            d.rod((-3.704, y, 0.072), (-3.473, y, 0.072), 0.176, rib, 14 if lod == 0 else 7)
            d.rod((-3.721, y, 0.072), (-3.69, y, 0.072), 0.139, seal, 14 if lod == 0 else 7)
            if lod == 2:
                continue
            d.rod((-3.731, y, 0.072), (-3.716, y, 0.072), 0.094, violet, 12)
            for i in range(3):
                d.mark((-3.735, y - 0.105 + 0.105 * i, 0.459), Y, Z, 0.053, 0.069, jade, 0.013)
            d.box((-3.467, y, 0.665), (0.076, 0.608, 0.087), graph, k * 0.5, iron)
            d.mark((-3.51, y, 0.669), Y, Z, 0.462, 0.035, taillight, 0.009)
            d.box((-3.422, 1.002, 0.563), (0.382, 0.073, 0.102), metal, k * 0.5, alloy)
            if lod == 0:
                # Waterjet framing, drive-unit spine and looped recovery cable.
                d.rod((-3.467, 0.828, 0.137), (-3.106, 0.84, 0.386), 0.052, electrum, 10, 0.006, iron)
                d.rod((-3.122, y, 0.871), (-2.878, y, 0.88), 0.035, steel, 8)
                for dy in (-0.21, 0.21):
                    for z in (0.371, 0.544):
                        d.buckle((-3.713, y + dy, z), NX, 0.017, electrum)
                    d.box((-3.587, y + dy, 0.716), (0.126, 0.077, 0.064), iron, 0.009, steel)
                    d.rod((-3.546, y + dy, 0.669), (-3.281, y + dy, 0.929), 0.022, electrum, 8)
                d.mark((-3.424, 1.043, 0.555), X, Z, 0.285, 0.036, shadow, 0.008)
                for j in range(4):
                    d.mark((-3.549 + j * 0.079, 1.048, 0.556), X, Z, 0.046, 0.023, plate)
                d.hose(
                    [
                        (-3.335, 0.368, 0.791),
                        (-3.389, 0.287, 0.835),
                        (-3.328, 0.209, 0.869),
                        (-3.237, 0.198, 0.873),
                        (-3.078, 0.293, 0.828),
                        (-2.897, 0.361, 0.791),
                    ],
                    0.023,
                    seal,
                    8,
                )
    # Narrow transom swim step and handrail. It shelters the exhaust glow in water.
    d.box((-3.381, 0, 0.281), (0.534, 0.582, 0.091), aluminum, k, electrum)
    d.mark((-3.386, 0, 0.335), Y, X, 0.491, 0.438, tread, 0.029)
    if lod < 2:
        for i in range(4):
            d.mark((-3.554 + i * 0.11, 0, 0.337), Y, X, 0.418, 0.039, graph)
        d.hose(
            [
                (-3.573, -0.18, 0.337),
                (-3.573, -0.18, 0.493),
                (-3.573, -0.137, 0.548),
                (-3.573, 0.137, 0.548),
                (-3.573, 0.18, 0.493),
                (-3.573, 0.18, 0.337),
            ],
            0.023,
            electrum,
            8,
        )


matte = P("37434a", 0.51, 0.39, tex=4)
aluminum = P("899395", 0.41, 0.7)
plate = light("ffeac9", 1.45)


def stern(d):
    level = d.lod
    k = 0.017 if level == 0 else 0
    # Engine room deck, twin louvered intakes, and maintenance access covers.
    rings = []
    for x, w, b, h in (
        (-3.094, 0.982, 0.723, 0.821),
        (-2.636, 1.004, 0.771, 0.934),
        (-2.114, 0.987, 0.805, 1.083),
        (-1.729, 0.906, 0.831, 1.132),
        (-1.32, 0.831, 0.867, 1.23),
    ):
        rings.append([(x, y, (b + h) * 0.5 + z) for y, z in corner_rect(w, (h - b) * 0.5, 0.041)])
    d.loft(rings, aqua, lambda i, j: pearl if j in (2, 6) else frost if j in (3, 5) else aqua, caps=(metal, midnight))
    with d.at((-2.398, 0, 0.999), rot_y(-13.748)):
        d.prism(ORIGIN, X, Y, corner_rect(0.58, 0.872, 0.09), 0.112, midnight, k, metal)
        d.mark((0, 0, 0.061), Y, X, 1.679, 1.104, dark, 0.073)
        d.mark((0, 0, 0.066), Y, X, 0.297, 1.046, coral, 0.047)
        d.mark((0, 0, 0.07), Y, X, 0.221, 0.983, shiny, 0.027)
        d.logo((-0.278, 0, 0.073), Y, X, 0.111, pearl)
        for s in (-1, 1):
            with d.at(ORIGIN, mirror(s)):
                d.mark((0, 0.495, 0.067), Y, X, 0.563, 1.014, seal, 0.051)
                for j in range(7):
                    x = -0.396 + j * 0.128
                    if level == 2:
                        d.mark((x, 0.498, 0.071), Y, X, 0.493, 0.074, metal)
                    else:
                        with d.at((x, 0.496, 0.09), rot_y(-16.42)):
                            d.box(ORIGIN, (0.087, 0.483, 0.04), rib, k * 0.3, alloy)
                            d.mark((-0.028, 0, 0.022), Y, X, 0.448, 0.019, metal)
                d.box((0.013, 0.825, 0.093), (0.884, 0.05, 0.077), metal, k * 0.44, electrum)
                if level == 0:
                    for x in (-0.48, 0.481):
                        d.buckle((x, 0.789, 0.068), Z, 0.018, electrum)
                    d.rod((-0.473, 0.211, 0.084), (0.462, 0.211, 0.084), 0.018, metal, 8)
                    d.box((0.358, 0.174, 0.098), (0.111, 0.088, 0.071), metal, 0.011, electrum)
                    d.buckle((0.351, 0.175, 0.131), Z, 0.018, graph)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            # Raised handrail follows the gunwale; on the real-time shadow side
            # undercuts and edge beads prevent the stern becoming one dark block.
            pts = [
                (-3.015, 1.016, 0.826),
                (-2.951, 1.071, 1.011),
                (-2.792, 1.117, 1.098),
                (-2.316, 1.184, 1.128),
                (-1.811, 1.196, 1.186),
                (-1.696, 1.167, 0.848),
            ]
            d.hose(pts, 0.028, electrum, 8 if level == 0 else 5)
            d.box((-2.982, 0.943, 0.818), (0.183, 0.263, 0.173), coral, k, shiny)
            d.mark((-3.076, 0.944, 0.833), Y, Z, 0.183, 0.068, taillight, 0.011)
            if level == 2:
                continue
            d.rod((-2.445, 1.17, 0.837), (-2.445, 1.164, 1.126), 0.028, metal, 8)
            d.box((-2.745, 1.017, 0.781), (0.507, 0.14, 0.118), midnight, k, metal)
            d.mark((-2.741, 1.094, 0.793), X, Z, 0.386, 0.034, taillight)
            d.box((-2.319, 1.031, 0.849), (0.421, 0.131, 0.118), frost, k, pearl)
            if level == 0:
                for j in range(4):
                    d.mark((-2.451 + j * 0.087, 1.025, 0.916), X, NY, 0.052, 0.082, iron)
                # Braided dock line coiled against the aft safety rail
                if s == 1:
                    pts = []
                    for i in range(61):
                        a = tau * i / 15
                        pts.append((-2.63 + 0.161 * cos(a), 1.103 + 0.092 * i / 61, 0.993 + 0.143 * sin(a)))
                    d.hose(pts, 0.017, hide, 6)
                    d.hose(
                        [(-2.471, 1.195, 0.99), (-2.394, 1.187, 0.875), (-2.322, 1.16, 0.821), (-2.262, 1.107, 0.855)],
                        0.016,
                        hide,
                        6,
                    )
                else:
                    # Orange flotation collar with two retroreflective bands
                    d.lathe(
                        (-2.57, 1.166, 0.958),
                        Y,
                        [
                            (-0.056, 0.193),
                            (-0.02, 0.224),
                            (0.022, 0.224),
                            (0.054, 0.194),
                            (0.053, 0.133),
                            (0.022, 0.109),
                            (-0.022, 0.109),
                            (-0.056, 0.137),
                            (-0.056, 0.193),
                        ],
                        coral,
                        24,
                        caps=False,
                    )
                    for j in range(4):
                        with d.at((-2.57, 1.166, 0.958), rot_y(45 + j * 90)):
                            d.mark((0, 0.057, 0.168), X, Z, 0.078, 0.073, pearl, 0.005)
    d.box((-3.047, 0, 0.849), (0.143, 1.347, 0.092), metal, k, alloy)
    d.mark((-3.123, 0, 0.847), Y, Z, 1.141, 0.053, taillight, 0.006)


def canopy(d, cockpit):
    level = d.lod
    k = 0.021 if level == 0 else 0
    # Bubble on a slightly aft-raked bridge. As with JACKAL, the pilot mesh has
    # open sightlines and uses the same corner hardpoints and exterior dimensions.
    a = [
        (-1.871, -0.786, 0.991),
        (0.671, -0.864, 0.967),
        (1.204, -0.586, 1.063),
        (1.204, 0.586, 1.063),
        (0.671, 0.864, 0.967),
        (-1.871, 0.786, 0.991),
    ]
    b = [
        (-1.371, -0.666, 1.956),
        (-0.018, -0.638, 1.977),
        (0.153, -0.482, 1.981),
        (0.153, 0.482, 1.981),
        (-0.018, 0.638, 1.977),
        (-1.371, 0.666, 1.956),
    ]
    if not cockpit:
        # Split continuous glazing with a slight optical falloff to the margins.
        for j in range(6):
            i = (j + 1) % 6
            count = 5 if level == 0 else 1
            for z0 in range(count):
                u0 = z0 / count
                u1 = (z0 + 1) / count
                points = [mix(a[j], b[j], u0), mix(a[i], b[i], u0), mix(a[i], b[i], u1), mix(a[j], b[j], u1)]
                out = sub(centroid(points), (-0.31, 0, 1.501))
                d.face(points, tint if j == 2 else glazing, out)
                for z in range(4):
                    p = d.v[-4 + z]
                    q = 1.37 - 0.84 * abs((u0 if z < 2 else u1) - 0.671)
                    d.v[-4 + z] = p[:-3] + glazing.tint("387281", 0.38 if j == 2 else 0.26).shade(q).c
    d.prism(
        (-0.591, 0, 1.981),
        X,
        Y,
        [
            (-0.879, -0.562),
            (-0.821, -0.716),
            (0.637, -0.706),
            (0.872, -0.531),
            (0.872, 0.531),
            (0.637, 0.706),
            (-0.821, 0.716),
            (-0.879, 0.562),
        ],
        0.123,
        pearl,
        k,
        frost,
    )
    d.prism((-0.633, 0, 2.061), X, Y, corner_rect(0.747, 0.604, 0.174), 0.108, aqua, k, turq)
    d.mark((-0.702, 0, 2.122), Y, X, 0.995, 1.024, dark, 0.142)
    d.label((-0.739, 0, 2.131), Y, X, "09", 0.613, ink, width=0.529, slant=0.161)
    d.logo((-0.249, 0, 2.137), Y, X, 0.127, coral)
    for i in range(6):
        j = (i + 1) % 6
        d.bar(a[i], a[j], 0.122, 0.141, metal, k * 0.68, edge=frost)
        d.bar(b[i], b[j], 0.116, 0.107, dark, k * 0.67, edge=metal)
        if i not in (2, 3) or not cockpit:
            d.bar(a[i], b[i], 0.081, 0.071, midnight, k * 0.6, edge=metal)
        elif cockpit:
            pass  # one-piece curved pilot canopy
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            # Sweeping side coamings, aft supports and navigation lights.
            d.prism(
                (0, 0.859, 0),
                X,
                Z,
                [(-1.923, 0.85), (0.866, 0.826), (1.228, 0.984), (0.573, 1.096), (-1.481, 1.179), (-1.83, 1.076)],
                0.173,
                frost,
                k,
                pearl,
            )
            d.prism(
                (0, 0.897, 0),
                X,
                Z,
                [(-1.978, 0.911), (-1.767, 0.885), (-1.221, 1.602), (-1.326, 1.91), (-1.611, 1.532)],
                0.164,
                aqua,
                k,
                turq,
                concave=True,
            )
            d.bar((-1.764, 1.014, 0.997), (-1.242, 0.637, 1.98), 0.096, 0.131, metal, k * 0.63, edge=electrum)
            d.bar((-1.793, 1.047, 0.973), (-1.301, 0.675, 1.929), 0.049, 0.101, coral, k * 0.41, edge=shiny)
            d.box((-1.334, 0.682, 1.983), (0.321, 0.157, 0.129), coral, k * 0.57, shiny)
            d.mark((-1.501, 0.682, 1.978), Y, Z, 0.123, 0.066, taillight, 0.012)
            d.box((-0.051, 0.654, 2.043), (0.294, 0.142, 0.135), dark, k * 0.5, metal)
            d.mark((-0.059, 0.728, 2.044), X, Z, 0.218, 0.074, go if s == 1 else stop, 0.018)
            d.box((-0.14, 1.011, 0.86), (2.213, 0.246, 0.079), tread, k * 0.4, rib)
            d.bar((-1.214, 1.176, 0.879), (0.953, 1.176, 0.887), 0.081, 0.073, metal, k * 0.5, edge=electrum)
            if level == 2:
                continue
            for i in range(10):
                d.mark((-1.078 + i * 0.203, 1.017, 0.907), X, NY, 0.073, 0.183, belly, 0.009)
            d.rod((-1.237, 0.626, 2.137), (-0.104, 0.626, 2.137), 0.026, electrum, 8)
            for x in (-1.107, -0.187):
                d.rod((x, 0.624, 2.068), (x, 0.624, 2.147), 0.031, metal, 8)
                d.box((x, 0.622, 2.086), (0.137, 0.079, 0.084), iron, k * 0.5, metal)
            if level == 0:
                d.rod((-0.633, 0.822, 1.116), (-0.676, 0.644, 1.957), 0.027, iron, 8)
                for i in range(6):
                    d.mark((-0.733 + i * 0.189, 0.952, 1.013), X, Z, 0.056, 0.056, dark, 0.012)
                d.rod((-1.46, 1.012, 1.374), (-1.28, 0.813, 1.808), 0.028, electrum, 8)
                d.rod((-1.537, 1.055, 1.216), (-1.429, 0.984, 1.438), 0.042, iron, 8, 0.008, metal)
                d.box((-0.449, 0.928, 1.095), (0.372, 0.079, 0.116), graph, 0.012, iron)
                d.rod((-0.571, 0.972, 1.089), (-0.324, 0.972, 1.089), 0.019, electrum, 9)
                d.box((-1.616, 0.924, 1.306), (0.273, 0.156, 0.159), frost, 0.021, pearl)
                d.mark((-1.614, 1.008, 1.302), X, Z, 0.176, 0.049, coral)
    d.box((-1.417, 0, 2.082), (0.171, 1.038, 0.106), dark, k * 0.57, metal)
    d.mark((-1.513, 0, 2.086), Y, Z, 0.973, 0.045, taillight, 0.009)
    d.box((0.167, 0, 2.072), (0.157, 0.946, 0.127), iron, k * 0.58, alloy)
    d.mark((0.249, 0, 2.079), NY, Z, 0.846, 0.067, led, 0.017)
    if level == 2:
        d.bar((-1.276, -0.475, 2.106), (-1.419, -0.475, 2.619), 0.032, 0.032, graph)
        return
    # Compact communications mast and segmented front running lamp
    for s in (-1, 1):
        y = 0.475 * s
        d.rod((-1.276, y, 2.106), (-1.316, y, 2.215), 0.047, metal, 8)
        d.rod((-1.316, y, 2.213), (-1.407, y, 2.531 if s == -1 else 2.376), 0.012, graph, 7)
        if s == -1:
            d.rod((-1.407, y, 2.53), (-1.419, y, 2.619), 0.014, coral, 7)
        else:
            d.rod((-1.403, y, 2.36), (-1.411, y, 2.419), 0.031, warm, 8)
    for i in range(8):
        d.mark((0.255, 0.097 * (i - 3.5), 2.079), NY, Z, 0.019, 0.082, graph)
    if level == 0:
        d.mark((-1.426, 0, 2.141), Y, X, 0.871, 0.078, coral, 0.011)
        d.label((-1.425, 0, 2.146), Y, X, "MANTA", 0.054, pearl, width=0.723, slant=0.173)
        d.rod((1.044, -0.472, 1.209), (1.003, 0.211, 1.276), 0.012, iron, 8)
        d.bar((1.027, -0.19, 1.237), (0.976, 0.493, 1.278), 0.015, 0.026, seal, 0.004)


def weather(d):
    # Recessed port utility slots. The parallel belt receives a few small chips
    # of dock abrasion, then a salt gradient is baked at the waterline.
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):

            def hullpt(x, j, t, lift=0.006):
                _, w, h, k = rails(x)
                bottom = max(k + 0.127, 0.004)
                frac0, frac1 = (0.246, 0.668) if j == 6 else (0.668, 0.767)
                w0, w1 = (0.915, 0.969) if j == 6 else (0.969, 0.989)
                return (x, w * (w0 + (w1 - w0) * t) + lift, bottom + (h - bottom) * (frac0 + (frac1 - frac0) * t))

            # Bow racing slash, inset service cove and rib break.
            for j in range(3):
                x = 1.398 + j * 0.18
                for a, b in ((0, 0.5), (0.5, 1.0)):
                    d.face(
                        [hullpt(x + u - 0.098 * t, 6, t) for u, t in ((0, a), (0.101, a), (0.101, b), (0, b))], pearl, Y
                    )
            for x in (-2.43, -1.774, 0.937, 2.148):
                c = hullpt(x, 6, 0.551)
                u = unit(sub(hullpt(x + 0.12, 6, 0.551), hullpt(x - 0.12, 6, 0.551)))
                v = unit(sub(hullpt(x, 6, 0.69), hullpt(x, 6, 0.39)))
                n = unit(cross(v, u))
                d.prism(c, u, v, corner_rect(0.101, 0.043, 0.027), 0.027, metal, 0.006, electrum)
                d.mark(move(c, n, 0.018), u, v, 0.152, 0.055, shadow, 0.017)
                for k in (-1, 1):
                    d.buckle(move(move(c, n, 0.017), u, k * 0.083), n, 0.007, steel)
            for j in range(117):
                x = d.rng.uniform(-2.951, 2.62)
                t = d.rng.uniform(0.17, 0.95)
                if -1.62 < x < 0.723:
                    t *= 0.153
                ln = d.rng.uniform(0.008, 0.051)
                ht = d.rng.uniform(0.006, 0.026)
                d.face(
                    [
                        hullpt(x + u, 6, t + v, 0.008)
                        for u, v in ((-ln, 0), (ln * 0.526, -ht * 0.3), (ln, ht * 0.521), (-ln * 0.63, ht * 0.727))
                    ],
                    (frost if j % 6 == 0 else dark).shade(d.rng.uniform(0.71, 0.95)),
                    Y,
                )
            for j in range(34):
                x = d.rng.uniform(-2.628, 1.961)
                _, w, h, k = rails(x)
                d.mark((x, w * 1.036, h * 0.86 + 0.011), X, Z, d.rng.uniform(0.009, 0.076), 0.009, rib)
            # Fore entry mirror and quarter rails at the cockpit pillars.
            d.rod((0.386, 0.893, 1.063), (0.338, 1.052, 1.242), 0.033, metal, 8)
            d.prism((0.322, 1.11, 1.253), Y, Z, corner_rect(0.142, 0.067, 0.028), 0.117, frost, 0.018, pearl)
            d.mark((0.262, 1.108, 1.253), Y, Z, 0.209, 0.087, glazing, 0.021)
            d.mark((0.384, 1.106, 1.254), NY, Z, 0.169, 0.022, glass, 0.005)
            # Running-light access hatch and two unpainted securing pins
            d.box((-0.413, 1.212, 0.841), (0.482, 0.117, 0.06), midnight, 0.011, rib)
            for x in (-0.579, -0.242):
                d.buckle((x, 1.209, 0.878), Z, 0.021, metal)
            d.mark((-0.413, 1.21, 0.878), X, NY, 0.194, 0.039, coral)
            for j in range(5):
                d.mark((-0.48 + j * 0.032, 1.209, 0.881), X, NY, 0.016, 0.026, ink)
            # Engine pod recovery eye and molded casing seams
            d.hose(
                [
                    (-3.546, 0.914, 0.374),
                    (-3.613, 0.947, 0.34),
                    (-3.634, 0.931, 0.284),
                    (-3.614, 0.913, 0.25),
                    (-3.53, 0.909, 0.269),
                ],
                0.017,
                coral,
                8,
            )
            for dy in (-0.22, 0.22):
                d.buckle((-3.368, 0.641 + dy, 0.887), Z, 0.021, metal)
            for x in (-3.504, -3.285, -3.147):
                d.box((x, 0.645, 0.321), (0.03, 0.708, 0.071), iron, 0.009, steel)
            # Rear visor stays and little inboard amber wedges
            d.bar((-1.901, 0.665, 1.093), (-1.455, 0.531, 1.901), 0.049, 0.057, metal, 0.007, edge=electrum)
            d.mark((-1.496, 0.512, 1.952), Y, Z, 0.078, 0.036, orange, 0.009)
            # More purposeful pad retention stops and ruby rear collar lights
            for y in (0.212, 0.425):
                d.buckle((-1.507, y, 2.062), NX, 0.017, electrum)
            d.box((-1.603, 0.899, 1.193), (0.121, 0.237, 0.066), rib, 0.012, metal)
    # Dorsal shell receive bars break up the black aft light transom.
    d.rod((-1.483, -0.587, 1.837), (-1.483, 0.587, 1.837), 0.022, metal, 9)
    for s in (-1, 1):
        d.rod((-1.476, 0.548 * s, 1.837), (-1.513, 0.548 * s, 1.832), 0.044, rib, 9)
    d.mark((-1.511, 0, 2.033), Y, Z, 0.567, 0.028, coral)
    d.label((-1.517, 0, 2.033), Y, Z, "SEA RUNNER", 0.021, ink, width=0.581, spacing=0.22)


def patina(a):
    p = a[:, :3]
    salt = np.clip((0.372 - p[:, 2] + 0.051 * np.sin(9 * p[:, 0]) + 0.0035 * np.cos(17.92 * p[:, 0])) * 2.7, 0, 1)
    salt *= a[:, 10] < 0.2
    a[:, 12:] += (np.array([107, 111, 93]) - a[:, 12:]) * (0.19 * salt)[:, None]
    a[:, 8] = np.minimum(0.92, a[:, 8] + 0.091 * salt)


def helm():
    d = Dock()
    # Soft rubber wheel with brushed three-spoke center and finger detents.
    d.lathe(
        ORIGIN,
        X,
        [(-0.028, 0.051), (-0.009, 0.069), (0.039, 0.071), (0.066, 0.061), (0.156, 0.051)],
        graph,
        20,
        [metal, iron, graph, rubber],
        (midnight, iron),
    )
    d.logo((-0.03, 0, 0), Y, Z, 0.047, pearl)
    for i in range(3):
        with d.at(ORIGIN, rot_x(i * 120)):
            d.prism(
                ORIGIN,
                Y,
                Z,
                [(-0.024, -0.045), (-0.052, -0.173), (0.036, -0.176), (0.031, -0.108), (0.019, -0.041)],
                0.024,
                metal,
                0.005,
                electrum,
            )
            d.mark((-0.015, 0, -0.124), Y, Z, 0.033, 0.053, midnight, 0.008)
    pts = [(-0.008, 0.183 * cos(tau * j / 44), 0.183 * sin(tau * j / 44)) for j in range(45)]
    d.hose(pts, 0.021, seal, 10, False)
    for j in range(6):
        with d.at(ORIGIN, rot_x(j * 60)):
            d.box((-0.008, 0, 0.184), (0.047, 0.048, 0.045), coral if j == 0 else metal, 0.007, electrum)
            d.buckle((-0.032, 0, 0.187), NX, 0.011, graph)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            d.rod((-0.013, 0.147, 0.079), (-0.024, 0.151, 0.078), 0.032, iron, 12)
            d.rod((-0.024, 0.151, 0.078), (-0.043, 0.161, 0.077), 0.033, graph, 12, 0.006, metal)
            d.mark((-0.05, 0.162, 0.076), Y, Z, 0.021, 0.022, warm, 0.004)
    from instrument_art import yoke_trim
    yoke_trim(d, True)
    return d


def interior(d):
    # White fiberglass buck around a vinyl cockpit with a run of brass toggle keys.
    d.box((0.364, 0, 1.062), (0.937, 1.521, 0.47), frost, 0.071, pearl)
    d.box((0.238, 0, 1.246), (0.741, 1.384, 0.236), dark, 0.045, aqua)
    d.box((0.169, 0, 1.319), (0.638, 1.291, 0.121), avionics.vinyl, 0.037, iron)
    d.box((-0.067, 0, 1.353), (0.23, 1.184, 0.231), midnight, 0.028, rib)
    d.mark((-0.187, 0, 1.357), Y, Z, 1.091, 0.184, graph, 0.021)
    d.box((-0.118, 0, 1.47), (0.179, 1.218, 0.043), frost, 0.009, pearl)
    d.mark((-0.211, 0, 1.471), Y, Z, 1.101, 0.019, aqua)
    d.mark((-0.122, 0, 1.494), Y, X, 0.298, 0.092, dark, 0.009)
    d.logo((-0.124, 0, 1.496), Y, X, 0.064, coral)
    for s in (-1, 1):
        for i in range(8):
            d.mark((-0.113, (0.201 + i * 0.047) * s, 1.493), Y, X, 0.027, 0.059, metal, 0.005)
        d.buckle((-0.117, 0.582 * s, 1.494), Z, 0.012, steel)
    d.mark((-0.217, 0, 1.47), Y, Z, 0.271, 0.009, phosphor)
    d.rod((-0.137, 0, 1.316), (0.009, 0, 1.278), 0.079, iron, 16, 0.012, metal)
    for s in (-1, 1):
        avionics.toggles(d, (-0.195, 0.438 * s, 1.286), 0.19)
        with d.at(ORIGIN, mirror(s)):
            d.box((0.089, 0.688, 1.322), (0.421, 0.164, 0.179), frost, 0.018, pearl)
            d.box((0.066, 0.684, 1.417), (0.271, 0.137, 0.071), iron, 0.014, metal)
            for k in range(4):
                d.mark((-0.019 + k * 0.057, 0.682, 1.457), Y, X, 0.099, 0.029, tread)
            avionics.beacon(d, (-0.123, 0.677, 1.329), 0.027, taillight)
            d.box((-0.434, 0.806, 1.037), (1.887, 0.148, 0.317), frost, 0.047, pearl)
            d.box((-0.477, 0.719, 1.119), (1.523, 0.139, 0.176), hide, 0.034, frost)
            d.mark((-0.573, 0.644, 1.164), NX, Z, 1.117, 0.027, aqua)
            d.box((-0.196, 0.649, 1.166), (0.411, 0.13, 0.162), graph, 0.021, metal)
            d.rod((-0.831, 0.753, 1.142), (-0.829, 0.613, 1.221), 0.026, metal, 8)
            d.rod((-1.151, 0.762, 1.119), (-1.152, 0.615, 1.217), 0.026, metal, 8)
            d.rod((-0.813, 0.616, 1.22), (-1.169, 0.616, 1.22), 0.031, pearl, 10)
            # Cabin window posts match the hard points and add visible joinery
            d.rod((0.523, 0.779, 1.102), (-0.067, 0.591, 1.963), 0.033, electrum, 10)
            d.rod((0.477, 0.778, 1.199), (0.358, 0.724, 1.346), 0.041, rubber, 8)
            d.hose(
                [
                    (0.185, 0.687, 1.569),
                    (0.076, 0.586, 1.558),
                    (-0.023, 0.568, 1.719),
                    (-0.026, 0.573, 1.784),
                    (0.025, 0.629, 1.823),
                ],
                0.021,
                coral,
                10,
            )
            d.rod((-0.961, 0.752, 1.106), (-0.964, 0.631, 1.919), 0.033, metal, 8)
            d.box((-1.342, 0.363, 1.135), (0.174, 0.639, 0.492), hide, 0.04, frost)
            d.box((-1.414, 0.362, 1.332), (0.146, 0.603, 0.182), aqua, 0.028, turq)
            d.mark((-1.332, 0.351, 1.327), NY, Z, 0.483, 0.081, pearl, 0.016)
            d.rod((-1.372, 0.623, 1.133), (-1.323, 0.593, 1.938), 0.039, metal, 9)
    # Demister grille, sun hood and compass puck
    d.box((0.19, 0, 1.381), (0.137, 1.081, 0.043), midnight, 0.012, metal)
    for k in range(20):
        d.mark((0.192, (k - 9.5) * 0.05, 1.404), Y, X, 0.029, 0.112, rib, 0.005)
    d.box((0.124, 0, 1.879), (0.181, 1.128, 0.086), dark, 0.014, metal)
    d.mark((0.029, 0, 1.878), Y, Z, 1.026, 0.067, midnight, 0.009)
    d.label((0.024, 0, 1.878), Y, Z, "MANTA 09", 0.043, phosphor, width=0.634, slant=0.113)
    for s in (-1, 1):
        d.mark((0.022, 0.348 * s, 1.878), Y, Z, 0.24, 0.021, jade if s > 0 else stop)
    # The enclosed pilot mesh has more helmet clearance inside its roof.
    d.v = [(x, y, z + 0.189 * max(0.0, min(1.0, (z - 1.534) / 0.322)), *tail) for x, y, z, *tail in d.v]
    from instrument_art import cabin_finish, marine_dash
    marine_dash(d)
    cabin_finish(d, 1)


phosphor = light("aff1f9", 2.4)


def distant_boat():
    """A low strip of aqua hull and twin bright engine cowls at the horizon."""
    d = Dock(3)
    rings = []
    for i in (0, 2, 5, 7, 9, 10, 12):
        x, w, h, k = hull_sections[i]
        base = max(k + 0.088, 0.0)
        p = [(0, k), (0.865 * w, base), (1.034 * w, h - 0.127), (1.016 * w, h), (0.612 * w, h + 0.157)]
        rings.append([(x, y, z) for y, z in p + [(-y, z) for y, z in p[:0:-1]]])
    d.loft(rings, aqua, lambda i, j: (belly, aqua, midnight, frost, turq)[min(j, 8 - j)], caps=(midnight, coral))
    a = [
        (-1.938, -0.924, 0.797),
        (0.951, -0.923, 0.844),
        (1.261, -0.581, 1.03),
        (1.261, 0.581, 1.03),
        (0.951, 0.923, 0.844),
        (-1.938, 0.924, 0.797),
    ]
    b = [
        (-1.39, -0.684, 2.051),
        (-0.012, -0.646, 2.044),
        (0.166, -0.506, 2.048),
        (0.166, 0.506, 2.048),
        (-0.012, 0.646, 2.044),
        (-1.39, 0.684, 2.051),
    ]
    d.loft([a, b], glazing, caps=(None, glazing))
    d.box((-0.609, 0, 2.037), (1.697, 1.395, 0.169), aqua)
    d.mark((-0.615, 0, 2.129), Y, X, 0.992, 1.121, dark)
    d.mark((0.249, 0, 2.075), NY, Z, 0.843, 0.094, led)
    d.mark((-1.465, 0, 2.077), Y, Z, 0.938, 0.083, taillight)
    d.box((-2.414, 0, 0.919), (1.355, 1.913, 0.315), dark)
    d.box((1.557, 0, 1.022), (1.431, 1.931, 0.192), pearl)
    d.mark((-2.484, 0, 1.089), Y, X, 0.274, 1.018, shiny)
    for s in (-1, 1):
        with d.at(ORIGIN, mirror(s)):
            d.box((-3.355, 0.638, 0.34), (0.735, 0.664, 0.873), midnight)
            d.box((-3.283, 0.634, 0.788), (0.629, 0.673, 0.176), coral)
            d.mark((-3.734, 0.637, 0.431), Y, Z, 0.374, 0.192, jade)
            d.bar((-1.827, 0.986, 1.077), (-1.28, 0.732, 2.041), 0.13, 0.14, aqua)
            d.box((1.499, 0.896, 1.104), (1.211, 0.276, 0.289), turq)
            d.mark((2.113, 0.898, 1.102), NY, Z, 0.164, 0.125, jade)
    return d


def boat(lod=0, cockpit=False):
    if lod == 3:
        return distant_boat()
    d = Dock(lod)
    hull(d, cockpit)
    bow(d, cockpit)
    stern(d)
    propulsion(d)
    canopy(d, cockpit)
    if lod == 0:
        weather(d)
    if cockpit:
        from instrument_art import cockpit_profile
        cockpit_profile(d, True)
        interior(d)
    return d


if __name__ == "__main__":
    ao = int(sys.argv[1]) if len(sys.argv) > 1 else 56
    # instruments.sh builds the pilot view and helm with the other cabins.
    for lod in (0, 1, 2, 3):
        mesh = boat(lod)
        mesh.save(
            "fleet_boat" + (f"_lod{lod}" if lod else ""),
            ao,
            ao_strength=0.65,
            grade=patina,
            preview="preview" in sys.argv,
        )
